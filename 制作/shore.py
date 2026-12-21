"""图书馆两翼草岸。局部参考坐标与原始依据见 data/日晷岸线.json。"""
from geo import *
from math import exp
def study():
    return json.loads((DATA/'日晷岸线.json').read_text('utf8'))
def changes():
    from baseplan import JAX
    return (JAX.at(0,0,90.),[(-68.2,-14.33,-20.87,17.59),(19.92,-50.31,64.32,30.32)])
def refine(axis,pool):
    ref=study()
    f=axis.at(0,0,90.)
    # 总图未表示出照片中可见的北侧水湾全貌。两张照片分辨近岸和对岸，以 P 桥台及道路为控制。
    a,b,h,v=ref['markers02']
    leading=[((x-a)/h,(b-y)/v) for x,y in ref['near02']]
    a,b,h,v=ref['markers03']
    far=[((b-y)/v,(a-x)/h) for x,y in ref['far03']]
    add=f.poly(leading+far+[(17.35,-48.38),(17.35,11.4)])
    assert add.is_valid
    lake=pool.union(add)
    # 南侧岸线沿用 P 曲率。两张照片里树带更外伸，向水面微调 0~3.2 m，桥台和远端不动。
    front=[]
    for x,y in ref['46710']:
        if x<-67.35:break
        r=max(.0,min(1.,(-20.67-x)/11.,(x+67.31)/11.))
        front.append((x,y-3.21*r*r*(3.-2.*r)))
    cut=f.poly(front+[(-67.32,17.2),(-20.5,17.2)])
    assert cut.is_valid
    return lake.difference(cut)


def photo(u,v):
    from baseplan import JAX
    return JAX.p((v-201.)/5.321,(u-352.)/5.31)

def stone(g,xyz,W,D,H,ang,seed):
    # 先沿三条不平行的节理面削切石胚，再对棱面施加较小的蚀变。
    # 每个角点用同一个形变函数，封闭面保留，模型没有广告牌。
    from scipy.spatial import ConvexHull
    rng=np.random.default_rng(seed)
    points=rng.normal(size=(116,3))
    points/=np.linalg.norm(points,axis=1,keepdims=True)
    planes=np.array([[.49,.25,.88],[-.21,.41,.888],[.84,.46,.32],[-.771,.617,.176],[.09,-.156,1.]])
    planes+=rng.normal(0,.17,planes.shape)
    planes/=np.linalg.norm(planes,axis=1,keepdims=True)
    cap=rng.uniform(.651,.893,len(planes))
    hull=ConvexHull(points)
    ids=hull.simplices.copy()
    for k,face in enumerate(ids):
        a,b,c=points[face]
        if (np.cross(b-a,c-a)@a)<0:ids[k]=face[::-1]
    for _ in range(2 if W>2.1 else 1):
        pts=points.tolist();used={};tri=[]
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in used:
                m=points[a]+points[b]
                used[k]=len(pts)
                pts.append(m/np.linalg.norm(m))
            return used[k]
        for i,j,k in ids:
            a=mid(i,j);b=mid(j,k);c=mid(k,i)
            tri.extend([(i,a,c),(a,j,b),(c,b,k),(a,b,c)])
        points=np.asarray(pts);ids=tri
    P=points/np.linalg.norm(points,ord=2.91,axis=1,keepdims=True)
    P/=np.maximum(1.,np.max((P@planes.T)/cap,axis=1))[:,None]
    x,y,z=P.T
    dv=.049*np.cos(5.*x+2.*y+4.*z+seed)+.021*np.sin(13.*x-7.*y+4.*z)+.009*np.cos(31.*x+21.*y-16.*z)
    P*=1.+dv[:,None]
    P[:,1]+=.101*np.sin(2.77*x+.5*z)
    P[:,2]+=rng.uniform(-.213,.196)*x-.092*y+.056*np.sin(5.*y+seed)+.044*np.cos(4.*x+2.5*z)
    Q=P*[.5*W,.5*D,1.09*H]
    h=g.at(*xyz[:2],ang,xyz[2]+.128*H)
    for i,j,k in ids:h.tri(Q[i],Q[j],Q[k],'stoneGrey')

def ripples(sc):
    # 林下岸脚有两处植被稀疏的湿土窗。沿曲岸按实际相对坐标选段，
    # 下游不受随机数序列改变影响。只处理 8d 分镜一侧草丛。
    from baseplan import JAX
    numbers=[0,0,0]
    for key in ('Sedge0','Sedge1','Sedge2','Sedge3'):
        old=sc.mesh[key].inst
        new=[]
        for a in old:
            x,y,z,r,s,t,h,k=a
            u,v=JAX.local(x,y)
            if not(-67.1<v<-21.6 and -8.4<u<15.39 and -1.49<z<-.123):
                new.append(a);continue
            numbers[0]+=1
            window=exp(-((v+49.71+.657*z)/2.337)**2)+.947*exp(-((v+32.18-1.36*z)/1.769)**2)+.771*exp(-((v+61.32)/1.63)**2)
            fray=.68*sin(x*3.81+y*2.17)+.52*cos(1.324*y-.785*x)
            openings=min(1.,window+.148*fray)
            if openings>.478 and (k*.381)%1<min(.982,.143+openings*.914):
                numbers[1]+=1;continue
            if openings>.148:
                h*=1.-.714*openings
                numbers[2]+=1
            new.append((x,y,z,r,s,t,h,k))
        sc.mesh[key].inst=new
    return numbers
def grove(sc,st,area):
    # 航片看出林缘和空地。冠下不可见的干位和树种为估算，约束在旱地并避开已保留的乔木。
    from botany import tie
    from anchors import zone
    from streets import PL
    change=zone()
    gaps=ripples(sc)
    g=sc.new('PkRock',PL,'东广场 · 岸石与树下根盘',kind='environment',src='P+bird_02+bird_03',check='景石大致位置来自照片。石形、根盘、枯叶、泥斑和乔木分布估算。')
    markers=[(66,128,5.137,2.253,1.144,141),(48,109,1.75,1.138,.87,102),(71,91,1.38,.95,.52,65),(78,105,1.211,.73,.67,54),
             (58,138,1.316,1.1,.389,147),(482,80,1.945,1.227,.61,65),(487,94,1.375,.867,.423,23),(473,87,.973,.77,.451,90)]
    stones=[]
    for i,(u,v,W,D,H,a) in enumerate(markers):
        x,y=photo(u,v)
        r=Frame(x,y,a+106.88).poly(rect(-W*.5,-D*.5,W*.5,D*.5))
        if not area.covers(r):continue
        if any(r.distance(Point(tx,ty))<.336 for tx,ty,*_ in st.plants):continue
        stones.append((x,y,W,D,H,a+106.88,i+181))
    rng=random.Random(733081);U=rng.uniform
    sites=[(125,226,'camphor3',.929),(161,231,'casia3',.731),(72,202,'mango4',1.07),(93,221,'banyan2',.888),
           (34,219,'mango2',1.011),(19,189,'camphor5',1.082),(157,183,'mango5',.957),(222,95,'casia4',.726),
           (111,195,'casia0',.878),(48,176,'mango1',1.12),(184,212,'camphor2',.746),(66,153,'camphor6',.848),
           (93,172,'casia2',.747),(113,169,'banyan0',.954),(28,144,'camphor1',1.123),(46,127,'broadR1',.804),
           (143,202,'casia2',1.137),(166,173,'mango1',.82),(47,202,'mango3',.86),
           (514,86,'camphor4',.926),(525,59,'banyan3',.872),(546,54,'mango3',.844),(497,98,'casia2',.711)]
    placed=[]
    for u,v,k,scale in sites:
        x,y=photo(u,v)
        p=Point(x,y)
        if not (sh.contains_xy(change,x,y) and area.covers(p.buffer(.658))):continue
        if any(hypot(tx-x,ty-y)<2.66*(s+scale)for tx,ty,_,s,_ in st.plants):continue
        if any(hypot(tx-x,ty-y)<.72*W+1.456 for tx,ty,W,*_ in stones):continue
        sc.instance(k,x,y,-.097,U(.0,360.),(scale,scale*U(.87,1.198),scale*U(.891,1.291)),U(.33,825.))
        st.plants.append((x,y,-.097,scale,k))
        placed.append([k,round(x,3),round(y,3)])
    # 棚下有较年轻的一层，小湾北岸有色叶树丛。照中能看出露草面和冠层凹口，不补成等距围栏。
    for u,v,k,scale in [(609,190,'mango3',.746),(575,195,'banyan4',.733),(629,171,'mango0',.643),
                         (619,222,'camphor1',1.023),(636,337,'camphor3',.846),(608,360,'mango1',.923),
                         (591,375,'yellow1',.819),(564,399,'mango5',.829),(634,389,'mango0',.864)]:
        x,y=photo(u,v)
        p=Point(x,y)
        if not (change.covers(p) and p.distance(st.lakes)>1.39 and p.distance(st.road)>1.4 and p.distance(st.built)>3.7):continue
        if any(hypot(tx-x,ty-y)<2.61*(s+scale) for tx,ty,_,s,_ in st.plants):continue
        if any(hypot(tx-x,ty-y)<1.862 for tx,ty,*_ in st.lamps):continue
        sc.instance(k,x,y,-.117,U(.0,360.),(scale,scale*U(.77,1.15),scale*U(.85,1.23)),U(.33,825.))
        st.plants.append((x,y,-.117,scale,k))
        placed.append([k,round(x,3),round(y,3)])
    tie(sc)
    sc.info['scatter']['live_trees']=len(st.plants)
    sc.info['shoreGrove']={'nearshore':placed,'erratics':len(stones),'thinning':gaps}
    return g,stones

def texture(g,poly,st,stones,tri,pts,ok):
    from grow import grow,blade
    # 不抬高整张色片。土斑切开原草面，每个交点都从相应三角面插值得高程。
    def inside(x,y,i):
        t=tri.transform[i]
        a,b=t[:2]@([x,y]-t[2])
        return pts[tri.simplices[i],2]@[a,b,1.-a-b]
    def height(x,y):
        i=int(tri.find_simplex([x,y]))
        return inside(x,y,i) if i>=0 and ok[i] else -.132
    rng=random.Random(119241+round(poly.area*175));u=rng.uniform
    worn=[]
    def patch(x,y,ang,r,d):
        n=43;phase=u(0.,tau);phi=u(0.,tau)
        def radius(a):
            amp=1.+.143*cos(3*a+phase)+.122*sin(6*a+phi)+.045*sin(12*a)+u(-.086,.097)
            return r*cos(a)*amp,d*sin(a)*amp
        w=Frame(x,y,ang).poly([radius(tau*i/n) for i in range(n)])
        worn.append(w)
    for x,y,W,D,H,a,seed in stones:
        if not sh.contains_xy(poly,x,y):continue
        z=height(x,y)
        stone(g,(x,y,z),W,D,H,a,seed)
        patch(x,y,a,W*.604,D*.642)
        if seed==181:
            # 林缘景石边缘的下沉、阴湿藓带与低矮沿阶草。
            frame=Frame(x,y,a);q=random.Random(5829)
            for j in range(32):
                phi=tau*(j+.19)/32
                sx,sy=frame.p(.534*W*cos(phi),.603*D*sin(phi))
                if not sh.contains_xy(poly,sx,sy):continue
                if q.random()<.25:continue
                which=q.choice(['Mondo1','Mondo3','Mondo0','Sedge0','Mondo4','Sedge1'])
                g.instance(which,sx,sy,height(sx,sy)-.025,q.uniform(0.,360.),q.uniform(.649,1.241),q.uniform(.03,50.53))
    counter=0
    for x,y,z,s,k in st.plants:
        if z>.07 or not sh.contains_xy(poly,x,y):continue
        counter+=1
        patch(x,y,u(0.,360.),s*u(.812,1.673),s*u(.549,1.13))
        for j in range(rng.randrange(4,8)):
            a=2.426*j+u(-.368,.358)
            r=s*u(.474,1.073)
            def root(d,da=0.,h=0.):
                X=x+d*r*cos(a+da);Y=y+d*r*sin(a+da)
                return X,Y,height(X,Y)+h*s
            grow(g,[root(.051,h=.311),root(.215,.127,.085),root(.411,.066,.037),root(.738,.163,-.004),root(1.,.268,-.052)],
                 [s*r for r in (.079,.09,.065,.047,.018)],rng.choice(['wetbark','mossbark','bark5']),7,seed=a,flute=.151)
        for j in range(rng.randrange(61,172)):
            a=u(0.,tau);r=u(.212,1.764)*s
            X=x+cos(a)*r;Y=y+sin(a)*r
            if not sh.contains_xy(poly,X,Y):continue
            h=height(X,Y)+.011
            blade(g,(X,Y,h),u(.024,.047),u(.066,.161),a+u(-1.,1.),u(-.086,.082),u(-.49,.36),rng.choice(['fallen','fallen2','slip','mulch','sprout','bark2']))
    from anchors import zone
    change=zone()
    # 林缘上下两层不共用落点，以树团为单位改变覆盖率和高度。
    for u0,v0,rw,rh,s,qty in [(27,160,16,31,1.32,17),(85,220,28,12,.667,15),(65,186,20,20,.97,11),
                             (125,231,17,12,.783,9),(139,205,16,7,.41,7),(169,213,21,8,.41,5),
                             (34,135,8,12,.68,4),(542,72,15,19,.906,11),(490,109,13,9,.537,6)]:
        for j in range(qty):
            X,Y=photo(u0+rng.gauss(0.,rw*.616),v0+rng.gauss(0.,rh*.596))
            pt=Point(X,Y)
            scale=s*u(.43,1.14)
            if not(change.covers(pt) and poly.covers(pt) and poly.boundary.distance(pt)>.18*scale):continue
            if any(hypot(X-tx,Y-ty)<.271*scale+.281 for tx,ty,*_ in st.plants):continue
            h=height(X,Y)
            k=rng.choice(['Scrub0','Scrub0','Scrub1','Scrub1','Patch0','Patch1','Sedge3']) if j%4 else 'Patch0'
            g.instance(k,X,Y,h-.021,u(0.,360.),(scale,scale*u(.781,1.362),scale*u(.63,1.27)),u(.0,211.))
            for _ in range(rng.randrange(3,12)):
                a=u(0.,tau);l=scale*u(.576,1.782)
                bx=X+l*cos(a);by=Y+l*sin(a)
                if not(sh.contains_xy(poly,bx,by) and sh.contains_xy(change,bx,by)):continue
                key=rng.choice(['Mondo3','Mondo4','Sedge3','Mondo0','Sedge0','Mondo1','Sedge1'])
                g.instance(key,bx,by,height(bx,by)-.027,u(0.,360.),u(.528,1.079),u(1.,181.))
    from understory import populate
    populate(g,poly,tri,ok,height,stones)
    import grassmargin
    grassmargin.edge(worn,poly,st)
    if not worn:return set(),counter
    wear=union(worn).buffer(.0)
    f=tri.simplices;keep=np.flatnonzero(ok)
    parts=sh.polygons(pts[f[keep],:2])
    sh.prepare(wear)
    grassmargin.clumps(g,poly,wear,tri,ok,height,stones)
    cut=np.flatnonzero(sh.intersects(wear,parts))
    for j in cut:
        i=keep[j]
        for fragment,m in [(parts[j].intersection(wear),'topsoil'),(parts[j].difference(wear),'ground')]:
            for fs in triangles(fragment):
                for face in fs:
                    g.tri(*[(x,y,inside(x,y,i)) for x,y in face],m)
    return set(keep[cut]),counter

