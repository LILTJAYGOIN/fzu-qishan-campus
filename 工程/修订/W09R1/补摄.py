"""W09R1 补摄。只替换 Renderer.load 读取的网格包。其余 136 项沿用 M1 原始输入。
完整图像独立渲染。以无损逐字节 XOR 压缩相对 M1 和 W1 的变化，合成时还原实际拍摄的完整 RGB。
"""
from 实墙 import ROOT,HERE,FIX,SOURCE,QA,SHA,sha,SHADE,save
from pathlib import Path
import sys
sys.path.insert(0,str(ROOT/'剪辑/后期F1'))
import recording as r,conform as c,侧幅 as sv,宽幅 as w
import hashlib,json,csv,time,datetime,shutil
import numpy as np,cv2
from 试底复看 import source
BASE=sv.SIGN
NAME='W09R1'
HOME=c.CUTS_DIR/NAME
WORK={'原幅':HOME,'侧幅':sv.R/NAME}
CAMERA=HOME/'补摄清单.json'
# 首末两端在视锥候选外留出余量。微小边缘另作复查。前 2 段没有 W1。
RANGES={'原幅':[(820,1124),(2096,2412),(4384,4453),(4506,4555),(5504,5768),(6256,7005)],
        '侧幅':[(5454,5590)]}
def use(frame,kind='原幅'):return any(a<=frame<b for a,b in RANGES[kind])
def plan(kind):return [i for a,b in RANGES[kind]for i in range(a,b)]
def where(kind,n):return sv.file(WORK[kind],n)
def md(a):return hashlib.md5(a).hexdigest()
def now():return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
def read(p):return json.loads(p.read_bytes())
class Revision(r.Photography):
    def load(self,scene,include):
        assert scene=='qishan'
        super().load(FIX.stem,include)
        index={q['key']:q for q in self.doc['objects']}
        assert index['W09']['count']==read(SHADE)['新面数']
def source_check(create=False):
    root,man,sign=r.setup('M1')
    assert sign==BASE and not list((root/'在拍').iterdir())
    spec=read(SHADE)
    assert man['输入']['工程/qishan.zip']==spec['基准']==SHA
    assert sha(FIX)==spec['网格']
    photo=man['摄影表']
    assert photo['sample']==list(sv.SAMPLES) and photo['by_chapter']=={} and photo['probes']==2
    stamp=read(sv.R/w.NAME/'侧幅记录.json')
    assert stamp['source']==BASE and stamp['sha']==sha(Path(sv.__file__))
    signature=dict(项目=NAME,原摄影=BASE,摄影输入数=len(man['输入']),摄影表=photo,侧幅=stamp,网格例外=spec['网格'],
        范围={k:[list(t)for t in v]for k,v in RANGES.items()},视锥候选=sha(QA/'直视检查.csv'),补摄程序=sha(Path(__file__)),
        方法='按全局帧真实曝光，未换机位或变焦。原幅与同一帧原卷、侧幅与原 W1 逐字节做异或。还原计算也是异或。两次拍摄均保留 RGB 校验值。')
    if create and not CAMERA.exists():
        for p in WORK.values():p.mkdir(exist_ok=True,parents=True)
        save(CAMERA,signature)
    assert read(CAMERA)==signature
    return r.digest(signature)
def restore(rgb,n,kind='原幅',verify=True):
    if not use(n,kind):return rgb
    p=where(kind,n)
    v=read(p.with_suffix('.json'))
    assert v['帧']==n and v['幅']==kind and v['原摘要']==md(rgb),n
    if v['像素数']==0:
        assert v['新摘要']==v['原摘要'] and v['底片'] is None
        return rgb
    b=np.fromfile(p,'u1')
    if verify:assert hashlib.sha256(b).hexdigest()==v['底片']
    q=cv2.imdecode(b,cv2.IMREAD_COLOR)
    assert q.shape==rgb.shape
    new=cv2.bitwise_xor(rgb,cv2.cvtColor(q,cv2.COLOR_BGR2RGB))
    assert md(new)==v['新摘要'],n
    return new
def take(cam,render,kind,n,raw,token):
    p=where(kind,n);log=p.with_suffix('.json')
    if log.is_file():
        assert read(log)['签名']==token
        restore(raw,n,kind)
        return
    assert not p.exists(),('未登记的已拍图',p)
    assert shutil.disk_usage(HOME).free>8*2**30
    t=time.perf_counter()
    pic=render(n)
    cost=round(time.perf_counter()-t,4)
    assert pic.shape==raw.shape and pic.dtype==raw.dtype
    levels=cv2.absdiff(pic,raw).max(2)
    count=int(np.count_nonzero(levels))
    key=None
    if count:
        delta=cv2.bitwise_xor(pic,raw)
        key=sv.put(p,delta)
        back=cv2.cvtColor(cv2.imdecode(np.fromfile(p,'u1'),1),cv2.COLOR_BGR2RGB)
        assert np.array_equal(cv2.bitwise_xor(raw,back),pic)
    box=list(cv2.boundingRect((levels>=5).astype('u1')))
    desc=dict(帧=n,幅=kind,签名=token,时间=now(),底片=key,原摘要=md(raw),新摘要=md(pic),拍摄秒=cost,
              像素数=count,峰值=int(levels.max()),均差=round(float(cv2.absdiff(pic,raw).mean()),7),
              五级以上=int(np.sum(levels>=5)),明显变化边界=box,反射=[round(float(v),6)for v in cam.lastPlanes[1]])
    if n%8==0 or n in PICKS or n in ENDS:
        desc['设备']=r.healthy(cam,True)
        print(kind,n,cost,count,desc['五级以上'],box,desc['设备'],flush=True)
    log.parent.mkdir(exist_ok=True,parents=True)
    assert not log.exists()
    r.jsonout(log,desc)
PICKS=(914,984,1031,859,2144,2349,4407,4532,5545,5689,6436,6881)
ENDS={q for ranges in RANGES.values() for a,b in ranges for q in (a,b-1)}
def shoot(kind,mode='全段'):
    token=source_check(True)
    out,pack,rows,k=c.catalog('M1')
    assert k==BASE
    if kind=='侧幅':sv.checkgate()
    review=PICKS if kind=='原幅' else (5484,5530,5562)
    assert all(use(i,kind)for i in review)
    targets=review if mode=='试片' else plan(kind)
    if all(where(kind,n).with_suffix('.json').exists() for n in targets):
        print('已有',kind,len(targets),flush=True);return
    cam=Revision(2)
    if kind=='侧幅':
        wide=sv.supplement(cam)
        render=lambda n:sv.pack(wide(n))
    else:render=lambda n:cam.image(n,*sv.SAMPLES)
    for i in review:
        raw=source(i,out,rows)if kind=='原幅'else sv.read(sv.R/w.NAME,i)
        take(cam,render,kind,i,raw,token)
    if mode=='试片':return
    if kind=='原幅':
        for q in rows:
            if not any(a<q['end'] and b>q['first']for a,b in RANGES[kind]):continue
            movie,meta=r.locations(out,q)
            assert r.finishroll(out,q,BASE,True)
            marks=read(meta)['timings']
            # 分段解码。渲染期间只保留一帧原片。
            with c.reader(movie)as pipe:
                for tick in marks:
                    rgb=c.frame(pipe);i=tick['frame']
                    assert tick['md5']==md(rgb)
                    if use(i,kind):take(cam,render,kind,i,rgb,token)
                c.done(pipe)
    else:
        for i in targets:take(cam,render,kind,i,sv.read(sv.R/w.NAME,i),token)
    assert source_check()==token
    print('完成',kind,len(targets),flush=True)
def verify():
    token=source_check()
    total={};folder,_,rows,base=c.catalog('M1')
    assert base==BASE
    for kind in RANGES:
        desc=[]
        for n in plan(kind):
            p=where(kind,n)
            d=read(p.with_suffix('.json'))
            assert d['签名']==token and d['帧']==n and d['幅']==kind
            if d['底片']:assert sha(p)==d['底片']
            desc.append(d)
        if kind=='原幅':
            for row in rows:
                if not any(a<row['end'] and b>row['first']for a,b in RANGES[kind]):continue
                src,log=c.locations(folder,row)
                with c.reader(src)as stream:
                    for u in read(log)['timings']:
                        n=u['frame'];buf=c.frame(stream)
                        if use(n,kind):
                            assert u['md5']==md(buf)
                            restore(buf,n,kind)
                    c.done(stream)
        else:
            for n in plan(kind):restore(sv.read(sv.R/w.NAME,n),n,kind)
        summary=[]
        for a,b in RANGES[kind]:
            zz=[d for d in desc if a<=d['帧']<b]
            assert len(zz)==b-a
            q=max(zz,key=lambda d:d['五级以上'])
            summary.append(dict(始=a,终含=b-1,原始像素完全相同=sum(d['像素数']==0 for d in zz),
                      最大平均差=max(d['均差'] for d in zz),五级变化最多帧=q['帧'],变化五级以上=q['五级以上'],首尾五级以上=[zz[0]['五级以上'],zz[-1]['五级以上']]))
        total[kind]=dict(覆盖=len(desc),实耗小时=round(sum(d['拍摄秒']for d in desc)/3600.,4),
            差值字节=sum(where(kind,d['帧']).stat().st_size for d in desc if d['底片']),
            清单摘要=r.digest(desc),区间=summary)
        print(kind,total[kind],flush=True)
        dst=QA/(kind+'逐帧差异.json')
        if dst.exists():assert read(dst)==desc
        else:save(dst,desc)
    doc=dict(批次=token,输入=BASE,局部模型=sha(FIX),补摄=total)
    log=QA/'同机位验收.json'
    if log.is_file():assert read(log)==doc
    else:save(log,doc)
if __name__=='__main__':
    if sys.argv[1]=='验收':verify()
    else:shoot(*sys.argv[1:])
