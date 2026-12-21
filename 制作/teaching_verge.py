"""教学翼楼入口地被。贴合铺地边长。仅处理草坪和水泥板顶面确认相邻的地方。"""
from geo import *
from baseplan import SITE
from teaching_wings import local

def lawn_shoulder(sc,cleared,solid,scope):
    # 低矮草苗即使根点在板外，茎尖也会越过石边。用放样后的板边和原型实际半径腾出位置。
    # 只调整植草层，不动乔木、树池、灌木和其它片区已经复核的实例。
    apron=solid.intersection(scope.buffer(.292))
    candidate=scope.buffer(.179).intersection(apron.buffer(1.01))
    sh.prepare(candidate);sh.prepare(apron)
    moves=[];left=[]
    rings={};plans={}
    for k,m in sc.mesh.items():
        if not m.inst or not k.removeprefix('WingLow').startswith(('Mondo','TuftEast','GrassB','BankFern','BankSprout')):continue
        if k=='GrassB'or k.startswith('Bank'):continue
        v=np.asarray(m.inst)
        ids=np.flatnonzero(sh.contains_xy(candidate,*v[:,:2].T)&(v[:,2]<.084))
        if not len(ids):continue
        faces=m.asarray()[0].reshape(-1,3)
        f=faces.astype(float)
        for i in ids:
            q=v[i].copy();p=Point(*q[:2])
            tips=f[f[:,2]*q[6]+q[2]>.003]
            if not len(tips)and not apron.contains(p):continue
            rad=np.linalg.norm(tips[:,:2]*q[4:6],axis=1).max()if len(tips)else .077
            if not apron.dwithin(p,rad+.009):continue
            a=radians(q[3]);c,s=cos(a),sin(a)
            if not apron.contains(p):
                world=(tips[:,:2]*q[4:6])@np.array([[c,s],[-s,c]])+q[:2]
                if not sh.contains_xy(apron,*world.T).any():continue
            ok=False
            # 距原位置最近的小片土。优先保留原型大小。
            for factor in [1.,.842,.651,.496]:
                pad=ceil((.026+rad*factor)/.063)*.063
                if pad not in plans:
                    t=cleared.buffer(-min(.137,pad),quad_segs=2)
                    plan=t.difference(apron.buffer(pad,quad_segs=3))
                    plans[pad]=plan
                    rings[pad]=sh.STRtree(sh.get_parts(plan))
                ix=rings[pad].nearest(p)
                if ix is None:continue
                edge=sh.shortest_line(p,rings[pad].geometries[ix])
                if edge.length>1.573:continue
                target=np.array(edge.coords[-1])
                # 越界草簇错开，不在板外重排为同距直线。
                vec=target-q[:2];norm=np.linalg.norm(vec)
                off=.164*(.5+.5*sin(i*13.672+q[7]))
                sample=target+vec*off/max(.003,norm)
                if sh.contains_xy(plans[pad],*sample):target=sample
                q[:2]=target
                q[4:7]*=factor
                m.inst[i]=tuple(q)
                moves.append((k,int(i),round(float(np.linalg.norm(q[:2]-v[i,:2])),4),factor))
                ok=True;break
            if not ok:left.append((k,int(i),q.tolist()))
    return dict(调整数=len(moves),缩小次数=sum(t[-1]<.999 for t in moves),
                最大平移米=round(max([0.]+[r[2] for r in moves]),4),未找到空地=left)

def groundedge(sc,hard):
    # 读取既有的地面边界。不能把上层走道当成地坪，也不能跨入车轮下方。
    from teaching_passage import approaches
    scope=union([p.poly(rect(-12.33,-min(d,21.),12.08,-5.124))for _,p,d in approaches()]).intersection(SITE)
    idx=hard.query(scope.buffer(1.834))
    geom=hard.geometries[idx]
    ok=sh.area(geom)>.00031
    land=sh.union_all(sh.make_valid(geom[ok]),grid_size=.001)
    cleared=scope.difference(land.buffer(.019,quad_segs=2),grid_size=.002).buffer(0)
    sc.info['teachingBorders']={}
    if cleared.area<1:return
    sh.prepare(cleared)
    apron=sc.mesh["Mob1"]
    p,m=apron.asarray()
    deck=(m==colors['concrete'])&(np.ptp(p[:,:,2],axis=1)<.009)&(p[:,0,2]>.013)&(p[:,0,2]<.056)
    q=sh.polygons(p[deck,:,:2])
    parking=sh.union_all(q[sh.intersects(scope,q)],grid_size=.002)
    road=sc.mesh['T09'];p,m=road.asarray()
    deck=np.isin(m,[colors['curb'],colors['paver']])&(np.ptp(p[:,:,2],axis=1)<.002)&(p[:,0,2]>-.04)&(p[:,0,2]<.106)
    walk=sh.union_all(sh.polygons(p[deck,:,:2]),grid_size=.001)
    solid=parking.union(walk,grid_size=.002).buffer(0)
    # 车坪为 concrete，不全在绿化布置的老材质表内。用实际板顶再扣一次。
    cleared=cleared.difference(solid.buffer(.021,quad_segs=3),grid_size=.002)
    sh.prepare(cleared)
    rim=solid.boundary.intersection(scope)
    rootmark=[]
    # 保留曲线弧段，边缘只翻起少量草皮和淤泥。朝内还是朝外由逐点覆盖确定。
    rng=random.Random(437160);u=rng.uniform
    g=sc.new('T09Border','14 园林','通学路 · 草缘、雨蚀土肩和散叶',kind='environment',src='T1+midA05，局部陈设推测')
    length=0.;leaves=sprouts=pebbles=0
    for k,seg in enumerate(sorted(sh.get_parts(rim),key=lambda q:tuple(q.bounds))):
        if seg.geom_type!='LineString' or seg.length<.328:continue
        count=ceil(seg.length/.153)
        t=np.linspace(0,seg.length,count+1)
        v=sh.get_coordinates(sh.line_interpolate_point(seg,t))
        along=np.gradient(v,axis=0)
        perp=along[:,::-1]*[-1.,1.]/np.maximum(.00001,np.linalg.norm(along,axis=1)[:,None])
        o=np.array([u(-11.,11.),u(-5.,5.)])
        for sign in [-1,1]:
            left=perp*sign
            w=.105+.163*(.5+.5*np.sin(t*1.468+o[1])**3)+np.array([u(-.072,.069)for _ in t])
            h=np.array([u(-.107,-.073)for _ in t])
            inside=np.logical_and.reduce([sh.contains_xy(cleared,*(v+left*s).T)for s in [.047,.131,.319]])
            for i in np.flatnonzero(inside[1:]&inside[:-1]):
                A=v[i];B=v[i+1]
                if np.linalg.norm(A-B)<.036:continue
                length+=np.linalg.norm(A-B)
                a0=A+.014*left[i];a1=A+w[i]*left[i];a2=A+(w[i]+.087)*left[i]
                b0=B+.014*left[i+1];b1=B+w[i+1]*left[i+1];b2=B+(w[i+1]+.087)*left[i+1]
                soil=rng.choice(['natural','wetedge','natural','mulch','natural','mulch'])
                g.quad((*a0,h[i]),(*b0,h[i+1]),(*b1,-.119),(*a1,-.119),soil)
                g.quad((*a1,-.119),(*b1,-.119),(*b2,-.139),(*a2,-.139),'natural')
                # 以草簇为单位密生和留白。雨水把小叶推到板脚，方向大致随板缝。
                band=.438+.247*sin(t[i]*1.73+o[0])+.296*sin(t[i]*3.55+o[1])
                for j in range(1+int(band>.613)):
                    if u(.0,1.)<.083+.372*band:continue
                    P=(A+B)*.5+left[i]*u(.131,.276)
                    scale=u(.497,1.17);sz=u(.746,1.63) if j==0 else u(.453,.972)
                    if u(0.,1.)<.196 and scale>.806:
                        P+=left[i]*.096;tag='Mondo'+str(rng.randrange(5));scale*=.584;sz*=.587
                        if len(hard.query(Point(*P),predicate='dwithin',distance=.243)):continue
                    else:tag='TuftEast'+str(rng.randrange(8))
                    if not sh.contains_xy(cleared,*P):continue
                    rootmark.append(P)
                    sc.instance(tag,*P,-.126,u(0.,360),(scale,scale*u(.771,1.253),sz),u(.01,225.))
                    sprouts+=1
                if band>.017:
                    # 向草地内部稀释密度。避免只沿挡边排成一圈。
                    for j in range(int(1.417+band*3.64)):
                        dist0=.297+abs(rng.gauss(.236,.401))
                        P=A+left[i]*dist0+(B-A)*u(-1.041,1.363)
                        if not sh.contains_xy(cleared,*P) or not sh.contains_xy(cleared,*(P+.228*left[i])):continue
                        if solid.distance(Point(P))<.181:continue
                        s0=u(.536,1.122)
                        rootmark.append(P)
                        sc.instance('TuftEast'+str(rng.randrange(8)),*P,-.143,u(0.,360),(s0,s0*u(.634,1.223),u(.422,1.16)),u(.0,238.))
                        sprouts+=1
                if band<.532:
                    xy=A+left[i]*u(.039,.243)
                    r=u(.012,.044)
                    g.tube(*xy,-.139,u(-.10,-.071),r,rng.choice(['mulch','bark5','wetedge','bark2']),5,r*.78)
                    pebbles+=1
                for j in range(rng.randrange(2,6) if band>.27 else rng.randrange(1,3)):
                    d0=u(.075,.278);s0=u(.014,.987)
                    Q=A+(B-A)*s0+left[i]*d0
                    l,d=u(.066,.153),u(.009,.037)
                    a=direction(A,B)+u(-55.,61.)+180.*(j%2)
                    s=g.at(*Q,a)
                    top=h[i]*(1-s0)+h[i+1]*s0
                    reach=max(.101,w[i]*(1-s0)+w[i+1]*s0)
                    z0=float(np.interp(d0,[.014,reach,reach+.087],[top,-.119,-.132]))+.008
                    hue=rng.choice(['fallen','fallen','fallen2','wetbark','mulch','bark4','slip'])
                    for side in [-1.,1.]:
                        s.quad((0,0,z0-.012),(.411*l,side*d,z0+.004),(.723*l,side*d*.724,z0+.012),(.594*l,0,z0),hue)
                        s.quad((.594*l,0,z0),(.723*l,side*d*.724,z0+.012),(l,0,z0-.011),(.844*l,0,z0-.006),hue)
                    leaves+=1
    assert len(rootmark)>0
    overlap=int(sh.contains_xy(solid,*np.asarray(rootmark).T).sum())
    assert not overlap,overlap
    stats=dict(新增根点入板=overlap,草缘长度米=round(float(length),2),落叶=leaves,小石块=pebbles,沿边草簇=sprouts)
    stats['板边复核']=lawn_shoulder(sc,cleared,solid,scope)
    sc.info['teachingBorders']=stats
    sc.note('教学翼楼草缘',stats)

