"""R3S。使用原始面序给未改窗格分配稳定的顶点编号，保留窗后灯光、百叶和帘色。
网格与 R3 相同。只有 C03、N01 的索引缓冲有变化，未引用槽不绘制。原 M1 着色代码不变。
"""
from 补拍 import *
import 补拍 as service,render
import zipfile,io,json
from collections import defaultdict,deque
from 收边 import arr
TRIAL=render3.CAMERA
FRAMESET='R3S'
BaseBatch=render.Batch
BaseCamera=service.Camera
def preserve(k,b,m,doc):
    with zipfile.ZipFile(PREV)as z:
        a=arr(z,k+'_p');j=arr(z,k+'_m')
    assert len(a)>len(b)and len(b)==len(m)
    lut=defaultdict(deque)
    for n,(quad,kind)in enumerate(zip(a,j)):
        lut[quad.tobytes(),int(kind)].append(n)
    ix=np.full(len(b),-1,'i4')
    for n,(quad,kind)in enumerate(zip(b,m)):
        hit=lut.get((quad.tobytes(),int(kind)))
        if hit:ix[n]=hit.popleft()
    kept=ix>=0;used=np.zeros(len(a),bool)
    used[ix[kept]]=True
    assert np.array_equal(a[ix[kept]],b[kept])and np.array_equal(j[ix[kept]],m[kept])
    ix[~kept]=np.flatnonzero(~used)[:np.sum(~kept)]
    assert len(np.unique(ix))==len(b)and min(ix)>=0 and max(ix)<len(a)
    glass=np.array([v[4]for v in doc['materials']])[m]==3
    result=dict(原面=len(a),新面=len(b),保留编号=int(kept.sum()),新面槽=int((~kept).sum()),空闲不绘制=len(a)-len(b),
          保留玻璃=int(np.sum(kept&glass)),新玻璃=int(np.sum((~kept)&glass)),
          编号摘要=hashlib.sha256(ix.tobytes()).hexdigest())
    return ix,result
def index_map():
    with zipfile.ZipFile(MODEL)as z:
        doc=json.loads(z.read('scene.json'))
        return {k:preserve(k,arr(z,k+'_p'),arr(z,k+'_m'),doc)[1]for k in ('N01','C03')}
class StableBatch(BaseBatch):
    def __init__(self,r,k,xyz,mats,*args,**kwargs):
        super().__init__(r,k,xyz,mats,*args,**kwargs)
        if k not in ('C03','N01'):return
        assert not self.origin and self.paint is None and not self.acting
        remap,log=preserve(k,xyz,mats,r.doc)
        assert read(render3.CAMERA)['编号'][k]==log
        # 只重排已打包的顶点。确保每个着色输入字节、每个三角形和绘制顺序与修订网格相符。
        packed=np.frombuffer(self.vb.read(),np.uint8).reshape((-1,64))
        segments=np.zeros((log['原面'],64),np.uint8)
        segments[remap]=packed
        assert np.array_equal(segments[remap],packed)
        ix=(4*remap.astype('u4')[:,None]+np.array([[0,1,2,0,2,3]],np.uint32))
        assert ix.dtype==np.uint32 and ix.size==self.verts*6
        for v in self.vaos.values():v.release()
        self.vb.orphan(segments.nbytes);self.vb.write(segments.tobytes())
        self.remapped=r.ctx.buffer(ix.tobytes())
        for prog in (r.obj,r.zprog):
            attrs=[(self.vb,'3f 3f1 1u1','pos','encoded','mat'),(self.ib,'4f 4f /i','place','scl')]
            if 'encoded' not in prog:attrs[0]=(self.vb,'3f 3x 1u1','pos','mat')
            self.vaos[prog]=r.ctx.vertex_array(prog,attrs,self.remapped,skip_errors=True)
        print(k,log,flush=True)
class StableCamera(BaseCamera):
    def load(self,scene,include):
        assert render.Batch==BaseBatch
        try:
            render.Batch=StableBatch
            super().load(scene,include)
        finally:render.Batch=BaseBatch
        assert {b.key for b in self.batches if hasattr(b,'remapped')}=={'N01','C03'}
def source_check(create=False):
    prev=layer2();spec=read(TRIAL)
    assert spec['上轮']==prev and spec['原摄影']==BASE and spec['网格']==sha(MODEL)
    assert spec['生成程序']==sha(HERE/'收边.py')and spec['补摄程序']==sha(HERE/'补拍.py')
    assert spec['视野']==sha(VIEW) and spec['区间配置']==sha(FILE)and spec['范围']==render3.RANGES
    assert spec['局部着色']==sha(last.SHADER)
    for k,v in render3.RANGES.items():
        assert sorted(set(render3.plan(k)))==render3.plan(k)
        assert all(any(l<=a<=b<h for l,h in v)for a,b in read(VIEW)['总计'][k])
    stamp={**spec,'项目':FRAMESET,'试片清单':sha(TRIAL),'窗序程序':sha(Path(__file__)),'编号':index_map(),
        '说明':'几何保持 R3，面坐标与材质均未变更的面使用原来的顶点编号。原幅与 M1，侧幅与 W1 比较。'}
    if create and not render3.CAMERA.exists():
        for p in render3.WORK.values():p.mkdir(parents=True,exist_ok=True)
        save(render3.CAMERA,stamp)
    assert stamp==read(render3.CAMERA)
    return r.digest(stamp)
def enable():
    render3.NAME=FRAMESET
    render3.HOME=c.CUTS_DIR/FRAMESET
    render3.WORK={'原幅':render3.HOME,'侧幅':sv.R/FRAMESET}
    render3.CAMERA=render3.HOME/'补摄清单.json'
    render3.Revision=service.Camera=StableCamera
    render3.source_check=service.source_check=source_check
enable()
if __name__=='__main__':
    mode,*more=sys.argv[1:]
    if mode=='验收':verify()
    elif mode in ('原幅','侧幅'):capture(mode,'试片'in more)
    else:raise ValueError(mode)
