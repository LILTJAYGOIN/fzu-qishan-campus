"""棕榈状扇叶、保留枯叶的裙状树冠和院内小乔木。"""
from geo import *
def palm(sc,index):
    g=sc.new('FanPalm'+str(index),'14 园林','第一学科群 · 扇叶棕榈 '+str(index+1),template=True,style=3,plant='palm')
    rng=random.Random(5812+index);r=rng.uniform
    H=r(8.859,10.553)
    lean,dy=r(-.79,.896),r(-.808,.936)
    original=r(.173,.259)
    def trunk(z):
        s=z/H
        return lean*s+.08*sin(2.6*s),dy*s+.053*cos(3.1*s),z
    p=trunk(-.369)
    levels=np.cumsum([.369]+[r(.081,.244) for _ in range(65)])
    for i,z in enumerate(levels*(H/levels[-1])):
        w=original+.133*max(0,1.-z/1.42)+.067*max(0,1-(H-z)/2.18)+.027*sin(z*1.477)+r(-.006,.006)
        q=trunk(z)
        g.rod(p,q,w,rng.choice(['bark','bark3','bark4','bark5']),11,w-.0135)
        g.rod(trunk(z-.024),trunk(z+.014),w+.003,rng.choice(["wetbark","bark3","bark4"]),11,w+.001)
        p=q
        if i<51 and i%3:
            for j in range(4):
                angle=r(0,tau);b=angle+r(.087,.2)
                def scar(v,h):return (q[0]+(w+.004)*cos(v),q[1]+(w+.004)*sin(v),z+h)
                g.tri(scar(angle,-.017),scar(b,.005),scar(b+.136,.043),rng.choice(['slip','bark4','bark2']))
    for j in range(118):
        z=H-2.094+(j/97.)*2.21
        a=j*2.39991
        x,y,h=trunk(z)
        g.rod((x+.192*cos(a),y+.192*sin(a),h-.211),(x+.403*cos(a),y+.403*sin(a),h+.224),.081,'bark',4,.137)
    az=r(0,1)
    # JX2 下部叶片劈裂成下垂纤维。叶片先扇展，边缘在逆风中卷曲、叉开。
    # 叶柄与叶片用同一局部基，扇缘以世界向下的重力控制，避免幼叶和老叶一同翻向树心。
    n=[60,67,72][index]
    for i in range(n):
        a=az+2.39994*i+r(-.31,.255)
        f=i/n
        age=min(1.,max(.0,1.-f+r(-.082,.091)))
        dry=i<[14,11,21][index] and rng.random()<.888
        torn=dry or (age>.536 and rng.random()<.359)
        tilt=(-1.353+.419*f+r(-.065,.372)) if dry else -1.128+2.623*((f-.195)/.806)+r(-.17,.161)
        st=sin(tilt);ct=cos(tilt);si=sin(a);co=cos(a)
        x0,y0,z0=trunk(H-(1.-f)*1.378+r(-.031,.086))
        def pos(h,d,t,dip=.0):
            x=.216+h*ct+t*st
            return x0+co*x-si*d,y0+si*x+co*d,z0+st*h-ct*t-dip
        scope=r(.757,1.242)
        length=scope*(r(.656,1.204) if dry else r(.895,1.631))
        s=r(.041,.178)
        drift=r(-.237,.165)
        mid=pos(length,drift,s*.321)
        bladebase=rng.choice(['bark4','bark3','slip']) if dry else rng.choice(['frond3','frond2','green'])
        q=pos(-.131,.0,.0)
        for j in range(1,5):
            u=j*.25
            w=pos(u*length,drift*u*u,-.065*sin(pi*u)+s*.321*u)
            g.rod(q,w,.0431-.0053*(j-1),bladebase,5,.0431-.0053*j)
            q=w
        count=rng.randrange(31,42)
        angle=r(.992,1.437)*(1.-.322*max(.0,(f-.88)*8.))
        m=rng.choice(['bark3','bark4','fallen2','bark','bark5'] if dry else
                     (['frond2','frond2','frond','frond3'] if f>.72 else ['frond','frond2','frond','frond','frond2']))
        pitch=2*angle/count
        split=r(.365,.573) if torn else r(.423,.794)
        twist=r(-.28,.262)
        drop=r(.51,.935)*(.62+age*.47)
        delta=r(-.231,.231)
        phase=r(0.,tau)
        def palmpt(u,b,fold=0.,tilt0=0.,kink=0.,hang=0.):
            ripple=.055*sin(3.*b+phase)+.031*sin(5.*b-1.23*phase)
            h=scope*u
            rad=h*(.994-.083*abs(b)**1.713)
            z=(.098+delta*.13)*h*h+.097*abs(b)*h+twist*h*sin(b)+ripple*h
            x=length+cos(b)*rad+.031*h*sin(b+phase)-kink
            y=drift+rad*sin(b)*.892
            return pos(x,y,s*.321+z+fold*h+tilt0,hang)
        splitpos=[split*(.891+.121*cos(5.*(j/count)+phase))+r(-.082,.074) for j in range(count+1)]
        left=None
        for j in range(count):
            a0=pitch*j-angle;a1=a0+pitch;ac=(a0+a1)*.5
            u0=splitpos[j];u1=splitpos[j+1]
            q0=left if left is not None else palmpt(u0,a0,-.013)
            q1=palmpt(u1,a1,-.013)
            crown=palmpt(.5*(u0+u1),ac,.036)
            mat=m
            if dry and rng.random()<.128:mat=rng.choice(['slip','fallen','bark4','bark3'])
            elif not dry and rng.random()<.085:mat=rng.choice(['frond','frond2','frond3'])
            g.tri(mid,q0,crown,mat);g.tri(mid,crown,q1,mat)
            left=q1
            if rng.random() < (.262 if torn else .044):continue
            total=r(.892,1.317)*(.98+.053*cos(ac*4.521+phase))
            free=max(.081,total-(u0+u1)*.5)
            full=drop*r(.85,1.16)*free*scope
            curl=r(.14,.66)
            turn=r(-.106,.121)
            def tip(k,side=.0,sep=.0):
                b=ac+turn*k*k+side*.5*pitch*(1.-.54*k-.374*k**3)+sep*k
                u=(u0+u1)*.5+free*k
                return palmpt(u,b,-.013 if side else .018,cos(phase+2*b)*.027*k,
                              min(.576,.335+.372*ct)*k**1.91*free*scope,
                              full*(k**1.976+.118*curl*k**3))
            A,B=q0,q1
            a2,b2=tip(.382,-1),tip(.382,1)
            g.quad(A,a2,b2,B,mat)
            a3,b3=tip(.731,-1),tip(.731,1)
            g.quad(a2,a3,b3,b2,mat)
            m2=mat if rng.random()>.069 or dry else rng.choice(['sprout','frond3','fallen2'])
            if rng.random() < (.53 if torn else .216):
                c3=tip(.695,.0)
                g.tri(a3,tip(r(.896,1.099),-1,-.036),c3,m2)
                g.tri(c3,tip(r(.938,1.06),1,.022),b3,m2)
            else:g.tri(a3,tip(1.),b3,m2)
        # 老叶下的几根残留叶脉，分叉端部随干枯程度自然下垂
        if dry:
            for j in range(rng.randrange(1,6)):
                b=r(-angle,angle)
                prev=palmpt(.27,b)
                for t in (.48,.725,.961):
                    nxt=palmpt(t,b+.07*t,.012,.0,.173*t*t,.59*t**2)
                    g.rod(prev,nxt,.005,rng.choice(['bark3','fallen','sprout']),3,.003)
                    prev=nxt
    g.mesh.bake()


def understorey(sc,f,plant,parks,pits):
    for i in range(3):palm(sc,i)
    rng=random.Random(3072);r=rng.uniform;ch=rng.choice
    reserve=False
    def inst(k,x,y,z,a=None,s=1,tree=False):
        if k not in sc.mesh:raise KeyError(k)
        pos=f.p(x,y,z)
        yaw=(r(0,360)if a==None else a)+f.a;seed=rng.random()
        if reserve:return  # W02 低跨，保留后续已验证点位的伪随机序列
        sc.instance(k,*pos,yaw,s,seed)
        if tree:plant.append((*pos,s if isinstance(s,(int,float))else s[0],k))
    for j,(x,y) in enumerate(pits):
        H=[.639,.661,.716,.931,.674,.806,.675,.916,.768,.898,.538,.685,.611,.703,.698,.59][j]
        D=H*r(.83,1.1) if j<4 else H*r(.93,1.21)
        inst('FanPalm'+str([2,1,0,1][j%4]),x+.209*r(-1,1),y+.1*r(-1,1),.236,s=(D,D,H),tree=True)
        for _ in range(rng.randint(6,12)):
            a=r(0,tau);l=r(.399,.789)
            inst('Mondo'+str(ch([0,2,4])),x+cos(a)*l,y+sin(a)*l,.233,s=r(.45,.881))
        inst('Chip'+str(j%2),x,y,.243,s=.81)
    for i,p in enumerate(parks):
        reserve=i==1
        x0,y0,x1,y1=p.bounds
        # 草带边缘散落园艺枝丛，中间保留草坪。
        p=p.buffer(-.352)
        for j in range(max(15,int(p.area*.492))):
            v=p.boundary.interpolate(rng.random(),normalized=True)
            x=v.x+r(-.438,.438);y=v.y+r(-.429,.427)
            inst(ch(['Mondo0','Mondo4','Mondo2','Patch2','Shed1','GrassB','Mondo3','Chip0']),x,y,.263,s=r(.67,1.089))
        for j in range(int(p.area*.05)):
            v=p.boundary.interpolate(rng.random(),normalized=True)
            for l in range(3):
                inst(ch(['Scrub0','Scrub1','Garden','Bush','Ixora1','Ixora0']),v.x+r(-.56,.56),v.y+r(-.53,.53),.262,s=r(.47,1.239))
        if i in [7,13,14]:continue
        for x in np.arange(x0+r(2.086,4.06),x1-2.17,6.821):
            y=r(y0+1.974,y1-1.973)
            if p.distance(Point(x,y))>.062 or hypot(x+39,y-23)<3.6 or hypot(x-11.,y-56.6)<5.3:continue
            inst(ch(['broad0','casia2','camphor5','casia1','mango4','mango0','broad3','camphor1']),x,y,.263,s=r(.66,1.089),tree=True)
    reserve=False
    for x,y,l in [(10.117,-75.27,3.486),(-20.554,-34.417,3.408),(-39.18,22.93,2.21),(10.96,56.781,3.846)]:
        if x!=10.117:inst(ch(['banyan0','camphor2','camphor5']),x,y,.338,s=r(.631,1.05),tree=True)
        for i in range(60):
            a=r(0,tau);d=r(.931,l)
            inst(ch(['Mondo2','Scrub0','Mondo3','Cushion1','Garden','Ixora0','Patch2','Cushion1']),x+d*cos(a),y+d*sin(a),.341,s=r(.428,.819))
    for x,w in [(36.,3.806),(44.5,4.977),(68.362,5.655)]:
        for t in np.arange(x-w/2+.25,x+w/2,.47):
            inst(ch(['Bush','Scrub0','Scrub1']),t,-13.85+r(-.16,.16),.358,s=r(.437,.891))
            inst(ch(['Mondo4','Ixora1','Cushion1']),t,-14.294,.358,s=r(.417,.642))
    for y in [-42.43,-18.073]:
        inst(ch(['mango3','camphor1']),71.103,y,.328,s=r(.59,.773),tree=True)
        for _ in range(30):inst(ch(['Ixora0','Scrub0','Garden','Cushion2']),71.107+r(-.691,.702),y+r(-2.941,2.912),.336,s=r(.467,.804))
    # 规整树池以外的小乔木，地面露土、保留自行车停车空隙。
    for x,y,n,dir in [(47.41,-15.163,6,0),(63.773,-15.616,6,0),(8.218,-46.35,7,1),(-13.77,-46.641,9,1),(-7.41,26.816,8,1),
                      (1.73,-131.516,11,0),(19.32,-88.37,7,0),(1.53,50.121,5,0)]:
        for i in range(n):
            if rng.random()<.216:continue
            kind=ch([0,1,2,4,5,6,6,7])
            px=x+i*.944+r(-.063,.063);py=y+r(-.051,.132)
            turn=90+180*dir+r(-13.61,9.83);size=r(.904,1.031)
            if x==63.773:
                kind=[5,2,6,7,1,4][i]
                turn+=[.0,11.,187.,.0,-17.,.0][i]
                py+=[-.183,-.012,.294,.0,-.362,-.183][i]
            elif x==47.41:
                kind=[1,4,2,6,7,0][i]
                turn+=[154.,.0,.0,-11.,171.,.0][i]
                py+=[-.294,-.189,.082,.0,.294,-.136][i]
            inst('Bike'+str(kind),px,py,.133 if y==-15.163 or y==-15.616 else .116,turn,s=size)
    for x,y,z,i,a in [(51.03,-18.461,.131,4,21),(51.93,-18.209,.131,0,183),
                      (64.758,-23.572,.134,7,124),(64.334,-22.714,.132,2,261),(63.197,-16.013,.138,8,296)]:
        inst('Student'+str(i),x,y,z,a,s=r(.932,1.024))


    # 依时刻安排院内通行。活动者单独用实铺地坪标高，陀螺姿态按首末速度平滑。
    from camera_ref import CUTS
    def transit(k,path,shot,dt,v,station,idx,seed,scale=1.,dy=0.):
        pts=[[round(z,5)for z in f.p(*p)] for p in path]
        t=CUTS[shot].t0+dt
        p=pts[0];q=pts[1]
        sc.info['motion'][k]=[pts,False]
        sc.instance('Walk'+str(idx),*p,direction(p,q),scale,seed,[k,v,station-v*t,dy])
    transit('院内步行·讲堂',[(-14.,-29.319,.119),(12.,-28.812,.117),(19.,-27.947,.117),(27.,-27.15,.117),(31.459,-27.051,.117),(32.94,-27.157,.131),(39.,-27.395,.131),(66.2,-30.687,.131)],'2c',6.11,1.173,38.567,5,.169,.987)
    transit('院内步行·归宿',[(66.5,-32.149,.131),(43.,-32.738,.131),(34.141,-33.372,.131),(32.94,-33.372,.131),(31.459,-33.29,.117),(25.,-32.107,.117),(13.349,-30.64,.123),(8.875,-30.174,.118)],'2c',6.77,1.013,30.775,0,.363,1.021)
    transit('院内步行·出门',[(66.2,-33.291,.131),(43.,-33.756,.131),(34.521,-34.42,.131),(32.94,-34.444,.131),(31.459,-34.348,.117),(25.,-33.156,.117),(13.698,-31.623,.12),(9.099,-31.134,.121)],'2c',6.71,1.047,30.394,2,.857,.973)
    transit('院内步行·过廊',[(31.123,-15.212,.117),(31.063,-23.154,.117),(30.967,-32.213,.117),(31.126,-44.519,.117)],'2c',6.14,1.151,22.358,4,.031,1.017)
    transit('院内步行·嘉锡楼前',[(57.394,-14.901,.163),(57.632,-17.211,.137),(57.713,-21.5,.133),(56.845,-26.603,.135),(56.281,-30.531,.137),(55.424,-36.123,.14)],'2g',.153,1.027,4.571,1,.679,1. )
    from courtwalk import SEED,CYCLES,SCALE
    transit('院内步行·化学入口',[(58.111,64.756,.164),(61.174,64.421,.168),(65.576,64.625,.168),(75.31,64.331,.168)],'2e',1.46,1.142,6.369,8,SEED/CYCLES,SCALE)

