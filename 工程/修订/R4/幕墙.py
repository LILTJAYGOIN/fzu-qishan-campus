"""R4 机院近景着色测试。相同网格和曝光，对一处蓝玻璃加拍真实前院的反射。
源文件、M1 原卷及以前的补摄均只读。每格仍相对于 M1 单独恢复。
"""
from pathlib import Path
import importlib.util,hashlib,zipfile,sys,json,io
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
import 园路摄影 as lake
from 园路摄影 import ROOT,QA,MODEL,BASE,c,r,sv,source,render3,取用,old,last,sha,read,save,INTERNAL
from 湖岸 import arr
from geo import base
import reflection
HERE=Path(__file__).resolve().parent
TINT=HERE/'雨后幕墙.glsl'
PROJ=ROOT/'核验/修订/R3/视野.npz'
START=3552;END=3888;UNITS='原幅'
TRIAL=(3734,3688,3769,3805,3841,3651,3591,3552,3872,3887)
F=base(490,358)
ORIGIN=np.asarray(F.p(-2.067,-13.361,0.))
NORM=np.array([F.s,-F.c,0.])
PLANE=tuple(map(float,[*NORM,-np.dot(NORM,ORIGIN)-1.701]))
BaseFacet=reflection.Facet
BaseLibrary=last.Library
def code():
    origin=(last.ORIGINAL/'bounce.glsl').read_text('utf-8-sig')
    tail=' return color;'
    assert origin.count(tail)==1
    return origin.replace(tail,TINT.read_text('utf-8-sig')+'\n'+tail)
class Tint:
    def read_text(self,encoding):return code()
class Library(BaseLibrary):
    def __truediv__(self,k):return Tint() if k=='bounce.glsl'else super().__truediv__(k)
class Facet(BaseFacet):
    def __init__(self,r,limit):
        assert limit==4 and reflection.NMAX==5
        super().__init__(r,5)
    def shoot(self,cam,t):
        # 主路径仍精确使用前四层的原始权重。额外镜面单独从最后一层读取。
        assert not self.needed and len(self.planes)<=4
        self.planes=[*self.planes,PLANE]
        return super().shoot(cam,t)
class Camera(lake.Camera):
    def __init__(self,probes=2):
        assert last.Library is BaseLibrary and BaseFacet is reflection.Facet
        try:
            last.Library=Library
            reflection.Facet=Facet
            super().__init__(probes)
            assert self.facets.limit==5
        finally:
            last.Library=BaseLibrary
            reflection.Facet=BaseFacet
def mesh():
    with zipfile.ZipFile(MODEL)as z:
        m=arr(z,'N04_m')
        p=arr(z,'N04_p')
        np.testing.assert_allclose(p[18293]@NORM+PLANE[-1],0,atol=.00015)
        indices=np.flatnonzero(m==181).tolist()
        assert len(indices)==344
        for i in [18311,18441,18558,23935,24007]:
            assert m[i]==38 and m[i-1]==32
            indices.extend([i-1,i])
        xyz=p[indices]
    return xyz
def project(q,points):
    mat=q[4:20].reshape(4,4)
    clip=points@mat[:,:3].T+mat[:,3]
    return clip[...,:2]/clip[...,3:]*[960.,-540.]+[959.5,539.5],clip[...,3]
def timing():
    p=mesh()
    with np.load(PROJ)as z:table=z['rows']
    near=np.flatnonzero(np.linalg.norm(table[:,1:4]-[84,566,11],axis=1)<116.15)
    ids=[]
    for n in near:
        mat=table[n,4:20].reshape(4,4)
        clip=p@mat[:,:3].T+mat[:,3]
        x,y,z,w=clip.transpose(2,0,1)
        see=np.logical_and.reduce([d.max(1)>=0 for d in (w-1.11,1.005*w-x,1.005*w+x,1.008*w-y,1.008*w+y)])
        if see.any():ids.append(int(n))
    assert START+5<min(ids)<max(ids)<END-5
    return dict(直接候选=[min(ids),max(ids)],数量=len(ids),正面方程=PLANE,窗面四边形数=len(p),
        方式='主摄影直接可见的近距幕墙面和五扇微启上悬窗。快门前后的余量在区间两端。远处及其他镜面中的二次光沿用原始摄影。')
def base_rgb(raw,i):
    if 取用.use(i):return render3.restore(raw,i)
    assert not old.use(i) and not lake.film.use(i)
    return raw
def change(clip):
    file=clip.CAMERA
    def sign(create=False):
        tag=lake.checked()
        assert read(lake.film.CAMERA)['网格']==sha(MODEL)
        stamp=dict(版次=clip.NAME,原摄影=BASE,R4=tag,网格=sha(MODEL),面砖=sha(last.SHADER),玻璃=sha(TINT),
            反射=sha(ROOT/'制作/reflection.py'),底片程序=sha(INTERNAL),计算=sha(Path(__file__)),定位=sha(PROJ),面板=timing(),
            着色编译源=hashlib.sha256(code().encode()).hexdigest(),曝光=read(lake.film.CAMERA)['摄影参数'],范围=clip.RANGES)
        stamp=json.loads(json.dumps(stamp))
        if create and not file.exists():
            file.parent.mkdir(exist_ok=True,parents=True);clip.QA.mkdir(exist_ok=True,parents=True);save(file,stamp)
        assert read(file)==stamp
        return r.digest(stamp)
    return sign
def batch(name):
    assert name in ('MXA','MXB','MXC')
    spec=importlib.util.spec_from_file_location('mx_'+name,INTERNAL)
    v=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    v.NAME=name;v.HOME=c.CUTS_DIR/name;v.QA=QA/name;v.FIX=MODEL
    v.WORK={UNITS:v.HOME};v.CAMERA=v.HOME/'补摄清单.json'
    v.RANGES={UNITS:[[START,END]]};v.PICKS=TRIAL;v.ENDS={START,END-1}
    v.Revision=Camera;v.source_check=change(v)
    return v
def images(v,trial):
    key=v.source_check(True)
    folder,_,rows,sign=c.catalog('M1')
    assert sign==BASE
    selected=TRIAL if trial else v.plan(UNITS)
    todo={i for i in selected if not v.where(UNITS,i).with_suffix('.json').is_file()}
    if not todo:return
    cam=Camera(2)
    shot=lambda i:cam.image(i,*sv.SAMPLES)
    if trial:
        for i in TRIAL:
            if i in todo:v.take(cam,shot,UNITS,i,source(i,folder,rows),key)
    else:
        for x in rows:
            if not any(x['first']<=n<x['end']for n in todo):continue
            src,meta=c.locations(folder,x)
            assert c.finishroll(folder,x,BASE,True)
            with c.reader(src)as f:
                for row in read(meta)['timings']:
                    a=c.frame(f);i=row['frame']
                    assert v.md(a)==row['md5']
                    if i in todo:v.take(cam,shot,UNITS,i,a,key)
                c.done(f)
    assert key==v.source_check()

def readonly(v,trial=False):
    import 映色
    映色.install()
    folder,_,rows,key=c.catalog('M1')
    assert key==BASE
    pts=mesh()
    with np.load(PROJ)as z:mt=z['rows']
    pairs={};data=[]
    def compare(raw,i):
        before=base_rgb(raw,i)
        after=v.restore(raw,i)
        patch=cv2.absdiff(before,after).max(2)
        count=int((patch>=5).sum())
        outside=None
        if count:
            uv,depth=project(mt[i],pts)
            assert depth.min()>0
            poly=cv2.convexHull(np.rint(uv.reshape(-1,2)).astype('i4'))
            gate=np.zeros_like(patch)
            cv2.fillConvexPoly(gate,poly,1);cv2.polylines(gate,[poly],True,1,31)
            outside=int((patch[gate==0]>=5).sum())
        if i in TRIAL:
            pairs[i]=tuple(映色.fl.grade(np.ascontiguousarray(k))for k in (before,after))
        data.append(dict(帧=i,五级以上=count,峰值=int(patch.max()),投影外五级以上=outside or 0,
                  均差=round(float(patch.mean()),7),变化边界=list(cv2.boundingRect(np.uint8(patch>=5)))))
    if trial:
        for i in sorted(TRIAL):compare(source(i,folder,rows),i)
    else:
        for x in rows:
            if x['end']<=START or x['first']>=END:continue
            src,meta=c.locations(folder,x)
            assert c.finishroll(folder,x,BASE,True)
            with c.reader(src)as f:
                for row in read(meta)['timings']:
                    a=c.frame(f);i=row['frame']
                    assert v.md(a)==row['md5']
                    if v.use(i):compare(a,i)
                c.done(f)
        assert [x['帧']for x in data]==list(range(START,END))
    if trial:
        dest=v.QA/'初看';dest.mkdir(exist_ok=True)
        for n,(before,after) in pairs.items():
            file=dest/f'{n}.png'
            if not file.exists():
                with file.open('xb')as fp:Image.fromarray(after).save(fp,format='PNG',compress_level=3)
        board(pairs,v.QA/'机院幕墙对照.png')
    checks=[x['帧']for x in data if x['五级以上']]
    note=dict(批次=v.source_check(),比较='未加后期调色与局部修正的 RGB。逐格与同一时刻前一版相比。检查所有幕墙及开扇顶点的投影凸包，快门与滤光留出 16 像素。',帧数=len(data),首尾五级以上=[data[0]['五级以上'],data[-1]['五级以上']],明显变化区间=[min(checks),max(checks)]if checks else [],投影外五级以上峰值=max(u['投影外五级以上']for u in data),明细=data)
    file=v.QA/('试片检查.json' if trial else '取用检查.json')
    if not file.exists():save(file,note)
    assert read(file)==note
    print({k:d for k,d in note.items() if k!='明细'},flush=True)
    if trial:print(data)
    else:assert not any(note['首尾五级以上'])and checks
def board(pairs,dest,decoded=False):
    items=[(3688,776,336),(3734,257,368),(3769,14,438),(3805,0,536)]
    h=376;w=772;W=w*2+72
    sheet=Image.new('RGB',(W,len(items)*(h+48)+149),'#102024')
    d=ImageDraw.Draw(sheet)
    def font(size):return ImageFont.truetype(str(ROOT/'剪辑/字稿/notoserifsc/NotoSerifSC[wght].ttf'),size)
    d.text((24,13),'机械工程及自动化学院　/　前院反射',font=font(30),fill='#efdfc6')
    d.text((24,68),'原摄影',font=font(22),fill='#b6cac6')
    d.text((48+w,68),'交付版回读' if decoded else '同一位置的补摄',font=font(22),fill='#ebca96')
    for j,(i,x,y)in enumerate(items):
        yy=j*(h+48)+116
        for k,pix in enumerate(pairs[i]):
            sheet.paste(Image.fromarray(pix[y:y+h,x:x+w]),(24+k*(w+24),yy))
        d.text((24,yy+h+7),f'{i//1440:02d}:{i/24%60:06.3f}    /    {i:04d}',font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',21),fill='#b6cccc')
    if not dest.exists():
        with dest.open('xb')as fp:sheet.save(fp,format='PNG',compress_level=3)
def proof(v):
    key=v.source_check()
    confirm=read(v.QA/'同机位验收.json')
    verify=read(v.QA/'取用检查.json')
    desc=read(v.QA/'原幅逐帧差异.json')
    assert confirm['批次']==key==verify['批次']
    assert confirm['局部模型']==sha(MODEL)
    assert not any(verify['首尾五级以上'])and verify['明显变化区间']
    assert len(desc)==verify['帧数']==END-START
    assert r.digest(desc)==confirm['补摄']['原幅']['清单摘要']
    return dict(版次=v.NAME,签名=key,原幅右端不含=[START,END],范围=read(v.CAMERA)['面板'],验收=sha(v.QA/'取用检查.json'),玻璃=sha(TINT),程序=sha(Path(__file__)))
if __name__=='__main__':
    name,*ops=sys.argv[1:]
    v=batch(name)
    for cmd in ops:
        if cmd=='预查':print(timing())
        elif cmd=='试片':images(v,True);readonly(v,True)
        elif cmd=='拍摄':images(v,False)
        elif cmd=='验收':v.verify();readonly(v);print(proof(v))
        else:raise ValueError(cmd)

