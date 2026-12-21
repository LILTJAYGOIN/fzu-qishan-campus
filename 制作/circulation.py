"""人行和骑行净空检查。只取道旁低层构件，用脚下三角面估计高差。"""
from geo import *
from placement import obstacle,candidates,collider,box2d
from motion import Paths
from collections import Counter
def read():
    with zipfile.ZipFile(OUTPUT/'qishan.zip') as z:
        d=json.loads(z.read('scene.json'))
        routes=d['info']['motion']
        meshes=[];ins=[];people=[]
        def get(k):return np.load(io.BytesIO(z.read(k+'.npy')),allow_pickle=False)
        for r in d['objects']:
            k=r['key']
            if r['instances'] and (candidates(k)or collider(k)):ins.append((k,get(k+'_i')))
            if r['anim']:
                f=get(k+'_i')
                for i,a in r['anim']:people.append((k,i,a,f[i]))
            if r['props'].get('template') or k.startswith(('Mt','Out','Lakes','Land','S01')):continue
            ar=get(k+'_p')
            hi=ar[:,:,2].max(axis=1);lo=ar[:,:,2].min(axis=1)
            low=(lo<2.04)&(hi>-.13)
            if np.any(low):meshes.append((k,ar[low]))
        return routes,ins,meshes,people
def blockers(ins,meshes):
    ps=[];names=[]
    for k,inst in ins:
        for f in inst:
            a,b,c=obstacle(k,f) if collider(k)else box2d(k,f)
            if b<2.1 and c>.13:ps.append(a);names.append(k)
    for k,p in meshes:
        if k in ('E02',):continue
        z=p[:,:,2]
        q=p[(z.max(axis=1)>.177)&(z.min(axis=1)<2.01)]
        if len(q):
            hulls=sh.convex_hull(sh.multipoints(q[:,:,:2]))
            ps.extend(hulls);names.extend([k]*len(q))
    return sh.STRtree(ps),np.array(names)
def offsets(routes):
    return {k:np.array(p) for k,(p,loop) in routes.items()}
def describe(routes,st,names,radius=.42):
    for k,A in offsets(routes).items():
        s=LineString(A[:,:2])
        ids=st.query(s,predicate='dwithin',distance=radius)
        pts=sh.centroid(st.geometries[ids])
        loc=sh.line_locate_point(s,pts)
        order=np.argsort(loc)
        if len(loc):print(k,len(loc),Counter(names[ids]).most_common(12),np.unique(np.round(loc)).astype(int)[:14])
if __name__=='__main__':
    routes,ins,meshes,people=read()
    st,names=blockers(ins,meshes)
    print(len(names))
    describe(routes,st,names)


def design(routes,ins,meshes,check=False):
    """给步道计算绕行折点。每个位置取连续平滑且避开实物的最小侧移。"""
    from scipy.ndimage import gaussian_filter1d
    st,names=blockers(ins,meshes)
    res={}
    notes={}
    for k,p in offsets(routes).items():
        if k.startswith(('田径道','卧龙桥','院内步行')):continue
        ride='骑行'in k
        l=LineString(p[:,:2]);ds=.428 if not ride else .65
        n=round(l.length/ds)+1
        t=np.linspace(0,l.length,n)
        q=sh.get_coordinates(sh.line_interpolate_point(l,t))
        v=np.gradient(q,axis=0)
        normal=np.stack((-v[:,1],v[:,0]),axis=1)/np.linalg.norm(v,axis=1)[:,None]
        if '文源路骑行'in k:
            delta=np.abs(((q-xy(122.,914.))*np.array(polar(1.,16.58))).sum(1))
            # 从两侧岗亭之间穿过
            a=3.112*np.exp(-.5*(delta/8.65)**2)
        elif k.startswith(('core3','north','armW','tail','qJ'))and not ride:a=np.full(n,-.768)
        elif k.startswith('inner'):a=np.full(n,.495)
        else:a=np.zeros(n)
        pad=.67 if not ride else .914
        Q=q+normal*a[:,None]
        # 每个路段只保留可能相交的构件
        ids=st.query(LineString(Q),predicate='dwithin',distance=5.8)
        T=sh.STRtree(st.geometries[ids])
        candidates=T.query(sh.points(Q),predicate='dwithin',distance=pad+.084)
        if candidates.shape[1]:
            centers=np.zeros(n,bool)
            centers[candidates[0]]=1
            from scipy.ndimage import maximum_filter1d
            change=maximum_filter1d(centers,size=25)
            r=.122
            x=np.arange(-40,41)*r
            F=np.where(change)[0]
            qs=Q[F,None,:]+normal[F,None,:]*x[None,:,None]
            metric=np.full(qs.shape[:2],2.4)
            loc,dd=T.query_nearest(sh.points(qs.reshape((-1,2))),max_distance=pad+.11,return_distance=True,all_matches=False)
            metric.ravel()[loc[0]]=dd
            cost=np.full((n,len(x)),1.e5)
            cost[:,40]=0
            # 人行优先停留在同一侧的红砖步道，绕不过时可借用低速车道边缘
            cost[F]=x[None,:]**2 + 2.32*np.maximum(0.,x[None,:]-.11)**2*(not ride)+140.*np.maximum(0.,pad+.055-metric)**2+2200.*np.maximum(0.,pad-.093-metric)**2+8100.*np.maximum(0.,pad-.232-metric)**2
            distx=(x[:,None]-x[None,:])/ds
            trans=7.52*distx**2+37.*np.maximum(0.,np.abs(distx)-.42)**2
            best=cost[0].copy()
            back=np.zeros((n,len(x)),int)
            for j in range(1,n):
                V=trans+best[None,:]
                back[j]=V.argmin(axis=1)
                best=cost[j]+V.min(axis=1)
            index=[int(np.argmin(best))]
            for j in range(n-1,0,-1):index.append(back[j,index[-1]])
            o=x[index[::-1]]
            sm=gaussian_filter1d(o,.64/ds,mode='nearest')
            for j in range(3):
                pairs,dd=T.query_nearest(sh.points(Q+normal*sm[:,None]),max_distance=pad-.045,return_distance=True,all_matches=False)
                if not len(dd):break
                h=pairs[0]
                sm[h]=.071*sm[h]+.929*o[h]
                sm=gaussian_filter1d(sm,.163/ds,mode='nearest')
            a+=sm
        result=q+normal*a[:,None]
        hit,d=T.query_nearest(LineString(result),return_distance=True,all_matches=False)
        miss=T.query(LineString(result),predicate='dwithin',distance=pad-.086)
        notes[k]=[round(float(np.min(d)),3)if len(d) else None,round(float(a.min()),3),round(float(a.max()),3),list(set(map(str,names[ids[miss]])))]
        if check:print(k,'净空，侧移，邻物',notes[k],flush=True)
        res[k]=np.c_[t,a]
    return res,notes


def floors(sc):
    # 计入路口、铺砖、台基和桥接缝。把明沟、路缘等立面排除在外。
    faces=[]
    for k,m in sc.mesh.items():
        if m.meta.get('template')or k.startswith(('Mt','Out','Lakes','TrP','Pk05a','E02')):continue
        m.bake()
        for p,f in m.arr:
            z=p[:,:,2]
            keep=(z.min(axis=1)>-.145)&(z.max(axis=1)<.24)&(np.ptp(z,axis=1)<.039)
            if np.any(keep):faces.append(p[keep])
    p=np.concatenate(faces)
    g=sh.polygons(p[:,:,:2])
    ma=sh.area(g)>.0003
    P=p[ma];T=sh.STRtree(g[ma])
    Z=P[:,:,2].mean(axis=1)
    def h(q):
        xy=np.asarray(q)[:,:2]
        ids,idx=T.query(sh.points(xy),predicate='intersects')
        z=np.full(len(xy),-.133)
        np.maximum.at(z,ids,Z[idx])
        return z
    return h
def rdp(q,tol=.015):
    # 同时约束三个坐标；二维几何简化会抹掉路缘的高差
    keep=[0,len(q)-1]
    todo=[tuple(keep)]
    while todo:
        i,j=todo.pop()
        if j<=i+1:continue
        a=q[i];b=q[j];d=b-a
        dr=q[i+1:j]-a
        disp=dr-np.outer(np.clip((dr@d)/max(1.e-12,d@d),0.,1.),d)
        err=(disp*disp).sum(axis=1)
        if err.max()>tol*tol:
            m=i+1+int(err.argmax())
            keep.append(m);todo.extend([(i,m),(m,j)])
    return q[sorted(keep)]
def follow(line,axis,t):
    s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
    def interp(x):return np.column_stack([np.interp(x,s,line[:,j])for j in range(2)])
    v=interp(t+.42)-interp(t-.42)
    normal=np.column_stack((-v[:,1],v[:,0]))/np.linalg.norm(v,axis=1)[:,None]
    return interp(t)+normal*np.interp(t,axis[:,0],axis[:,1])[:,None]
def adapt(sc):
    from scipy.ndimage import gaussian_filter1d
    active=sc.info['motion']
    base_routes=dict(active)
    (CACHE/'原始小径.json').write_text(json.dumps(base_routes,ensure_ascii=False),'utf8')
    H=floors(sc)
    points=0
    adjustment=[]
    with np.load(DATA/'行人绕行.npz')as steer:
        for name,(p,loop)in base_routes.items():
            if name not in steer.files:continue
            line=np.array(p)[:,:2]
            L=LineString(line).length
            axis=steer[name]
            if abs(L-axis[-1,0])>.083:raise ValueError('请更新绕行位置：'+name)
            step=.146
            t=np.linspace(0,L,round(L/step)+1)
            uv=follow(line,axis,t)
            if name=="inner人行":
                from fuwansquare import steer as past_mast
                uv=past_mast(uv)
            z=H(uv)
            # 行人重心在路缘前即开始过渡。轮胎沿行车面，标线不应引起车身颠簸。
            if '骑行'in name:
                z=np.maximum(z,-.055)
                z=np.where(z<-.031,-.055,z)
            z=gaussian_filter1d(z,.19/step,mode='nearest')
            q=rdp(np.column_stack((uv,z)),.0094)
            active[name]=[np.round(q,5).tolist(),loop]
            points+=len(q)
    # 静止学生的脚底落在实铺表面
    for k,m in sc.mesh.items():
        if k.startswith('Student')and m.inst:
            f=np.array(m.inst)
            z=H(f[:,:2])
            for i,h in enumerate(z):
                adjustment.append(float(h-f[i,2]))
                f[i,2]=h+.001
            m.inst=list(map(tuple,f.tolist()))
    plan=Paths(active)
    arrivals(plan,[a for m in sc.mesh.values() for j,a in m.anim])
    for k,m in sc.mesh.items():
        if not m.anim:continue
        for j,a in m.anim:
            if a[0]in ('qJ人行','north2人行'):a[3]=float(np.clip(a[3],-.102,.11))
            elif a[0]not in ('卧龙桥北','卧龙桥南')and '田径'not in a[0]:a[3]=float(np.clip(a[3],-.169,.168))
            x,y,z,b=plan.pose(a,0.)
            m.inst[j]=x,y,z,degrees(b),*m.inst[j][4:]
    from supportstep import apply
    apply(sc,plan)
    sc.info['walk_check']={'knees':points,'foot':np.round(np.percentile(np.abs(adjustment),[50,95,100]),4).tolist()}
    sc.note('人行轨迹与脚底校准',sc.info['walk_check'])
def update():
    src=CACHE/'原始小径.json'
    routes,ins,meshes,people=read()
    if src.exists():routes=json.loads(src.read_text('utf8'))
    fields,report=design(routes,ins,meshes,True)
    np.savez_compressed(DATA/'行人绕行.npz',**fields)


def arrivals(plan,records):
    """开放路段不沿原路逆行穿过来车。独立安排候车、起步和到达时刻。"""
    from scipy.optimize import isotonic_regression
    from camera_ref import CUTS
    groups=defaultdict(list)
    for a in records:groups[a[0]].append(a)
    for k,items in groups.items():
        _,s,loop=plan.q[k]
        if loop:continue
        rid='骑行'in k
        pair=k.startswith('卧龙桥')
        length=s[-1]
        scene_time=6. if k.startswith('文源') else CUTS['8a'].t0+1.8 if pair else CUTS['7b'].t0 if k.startswith('嘉锡') else 64.
        items.sort(key=lambda a:a[2]+a[1]*scene_time)
        n=len(items)
        margin=(3.41 if rid else .969)
        if pair:margin=0.
        # 保持各人在同一通道中的顺序，同时减少对原有通过时刻的影响。
        rank=np.arange(n)
        spread=rank*margin
        u=np.array([a[2]for a in items])
        v=np.array([a[1]for a in items])
        T=max(210.,float(np.ceil(max(s.t1 for s in CUTS.values()))))
        def orderly(y):return isotonic_regression(y-spread).x+spread
        if not pair:
            if k=='armW骑行':u=np.array([-217.,-134.])
            A=orderly(u-v*4.)
            B=orderly(u+v*(T-4.))
            v=(B-A)/T;u=A+4.*v
        rng=random.Random(stable(k))
        # 进出点分开，入口处不把队尾与下一个路口重合
        gaps=np.cumsum([0.]+[rng.uniform(5.23,15.45)if rid else rng.uniform(2.75,7.55)for i in range(n-1)])
        gaps*=min(1.,length*.245/max(.01,gaps[-1]))
        if k.startswith('弧道'):
            # 长弧在整个航程内均有余量；让近路口车流快于前方车流，留出安全车距。
            rank=np.sort(np.linspace(.0,1.,n)+np.array([rng.uniform(-.14,.14)for _ in items])/(n-1))
            u=(7.13 if rid else 11.68)+(length*(.591 if rid else .729))*rank
            v=(3.12-1.36*rank if rid else 1.04+.07*np.sin(34.*rank))+np.array([rng.uniform(-.024,.025)for _ in items])
        if k.startswith('嘉锡步行'):
            u=np.array([-107.,-76.,-59.,-16.,8.,21.82,57.36])+(1.81 if k.endswith('-1')else 0.)
            v=np.array([1.083,1.047,1.102,1.035,1.04,1.082,1.036])
        if k=='tail人行':u=np.array([3.12,22.32,78.16]);v=np.array([1.044,1.022,1.05])
        if k=='north2人行':u=np.array([-62.25,-5.24])
        for i,a in enumerate(items):
            a[1]=float(v[i]);a[2]=float(u[i])
            lo=.96+gaps[i];hi=length-1.83-gaps[n-1-i]
            if k.startswith('文源路步行'):lo=.88+gaps[i]*.52
            if k=='qJ人行':hi-=7.2
            if k.startswith('嘉锡步行'):lo=4.36+.46*gaps[i];hi=length-2.-gaps[n-1-i]*.423
            if k.startswith('弧道'):lo=.766;hi=length-1.127
            if pair:lo=1.22;hi=length-.87
            a[4:]=[float(lo),float(hi),3.16 if rid else .765]

