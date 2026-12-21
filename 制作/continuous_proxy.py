"""单台摄影机的低成本运动预演。优先送审 7b 至 8e，另两部分直接续接。
24 fps 每一帧独立投影、遮挡、阴影和湖面反射。无变速抽帧、机位切换、补间视频或章节曝光重置。
"""
from reel import *
from skyway import MASTER,Shots,TOTAL,FPS,at_frame,CUTS
from preview_aa import Accum
import parallax_check
import cv2
import shutil
cv2.setNumThreads(2)
DIM=(1440,810)
OUTPUT=(1280,720)
BASE=(4096,7680,.57,9)
PALM=.591
def sha(f):
    with f.open('rb')as fd:return hashlib.file_digest(fd,'sha256').hexdigest()
def dependencies():
    # 隔离试制目录和主工程按同一相对文件名比较。追溯脚本与贴图。
    root=GL.parent
    files={Path('工程')/f.name:f for f in sorted(SHAPE.glob('叶簇*.png'))+list(SHAPE.glob('*.hdr'))}
    files.update({Path('工程')/n:SHAPE/n for n in ('qishan.zip','步态.npz','湿度分布.npz','水域.npz')})
    files.update({Path('工程')/f.relative_to(SHAPE):f for f in (SHAPE/'表面').glob('*.jpg')})
    files.update({Path('制作/gl')/p.name:p for p in GL.glob('*.*')if p.is_file()})
    for k in ('render finishes palette clearglass motion contact footfall reflection irradiance hydrophytes cameras camera_ref controls skyway flightcast lift camera_arc reel porchlight hillside preview_aa continuous_proxy parallax_check').split():
        p=root/(k+'.py')
        if not p.is_file():p=ROOT/'制作'/p.name
        files[Path('制作')/p.name]=p
    files[Path('制作/data/terrain.npz')]=ROOT/'制作/data/terrain.npz'
    return {f.as_posix():sha(p)for f,p in files.items()}
def contact_plate(r):
    # 四块接触纹理固定到同一个世界坐标栅格。局部人物另算。
    t=r.contacts;n=t.N
    center=(45.,115.);size=704.
    tex=r.ctx.texture((2*n,2*n),1,dtype='f1')
    tex.repeat_x=tex.repeat_y=False
    for y in range(2):
        for x in range(2):
            t.focus((center[0]+size*(x-.5),center[1]+size*(y-.5)),size/1.056)
            tex.write(t.tx.read(alignment=1),viewport=(n*x,n*y,n,n),alignment=1)
    tex.build_mipmaps(max_level=6)
    t.tx.release()
    t.tx=tex;t.N=2*n
    t.pos=(*center,.5/size,size/n)
def healthy(r,thermal=False):
    e=r.ctx.error
    if e!='GL_NO_ERROR':raise RuntimeError(e)
    if not thermal:return
    g=stat()
    if g[1]>=85 or 0<g[0]<230:
        time.sleep(5.)
        g=stat()
        if g[1]>=87 or 0<g[0]<120:raise RuntimeError(g)
    return g
def prepare():
    warm()
    r=Renderer('qishan',DIM,*BASE,dome=1792,street=.469,probes=1,planar=0)
    assert r.doc['info']['continuousCast']['flight_frames']==TOTAL
    r.bake(1,[53.,173.,47.],1500.)
    contact_plate(r)
    aa=Accum(r,PALM)
    r.ctx.finish()
    r.note('统一场景日照',healthy(r,True))
    return r,aa
def draw(r,aa,frame,samples):
    sec=(frame+.5)/FPS
    raw=r.frame(MASTER.look,sec,samples,grain=.24,central_road=True)
    out=aa.finish(MASTER.look,sec)if aa is not None else raw
    healthy(r)
    return raw,out
def critical(folder,steps='both'):
    # 各章节头尾与中部取样，同时看校名石、转向、桥面和拉开转弯前后。
    dst=ROOT/'核验'/'连续摄影'/folder
    r,aa=prepare()
    if steps in ('both','survey','main'):
        d=dst/'取景';d.mkdir(parents=True,exist_ok=True)
        extra=[142.42,142.54,143.04,145.25,146.62,207.71,230.,238.,241.,244.,245.79,247.,249.,250.,251.,252.,253.5,265.,268.,274.,280.,285.,290.,294.,296.,299.,300.,300.5,301.,302.5,304.,305.5,308.,311.,314.,318.,319.,321.,324.,328.,331.,334.,338.,342.,344.,346.5,349.,351.5,387.,403.,411.]
        frames=sorted(set([round(v*FPS)for v in extra if v*FPS<TOTAL]+[s.start+int(x*s.length)for s in Shots for x in (.0,.35,.67)]+[TOTAL-1]))
        for i,f in enumerate(frames):
            s=at_frame(f)
            if steps=='main' and s.part not in (7,8):continue
            a,p=draw(r,None,f,2)
            save(d/(f'{s.id}_{f:05d}.jpg'),p)
            if i%28==0:r.note(i,f,healthy(r,True))
    if steps in ('both','test'):
        d=dst/'试样';d.mkdir(parents=True,exist_ok=True)
        report=[]
        for t in (245.46,297.71,328.5,140.86,143.25,261.75,64.,3.7):
            first=round(t*FPS)
            for n in range(15):
                a=time.perf_counter()
                raw,p=draw(r,aa,first+n,4)
                elapsed=time.perf_counter()-a
                a=cv2.resize(raw,OUTPUT,interpolation=cv2.INTER_AREA)
                b=cv2.resize(p,OUTPUT,interpolation=cv2.INTER_AREA)
                z=cv2.absdiff(a,b);mad=float(z.mean())
                report.append([first,n,round(elapsed,4),round(mad,4),int(z.max()),float(np.quantile(z,.9999))])
                if n==0:assert z.max()<=1
                save(d/f'{first}_{n:02d}_原.png',a)
                save(d/f'{first}_{n:02d}_稳.png',b)
            # 相同时刻的高采样参照。独立重算镜头与路面倒影，不沿用相邻画格。
            t=(first+14+.5)/FPS
            ref=r.frame(MASTER.look,t,32,grain=.24)
            save(d/f'{first}_14_参照.png',cv2.resize(ref,OUTPUT,interpolation=cv2.INTER_AREA))
            if first==round(297.71*FPS):
                # 验证路面平面以下水生植被的裁除不影响实际着色。
                skip=[b for b in r.batches if b.belowRoad]
                test=r.frame(MASTER.look,t,2,grain=.24)
                for b in skip:b.belowRoad=False
                ordinary=r.frame(MASTER.look,t,2,grain=.24)
                for b in skip:b.belowRoad=True
                e=cv2.absdiff(test,ordinary)
                r.note('路面裁除',len(skip),float(e.mean()),int(e.max()))
                assert not e.any()
            r.note(first,healthy(r,True),np.round(np.mean(report[-10:],axis=0)[2:],3))
            (d/'记录.json').write_text(json.dumps(report),'utf8')
    r.note('试拍完成',healthy(r,True))
def span(group):
    return {'east':('7b','8e'),'out':('1a','7a'),'home':('9a',Shots[-1].id)}[group]
def bounds(group):
    a,b=span(group)
    return CUTS[a].start,CUTS[b].end
def paths(label):
    assert Path(label).name==label and label not in ('.','..')
    return ROOT/'验收/航线'/(label+'.mp4'),ROOT/'核验/运动预演'/label
def savejson(log,rec):
    out=log/'metrics.json'
    tmp=out.with_suffix('.partial')
    tmp.write_text(json.dumps(rec,ensure_ascii=False,indent=1),'utf8')
    tmp.replace(out)
def run(label,group,samples=4):
    samples=int(samples)
    assert samples in (2,3,4,5,6,8)
    a,b=bounds(group)
    movie,log=paths(label)
    assert not movie.exists() and not (log/'metrics.json').exists()
    log.mkdir(parents=True,exist_ok=True)
    start=time.perf_counter()
    rec=dict(name=label,scene=dependencies(),low_cost=True,shots=[],gpu=stat(),camera_count=1,physical_cuts=0,
        first=a,end=b,group=group,samples=samples,canvas=DIM,picture=OUTPUT,reuse=PALM,clock=FPS,
        lighting='固定日照网格，四格接触贴图，人物共用主时钟。街面单独取快门中心。玻璃用全局体素和室内层。')
    r,aa=prepare()
    labels=np.array(['sky']+[j.key for j in r.batches])
    index={j.key:j.obj_id for j in r.batches}
    assert len(index)==len(r.batches) and all(labels[b.obj_id]==b.key for b in r.batches)
    count=np.zeros((b-a,len(labels)),np.uint32)
    meter=parallax_check.Monitor(*DIM,samples,labels)
    enc=writer(movie,*OUTPUT,FPS,crf=14,preset='fast')
    prev=None
    try:
        for f in range(max(a-21,0),a):
            _,pic=draw(r,aa,f,samples)
            prev=gray(pic)
        for s in Shots:
            if s.start<a or s.end>b:continue
            begin=time.perf_counter()
            close=1e5;nearest='';lum=[];change=[];seam=None
            for i in range(s.length):
                f=s.start+i
                _,data=draw(r,aa,f,samples)
                idx=r.ids().ravel()
                count[f-a]=np.bincount(idx,minlength=len(labels))
                depth=r.depths()
                meter.record(f,depth,idx)
                d=float(depth.min())
                if d<close:close=d;nearest=labels[idx[depth.argmin()]]
                rgb=cv2.resize(data,OUTPUT,interpolation=cv2.INTER_AREA)
                current=gray(rgb)
                lum.append(round(float(np.mean(current)),3))
                if prev is not None:
                    diff=round(float(cv2.absdiff(current,prev).mean()),3)
                    if i:change.append(diff)
                    else:seam=diff
                prev=current
                if i in (0,s.length//4,s.length//2,s.length*3//4,s.length-1):
                    save(log/f'{s.id}_{i:04}.jpg',rgb)
                enc.stdin.write(rgb.data)
                if i%72==0:r.note('预演',s.id,i,s.length,f,healthy(r,True))
            g=healthy(r,True)
            seen={}
            for k in s.watch:
                if k not in index:seen[k]=None;continue
                pct=count[s.start-a:s.end-a,index[k]].astype('d')*(100./(r.w*r.h))
                seen[k]=dict(peak_pct=round(float(pct.max()),4),above_0_1=int((pct>=.1).sum()),frames=int((pct>0).sum()),best=int(pct.argmax()))
            rec['shots'].append(dict(shot=s.config(),cost=round(time.perf_counter()-begin,2),visible=seen,near=round(close,3),near_key=str(nearest),lum=lum,diff=change,boundary=seam,gpu=g))
            meter.save(log)
            savejson(log,rec)
            r.note(s.id,len(rec['shots']),g,('%.3fm'%close),nearest,' '.join(k+' '+str(o['peak_pct']if o else '?')for k,o in seen.items()))
    finally:
        enc.stdin.close();status=enc.wait()
    if status:raise RuntimeError(status)
    assert len(rec['shots']) and np.all(count.sum(axis=1)==r.w*r.h)
    rec.update(decode=probe(movie,b-a),elapsed=round(time.perf_counter()-start,2),width=r.w,height=r.h)
    np.savez_compressed(log/'屏幕覆盖.npz',labels=labels,pixels=count)
    rec['hash']=sha(movie)
    assert rec['scene']==dependencies()
    savejson(log,rec)
    parallax_check.analyse(label)
    print(rec['decode'],rec['elapsed'],flush=True)
def gray(pic):
    return cv2.resize(cv2.cvtColor(pic,cv2.COLOR_RGB2GRAY),(240,135),interpolation=cv2.INTER_AREA)
def times(movie,n):
    import fractions
    j=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=time_base,r_frame_rate,nb_frames:packet=pts,dts','-of','json',str(movie)]))
    tb=fractions.Fraction(j['streams'][0]['time_base'])
    pack=np.asarray([(p['pts'],p['dts'])for p in j['packets']],np.int64)
    assert len(pack)==n and np.all(np.sort(pack[:,0])*tb.numerator*FPS==np.arange(n)*tb.denominator)
    assert np.all(np.diff(pack[:,1])*tb.numerator*FPS==tb.denominator)
    return dict(frames=n,cfr=True,presentation_step=f'1/{FPS}',timebase=str(tb))
def framedigest(movie):
    # 取解码后 YUV 帧的摘要。万一遇到参数集衔接或封装重定时错误，首末帧数相等仍会报错。
    res=subprocess.check_output(['ffmpeg','-v','error','-xerror','-threads','4','-i',str(movie),'-map','0:v:0','-fps_mode','passthrough','-f','framemd5','-'])
    return [r.rsplit(b',',1)[1].strip()for r in res.splitlines()if not r.startswith(b'#') and r]
def join(label,outside,east,home):
    movie,log=paths(label)
    assert not movie.exists() and not (log/'metrics.json').exists()
    log.mkdir(parents=True,exist_ok=True)
    enc=[];count=[];sequence=[];pre=0
    for i,(part,group) in enumerate(zip([outside,east,home],('out','east','home'))):
        path,folder=paths(part)
        data=json.loads((folder/'metrics.json').read_bytes())
        a,b=bounds(group)
        assert pre==a and data['group']==group and data['first']==a and data['end']==b and data['hash']==sha(path)
        pre=b
        assert not "'" in str(path)
        enc.extend(["file '"+path.as_posix()+"'",f'duration {(b-a)/FPS:.9f}'])
        times(path,b-a)
        with np.load(folder/'屏幕覆盖.npz')as z:
            if not i:
                labels=z['labels']
                rec={k:v for k,v in data.items()if k not in ('shots','decode','name','group','end','hash','elapsed')}
                rec.update(name=label,first=0,end=TOTAL,group='joined',shots=[],parts=[],elapsed=0)
            else:
                assert np.array_equal(labels,z['labels'])
                assert all(rec[k]==data[k]for k in ['scene','width','height','samples','reuse','clock','canvas','picture','lighting'])
            count.append(z['pixels'])
        rec['parts'].append(dict(name=part,first=a,end=b,digest=data['hash']))
        rec['shots'].extend(data['shots']);rec['elapsed']+=data['elapsed']
        sequence+=framedigest(path)
        for pic in folder.glob('*.jpg'):shutil.copy2(pic,log/pic.name)
    assert pre==TOTAL==len(sequence) and [r['shot']['id']for r in rec['shots']]==[s.id for s in Shots]
    cat=log/'运行拼接.ffconcat'
    cat.write_text('ffconcat version 1.0\n'+'\n'.join(enc)+'\n','utf8')
    subprocess.run(['ffmpeg','-hide_banner','-v','error','-f','concat','-safe','0','-i',str(cat),'-map','0:v:0','-c','copy','-video_track_timescale','24000','-movflags','+faststart','-n',str(movie)],check=True)
    rec.update(decode=probe(movie,TOTAL),timeline=times(movie,TOTAL),hash=sha(movie))
    check=framedigest(movie)
    assert check==sequence
    parallax_check.join(log,[paths(k)[1]for k in [outside,east,home]],TOTAL)
    parallax_check.analyse(label)
    rec.update(all_frames_identical=True)
    np.savez_compressed(log/'屏幕覆盖.npz',labels=labels,pixels=np.concatenate(count,axis=0))
    savejson(log,rec)
    print(rec['decode'],rec['timeline'],rec['all_frames_identical'])
if __name__=='__main__':
    {'run':run,'critical':critical,'join':join}[sys.argv[1]](*sys.argv[2:])
