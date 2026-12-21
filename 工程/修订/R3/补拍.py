"""R3 使用完整 R2 网格再修两处。拍摄底片仍然与 M1 或 W1 的同一帧比较。
重合帧读 R3 一次，其他帧按 R2、原片的顺序回读。保留两个批次的核对文件。
"""
from 收边 import ROOT,HERE,QA,PREV,MODEL,REPORT,read,save,sha,np,sys,Path
import 院景 as last
import 院落合片 as stage
import importlib.util,hashlib,time,shutil,csv,cv2
from 院景 import BASE,r,c,w,sv,patch as old
from 试底复看 import source
NAME='R3'
FILE=QA/'拍摄区间.json'
VIEW=QA/'直接可见.json'
INTERNAL=HERE.parent/'W09R1/补摄.py'
spec=importlib.util.spec_from_file_location('repeat_frame',INTERNAL)
render3=importlib.util.module_from_spec(spec)
spec.loader.exec_module(render3)
def layer2():
    key=old.source_check()
    assert read(REPORT)['新网格']==sha(MODEL)
    assert read(REPORT)['基准']==sha(PREV)
    return key
class Camera(last.Camera):
    def load(self,scene,include):
        assert scene=='qishan'
        r.Photography.load(self,MODEL.stem,include)
        assert self.doc['info']['sideWalls']==read(REPORT)['区间']
        mesh={ob['key']:ob['count']for ob in self.doc['objects']}
        assert [mesh[k] for k in ('W09','C03','N01')]==[24775,11195,100015]
def source_check(create=False):
    prev=layer2()
    folder,man,key=r.setup('M1')
    assert key==BASE and man['摄影表']['sample']==[48,12,6]and man['摄影表']['probes']==2
    assert not list((folder/'在拍').iterdir())
    assert sha(INTERNAL)==read(old.CAMERA)['底片程序']
    token=dict(项目=NAME,代替='原幅与 M1、侧幅与 W1 同机位。R3 包含 W09R2，不与其差片相加。',原摄影=key,上轮=prev,
        摄影表=man['摄影表'],网格=sha(MODEL),局部着色=sha(last.SHADER),生成程序=sha(HERE/'收边.py'),补摄程序=sha(Path(__file__)),
        视野=sha(VIEW),区间配置=sha(FILE),范围=render3.RANGES)
    for k,items in render3.RANGES.items():
        assert items and list(sorted(set(render3.plan(k))))==render3.plan(k)
        assert all(0<=l<h<=9960 for l,h in items)
        assert all(any(l<=a<=b<h for l,h in items)for a,b in read(VIEW)['总计'][k])
    if create and not render3.CAMERA.exists():
        for dst in render3.WORK.values():dst.mkdir(exist_ok=True,parents=True)
        save(render3.CAMERA,token)
    assert read(render3.CAMERA)==token
    return r.digest(token)
def select():
    render3.NAME=NAME;render3.QA=QA;render3.FIX=MODEL;render3.HOME=c.CUTS_DIR/NAME
    render3.WORK={'原幅':render3.HOME,'侧幅':sv.R/NAME};render3.CAMERA=render3.HOME/'补摄清单.json'
    render3.source_check=source_check;render3.Revision=Camera
    if FILE.is_file():
        cfg=read(FILE)
        render3.RANGES=cfg['范围']
        render3.ENDS={n for spans in render3.RANGES.values()for l,h in spans for n in (l,h-1)}
        render3.PICKS=tuple(cfg['定帧']['原幅'])
select()
def capture(kind,only=False):
    token=source_check(True)
    folder,_,rows,key=c.catalog('M1')
    assert key==BASE
    review=read(FILE)['定帧'][kind]
    if kind=='侧幅':sv.checkgate()
    assert all(render3.use(i,kind)for i in review)
    targets=review if only else render3.plan(kind)
    def done(n):return render3.where(kind,n).with_suffix('.json').is_file()
    if all(done(n)for n in targets):
        print('已拍',kind,len(targets));return
    cam=Camera(2)
    if kind=='侧幅':
        wide=sv.supplement(cam)
        render=lambda n:sv.pack(wide(n))
    else:render=lambda n:cam.image(n,*sv.SAMPLES)
    for i in review:
        raw=source(i,folder,rows)if kind=='原幅'else sv.read(sv.R/w.NAME,i)
        render3.take(cam,render,kind,i,raw,token)
    if only:return
    if kind=='原幅':
        wanted=set(targets)
        for q in rows:
            if not any(i in wanted and not done(i)for i in range(q['first'],q['end'])):continue
            movie,meta=c.locations(folder,q)
            assert c.finishroll(folder,q,BASE,True)
            with c.reader(movie)as pipe:
                for d in read(meta)['timings']:
                    rgb=c.frame(pipe);i=d['frame']
                    assert d['md5']==render3.md(rgb)
                    if i in wanted:render3.take(cam,render,kind,i,rgb,token)
                c.done(pipe)
    else:
        for i in targets:
            if not done(i):render3.take(cam,render,kind,i,sv.read(sv.R/w.NAME,i),token)
    assert source_check()==token
    print('完成',kind,len(targets),flush=True)
def verify():
    render3.verify()
    folder,_,rows,key=c.catalog('M1');assert key==BASE
    result={}
    for kind,sections in render3.RANGES.items():
        records=[]
        for start,stop in sections:
            for i in (start,stop-1):
                raw=source(i,folder,rows)if kind=='原幅'else sv.read(sv.R/w.NAME,i)
                a=old.restore(raw,i,kind);b=render3.restore(raw,i,kind)
                dif=cv2.absdiff(a,b).max(axis=2)
                records.append(dict(帧=i,替换对象='W09R2'if old.use(i,kind)else 'M1' if kind=='原幅'else 'W1',
                    五级以上=int((dif>=5).sum()),峰值=int(dif.max()),均差=round(float(dif.mean()),6)))
        result[kind]=records;print(kind,'衔接',[(v['帧'],v['五级以上'],v['峰值'])for v in records],flush=True)
    p=QA/'交接点.json'
    if not p.exists():save(p,result)
    else:assert read(p)==result
def check(quick=False):
    sig=source_check()
    if not quick:
        v=read(QA/'同机位验收.json')
        assert v['输入']==BASE and v['批次']==sig and v['局部模型']==sha(MODEL)
        for k in render3.WORK:
            rows=read(QA/(k+'逐帧差异.json'))
            assert r.digest(rows)==v['补摄'][k]['清单摘要']
            assert [x['帧']for x in rows]==render3.plan(k)
    return sig
if __name__=='__main__':
    mode,*params=sys.argv[1:]
    if mode=='验收':verify()
    elif mode in ('原幅','侧幅'):capture(mode,'试片'in params)
    else:raise ValueError(mode)
