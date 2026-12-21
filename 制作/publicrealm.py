"""圈内街道细部。学校教学区的铺砖、缘石、涂白、落叶和路口过渡。
道路平面保持原登记尺寸。小构件的具体数量、材料、使用痕迹按地段估计。
"""
from streets import *
from grow import blade,grow,shift
from building_detail import rim
from shapely.prepared import prep
from scipy.spatial import cKDTree
def landings(g,st):
    # 缘石坡道和两端的点状提示带
    for x,y,a,r,half,fw in st.passages:
        p=g.at(x,y,a)
        p.box(-2.376,-r+.241,ROAD-.054,2.376,r-.241,ROAD+.026,'curb',cap='paver')
        for j in np.arange(-r+.497,r-.286,.619):
            p.flat(-2.349,j,2.335,j+.019,ROAD+.031,'stoneGrey')
        for d in [1,-1]:
            s=p.at(0,d*half,0 if d==1 else 180)
            for i in [-1,0,1]:
                lo,hi=[(-2.624,-1.704),(-1.704,1.704),(1.704,2.624)][i+1]
                for j in range(7):
                    a0,a1=j/7,(j+1)/7
                    def corner(xx,a):
                        v=.042 if abs(xx)<1.91 else .0
                        z=ROAD+.016+(.106*a if abs(xx)<1.91 else .106)
                        return (xx,-v+(2.+v)*a,z)
                    t0,t1,t2,t3=corner(lo,a0),corner(hi,a0),corner(hi,a1),corner(lo,a1)
                    s.tri(t0,t1,t2,'paver');s.tri(t0,t2,t3,'paver')
                    s.beam(t0,t1,.012,.013,'slate')
                s.quad((lo,-.047,ROAD-.06),(hi,-.047,ROAD-.06),corner(hi,0.),corner(lo,0.),'plinth')
            s.flat(-1.936,2.012,1.936,2.434,WALK+.021,'buffgrey')
            for xx in np.arange(-1.861,1.92,.069):
                for h in [2.081,2.152,2.223,2.294,2.365]:s.tube(xx,h,WALK+.02,WALK+.029,.014,'sandstone',5,.012,True)
            for h in [2.01,2.426]:s.flat(-1.972,h-.006,1.962,h+.009,WALK+.025,'slate')
            p.flat(-2.313,(r-.447)*d,2.315,(r-.266)*d,ROAD+.042,'curb')
        for e in np.arange(-1.87,1.881,.531):p.flat(e,-r+.43,e+.012,r-.44,ROAD+.034,'slate')
def foundation(sc,st):
    # 有拧紧螺栓、底座和维护小门的路灯，灯杆位置在横道时向后错让。
    g=sc.new('LampBase',ST,'路灯底座和线盒',template=True,style=14)
    g.block(.0,.0,-.011,.525,.541,.063,'concrete')
    g.block(.0,.0,.05,.382,.39,.089,'metal')
    for xx in (-.19,.19):
        for yy in (-.19,.19):
            g.tube(xx,yy,.067,.097,.052,'iron',8)
            g.tube(xx,yy,.075,.177,.032,'coping',6)
            g.tube(xx,yy,.146,.184,.018,'black',6)
    g.box(-.078,-.128,.736,.076,-.077,1.033,'metal')
    g.panel(-.057,.056,-.13,.784,.91,'whiteframe')
    g.panel(-.046,.045,-.133,.803,.821,'navyblue')
    for z in [.686,1.145,2.33]:g.tube(.0,.0,z,z+.026,.114,'alloy',10,cap=False)
    for p in sc.mesh['Lantern'].inst:
        x,y,z,a,u,v,w,r=p
        if SITE.covers(Point(x,y)):sc.instance('LampBase',x,y,z,a,(u,v,w),r)
    g=sc.new('DrainCap',ST,'路缘侧向泄水口',template=True)
    g.box(-.468,.0,ROAD+.003,.467,.279,WALK+.018,'concrete')
    g.panel(-.371,.371,-.006,ROAD+.025,WALK-.008,'jet')
    for xx in np.arange(-.375,.391,.091):g.box(xx,-.009,ROAD+.023,xx+.024,.01,WALK-.01,'steel')
    g.flat(-.431,.062,.437,.242,WALK+.022,'iron')
    for xx in np.arange(-.394,.41,.061):g.flat(xx,.078,xx+.031,.217,WALK+.026,'jet')
def kerbs(sc,st):
    g=sc.new('Rd06',ST,'分段路缘、排水和引导砖',kind='environment',src='avenB03+avenD01+ds05',check='文源路和西弧参考校园同类人行道。铺砖色泽、收缝间距与横道缓坡按室外比例估计。')
    rng=random.Random(129461);u=rng.uniform
    sh.prepare(SITE);sh.prepare(st.carriage);sh.prepare(st.walks)
    outside=[Frame(x,y,a).poly(rect(-2.938,-w-2.65,2.938,w+2.65)) for x,y,a,r,w,h in st.passages]
    outside=union(outside)
    sh.prepare(outside)
    for key in ('wen','wenE','west','qJ','north','east','inner','north2'):
        road=graph()[key];main=key in ('wen','wenE');half=road.width*.5
        pitch=1.343 if main else 1.131
        for d in (-1,1):
            for i,(x,y,a) in enumerate(sample(road.L,pitch,1.471+d*.56,.784)):
                x,y=Frame(x,y,a).p(.0,d*half)
                if not sh.contains_xy(SITE,x,y) or sh.contains_xy(outside,x,y):continue
                s=g.at(x,y,a if d>0 else a+180)
                if not (sh.contains_xy(st.walks,*s.p(.651,.047))and sh.contains_xy(st.walks,*s.p(-.647,.046))and sh.contains_xy(st.carriage,*s.p(.0,-.154))):continue
                if key=='inner':
                    from arcfront import bend
                    s=g.at(*bend(x,y,a if d>0 else a+180))
                slab=rng.choices(['curb','plinth','pavement','concrete','stoneGrey'],[10,1,4,3,1])[0]
                e=pitch*.5-.011;h=WALK+u(.018,.03)
                if i%19==7:
                    s.instance('DrainCap')
                else:
                    s.box(-e,-.043,ROAD+.002,e,.215,h-.017,slab,(0,1,3))
                    s.quad((-e,-.044,h-.019),(e,-.044,h-.019),(e,-.018,h),(-e,-.018,h),slab)
                    s.flat(-e,-.019,e,.221,h,slab)
                    if main:s.flat(-e-.023,-.033,-e-.004,.249,WALK+.014,'stoneGrey')
                if i%11 in (4,5,6) and rng.random()<.567:
                    s.flat(-e,-.172,e,-.057,ROAD+.004,'road2')
                if not main or not sh.contains_xy(st.walks,*s.p(.0,2.827)):continue
                # 铺砖分隔带与外沿薄缘石
                outer=road.foot
                if sh.contains_xy(st.walks,*s.p(.0,outer-.071)):
                    s.block(.0,outer-.047,WALK-.18,pitch-.026,.156,.191,'curb',cap='pavement')
                s.flat(-e-.01,2.529,e+.01,2.842,WALK+.018,'buffgrey'if i%3 else 'sandstone')
                for v in [2.551,2.61,2.669,2.728,2.784]:
                    s.flat(-e,v,e,v+.026,WALK+.022,'step')
                s.flat(-e,2.842,-e+.024,outer-.111,WALK+.01,'slate')
                if i%24==1:
                    s.flat(-e,2.872,e,3.463,WALK+.013,'iron')
                    for v in [-.337,.339]:
                        s.flat(v-.301,2.911,v+.299,3.444,WALK+.017,'concrete')
                        for t in [.0,.281]:s.tube(v-.141+t,3.18,WALK+.014,WALK+.025,.027,'jet',7)
def furnishings(sc,st):
    g=sc.new('Rd05',ST,'文源路横道人行口与防滑面',kind='environment',src='P+avenD01+ds05',check='恢复横道穿过分隔带的联系。开口大小、砖材按通行关系拟合，具体位置未证实。')
    landings(g,st)
    foundation(sc,st)
    kerbs(sc,st)
    sc.info['median_access']=st.passages


ROOT="16 植物与水生群落"
def mulch(s,r,material,z,seed):
    rng=random.Random(seed);u=rng.uniform
    # 沿根系露出的松土，避开圆模板的整圈轮廓。
    h=u(0,6.28)
    q=None
    for i in range(23):
        a=i*tau/22+h
        rr=r*(.866+.076*sin(a*3+.36)+.053*sin(a*7+2.3)+u(-.091,.07))
        p=(rr*cos(a),rr*u(.673,1.083)*sin(a),z+u(.001,.018))
        if i==0:first=p
        if i==22:p=first
        if q:s.tri((0.,.0,z+.081),q,p,material if rng.random()>.17 else 'topsoil')
        q=p
def spires(sc):
    rng=random.Random(97831);u=rng.uniform
    for j in range(5):
        s=sc.new('Mondo'+str(j),ROOT,['短叶沿阶草','肾蕨与杂生草','阔叶麦冬','草籽长穗','斑叶地被'][j],template=True,style=14,plant='herbs')
        for k in range(5 if j!=4 else 8):
            p=(u(-.31,.31),u(-.218,.217),-.032)
            for i in range(rng.randint(8,15)if j!=4 else 5):
                a=u(.0,tau)
                h=u(.085,.351)if j!=3 else u(.16,.691)
                span=u(.058,.299)
                mat=rng.choice(['pine2','leafgreen','leafgreen','boxwood','pine','pine2','butter']if j<4 else ['limegrass','grassdark','leafgreen','natural','boxwood','yellowgreen'])
                if mat in ('butter','limegrass','yellowgreen'):mat='tea'
                base=shift(p,u(.0,.047),a,.0)
                if j in (2,4):
                    blade(s,base,span*.69,.75*h+.12,a,u(.16,1.56),u(-1.,1.25),rng.choice([231,234,232,232,211]))
                    continue
                tip=shift(base,span,a,h)
                lower=shift(base,span*.16,a-.13,h*.572)
                upper=shift(base,.581*span,a,h*u(.83,1.33))
                w=u(.003,.009) if j!=1 else u(.014,.026)
                s.quad(shift(base,w,a-1.571,.0),shift(base,w,a+1.571,.0),shift(lower,w,a+1.571,.0),shift(lower,w,a-1.571,.0),mat)
                s.quad(shift(lower,w,a-1.571,.0),shift(lower,w,a+1.571,.0),shift(upper,w*.54,a+1.571,.0),shift(upper,w*.54,a-1.571,.0),mat)
                s.tri(shift(upper,w*.54,a-1.571,.0),shift(upper,w*.54,a+1.571,.0),tip,mat)
                if j==3 and h>.5:
                    s.rod(tip,shift(tip,.073,a,.098),.0096,'sprout',4,.002)
                if j==1 and i%2:
                    for k2 in range(6):
                        u0=.132+k2*.126
                        pt=lerp(lower,upper,u0) if u0<.77 else lerp(upper,tip,(u0-.77)*4.)
                        for d in (1,-1):
                            end=shift(pt,(.052-.031*u0),a+d*.991,.012)
                            s.tri(pt,end,shift(pt,.027,a,.026),mat)
    for i in range(5):
        t=sc.new('Chip'+str(i),ROOT,'土粒、细枝和落叶 '+str(i+1),template=True,style=15,plant='litter')
        for n in range(39+i*6):
            x=u(-.74,.74);y=u(-.686,.68)
            p=(x,y,.006);a=u(.0,tau);r=u(.015,.062)
            if n%5==0:
                t.tube(x,y,-.01,u(.014,.049),r,rng.choice(['pebble','slip','mulch','slate','bark3']),5,r*u(.374,.78))
            elif n%7==0:
                t.rod(p,shift(p,r*3.6,a,u(.009,.031)),u(.003,.008),'bark2',4,.002)
            else:
                q=shift(p,r*1.38,a,u(.004,.016))
                t.tri(shift(p,r*.411,a-1.7,.004),shift(p,r*.41,a+1.46,.006),q,rng.choice(['fallen','mossbark','slip','fallen2','sprout','bark4','soil']))
    for variant in range(3):
        t=sc.new('Ixora'+str(variant),ROOT,['龙船花状小花灌木','白色花丛','玫红小花'][variant],template=True,style=14,plant='herbs')
        for i in range(19):
            a=u(.0,tau);d=u(.015,.54);p=(u(-.231,.231),u(-.232,.232),-.028)
            q=shift(p,d,a,u(.373,.687)-d*.28)
            t.rod(p,q,.009,'bark',4,.004)
            for n in range(7):
                b=a+2.42*n
                blade(t,lerp(p,q,.4+n*.099),u(.146,.276),u(.153,.258),b,u(-.441,.731),u(-.522,1.11),rng.choice([95,93,203,203,202,199,200]))
            if rng.random()<.41:continue
            for j in range(rng.randint(11,27)):
                r=u(.004,.091);b=j*2.4
                v=shift(q,r,b,.08-.581*r)
                col=rng.choice([['tangerine','red','vermilion','scarlet'],['linen','white','cream'],['flower','flower2','blossom','flower2']][variant])
                for k in range(4):
                    ang=b+pi*.5*k
                    t.tri(v,shift(v,.021,ang-.679,.008),shift(v,.022,ang+.725,.005),col)
                if j%4==1:t.tri(v,shift(v,.011,b,.018),shift(v,.009,b+1.59,.006),'yellow')
def carriage_edge(s,seed,key):
    rng=random.Random(seed);u=rng.uniform
    wet=rng.random()
    X=u(.722,.969);Y=u(.683,.782)
    h=u(.129,.203)
    if wet<.18:h=.105
    p=rect(-X,-Y,X,Y)
    s.prism(p,-.139,.089,'plinth','soil')
    for e in [-1,1]:
        for d in [-1,1]:
            m=rng.choice(['curb','paver','pavement','pavement','stoneGrey'])
            s.block(e*(X-.026),d*.497*(Y-.055),.082,.116,Y-.071,h-.072,m)
            s.block(d*(X-.069)*.509,e*Y,.085,X-.054,.131,h-.09,m)
            if rng.random()<.3:s.block(e*(X-.025),d*.46,.086,.123,.046,h-.064,'slate')
    mulch(s,.683,'mulch',.092,seed+248)
    s.instance('Chip'+str(seed%5),.0,.0,.108,90*(seed%4),.86,u(.0,4.))
    if wet<.26:
        # 铸铁树箅留中孔，方格让开主根
        for d in [-1,1]:
            for a in np.arange(-.618,.631,.078):
                l=max(.33,sqrt(max(0.,.52**2-a*a)))
                s.box(a-.024,d*l,.104,a+.023,d*(Y-.095),.133,'iron')
            for i in [-1,1]:s.block(d*(X-.166),i*.311,.109,.106,.603,.036,'metal')
    else:
        for i in range(rng.randint(2,8)):
            a=2.39*i+u(-.287,.413)
            r=.528 if i%2 else .627
            s.instance('Mondo'+str(rng.choice([0,1,2,2,3,4])),r*cos(a),r*sin(a),.102,u(0,360),u(.347,.829),u(.0,13.))
    if seed%13==1 or seed%19==12:
        # 小树或背风处保留三角支撑。绑带随树围收紧。
        for i in range(3):
            a=i*2.094+.672
            p=shift((.0,.0,.104),.731,a,.0)
            q=shift((.0,.0,.0),.222,a,1.47)
            s.rod(p,q,.038,'bark4',7,.033)
            s.rod(q,shift(q,.08,a+3.142,.18),.042,'wood',7,.031)
        for h1 in [1.31,1.372]:s.tube(0.,.0,h1,h1+.062,.286,'dark',16,cap=False)
    if key.startswith('wen') and wet>.41:
        s.instance('Shed'+str(seed%3),.361,-1.127,.076,u(-11,11),u(.481,1.134),u(.0,57.))
def anglemap():
    rows=[]
    for k in ('wen','wenE','west','east','inner','north','qJ','north2'):
        road=graph()[k]
        d=road.width*.5+road.foot-.51
        for x,y,a in sample(road.L,1.027,.21):
            for s in [-1,1]:rows.append((*Frame(x,y,a).p(0,d*s),a,k,s))
    return cKDTree([r[:2] for r in rows]),rows
def pits(sc,st):
    # 只取地面确认过的行道树中心。方池按道路切向，挂牌树池和枝端实例共享一个树心。
    from anchors import TREES
    from scipy.spatial import cKDTree
    tree,rows=anglemap()
    g=Draft(Frame(),sc.mesh['TrP'],sc)
    n=0;simple=0
    allrows=[(x,y,a) for r in graph().values() for x,y,a in sample(r.L,.858,.1)]
    nearest=cKDTree([v[:2]for v in allrows])
    for k,m in sc.mesh.items():
        if m.meta.get('plant')not in TREES:continue
        for x,y,z,a,*sv in m.inst:
            if not .065<z<.081:continue
            r,j=tree.query((x,y))
            if r<=1.16 and sh.contains_xy(SITE,x,y):
                _,_,az,key,sig=rows[j]
                t=g.at(x,y,az if sig>0 else az+180)
                seed=stable((round(x,1),round(y,1),key))
                carriage_edge(t,seed,key)
                n+=1
            else:
                t=g.at(x,y,allrows[nearest.query((x,y))[1]][2])
                t.box(-.835,-.841,-.1,.835,.841,.126,'curb',cap='soil')
                for j1 in [-1,1]:
                    t.block(j1*.83,0,.122,.074,1.77,.1,'pale')
                    t.block(0,j1*.82,.12,1.7,.091,.1,'pale')
                simple+=1
    sc.info['curb_pits']=n
    sc.info['curb_basic']=simple

def gardenavenue(sc,st):
    rng=random.Random(3305);u=rng.uniform
    s=sc.new('Rd08',ST,'文源路分隔绿地、香樟林下和绿墙收口',kind='environment',src='P+avenD01+avenB03+ds05',check='花带、树池组合、灌丛类型与分区位置为片中布景。')
    avoid=union([st.built.buffer(.568),st.road,st.track,st.parking.buffer(.749),st.lakes.buffer(1.1),st.apron,*st.custom])
    sh.prepare(avoid)
    for k in ['wen','wenE','west','east','north','inner','qJ']:
        road=graph()[k]
        main=k in ['wen','wenE']
        if main:
            # 绿带外缘由短篱、片植、落叶和低草过渡，靠近横道留矮株
            med=st.medians[k].buffer(-.403)
            sh.prepare(med)
            for sig in [-1,1]:
                for j,(x,y,a) in enumerate(sample(road.L,.603,.76)):
                    t=s.at(x,y,a if sig>0 else a+180)
                    r=road.corridor*.5
                    v=r-u(.752,1.023)
                    if not sh.contains_xy(med,*t.p(0.,v)):continue
                    block=sin(j*.094+sig*.817)+.557*sin(j*.221-sig*1.234)
                    if block>.74:
                        typ='Ixora'+str(2 if j>177 else 0)
                        size=u(.67,1.083)
                    elif block>.14:
                        typ='Mondo'+str(rng.choice([0,1,2,3,4]));size=u(.72,1.31)
                    elif block>-.46:
                        typ='Scrub0';size=u(.438,.687)
                    else:
                        typ='Cushion'+str(1 if j<110 else 0);size=u(.821,1.053)
                    t.instance(typ,u(-.192,.17),v,.317,u(-19,27),(size*1.096,size*.78,size*u(.733,1.172)),u(0.,127.))
                    if rng.random()<.51:t.instance('Mondo'+str(rng.choice([0,1,2,3])),u(-.315,.281),r-.581,.31,u(.0,360),u(.379,.843),u(.0,43.1))
                    if j%5==1:t.instance('Shed'+str(j%3),.0,r+.453,ROAD+.006,u(-7.7,13.4),u(.616,1.051),u(0.,21.3))
                    if j%13==3 and med.contains(Point(x,y)):
                        t.instance('Garden',u(-.23,.57),u(-.3,.623),.323,u(.0,360),(1.41,1.033,1.124),u(.0,13.))
        for sig in [-1,1]:
            pitch=.878 if main else 1.601
            for j,(x,y,a) in enumerate(sample(road.L,pitch,2.246)):
                if not sh.contains_xy(SITE,x,y):continue
                q=s.at(x,y,a if sig>0 else a+180).at(0,road.width*.5+road.foot)
                # 最外缘，分散到灌木群前、裸地和矮草之间
                d=.38+u(-.077,.246)
                if sh.contains_xy(avoid,*q.p(.0,d)):continue
                h=sin(j*pitch*.088+sig*1.7)+cos(j*pitch*.229+sig*.66)*.47+u(-.27,.27)
                if main or (h>.433 and rng.random()<.59):
                    q.instance('Patch2',.0,d,-.124,u(-26,22),(u(.724,1.312),u(.534,.874),u(.831,1.31)),u(.0,13.))
                if h<-.41:
                    if main and rng.random()<.41:q.instance('Shed0',.06,.413,-.108,u(-23,23),.745,u(.0,10.))
                    continue
                # 深层避开建筑、停车带与接入支路
                for i in range(2 if main else 1):
                    dx=u(-.38,.277)
                    dy=u(.91,1.578)+i*u(.514,2.06)
                    x1,y1=q.p(dx,dy)
                    if sh.contains_xy(avoid,x1,y1):continue
                    if h>.594:
                        p=u(.663,.972)+(i*.23)
                        o='Scrub'+str(1 if u(.0,1.)>.568 else 0)
                        q.instance(o,dx,dy,-.131,u(0,360),(p*1.161,p*.861,p*u(.93,1.364)),u(0.,173.))
                        if main and i==0 and rng.random()<.45:q.instance('Ixora'+str(1 if j<93 else 0),dx,dy*.559,-.116,u(0,360),u(.742,1.04),u(.0,39.))
                    else:
                        q.instance(rng.choice(['Patch0','Patch1','GrassB','Scrub0']),dx,dy,-.139,u(0.,360.),u(.747,1.52),u(0.,15.6))
def curbgarden(sc,st):
    spires(sc)
    gardenavenue(sc,st)
    from arbor import cultivate
    cultivate(sc,st)

