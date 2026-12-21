"""在日晷前两人身上复查已有衣料的明暗。仅输出局部亮度差值，不改原网格、动作或镜头。
从封存的半精度步态、三角索引和材质 UV 重建两人的画面遮罩。行人不在遮罩内。
"""
from 宽幅 import *
from eyelines import inpose
from classmates import model,FILES
from 侧幅 import SIGN
import fullflight as ff,recording as r,conform as c
import json,io,zipfile,hashlib,csv,time
from PIL import ImageDraw,ImageFont
from scipy import sparse
from scipy.spatial import cKDTree
from 北翼去闪 import apply
from 试底复看 import source
QA=ROOT/'核验/宽银幕/人物'
MATS={0:0,7:2}
def norm(p):return p/np.maximum(1.e-7,np.linalg.norm(p,axis=-1,keepdims=True))
def setup():
    # 为同一块布料建局部邻域，去掉整件衣服朝向造成的明暗偏差。
    dataset=[]
    with np.load(ROOT/'工程/步态.npz')as anim,zipfile.ZipFile(ROOT/'工程/qishan.zip')as z:
        props={x['key']:x['props']for x in json.loads(z.read('scene.json'))['objects']}
        for k,kind in MATS.items():
            key='Student'+str(k)
            data=props[key]
            assert data['pose']=='chat'+str(k) and data['asset']==FILES[kind]
            states=anim[data['pose']].astype('f')
            faces=anim[data['pose']+'i'].astype('i')
            m=np.load(z.open(key+'_i.npy'))
            assert len(m)==1
            uv=np.load(z.open(key+'_uv.npy'))[:,:3]
            p,n,tri,_,atlas=model(data['asset'])
            assert np.array_equal(faces[:len(tri)],tri)
            base=states[0]
            # 只在同向表面内平均。避免把胳膊的明暗借给躯干。
            tree=cKDTree(base[:,:3])
            dist,j=tree.query(base[:,:3],k=42,distance_upper_bound=.097)
            col=j.clip(0,len(base)-1)
            weight=np.exp(-.5*(dist/.048)**2)*np.maximum(0.,np.sum(base[col,3:]*base[:,None,3:],axis=2))**2
            weight/=np.maximum(.001,weight.sum(axis=1,keepdims=True))
            sp=sparse.csr_matrix((weight.astype('f').ravel(),col.ravel(),np.arange(len(base)+1)*j.shape[1]),shape=(len(base),len(base)))
            matrix,b=inpose(m[0])
            gain=float(m[0,7])
            gray=cv2.cvtColor(atlas,cv2.COLOR_RGB2GRAY).astype('f')
            # 过滤纹素中特别细的噪声，保留领口、褶皱和脸部真实纹理的层次。
            texture=cv2.GaussianBlur(gray,(0,0),1.25)
            dataset.append((states,faces,matrix,b,gain,float(data['stride']),uv,texture,sp,len(tri)))
    return dataset
def face_data(ds,t):
    states,faces,mat,b,gain,period,uv,tex,sp,numtex=ds
    s=((t/period+gain)%1.)*len(states)
    lo=int(s);x=s-lo
    frame=(1.-x)*states[lo]+x*states[(lo+1)%len(states)]
    p=frame[:,:3];n=norm(frame[:,3:])
    coarse=sp@(sp@p)
    nbase=norm(sp@(sp@n))
    # 光线来自右上方开口的天空。只加强已有法线的起伏，避免把局部掠射光当作直射日光。
    light=norm(np.array([-.67,.37,.86]))
    delta=(n-nbase)@mat@light
    curv=((p-coarse)*n).sum(1)
    # 偏移受限，避免稀疏三角形尖角发亮。
    shading=np.clip(delta,-.47,.47)*25+np.clip((curv-.001)*525,-4.1,3.4)
    return p@mat+b,faces,uv,shading.astype('f'),tex,numtex
def raster(v):
    # 光栅化到局部放大的像面。用透视正确的深度择近，衣袖、手机与手指保持前后关系。
    xy=v[:,:,:2]
    x0,y0=np.ceil(xy.min(1)).astype('i').T;x1,y1=np.floor(xy.max(1)).astype('i').T
    dx=(x1-x0+1).clip(0);dy=(y1-y0+1).clip(0)
    count=dx*dy
    assert count.sum()<9000000
    who=np.repeat(np.arange(len(v),dtype='i'),count)
    j=np.arange(len(who),dtype='i')-(np.cumsum(count,dtype='i')-count)[who]
    i=x0[who]+j%dx[who];k=y0[who]+j//dx[who]
    p=xy[:,0];a=xy[:,1]-p;b=xy[:,2]-p
    fmt=a[:,0]*b[:,1]-a[:,1]*b[:,0]
    f=1./np.where(abs(fmt)>.00001,fmt,1.)
    u=i-p[who,0];w=k-p[who,1]
    c1=(u*b[who,1]-w*b[who,0])*f[who]
    c2=(w*a[who,0]-u*a[who,1])*f[who]
    hit=(c1>=0)&(c2>=0)&(c1+c2<=1)&(abs(fmt[who])>.00001)
    i=i[hit];k=k[hit];who=who[hit]
    weight=np.stack((1-c1[hit]-c2[hit],c1[hit],c2[hit]),1)/v[who,:,2]
    d=weight.sum(1)
    ix=k*int(x1.max()+3)+i
    first=np.lexsort((-d,ix))
    keep=first[np.r_[True,np.diff(ix[first])!=0]]
    return i[keep],k[keep],who[keep],weight[keep]/d[keep,None]
def moment(dataset,t,ss):
    e,g,l=ff.MASTER.look(t);a=ff.perspective(l,16/9)@ff.look(e,g)
    tris=[]
    for ds in dataset:
        p,faces,uv,signal,tex,n=face_data(ds,t)
        v=p@a[:,:3].T+a[:,3]
        xy=v[:,:2]/v[:,3:4]*[960,-540]+[960,540]
        tris.append((np.column_stack((xy,v[:,3]))[faces],uv,signal[faces],tex,n))
    tri=np.concatenate([row[0]for row in tris]).astype('f')
    lo=np.floor(tri[:,:,:2].min((0,1))).astype('i')-2
    hi=np.ceil(tri[:,:,:2].max((0,1))).astype('i')+2
    w,h=hi-lo
    tri[:,:,:2]=(tri[:,:,:2]-lo)*ss-.5
    i,j,tag,alpha=raster(tri)
    mask=np.zeros((h*ss,w*ss),'f')
    shading=np.zeros_like(mask);albedo=np.zeros_like(mask)
    start=0
    for m,(tri,uv,sig,tex,n)in enumerate(tris):
        use=(tag>=start)&(tag<start+n)
        face=tag[use]-start
        idx=j[use],i[use];b=alpha[use]
        shading[idx]=(b*sig[face]).sum(1)
        uvmap=(uv[face,:,:2]*b[:,:,None]).sum(1)
        sample=uvmap*np.array(tex.shape[::-1],dtype='f')-.5
        step=30000
        value=np.concatenate([cv2.remap(tex,sample[q:q+step,None,:].astype('f'),None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).ravel()for q in range(0,len(sample),step)])
        albedo[idx]=value
        mask[idx]=1.
        start+=len(tri)
    def blur(x,ssize):return cv2.GaussianBlur(x,(0,0),ssize)
    # 同一区域内用扫描漫反射相对亮度，避开原 UV 的衣物换色边界。
    base=blur(albedo,ss*1.58)/np.maximum(.001,blur(mask,ss*1.58))
    diff=albedo-base
    contrast=13.*np.tanh(diff/23.)*np.exp(-np.square(diff/99.))
    signal=(shading+contrast)*mask
    signal*=np.minimum(1.,cv2.distanceTransform(mask.astype('u1'),cv2.DIST_L2,3)/(ss*.89))
    return lo,cv2.resize(signal,(w,h),interpolation=cv2.INTER_AREA)
def delta(ds,i,ss=2,samples=3,gain=1.):
    values=[moment(ds,(i+.5+ff.SHUTTER*((j+.5)/samples-.5))/24,ss)for j in range(samples)]
    lo=np.min([a for a,b in values],axis=0)
    hi=np.max([a+np.array(b.shape[::-1])for a,b in values],axis=0)
    y=np.zeros((hi-lo)[::-1],dtype='f')
    for a,b in values:
        x,z=a-lo
        y[z:z+len(b),x:x+b.shape[1]]+=b
    y*=float(smoother((i-6916)/66))*gain/samples
    y=cv2.GaussianBlur(y,(3,3),.41)
    return tuple(map(int,lo)),np.rint(y[:max(0,1080-lo[1])].clip(-16,16)).astype('i1')
def test(label,ss='3',samples='3',gain='1.5'):
    p=QA/label;p.mkdir(parents=True,exist_ok=False)
    ds=setup()
    folder,manifest,rows,token=c.catalog('M1',False)
    assert token==SIGN
    view=[6984,7017,7039,7047,7059]
    sheet=Image.new('RGB',(1320,305*len(view)),(32,36,42))
    for j,i in enumerate(view):
        tick=time.monotonic()
        m=source(i,folder,rows)
        (x,y),a=delta(ds,i,int(ss),int(samples),float(gain))
        n=apply(m,i,a,(x,y))
        print(i,a.shape,(x,y),np.percentile(a[a!=0],[1,50,99]),np.count_nonzero(a),round(time.monotonic()-tick,2),flush=True)
        cx=x+a.shape[1]//2;cy=min(978,y+a.shape[0]//2)
        for h,k in enumerate([m,n]):
            A=Image.fromarray(fl.grade(k[cy-100:cy+100,cx-146:cx+146]))
            sheet.paste(A.resize((438,300),Image.Resampling.LANCZOS),(438*h,j*305))
        q=np.zeros_like(m);q[y:y+a.shape[0],x:x+a.shape[1]]=np.uint8((a.astype(int).clip(-15,15)+16)*8)[:,:,None]
        sheet.paste(Image.fromarray(q[cy-100:cy+100,cx-146:cx+146]).resize((438,300),Image.Resampling.NEAREST),(876,j*305))
    sheet.save(p/'局部.png',compress_level=2)
if __name__=='__main__':test(*sys.argv[1:])
