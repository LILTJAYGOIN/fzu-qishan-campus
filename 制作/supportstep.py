"""沿已定曲线修正落地时鞋底的水平相对移动。脚下道路和步相保持原样。
求解同一只脚相邻帧的刚性平移残差，约束整个重心轨迹的二阶差分。
结果挂在该条轨迹的第 4、5 列，供摄影和 Blender 使用。单位米。
"""
from geo import *
from motion import Paths
from cameras import FPS
def lock(plan,a,key,r,stride,pack):
    from scipy.sparse import diags
    from scipy.sparse.linalg import spsolve
    name,speed,off,dy,lo,hi,pad=a
    if abs(dy)>1.e-6:raise ValueError(name)
    i0=ceil((lo+pad*.42-off)*FPS/speed-.5)
    i1=floor((hi-pad*.42-off)*FPS/speed-.5)
    times=(np.arange(i0,i1+1)+.5)/FPS
    count=len(times)
    sx,sy,sz,phase=r[4:]
    data=pack[key][:,:,:3].astype(float)
    # 所有抬脚相位均高于鞋底的点不参加拟合。
    data=data[:,data[:,:,2].min(axis=0)<.016]
    shifts=[]
    stations=[]
    last=None
    for t in times:
        x,y,h,theta=plan.pose(a,t)
        station=plan.sample(a,t)[1]
        stations.append(station)
        ph=len(data)*plan.phase(a,t,sx,stride,phase)
        v=floor(ph)
        sole=(data[v%len(data)]*(1.-ph+v)+data[(v+1)%len(data)]*(ph-v))*[sx,sy,sz]
        g=sole[:,2]<.0097
        points=sole[:,:2]@np.array([[cos(theta),sin(theta)],[-sin(theta),cos(theta)]])+[x,y]
        if last is not None:
            ok=g&last[1]
            shift=np.mean((last[0]-points)[ok],axis=0) if ok.sum()>=3 else np.zeros(2)
            shifts.append(shift)
        last=points,g
    motions=np.array(shifts)
    n=count
    d=diags([-1.,1.],[0,1],shape=(n-1,n))
    d2=diags([1.,-2.,1.],[0,1,2],shape=(n-2,n))
    taper=np.clip(np.minimum((np.array(stations)-lo)/pad,(hi-np.array(stations))/pad),0,1)
    taper=np.clip((taper-.47)/.53,0,1)
    # 化院五个周期步长略有不同。允许更长的低频位移，维持每步支撑段的相对静止。
    mu=(.0016 if name=='院内步行·化学入口' else .0071)+1.78*(1-taper)**2
    A=d.T@d+.133*d2.T@d2+diags(mu)
    track=spsolve(A.tocsc(),d.T@motions)
    assert abs(track).max()<.079
    p,s,loop=plan.q[name]
    xx=np.r_[lo,stations,hi]
    yy=np.vstack(([0.,0.],track,[0.,0.]))
    # 保留每一原始折点。极近样点优先保留原曲线控制点。
    close=np.min(abs(xx[:,None]-s),axis=1)<.00024
    knots=np.sort(np.r_[s,xx[~close]])
    pts=np.column_stack([np.interp(knots,s,k)for k in p.T]+[np.interp(knots,xx,k)for k in yy.T])
    change=motions-np.diff(track,axis=0)
    info=dict(frames=n,mm=np.round(np.percentile(1000*np.linalg.norm(track,axis=1),[50,95,100]),3).tolist(),
              residual=np.round(np.percentile(1000*np.linalg.norm(change,axis=1),[50,95,100]),3).tolist())
    return [pts.tolist(),False],info
def apply(sc,plan):
    chosen=['院内步行·紫金出厅','院内步行·外廊','院内步行·化学入口']
    data={}
    with np.load(OUTPUT/'步态.npz')as pack:
        for k,m in sc.mesh.items():
            for j,a in m.anim:
                name=a[0]
                if name not in chosen:continue
                if name in data:raise ValueError(name)
                r=np.asarray(m.inst[j],'f4').astype('f8')
                sc.info['motion'][name],data[name]=lock(plan,a,m.meta['pose'],r,m.meta['stride'],pack)
    if data:sc.info['support']=data
if __name__=='__main__':
    basepath=CACHE/sys.argv[1] if len(sys.argv)>1 else OUTPUT
    with zipfile.ZipFile(basepath/'qishan.zip') as z,np.load(basepath/'步态.npz') as pack:
        doc=json.loads(z.read('scene.json'));routes=doc['info']['motion']
        for q in routes.values():q[0]=[p[:3]for p in q[0]]
        plan=Paths(routes)
        for obj in doc['objects']:
            for j,a in obj['anim']:
                if a[0]!='院内步行·紫金出厅':continue
                r=np.load(io.BytesIO(z.read(obj['key']+'_i.npy')))[j].astype(float)
                print(lock(plan,a,obj['props']['pose'],r,obj['props']['stride'],pack)[1])
