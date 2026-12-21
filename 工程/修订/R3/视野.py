"""将南翼两端、实验馆屋面接点、东窗与西侧高窗分区投影。只读 AV11 相机。"""
from pathlib import Path
import numpy as np,math,io,zipfile,json,sys,csv
ROOT=Path(__file__).resolve().parents[3]
QA=ROOT/'核验/修订/R3';CACHE=QA/'视野.npz'
def outline():
    sys.path[:0]=[str(ROOT/'制作'),str(ROOT/'剪辑/后期F1')]
    from fullflight import MASTER,perspective,look,TOTAL
    from 宽幅 import box
    from 收边 import CIVIL,ORIGIN,PREV,MODEL,REPORT,read,sha,arr,local
    assert sha(PREV)==read(REPORT)['基准']and sha(MODEL)==read(REPORT)['新网格']
    clouds={}
    def add(name,s,f,source):
        if not len(s):return
        # 对长面按实际长度取点，短窗框和机箱按 18 cm 网格每格保留最外若干点。
        pts=[]
        for q in s:
            w,d=np.linalg.norm(q[1]-q[0]),np.linalg.norm(q[3]-q[0])
            tx=np.linspace(.001,.999,math.ceil(w/.6)+1)
            ty=np.linspace(.001,.999,math.ceil(d/.57)+1)
            a=q[0]+tx[:,None,None]*(q[1]-q[0])+ty[None,:,None]*(q[3]-q[0])
            pts.extend(a.reshape(-1,3))
        w=np.array(pts);a=local(w,f)
        if name=='实验馆':
            ok=(a[:,0]>32.48)&(a[:,1]>74.8)&(a[:,1]<=93.33)&(a[:,2]>.0)
            # 面向西侧的机架有 59 cm 进深。外沿在 32.34 米。
            if source=='外机':ok[:]=True
            w=w[ok]
        clouds.setdefault(name,[]).append(w)
    with zipfile.ZipFile(PREV)as z,zipfile.ZipFile(MODEL)as r:
        for k,f in [('N01',ORIGIN),('C03',CIVIL)]:
            va=arr(z,k+'_p');vb=arr(r,k+'_p')
            for v,other in ((va,vb),(vb,va)):
                # 连续面组比较，忽略完全重合的位置。
                known=set(e.tobytes()for e in other)
                vs=np.array([q for q in v if q.tobytes()not in known])
                if k=='N01':
                    u=local(vs.mean(1),f)
                    for tag,subset in [('紫金西',u[:,0]<-110.),('紫金东',u[:,0]>-110.)]:add(tag,vs[subset],f,'面')
                else:add('实验馆',vs,f,'面')
        for unit in read(REPORT)['取消设备']:
            k,j=unit['原型'],unit['序号']
            x,y,h,a,sx,sy,sz,_=arr(z,k+'_i')[j]
            mat=arr(z,k+'_p')*np.array([sx,sy,sz])
            s,c=math.sin(math.radians(a)),math.cos(math.radians(a))
            w=mat@np.array([[c,s,0],[-s,c,0],[0,0,1.]])+[x,y,h]
            tag={'紫金西端':'紫金西','紫金东端':'紫金东','高段':'实验馆'}[unit['区']]
            add(tag,w,CIVIL if tag=='实验馆'else ORIGIN,'外机')
    grids={}
    for k,parts in clouds.items():
        v=np.concatenate(parts)
        _,keep=np.unique(np.floor(v/.18).astype('i4'),axis=0,return_index=True)
        pts=v[keep]
        print(k,pts.min(0),pts.max(0),len(pts),flush=True)
        grids[k]=pts
    positions=[]
    for i in range(TOTAL):
        eye,g,l=MASTER.look((i+.5)/24)
        m=perspective(l,16/9)@look(eye,g)
        positions.append([i,*eye,*m.ravel(),*box(i)])
    with CACHE.open('xb')as fp:np.savez_compressed(fp,rows=positions,**grids)
def coverage():
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    with np.load(CACHE)as z:
        rows=z['rows'];targets={k:z[k]for k in z.files if k!='rows'}
    parts=[]
    with zipfile.ZipFile(ROOT/'工程/qishan_R3.zip')as z,zipfile.ZipFile(ROOT/'工程/qishan_W09R2.zip')as old:
        doc=json.loads(z.read('scene.json'));ids=np.array([k[4]for k in doc['materials']])
        def a(z,k):return np.load(io.BytesIO(z.read(k+'.npy')),allow_pickle=False)
        for row in doc['objects']:
            k=row['key']
            if row['instances']or row['props'].get('kind')!='building':continue
            v=a(z,k+'_p')
            size=np.linalg.norm(np.cross(v[:,2]-v[:,0],v[:,3]-v[:,1]),axis=1)
            keep=(size>.185)&np.isin(ids[a(z,k+'_m')],[0,1,2,4,6,8,12,13,18])
            if k in ('N01','C03'):
                prior=set(q.tobytes()for q in a(old,k+'_p'))
                keep&=np.array([q.tobytes()in prior for q in v])
            parts.append(v[keep])
    xyz=np.concatenate(parts)
    tree=BVHTree.FromPolygons(xyz.reshape(-1,3).tolist(),[(j,j+1,j+2,j+3)for j in range(0,len(xyz)*4,4)])
    def spans(src):
        if not src:return []
        t=np.asarray(sorted(set(src)))
        return [[int(s[0]),int(s[-1])]for s in np.split(t,np.flatnonzero(np.diff(t)>1)+1)if len(s)]
    rec={};primary=[];extra=[]
    for tag,pts in targets.items():
        corners=np.array([[x,y,z]for x in (pts[:,0].min(),pts[:,0].max())for y in (pts[:,1].min(),pts[:,1].max())for z in (pts[:,2].min(),pts[:,2].max())])
        vectors=[Vector(tuple(p))for p in pts];native=[];side=[];tab=[]
        for q in rows:
            n=int(q[0]);eye=Vector(tuple(q[1:4]));m=q[4:20].reshape(4,4)
            l,t,r,b=q[20:]
            vv=corners@m[:,:3].T+m[:,3]
            if vv[:,3].max()<=0:continue
            x,y=(vv[:,:2]/np.maximum(.001,vv[:,3:])*[960.,-540.]+[960.,540.]).T
            if x.max()<l-4 or x.min()>r+4 or y.max()<-4 or y.min()>1084:continue
            vv=pts@m[:,:3].T+m[:,3]
            x,y=(vv[:,:2]/np.maximum(.001,vv[:,3:])*[960.,-540.]+[960.,540.]).T
            potential=np.flatnonzero((vv[:,3]>0)&(x>l-3)&(x<r+3)&(y>-3)&(y<1083))
            seen=[]
            for j in potential:
                ray=vectors[j]-eye
                if tree.ray_cast(eye,ray.normalized(),ray.length-.031)[0]is None:seen.append(j)
            if seen:
                x,y=x[seen],y[seen]
                a=int(((x>=-4)&(x<=1924)).sum())
                sk=(x<132)|(x>=1788)
                s=int((sk&(y>t-4)&(y<b+4)).sum())if n>=4193 else 0
                if a:native.append(n)
                if s:side.append(n)
                tab.append([n,a,s,len(seen),*np.round([x.min(),y.min(),x.max(),y.max()],1)])
        rec[tag]=dict(原幅=spans(native),侧幅=spans(side),点数=len(pts),有帧=len(tab))
        print(tag,rec[tag],flush=True)
        with (QA/(tag+'.csv')).open('x',encoding='utf-8-sig',newline='')as f:
            w=csv.writer(f);w.writerow('帧 原幅点 侧幅点 可见点 左 上 右 下'.split());w.writerows(tab)
        primary+=native;extra+=side
    rec['总计']=dict(原幅=spans(primary),侧幅=spans(extra),原幅数=len(set(primary)),侧幅数=len(set(extra)))
    print(rec['总计'],flush=True)
    with (QA/'直接可见.json').open('x',encoding='utf-8')as f:json.dump(rec,f,ensure_ascii=False,indent=1)
if __name__=='__main__':
    if '候选'in sys.argv:outline()
    else:coverage()
