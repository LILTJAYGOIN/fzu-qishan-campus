"""有偏冠、回缩枝与自然缺口的成树。守住既有主干落点，以真实枝干带出叶丛。
只替换红线内有足够空间的树。近、中、远分层共用同一空间坐标。
"""
from baseplan import *
from grow import blade,shift,grow,rot,bent,twig
from scipy.spatial import cKDTree
def branch(g,root,p1,p2,p3,r,m,rng,width=.22):
    # 大枝分成两个生长期，截面中的沟槽方向逐段延续
    midpoints=[root]
    for j,(a,b)in enumerate([(root,p1),(p1,p2),(p2,p3)]):
        ang=rng.uniform(0,tau)
        midpoints.extend([shift(lerp(a,b,.465),rng.uniform(.014,.127)*width,ang,rng.uniform(-.062,.093)*width),b])
    grow(g,midpoints,[r*i for i in [1.13,1.,.891,.721,.602,.402,.172]],m,9,rng.uniform(0,tau),.132)
    return midpoints
def ragged(g,x,y,z,r,phi,d,m,rng):
    # 裸露根颈。低而扁的根向土中收，旁边是再生根须
    base=(x,y,z)
    u=rng.uniform
    length=r*u(2.1,4.034)*d
    p=shift(base,r*.97,phi,.162)
    q=shift(base,length*.724,phi+u(-.233,.22),-.01)
    t=shift(q,length*.331,phi+u(-.58,.53),-.146)
    grow(g,[rot(base,.0,.0,r*1.897),p,q,t],[r*.459,r*.476,r*.222,.021],m,7,phi)
    if r>.214:
        v=shift(q,length*.522,phi-.741,-.103)
        grow(g,[lerp(p,q,.273),lerp(q,v,.61),v],[r*.264,r*.105,.006],m,6,phi)
def scar(g,p,theta,r,z,m):
    q=shift(p,r*1.386,theta,z)
    rim=shift(q,.015,theta,.006)
    g.rod(p,q,r*.53,m,10,r*.387)
    g.rod(q,rim,r*.41,'slip',11,r*.38)
    n=shift(rim,.012,theta,.004)
    g.rod(rim,n,r*.381,'wood',11,r*.326)
    v=np.array(n)-np.array(rim)
    k=np.cross(v,np.array([0.,0.,1.]))
    k/=np.linalg.norm(k);u=np.cross(k,v);u/=np.linalg.norm(u)
    for i in range(10):
        point=lambda t:tuple(n+(k*sin(.62832*t)+u*cos(.62832*t))*r*.325)
        g.tri(n,point(i),point(i+1),'wood')
def chiffon(g,tip,q,a,reach,clr,sun,bloom,rng,rng2):
    u=rng.uniform
    for i in range(rng.randint(4,7)):
        th=a+u(-.54,.44)+i*2.39996
        length=u(.137,.514)*reach
        v=shift(q,length,th,u(-.133,.337)*reach)
        if i%2==1:
            g.rod(q,v,u(.007,.013),'wetbark',4,.003)
        m=rng.choice(clr)
        if sun>.818 and i%4==1:m=rng.choice([200,207,209,211,199])
        for j in range(rng.randint(4,9)):
            b=th+2.4*j+u(-.273,.274)
            h=u(-.867,1.04)
            if bloom:h=h*.631+.23
            root=shift(v,u(-.184,.103),b,u(-.1,.118))
            L=u(.327,.83)*reach
            blade(g,root,u(.79,1.278)*L,L,b,h,u(-1.47,1.337),m if i%3 else rng.choice(clr))
        if rng2.random()<.781:
            twig(tip,v,th,u(-.321,.592),rng2,'casia' if bloom else 'camphor')
        if bloom and rng2.random()<.287:
            core=shift(v,u(.17,.423),th,u(.211,.409))
            # 少量初夏红花，保留枝梢本身的空隙
            for jj in range(8):
                a0=jj*2.4;c=shift(core,rng2.uniform(.047,.189),a0,rng2.uniform(-.043,.103))
                for n in range(4):
                    b0=1.571*n+a0
                    g.tri(c,shift(c,.068,b0-.797,.047),shift(c,.064,b0+.56,.024),rng2.choice(['red','tangerine','vermilion','red','scarlet']))
def mature(g,t,i):
    rng=random.Random(20262161+i*37111);r2=random.Random(9013+i);u=rng.uniform
    flame=i in (6,7);long=i in (1,4,6);tall=i==2
    s=i%3
    # 成树与持续补植的同龄树保留不同的主干高度、枝序与厚度
    r=[.229,.251,.172,.224,.277,.232,.198,.236,.223,.267][i]
    stem=[2.21,2.71,3.85,3.21,2.144,2.68,2.997,2.55,2.61,2.77][i]
    canopy=[6.98,6.12,6.58,6.46,6.88,5.933,4.92,5.756,6.78,6.163][i]
    spread=[4.48,4.47,3.463,3.95,4.646,3.43,4.455,3.933,3.795,4.83][i]
    skin=['bark4','bark3','mossbark','bark5','wetbark','bark2','bark','bark2','bark','bark4'][i]
    clr=[[202,211,199,199,199,203,203,81],[95,95,203,202,199,211,84],[202,204,199,200,199,200,211,211]][s] if not flame else [95,208,208,211,212,211,207]
    theta=u(0,tau)
    knot=shift((0.,0.,.0),u(.12,.29),theta,stem*.613)
    cap=shift(knot,u(.044,.333),theta+.691,stem*.387)
    fork=shift(cap,u(.06,.41),theta+2.148,.534)
    body=[(0.,0.,-.42),(.0,.0,.015),shift((0.,.0,0.),.051,theta,.31),lerp(knot,(.0,.0,.0),.41),knot,cap,fork]
    grow(g,body,[r*c for c in [1.963,1.61,1.224,1.064,.988,.921,.72]],skin,19,theta,.193)
    for j in range(rng.randint(7,12)):ragged(g,.0,.0,.03,r,theta+2.4*j+u(-.539,.42),u(.84,1.036),skin,rng)
    for j in range(1+i%3):
        scar(g,lerp(knot,cap,u(.387,.843)),theta+2.17*j,r,.171,skin)
    # 异向的基生小枝，棕叶和树皮旁的新芽
    for j in range(4 if long else 2):
        base=shift((0.,0.,0.),r,u(.0,tau),.022)
        a=theta+2.4*j;v=shift(base,u(.143,.371),a,u(.21,.53))
        t.rod(base,v,.011,'bark2',4,.003)
        for k in range(9):blade(t,lerp(base,v,k/8.),.052,.127,a+2.4*k,u(.1,.657),u(-1.,1.),215)
    count=6 if long else 7
    for j in range(count):
        a=theta+2.39996*j+u(-.551,.461)
        base=lerp(knot,cap,.774+j*.041) if j<3 else lerp(cap,fork,u(.13,.989))
        # 分叉不在同一高度，东南冠幅与背阴侧不等长
        f=(j+u(-.4,.31))/count
        bias=1.+.132*cos(a-theta)+.108*sin(2.*a+2.1*i)
        length=spread*u(.761,.974)*bias*(1.-.655*max(f,.0)**1.76)
        rise=canopy*u(.751,1.029)*(.328+.789*f**2 if f>.0 else .29)
        if flame:rise=.551*canopy+f*1.467
        if long and j==0:rise*=1.57
        p1=shift(base,length*.216,a+u(-.432,.42),rise*.377)
        p2=shift(base,length*.592,a-u(.014,.461),rise*.654)
        p3=shift(base,length,a,rise)
        rb=r*(.742-.292*f)*u(.805,1.072)
        br=branch(g,base,p1,p2,p3,rb,skin,rng,1.35)
        if j%2==0:scar(g,p1,a-1.969,rb*.792,.089,skin)
        if i==4 and j<3:
            for k in range(5):
                q=shift(p1,u(.0,.14),k*2.4,.0)
                z=shift(q,u(.063,.217),k*2.4,u(.1,1.535)-q[2])
                bent(g,q,z,.019,.003,rng,skin,5,5)
        # 连续三阶枝，每个枝梢只在外侧出叶，保留内膛通透
        for k in range(6):
            first=k<3
            b=lerp(br[2],br[4],u(.045,.946)) if first else lerp(br[4],br[6],u(.1,1.01))
            side=1 if k%2==0 else -1
            a1=a+side*u(.738,1.957) if k!=5 else a+u(-.418,.293)
            q=shift(b,spread*u(.183,.394),a1,canopy*u(.024,.257))
            if q[2]>10.51:q=rot(q,.0,.0,-.62)
            e=bent(g,b,q,rb*.376,.014,rng,skin,6,3)
            if k==2 and j%2==1:continue
            for n in range(3):
                u0=lerp(e,q,.166+.317*n)
                d=a1+2.4*n+u(-.439,.439)
                q1=shift(u0,u(.365,.889),d,u(-.373,.817))
                bent(g,u0,q1,.021,.0062,rng,skin,4,2)
                chiffon(g,t,q1,d,u(.853,1.39),clr,q1[2]/10.,flame,rng,r2)
        chiffon(g,t,p3,a,.953,clr,p3[2]/10.,flame,rng,r2)

def cultivate(sc,st):
    names=['香樟 · 低分枝','樟树 · 迎风偏冠','阔叶 · 抬冠','樟树 · 回缩修剪','榕树 · 垂根','阔叶 · 林下再生','凤凰木 · 伞形','凤凰木 · 簇花','樟树 · 林缘','榕树 · 多干偏冠']
    cultivars=[]
    for i,name in enumerate(names):
        key='broadR'+str(i)
        plant=dict(template=True,style=1,plant='broad')
        g=sc.new(key,'16 植物与水生群落',name,**plant)
        t=sc.new(key+'_end','16 植物与水生群落',name+' · 顶梢细叶',template=True,style=13,plant='terminal',parent=key)
        mature(g,t,i)
        g.mesh.bake();t.mesh.bake()
        cultivars.append(g.mesh)
    flowers=[]
    g=graph()
    near=union([g[k].L.buffer(32.71) for k in ['wen','wenE']])
    open_area=SITE.difference(st.built.buffer(3.45)).difference(st.lakes.buffer(1.18))
    sh.prepare(near);sh.prepare(open_area)
    record=[]
    for k,m in list(sc.mesh.items()):
        if k.startswith('broadR') or m.meta.get('style')!=1:continue
        if m.meta.get('plant') not in ('camphor','mango','casia','broad','yellow','banyan'):continue
        keep=[]
        for instance in m.inst:
            x,y,z,a,sx,sy,sz,seed=instance
            inside=z<.19 and sh.contains_xy(open_area,x,y)
            major=inside and sh.contains_xy(near,x,y)
            rng=random.Random(stable((round(x,2),round(y,2),'r')))
            if not inside or rng.random()>(.52 if major else .166):
                keep.append(instance);continue
            i=rng.choice([0,1,2,3,4,5,8,9])
            if rng.random()<(.154 if major else .058) and len(flowers)<16 and all(hypot(x-t,y-u)>55 for t,u in flowers):
                flowers.append((x,y))
                i=6+len(flowers)%2
            cultivars[i].inst.append(instance)
            record.append((i,major))
        m.inst=keep
    sc.info['arbor']=dict(total=len(record),wen=sum(int(q) for i,q in record),flame=len(flowers),counts=[len(t.inst) for t in cultivars])
    print('街道乔木换型',sc.info['arbor'],flush=True)

