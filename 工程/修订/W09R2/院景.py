"""W09R2 同机位重拍。复用上一版无损记录与回读。上次的网格、补拍底片和 M1 均只读。"""
from 收口 import ROOT,HERE,MODEL,PREV,REPORT,QA,sha,save,read,np,sys,Path
import 补摄 as patch
from 补摄 import BASE,c,sv,w,r,md
import render
import hashlib
SHADER=HERE/'面砖.glsl'
ORIGINAL=render.GL
NAME='W09R2'
scope=QA/'直接可见.json'
RANGES={'原幅':[(820,1146),(2090,2418),(4384,4455),(4474,4568),(5504,5768),(6256,7005),(8308,8365)],'侧幅':[(5454,5590)]}
PICKS=(914,948,984,1020,1031,1076,867,2144,2349,4417,4498,4542,5570,6466,6950,8337)
keymat='    if(bookSkin)bookPlates(p,projpx,n,lod,runoff,drip,al,rough,wet,perturb);'
def material():
    s=(ORIGINAL/'surfaces.glsl').read_text('utf-8-sig')
    assert s.count(keymat)==1
    return s.replace(keymat,SHADER.read_text('utf-8-sig')+'\n'+keymat)
class Library:
    def __truediv__(self,name):
        if name=='surfaces.glsl':return self
        return ORIGINAL/name
    def read_text(self,encoding):return material()
class Camera(r.Photography):
    def __init__(self,probes=2):
        assert render.GL==ORIGINAL and probes==2
        # 只在本进程的着色程序编译时拼入局部面砖反应。原目录的 GLSL 文件不改。
        try:
            render.GL=Library()
            super().__init__(probes)
        finally:render.GL=ORIGINAL
    def load(self,scene,include):
        assert scene=='qishan'
        super().load(MODEL.stem,include)
        d=read(REPORT)
        assert self.doc['info']['rearCourt']=={'收口':d['窗台'],'植栽':d['院内']}
        assert next(k for k in self.doc['objects']if k['key']=='W09')['count']==24775
def source_check(create=False):
    folder,man,sign=r.setup('M1')
    assert sign==BASE and not list((folder/'在拍').iterdir())
    photo=man['摄影表']
    assert photo['sample']==[48,12,6]==list(sv.SAMPLES)and photo['by_chapter']=={} and photo['probes']==2
    report=read(REPORT);m1=read(HERE.parent.parent.parent/'核验/修订/W09R1/构件核对.json')
    assert m1['网格']==report['基准']==sha(PREV) and sha(MODEL)==report['新网格']
    assert man['输入']['工程/qishan.zip']==m1['基准']
    assert man['输入']['制作/gl/surfaces.glsl']==sha(ORIGINAL/'surfaces.glsl')
    stamp=read(sv.R/'W1/侧幅记录.json')
    assert stamp['source']==sign and stamp['sha']==sha(Path(sv.__file__))
    vis=read(scope)['三处合计']
    for k in RANGES:
        assert all(any(lo<=a<=b<hi for lo,hi in RANGES[k])for a,b in vis[k])
    signature=dict(项目=NAME,原摄影=BASE,摄影输入数=len(man['输入']),摄影表=photo,侧幅=stamp,
        范围={k:[list(t)for t in v]for k,v in RANGES.items()},直接可见=sha(scope),
        网格=report['新网格'],上一版=report['基准'],局部着色=sha(SHADER),材质编译源=hashlib.sha256(material().encode('utf8')).hexdigest(),
        底片程序=sha(Path(patch.__file__)),补摄程序=sha(Path(__file__)),生成程序=sha(HERE/'收口.py'),
        方法='从 M1 原始全帧逐字节可逆压缩。R2 直接与原卷同帧比对，不再叠加 R1 的差值。侧幅同理。')
    if create and not patch.CAMERA.exists():
        for p in patch.WORK.values():p.mkdir(exist_ok=True,parents=True)
        save(patch.CAMERA,signature)
    assert read(patch.CAMERA)==signature
    return r.digest(signature)
def select():
    # 原版模块提供原片解码、GPU 取帧、压缩、读回、逐格核验和热保护。以下仅切换本次文件夹及输入。
    patch.NAME=NAME;patch.QA=QA;patch.FIX=MODEL
    patch.HOME=c.CUTS_DIR/NAME;patch.WORK={'原幅':patch.HOME,'侧幅':sv.R/NAME}
    patch.CAMERA=patch.HOME/'补摄清单.json'
    patch.source_check=source_check;patch.Revision=Camera
    patch.PICKS=PICKS;patch.RANGES=RANGES
    patch.ENDS={n for spans in RANGES.values()for a,b in spans for n in (a,b-1)}
    assert all(patch.use(n)for n in patch.PICKS)
select()
def test(folder):
    root=QA/folder
    root.mkdir(exist_ok=False)
    folder0,_,rows,k=c.catalog('M1')
    assert k==BASE and sha(MODEL)==read(REPORT)['新网格']
    cam=Camera()
    results=[]
    for n in (984,1020,914,948,859,1076,2144,2349,4500,8337,819,1146):
        frm=cam.image(n,*sv.SAMPLES)
        p=root/(str(n)+'.png')
        rgb=patch.source(n,folder0,rows)
        dif=np.abs(rgb.astype('i2')-frm).max(axis=2)
        key=sv.put(p,frm)
        results.append(dict(帧=n,值=md(frm),原卷=md(rgb),底片=key,峰值=int(dif.max()),变化=int((dif>=5).sum()),设备=r.healthy(cam,True)))
        print(n,results[-1],flush=True)
    save(root/'试片记录.json',dict(网格=sha(MODEL),着色=sha(SHADER),帧=results))
if __name__=='__main__':
    mode,*rest=sys.argv[1:]
    if mode=='验收':patch.verify()
    elif mode=='试片':test(*rest)
    elif mode in RANGES:patch.shoot(mode,*rest)
    else:raise ValueError(mode)
