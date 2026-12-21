"""日晷交谈。由实际拟合头部姿态，不推断眼球朝向。量度屏幕投影面积和可观看的倾角。"""
from geo import *
from baseplan import JAX
from cameras import CUTS
from handset import geom
from tailor import Costume
from scipy.spatial.transform import Rotation
def V(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-9)
def angle(a,b):return np.rad2deg(np.arccos(np.clip(np.sum(V(a)*V(b),axis=-1),-1.,1.)))
def fit(p,q):
    x=p.mean(0);y=q.mean(0)
    U,s,T=np.linalg.svd((p-x).T@(q-y))
    R=U@np.diag([1.,1.,np.linalg.det(U@T)])@T
    return R,y-x@R
def project(P,cam):
    x,y,z,r,a,l,D=cam
    dx,dy,dz=(P-[x,y,z]).T
    front=dx*cos(r)+dy*sin(r)
    sc=1920*l/36./np.maximum(.001,front*cos(a)+dz*sin(a))
    return np.column_stack((960.+(dx*sin(r)-dy*cos(r))*sc,540.+(front*sin(a)-dz*cos(a))*sc))
def inpose(v):
    x,y,z,a,sx,sy,sz,seed=map(float,v)
    return (np.diag([sx,sy,sz])@Rotation.from_euler('z',a,degrees=True).as_matrix().T,np.array([x,y,z]))
def extract(folder=OUTPUT):
    data={}
    with zipfile.ZipFile(folder/'qishan.zip')as z,np.load(folder/'步态.npz')as poses:
        oo={m['key']:m for m in json.loads(z.read('scene.json'))['objects']}
        for key,variant in [(0,0),(7,2)]:
            k='Student'+str(key);m=oo[k]['props']
            P=poses[m['pose']][:,:,:3].astype(float)
            g=next(v for v in np.load(io.BytesIO(z.read(k+'_i.npy'))) if dist(JAX.local(*v[:2]),(11.263,3.141))<1.9)
            data[key]=(m['stride'],Costume(variant),g,P)
    return data
def mesh(dataset,t):
    period,h,g,p=dataset
    u=(t/period+float(g[7]))%1.
    j=int(u*len(p));w=u*len(p)-j
    M,b=inpose(g)
    return ((1.-w)*p[j]+w*p[(j+1)%len(p)])@M+b
def features(h,q):
    ids=np.flatnonzero(h.P[:,2]>1.571*h.scale)
    R,T=fit(h.P[ids],q[ids])
    nose=[.119,.0,h.H-.133]@R+T
    return nose,V(R[0])
def pack(data,t,cam):
    A=mesh(data[0],t);B=mesh(data[7],t)
    ha=data[0][1];hb=data[7][1]
    eyea,da=features(ha,A);eyeb,db=features(hb,B)
    phone=geom()[0]
    screen=B[-len(phone):]
    R,T=fit(phone,screen)
    normal=-V(R[1]);width=V(R[0]);length=V(R[2])
    p=T-.0055*R[1]
    lp=project(p+np.array([[-.033,0,-.071],[.033,0,-.071],[.033,0,.071],[-.033,0,.071]])@R,cam)
    centroid=lp.mean(0)
    def palm(h,Q,side):
        x,y,z=h.P.T
        idx=np.flatnonzero((z<.889)&(z>.74)&(y*side>.173))
        return Q[idx]
    L=palm(hb,B,1);r=palm(ha,A,-1)
    dist=np.linalg.norm(L[:,None,:]-r[None,:,:],axis=-1)
    return np.array([*centroid,p[2],Polygon(lp).area,angle(normal,cam[:3]-p),angle(normal,eyea-p),angle(normal,eyeb-p),
                  angle(da,p-eyea),angle(db,p-eyeb),np.min(dist)*1000,1000*np.min(np.linalg.norm(r-p,axis=1))])
def check(tag=None,folder=OUTPUT,detail=False):
    data=extract(folder)
    values=[]
    for name in ('8a','8b'):
        s=CUTS[name]
        for i in range(s.length):
            t=s.seconds(i);cam=s.coords(t)
            v=pack(data,t,cam)
            values.append(v)
            if detail and (i%10==0 or i==27):print(name,i,np.round(v,1))
    arr=np.array(values)
    # 对准误差只是头部纵轴相对指示方向的夹角，眼动可再弥补，并非真实视线。
    good=(arr[:,0]>0)&(arr[:,0]<1920)&(arr[:,1]>0)&(arr[:,1]<1080)
    # 甲右掌到屏幕约 10 cm 内时，检查手机位置和两人头部朝向。保留完整过桥到广场一段。
    signal=(arr[:,10]<100.) & (np.arange(len(arr))<=CUTS['8a'].length+24)
    near=arr[good & signal]
    assert len(near)>0
    summary=dict(检查帧=len(arr),屏幕中心入画帧=int(good.sum()),近段帧=len(near),近段指示帧=int(signal.sum()),参考入点全局帧=CUTS['8a'].start,指示纵坐标范围=np.round([near[:,1].min(),near[:,1].max()],2).tolist(),近段投影像素2=np.percentile(near[:,3],[0,50,100]).round(2).tolist(),
               屏幕对镜头中位夹角=float(np.median(near[:,4]).round(2)),屏幕对两人中位夹角=np.median(near[:,5:7],0).round(2).tolist(),
               头部对手机中位夹角=np.median(near[:,7:9],0).round(2).tolist(),最小手距毫米=float(arr[:,9].min().round(2)))
    print(summary)
    if tag:
        d=ROOT/'核验/全域'/tag;d.mkdir(parents=True,exist_ok=True)
        (d/'交谈角度.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1),'utf8')
        with (d/'交谈角度.csv').open('w',encoding='utf-8-sig',newline='') as file:
            w=csv.writer(file);w.writerow('帧 x像素 y像素 Z米 屏幕面积像素2 镜头夹角 甲可视角 乙可视角 甲头向偏角 乙头向偏角 掌间毫米 甲掌到屏幕中心毫米'.split())
            for i,row in enumerate(arr):w.writerow([i,*row.round(3)])
    return arr
if __name__=='__main__':check(sys.argv[1]if len(sys.argv)>1 else None,detail=True)

