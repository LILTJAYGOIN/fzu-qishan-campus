"""湖岸及真实高程山脊。方格局部重建与远山同用 Terrarium 数据。"""
from streets import *
from scipy.ndimage import map_coordinates,gaussian_filter
from shapely.ops import nearest_points
@lru_cache(None)
def data():
    d=np.load(DATA/'terrain.npz')
    return gaussian_filter(d['map'],.58),d['origin'],float(d['res'])
def dem(x,y):
    a,o,r=data()
    return map_coordinates(a,[o[1]-np.asarray(y)/r,o[0]+np.asarray(x)/r],order=1,mode='nearest')-7.6
def blend(a,b,x):
    r=np.clip((x-a)/(b-a),0.,1.)
    return r*r*(3-2*r)
# 长湾山靠湖一侧按 P 与校图削坡，不使草坡穿透校道。采样间距只体现插值精度。
hillring=ring([(291.,1049.),(327.,1039.),(362.,1011.),(394.,984.),(411.,964.),(491.,955.),(558.,938.),(614.,934.),(673.,948.),(706.,973.),(738.,1002.),(697.,1013.),(709.,1062.),(655.,1103.),(577.,1186.),(548.,1231.),(624.,1256.),(557.,1307.),(499.,1372.),(451.,1371.),(374.,1304.),(346.,1257.),(313.,1233.),(276.,1203.),(250.,1147.),(262.,1076.)])
def hillz(x,y):
    a=sh.points(x,y)
    edge=sh.distance(a,hillring.boundary)
    taper=blend(0,47,edge)*sh.contains(hillring,a)
    return (np.clip(dem(x,y)-.41,0,59)+.48*np.sin(x*.094+y*.035)+.45)*taper-.188
def farz(x,y):
    d=np.sqrt(np.array(x)**2+np.array(y)**2)
    h=dem(x,y)
    return np.maximum(.0,h-1.21)*blend(1030,1690,d)-.65
def grid(g,P,m,closed=False):
    for j in range(len(P)-1):
        A=P[j];B=P[j+1]
        for i in range(0 if closed else 1,len(A)):
            if m=='forest' and max(A[i-1][2],A[i][2],B[i-1][2],B[i][2])<-.171:continue
            g.mesh.face(A[i-1],A[i],B[i],B[i-1],m)
def mountains(sc,st):
    g=sc.new('Mt01',FAR,'长湾山 · 山肩、山脊与山脚',kind='environment',src='P+B1+DEM+L4',check='34.3 m 采样后在岸线内插削坡，非微地形实测。未复原远离指定范围的南坡小设施。')
    xs,ys=np.meshgrid(np.arange(-300,467,6.),np.arange(-820,-147,6.))
    zs=hillz(xs,ys)
    grid(g,np.dstack([xs,ys,zs]),'forest')
    sc.info['ridge_m']=round(float(zs.max()),2)
    g=sc.new('Mt02',FAR,'福州盆地及旗山方向远山',kind='environment',src='DEM+L4+hg05',nocast=True,check='周边地形仅作远景，使用中分辨率高程。校内不以此数据定尺。')
    t=np.linspace(0,tau,1988,endpoint=False)
    r=np.geomspace(845.,17450.,218)
    x=np.cos(t)[None,:]*r[:,None];y=-np.sin(t)[None,:]*r[:,None]
    z=farz(x,y)
    # 低分辨率 DEM 保留峰、谷、坡向，插值表面叠加林冠高度起伏
    rng=np.random.default_rng(42562)
    from scipy.ndimage import map_coordinates,gaussian_filter
    n0=rng.normal(size=(513,513))
    z0=z.copy()
    for sca,amp in [(346,12.31),(115,7.79),(57,3.94),(28,2.936)]:
        z+=blend(26.,179.,z0)*amp*map_coordinates(n0,[y/sca,x/sca],order=3,mode='wrap')
    z+=blend(53.,278.,z0)*np.clip(rng.normal(0.,2.69,x.shape),-5.22,6.21)
    grid(g,np.dstack([x,y,z]),'mount',True)
    sc.note('长湾山高差约',sc.info['ridge_m'],'m')
def coast(sc,st):
    # 低草斜坡、裸土与护脚从同一条闭合岸线放样
    g=sc.new('Land',PL,'教学区地表与湖岸',kind='environment',src='P+B1+M',check='场地标高采用相对值，桥顶、岸边和看台的竖向尺寸为图像估计。')
    rng=random.Random(191)
    area=Point(0,0).buffer(1123,quad_segs=92)
    lake=st.lakes
    baseground=clipped(area,lake)
    if 'courtwell'in sc.info:baseground=clipped(baseground,sh.from_wkt(sc.info['courtwell']))
    g.polygon(baseground,-.132,'ground')
    from bank import beach
    beach(g,sc,st)
    g=sc.new('Lakes',PL,'益清、思勤、奋楫、致知等水面',kind='environment',src='P+B1+BR+F4',nocast=True,check='同一水位 -1.25 m 用于实时反射，雨后波纹为程序动画。湾岸和岛的轮廓为拟合。')
    g.polygon(lake,WZ,'water')
    sc.info['water_m2']={k:round(p.area,2)for k,p in waters().items()}
    sc.info['water_z']=WZ
    g=sc.new('Br01',PL,'致知湖过湖机动车桥与道侧栏杆',kind='environment',src='P+B1+M')
    # 桥跨与岸边相接。桥梁有实体侧墙与底板
    for k in ['hill']:
        s=graph()[k]
        for l in lineparts(s.L.intersection(lake.buffer(3.27))):
            if l.length<8:continue
            w=s.width*.5+s.foot
            g.prism(l.buffer(w-.06,cap_style='flat'),-.92,-.197,'retaining','plinth',True)
            for side in (-1,1):
                edge=sh.segmentize(l.offset_curve((w-.16)*side),2.66)
                handrail(g,[(x,y,WALK) for x,y in edge.coords],1.13,2.,'ivory')
            for x,y,a in sample(l,13.52,5.,3.):
                t=g.at(x,y,a)
                for d in (-1,1):t.tube(0,(w-1.64)*d,-2.2,-.77,.73,'plinth')
    g=sc.new('Br02',PL,'行政楼小径与木拱桥',kind='environment',src='L1+L4+B1+P',check='航片有一座弧形步桥。桥孔、栏杆及南北桥头按照片比例推定。')
    l=graph()['ice'].L
    h=lambda d:.133+max(0,1.-((d-65.4)/13.24)**2)*1.93
    A=None
    for d in np.linspace(0,l.length,126):
        x,y,a=next(sample(l,1,min(l.length-.001,d)))
        t=g.at(x,y,a)
        v=h(d);w=2.25 if 48.<d<82 else 2.16
        m='deck' if 52<d<80 else 'wood'
        B=[(*t.p(0,j*w),z+v) for j in [-1,1] for z in [-.32,0]]
        if A:
            for i,j,mat in [(1,3,m),(0,1,'bark3'),(2,0,'bark2'),(3,2,'bark3')]:g.quad(A[i],B[i],B[j],A[j],mat)
            for k in [1,3]:
                x1,y1,z1=A[k];x2,y2,z2=B[k]
                for dz in [.2,1.12]:g.beam((x1,y1,z1+dz),(x2,y2,z2+dz),.114,.134,'wood',False)
                g.beam((x1,y1,z1+.18),(x2,y2,z2+1.1),.072,.089,'wood')
                g.beam((x2,y2,z2+.18),(x1,y1,z1+1.1),.072,.089,'wood')
                g.block(x1,y1,z1,.126,.126,1.2,'wood')
        A=B
    for d in [1,6,11,16,21,26,32,38,44,49,52.18,78.65,83,89,95,101,107,113,119]:
        if d>=l.length:continue
        x,y,a=next(sample(l,1,d))
        t=g.at(x,y,a)
        for j in [-1,1]:t.tube(0,j*1.89,-2.34,h(d)-.21,.23,'mooring')
    for j in [-1,1]:
        arcpts=[]
        for d in np.linspace(51.74,79.17,27):
            x,y,a=next(sample(l,1,d))
            t=g.at(x,y,a)
            arcpts.append(t.p(0,2.1*j,h(d)-.51))
        g.strip(arcpts,.34,.49,'bark3')
    # 南馆角至湖中小径的步桥
    q=lin([(471.19,839.2),(487.4,861.5),(495.3,873.55)])
    g.prism(q.buffer(1.97,cap_style='flat'),-.29,.103,'plinth','pavement',True)
    for j in [-1,1]:
        handrail(g,[(*p,.106)for p in q.offset_curve(1.79*j).coords],1.,1.94,'pale')
    for x,y,a in sample(q,6.89,.63,.41):
        g.at(x,y,a).box(-.41,-1.71,-2.34,.41,1.72,-.23,'retaining')
    st.custom.append(q.buffer(2.41))
    report=[]
    for pair in [(20.6,46.,-10.35),(20.6,46.,11.192)]:
        a,b,y=pair;q=LineString([JAX.p(a,y),JAX.p(b,y)])
        report.append(round(q.intersection(lake).length,3))
    sc.info['fangjing_free_m']=report
    sc.note('湖面',round(lake.area),'m²，双桥孔下水面',report)

