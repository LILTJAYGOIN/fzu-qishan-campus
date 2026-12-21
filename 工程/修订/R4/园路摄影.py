"""益清湖接路。与 M1 和 W1 拍摄同帧，完整取景，在底片还原时校验。
三项新路面、路肩和让道植物跟随 R4 网格。保留 R3S 窗格着色序号。
"""
import sys,importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'R3'))
from 湖岸 import QA,PRIOR,MODEL,sha,REPORT,read,save,ROOT
import 窗序 as prev
from 窗序 import old,render3,r,c,sv,w,render,last,BASE,source,INTERNAL
import 取用
settings=QA/'拍摄区间.json';view=QA/'直接可见.json'
cfg=read(settings)
name='R4'
spec=importlib.util.spec_from_file_location('campus_r4',INTERNAL)
film=importlib.util.module_from_spec(spec)
spec.loader.exec_module(film)
class Camera(last.Camera):
    def load(self,scene,include):
        assert scene=='qishan' and render.Batch==prev.BaseBatch
        try:
            render.Batch=prev.StableBatch
            r.Photography.load(self,MODEL.stem,include)
        finally:render.Batch=prev.BaseBatch
        assert self.doc['info']['shorePaths']==read(REPORT)['核对']
        assert {a.key for a in self.batches if hasattr(a,'remapped')}=={'N01','C03'}
def signature(create=False):
    previous=prev.check()
    d=read(REPORT)
    assert sha(PRIOR)==d['基准'] and sha(MODEL)==d['新网格']
    assert sha(HERE/'湖岸.py')==d['程序'] and sha(INTERNAL)==read(old.CAMERA)['底片程序']
    folder,man,key=r.setup('M1')
    assert key==BASE and man['摄影表']['sample']==[48,12,6] and man['摄影表']['probes']==2
    assert not list((folder/'在拍').iterdir())
    g=read(view)['总计']
    for kind,segments in film.RANGES.items():
        assert all(any(lo<=a<=b<hi for lo,hi in segments) for a,b in g[kind])
        assert sorted(set(film.plan(kind)))==film.plan(kind)
        assert all(film.use(i,kind)for i in cfg['定帧'][kind])
    descriptor=dict(项目=name,输入=BASE,前一批次=previous,网格=d['新网格'],岸线=sha(REPORT),定位=sha(view),
            计算=sha(HERE/'照面.py'),原底片恢复=sha(INTERNAL),摄影程序=sha(Path(__file__)),拍摄表=sha(settings),
            范围=film.RANGES,摄影参数=man['摄影表'],编号=read(render3.CAMERA)['编号'],方法='R4 含嘉锡楼修订、两处侧墙处理及湖岸接路。原幅逐格对 M1，侧幅对 W1。')
    if create and not film.CAMERA.exists():
        for p in film.WORK.values():p.mkdir(exist_ok=True,parents=True)
        save(film.CAMERA,descriptor)
    assert read(film.CAMERA)==descriptor
    return r.digest(descriptor)
def install():
    film.NAME=name;film.HOME=c.CUTS_DIR/name;film.QA=QA;film.FIX=MODEL
    film.WORK={'原幅':film.HOME,'侧幅':sv.R/name}
    film.CAMERA=film.HOME/'补摄清单.json'
    film.Revision=Camera;film.source_check=signature
    film.RANGES=cfg['范围'];film.PICKS=tuple(cfg['定帧']['原幅']+cfg['定帧']['侧幅'])
    film.ENDS={i for spans in film.RANGES.values()for a,b in spans for i in (a,b-1)}
def checked(early=False):
    token=signature()
    if early:return token
    report=read(QA/'同机位验收.json')
    assert report['批次']==token and report['局部模型']==sha(MODEL)and report['输入']==BASE
    for kind in film.WORK:
        rows=read(QA/(kind+'逐帧差异.json'))
        assert r.digest(rows)==report['补摄'][kind]['清单摘要']
        assert [v['帧']for v in rows]==film.plan(kind)
    return token
def capture(kind,trial=False):
    key=signature(True)
    folder,_,rows,b=c.catalog('M1')
    assert b==BASE
    if kind=='侧幅':sv.checkgate()
    probes=cfg['定帧'][kind]
    def done(i):return film.where(kind,i).with_suffix('.json').is_file()
    wanted=probes if trial else film.plan(kind)
    if all(done(i)for i in wanted):
        print(kind,'已保留',len(wanted));return
    cam=Camera(2)
    if kind=='原幅':take=lambda n:cam.image(n,*sv.SAMPLES)
    else:
        wide=sv.supplement(cam)
        take=lambda n:sv.pack(wide(n))
    for i in probes:
        if done(i):continue
        a=source(i,folder,rows)if kind=='原幅'else sv.read(sv.R/w.NAME,i)
        film.take(cam,take,kind,i,a,key)
    if trial:return
    if kind=='侧幅':
        for i in wanted:
            if not done(i):film.take(cam,take,kind,i,sv.read(sv.R/w.NAME,i),key)
    else:
        pending={i for i in wanted if not done(i)}
        for q in rows:
            if not any(i in pending for i in range(q['first'],q['end'])):continue
            movie,meta=c.locations(folder,q)
            assert c.finishroll(folder,q,BASE,True)
            with c.reader(movie)as pipe:
                for item in read(meta)['timings']:
                    rgb=c.frame(pipe);i=item['frame']
                    assert film.md(rgb)==item['md5']
                    if i in pending:film.take(cam,take,kind,i,rgb,key)
                c.done(pipe)
    assert signature()==key
    print(kind,'完成',len(wanted),flush=True)
install()
if __name__=='__main__':
    kind,*args=sys.argv[1:]
    if kind=='验收':film.verify()
    elif kind in film.WORK:capture(kind,'试片'in args)
    else:raise ValueError(kind)

