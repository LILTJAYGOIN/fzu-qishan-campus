"""同一三维视点两侧的附加底片。主机原片只读，所有运行都核对 M1 的 137 项输入。
中心仍用无损原卷。独立宽片只保存左右各 320 原像素的外延及各 128 像素的搭接带。
横向按 4:3 变形宽银幕采样，每次 1920 × 1080，保持纵向角分辨率，出片时还原。
这里不移动相机，不改焦距。不反射画面、不复制边缘、不处理别的时刻的图像。
"""
from pathlib import Path
import sys,types,os,datetime,hashlib,time,shutil,json
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'制作'))
import recording as r,fullflight as ff
import numpy as np,cv2
cv2.setNumThreads(2)
ROOT=r.ROOT
SIGN='50a97ae2947c443451f80212932dfde8fb39925d96609471903c780114acebb8'
Q=ROOT/'核验/宽银幕'
R=ROOT/'剪辑/侧幅'
GL=ROOT/'制作/gl'
SAMPLES=(48,12,6)
SIDE=336
OVER=128
WIDTH=2560
EXT=320
def gate(lens,aspect):
    vp=ff.perspective(lens,aspect)
    # 固定焦距下列数增加 1/3 的像平面，纵坐标保持逐像素相等。
    vp[0]*=.75
    return vp
def supplement(cam):
    # 限在这一趟左右采样。阴影、窗面选择、世界坐标接触和主底片完全共用。
    # 主画面以及路面和水面的对应投影同时覆盖两侧。
    fn=ff.Photography.image
    call=types.FunctionType(fn.__code__,dict(fn.__globals__,perspective=gate),fn.__name__,fn.__defaults__,fn.__closure__)
    # 将横向坐标还原到主片的镜头通光曲线，防止搭接带处出现亮暗缝。
    code=lambda f:(GL/f).read_text('utf-8-sig')
    response=code('response.glsl')
    assert response.count('dot(q,q)')==1
    response=response.replace('dot(q,q)','dot(q*vec2(4./3.,1.),q*vec2(4./3.,1.))')
    for name in ('post','add'):
        shader=code(name+'.frag')
        assert shader.count('#include "response.glsl"')==1
        p=cam.ctx.program(vertex_shader=code('full.vert'),fragment_shader=shader.replace('#include "response.glsl"',response))
        cam.quad[p]=cam.ctx.vertex_array(p,[])
        setattr(cam,name,p)
    return lambda n:call(cam,n,*SAMPLES)
def checkgate():
    for f in (4501,4891,5253,6973,7556,9345):
        eye,aim,lens=ff.MASTER.look((f+.5)/24)
        view=ff.look(eye,aim)
        a=ff.perspective(lens,16/9)@view
        b=gate(lens,16/9)@view
        assert np.allclose(a[1:],b[1:]) and np.allclose(960*a[0],1280*b[0])
    assert 2*(EXT+960)==WIDTH and 4*SIDE==3*(EXT+OVER)
def file(p,n):return p/('%05d'%(n//120*120))/('%05d.png'%n)
def pack(im):
    assert im.shape==(1080,1920,3)and im.dtype==np.uint8
    return np.concatenate((im[:,:SIDE],im[:,-SIDE:]),axis=1)
def put(path,im):
    assert not path.exists()
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.parent/(path.stem+'_'+str(time.time_ns())+'.part')
    ok,a=cv2.imencode('.png',im[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,2]);assert ok
    with tmp.open('xb')as f:f.write(a.tobytes())
    back=cv2.imdecode(np.fromfile(tmp,np.uint8),1)
    assert back is not None and np.array_equal(back,im[:,:,::-1])
    tmp.rename(path)
    return hashlib.sha256(a).hexdigest()
def read(p,n,verify=True):
    path=file(p,n)
    a=np.fromfile(path,np.uint8)
    if verify:
        d=r.read(path.with_suffix('.json'))
        assert d['frame']==n and d['sign']==SIGN and d['sha256']==hashlib.sha256(a).hexdigest()
    back=cv2.imdecode(a,1)
    assert back.shape==(1080,SIDE*2,3)
    return cv2.cvtColor(back,cv2.COLOR_BGR2RGB)
def start(name):
    assert name.isalnum()
    root,manifest,sign=r.setup('M1')
    assert sign==SIGN and not list((root/'在拍').iterdir())
    conf=manifest['摄影表']
    assert (conf['fps'],conf['total'],conf['probes'],conf['sample'],conf['by_chapter'])==(24,9960,2,list(SAMPLES),{})
    checkgate()
    dest=R/name;dest.mkdir(parents=True,exist_ok=True)
    stamp=dict(source=SIGN,sha=r.sha(Path(__file__)),gate=[WIDTH,1080],packed=[1920,1080],side=SIDE,overlap=OVER,extra=EXT,
               native='M1',model='AV11',camera='CF6',fps=24,samples=list(SAMPLES),shutter=ff.SHUTTER)
    path=dest/'侧幅记录.json'
    if path.is_file():assert r.read(path)==stamp
    else:r.jsonout(path,stamp)
    return dest
def shoot(name,mode,*targets):
    assert sys.flags.optimize==0
    p=start(name)
    savefull=mode=='试底'
    if savefull: frames=list(map(int,targets))
    else:
        assert mode=='连续'
        lo,hi=map(int,targets)
        assert 0<=lo<hi<=9960
        frames=range(lo,hi)
    timed=[];cam=None
    t0=time.monotonic()
    for n in frames:
        path=file(p,n)
        if path.with_suffix('.json').exists():
            read(p,n);continue
        if path.exists():raise RuntimeError(('有底片待核对',n))
        if cam is None:
            assert shutil.disk_usage(p).free>9*2**30
            cam=r.Photography(2)
            capture=supplement(cam)
        tick=time.monotonic()
        im=capture(n)
        if savefull:
            fp=Q/name/'试底'/('%05d.png'%n)
            put(fp,im)
        key=put(path,pack(im))
        sec=time.monotonic()-tick
        d=dict(frame=n,sha256=key,sign=SIGN,render=round(sec,4),sample=list(SAMPLES),
               time=datetime.datetime.now().astimezone().isoformat(timespec='seconds'))
        if len(timed)%8==0 or n==frames[-1]:
            assert shutil.disk_usage(p).free>8*2**30
            d['gpu']=r.healthy(cam,True)
            print('两翼',n,round(sec,3),d['gpu'],flush=True)
        r.jsonout(path.with_suffix('.json'),d)
        timed.append(sec)
    assert r.setup('M1')[2]==SIGN
    print(len(timed),'new',len(frames),'checked',round(time.monotonic()-t0,3),'s',round(sum(timed)/max(1,len(timed)),4),'s/frame')
if __name__=='__main__':shoot(*sys.argv[1:])

