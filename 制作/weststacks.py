"""图书馆西南面。米制坐标原点取 P 77225 短边中点。
图上首层后墙转折与上层窗轴分开。LS06 看见 8 跨深框和三道横窗。
第四层窗带的遮阳方向为推定，图上斜纹可能包含栅格混叠。
"""
from geo import *
import librarywest as west
def anchor():
    return base(435,790,16.08).at(west.frame.x,west.frame.y,west.angle)
def back(x):
    return 2.076+max(0.,x-15.527)*(8.029-2.076)/(59.792-15.527)
def mass(g,p,h):
    # P 77324、77327。首层退进形成露天廊，层高仍按同馆照片和檐高。
    bay=west.frame.poly([(15.527,1.828),(59.792,1.828),(59.792,8.029),(15.527,2.076)])
    ground=p.difference(bay)
    g.prism(ground,-.24,4.389,'lib')
    g.prism(ground.buffer(.166,join_style='mitre'),.139,.475,'plinth')
    from libraryroof import SOUTH
    g.prism(p,4.389,SOUTH,'lib',cap='rooflight',bottom=True)
    # 上层四周石质挡墙保持原檐口。落下的机房平台周边有反坎，外排的窗和屋架不移动。
    g.prism(p.difference(p.buffer(-.412,join_style='mitre')),SOUTH-.041,h-.173,'lib',cap='coping')
    g.prism(p.difference(p.buffer(-.624,join_style='mitre')),SOUTH-.041,SOUTH+.231,'plinth',cap='slate')
    g.prism([(-5.41,-66.571),(2.519,-66.571),(2.519,-54.134),(-5.41,-54.134)],SOUTH-.102,h,'lib',cap='roofdark')
def column(s,x,h,H):
    # 柱面与 P 的实线对齐，表面深灰蓝护板分节。屋顶收窄为廊柱。
    s.block(x,1.004,-.064,.811,1.884,h+.145,'steel')
    s.block(x,.099,.124,.872,.174,h-.031,'slateblue')
    s.block(x,.079,.103,.902,.173,.29,'metal')
    for sign in (-1,1):
        s.block(x+sign*.423,.105,.398,.043,.236,h-.357,'steel')
        s.block(x+sign*.432,1.039,.154,.059,1.711,h-.152,'slateblue')
        s.block(x+sign*.378,.012,.13,.015,.041,h-.13,'metal')
    for i in range(15):
        p=.397+1.507*i
        s.box(x-.438,-.002,p,x+.438,.033,p+.021,'dark')
    for dy in [.342,4.414]:
        s.block(x,dy,h+.035,.671,.552,H-h-.303,'slateblue',cap='metal')
        s.block(x,dy,h+.048,.748,.607,.228,'steel')
        s.block(x,dy,H-.761,.779,.672,.438,'steel')
def panes(s,lo,hi,z,layer,bay,rng):
    a,b=lo+.458,hi-.458
    y=1.189
    sill=z+.528;head=z+3.309
    s.panel(a,b,2.104,sill-.226,head+.383,'night')
    s.box(a-.064,.451,z-.385,b+.043,2.21,sill,'slateblue',cap='grayframe')
    s.box(a-.062,.488,head,b+.05,2.207,z+4.199,'metal')
    for dz in (.11,.253,.31,.468):
        s.box(a,.426,z+dz,b,.482,z+dz+.022,'steel')
    for dz,m in ((.463,'filter'),(3.292,'metal'),(4.278,'slateblue')):
        s.box(a-.066,.263,z+dz,b+.071,1.316,z+dz+.092,m,cap='grayframe')
        s.box(a,.227,z+dz-.066,b,.311,z+dz+.031,'steel')
    for j in range(4):
        # 三条窗带的层间都有向外探出的铝遮阳。
        h=z+3.429+.189*j
        s.box(a-.01,.177,h,b+.01,1.16,h+.047,'steel',cap='metal')
        s.box(a,.162,h+.01,b,.218,h+.087,'filter')
    for x in np.linspace(a,b,5):
        s.block(x,.637,z+3.373,.036,.733,.681,'steel')
    xs=np.linspace(a+.234,b-.215,5)
    zs=[sill,sill+.993,sill+1.925,head]
    for x in xs:
        s.block(x,y-.048,sill-.026,.108,.179,head-sill+.103,'filter')
        s.block(x,y-.152,sill,.024,.068,head-sill,'alloy')
    for v in zs:s.box(xs[0],y-.136,v-.042,xs[-1],y+.05,v+.048,'grayframe')
    for x0,x1 in [(a,xs[0]),(xs[-1],b)]:s.box(x0,.762,sill,x1,y+.042,head,'steel')
    for i,(a0,b0) in enumerate(zip(xs,xs[1:])):
        for j,(h0,h1) in enumerate(zip(zs,zs[1:])):
            m=rng.choice(['gshade','night','smoked','smoked','blue','navy','navy','gshade'])
            a1=a0+.022;b1=b0-.022
            if j==2 and layer<4 and rng.random()<.147:
                u=rng.uniform(.086,.279)
                s.quad((a1,y-u,h0),(b1,y-u,h0),(b1,y,h1),(a1,y,h1),m)
                s.box(a1,y-u-.042,h0-.024,b1,y-u+.037,h0+.045,'iron')
                for x in (a1,b1):s.beam((x,y-u,h0),(x,y,h1),.04,.071,'metal')
            else:s.panel(a1,b1,y,h0,h1,m)
        if rng.random()<.22:
            s.panel(a0+.045,b0-.045,y+.199,rng.uniform(sill+.388,sill+1.74),head,'blind')
    # 内墙的深色饰面位于玻璃之后。保留向室内的真实进深。
    if layer==4:
        for x in np.linspace(a+.032,b-.018,5):
            s.box(x-.027,-.052,z-.063,x+.027,.339,z+4.163,'steel')
        for j in range(14):
            h=z+.033+j*.293
            s.quad((a,-.082,h),(b,-.082,h),(b,.345,h+.213),(a,.345,h+.213),'filter')
            s.box(a,-.101,h-.021,b,-.054,h+.042,'slateblue',cap='metal')
        s.box(a,-.109,z-.057,b,.53,z+.059,'metal')


def openbase(s,lo,hi,bay):
    u=lo+.358;v=hi-.361
    a,b=back(u)-.217,back(v)-.217
    q=s.at(u,a,direction((u,a),(v,b)))
    width=dist((u,a),(v,b))
    q.box(-.047,-.045,.18,width+.04,.18,4.358,'steel')
    if bay in (3,4):
        q.panel(.217,width-.244,-.064,.223,3.932,'night')
        for i in range(6):
            x0=.24+(width-.466)*i/6.;x1=x0+(width-.466)/6.
            q.panel(x0,x1,-.127,.134,2.796,'teal' if i in (0,5) else 'smoked')
            q.panel(x0,x1,-.128,2.843,3.931,'gshade')
            q.box(x0-.032,-.204,.156,x0+.036,-.083,3.934,'metal')
            if i in [2,3]:
                x=x1-.098 if i==2 else x0+.098
                q.tube(x,-.271,.907,1.871,.019,'alloy',7)
        for z in [.164,2.816,3.922]:q.box(.124,-.194,z-.043,width-.125,-.08,z+.043,'grayframe')
        q.box(1.757,-.159,.136,4.49,-.14,.203,'iron')
        if bay==3:
            # 航拍见入口旁红色橱窗，仅保留可辨色面。
            for i in range(2):
                q.block(width-.544-i*.794,-.302,.231,.762,.292,1.538,'garnet',cap='metal')
                q.block(width-.541-i*.794,-.456,.596,.636,.041,.963,'vermilion')
        else:q.block(2.76,-.215,2.174,.861,.171,.351,'ivory')
    else:
        for i in range(5):
            q.panel(i*width/5+.036,(i+1)*width/5-.031,-.08,.727,3.29,'navy' if i!=2 else 'smoked')
        q.box(.0,-.073,.134,width,.161,.708,'plinth',cap='slab')
    # 拱廊影子下的吊顶缝线和灯。
    for x in np.arange(u+.147,v,.803):
        s.box(x-.019,.42,4.321,x+.019,back(x)-.094,4.422,'iron')
    for x in (u+1.292,v-1.309):
        s.block(x,.953,4.248,.312,.876,.145,'metal')
        s.block(x,.952,4.228,.245,.792,.02,'ivory' if bay not in (3,4) else 'warmbulb')
    s.box(u-.016,.181,3.618,v+.017,1.166,4.458,'slateblue',cap='metal')
    for j in range(4):
        h=3.448+.181*j
        s.box(u,-.136,h,v,.259,h+.04,'steel',cap='metal')
        s.box(u,-.149,h-.039,v,-.095,h+.027,'filter')
    for y in (.011,.297):s.box(u,y,4.242,v,y+.17,4.456,'steel')
def build(g):
    from libraryroof import screen
    s=g.at(*west.frame.p(),west.angle)
    t=s.related('L01West','南馆西南 · 三重横窗与遮阳屏',kind='detail',src='P 77225–77327 + LS06')
    rng=random.Random(772275)
    h,H=23.02,27.09
    for x in west.cuts:column(s,x,h,H)
    detail=[]
    for i,(lo,hi) in enumerate(zip(west.cuts,west.cuts[1:])):
        openbase(t,lo,hi,i)
        for j in range(1,5):panes(t,lo,hi,.42+4.52*j,j,i,rng)
        detail.append([i,round(lo,3),round(hi,3),round(back(lo),3),round(back(hi),3)])
    a,b=west.cuts[0],west.cuts[-1]
    from libraryroof import SOUTH
    t.box(a-.39,2.128,SOUTH-.12,b+.394,4.705,h-.587,'plinth',cap='metal')
    t.box(a-.39,.077,h-.632,b+.388,4.726,h+.217,'slateblue',cap='paver')
    t.box(a-.412,-.031,h+.134,b+.431,1.108,h+.27,'metal',cap='coping')
    t.box(a-.382,-.047,h-.422,b+.409,.102,h-.336,'steel')
    for y in (.692,4.219):
        for z in [.44,1.11,1.424]:t.box(a,y,h+z,b,y+.043,h+z+.055,'metal',cap='grayframe')
        for x in np.linspace(a,b,57):t.block(x,y,h+.217,.062,.072,1.237,'metal')
    screen(t.at(0.,west.depth),h,H,west.depth-west.line-.371,west.cuts)
    # 首层地坪沿后墙折线接入真实开口。
    t.prism([(a-.438,.634),(b+.142,.637),(b+.145,8.118),(15.527,2.156),(a-.438,2.121)],-.055,.112,'curb',cap='paver')
    g.scene.info['swHall']={'cross_sections':detail,'door_bays_from_one':[4,5],'source':'LS06，首层后墙随 P 77324、77327，遮阳与门窗为照片估计'}


def footprint():
    # 课间出入口左右界取 P 158186、158146，末端顺接环路内侧路缘。
    return Polygon([(20.469,.004),(22.873,-17.79),(22.068,-20.147),(20.279,-20.707),
                    (38.348,-19.986),(35.476,-18.612),(34.92,-17.552),(32.783,.017)])
def patch():
    # 复用主体的局部坐标。排除环路及相邻车道，不重排馆外树列。
    return anchor(),[(15.52,-16.93,41.11,1.56),(-1.97,-4.23,61.668,1.286)]
def landing(sc,st):
    from streets import PL
    from anchors import TREES
    from loropetalum import plants
    plants(sc)
    rng=random.Random(87651);u=rng.uniform
    f,box=patch()
    zone=union(f.poly(rect(*v)) for v in box)
    sh.prepare(zone)
    # 等大道与院落落点继承完再移开挡道的树、灌木与低草。
    removed={}
    for k,m in sc.mesh.items():
        if not m.inst or k.endswith('_end') or not (m.meta.get('plant') or k in ('Garden','Bush','GrassB','Bench','Walklight','Litterbin') or k.startswith(('Shed','Patch','Boug','Scrub'))):continue
        P=np.asarray(m.inst)
        drop=sh.contains_xy(zone,P[:,0],P[:,1])&(P[:,2]<.19)
        if drop.any():
            removed[k]=int(drop.sum())
            m.inst=[tuple(q)for q in P[~drop].tolist()]
    st.plants=[p for p in st.plants if not sh.contains_xy(zone,*p[:2])]
    g=sc.new('LG02',PL,'南馆西南门 · 铺装与绿篱',f,kind='environment',src='P 158146 158186 + LS06',check='场地线跟随图面，末段接现有环路。树种、坐凳和排水位置为估算。')
    # 末端以现有环路侧石为准。地面条带在入口横向轮流铺设。
    ring=f.local(*base(435.27,791.23,16.08).p())
    def yedge(x):return ring[1]-sqrt((76.41-2.345)**2-(x-ring[0])**2)
    xy=[(20.469,-1.276),(22.79,-17.17)]+[(x,yedge(x))for x in np.linspace(22.53,35.08,31)]+[(34.82,-16.78),(32.918,-1.276)]
    tile=Polygon(xy)
    assert tile.is_valid
    g.prism(tile,-.168,.088,'curb',cap='paver')
    def strip(dx,w,start=-1.29,stop=-18.5,mat='stoneGrey'):
        v=LineString([(26.737+dx-.133*y,y)for y in (start,stop)]).buffer(w/2,cap_style='flat').intersection(tile)
        g.polygon(v,.092,mat)
    strip(-2.82,.124,mat='brickpaver');strip(2.82,.124,mat='brickpaver')
    for j in range(18):
        y=-1.417-.913*j
        strip(0,3.32,y,y-.446,'brickpaver' if j%5!=4 else 'terra')
        a=26.737-.133*y
        g.polygon(LineString([(a-5.988,y),(a+5.947,y)]).buffer(.009,cap_style='flat').intersection(tile),.097,'slate')
    for i in (-1,1):
        for dx in (4.22,4.93):strip(dx*i,.018,mat='slate')
        x=26.78+i*5.35
        g.tube(x,-1.947,.084,.098,.311,'metal',24)
        g.tube(x,-1.947,.097,.106,.27,'topframe',24)
        for j in range(-2,3):g.block(x+j*.069,-1.947,.104,.026,.352,.01,'iron')
    for i in range(22):
        x=20.74+i*.556
        g.block(x,-1.445,.087,.542,.187,.018,'steel')
        for j in range(7):g.block(x-.235+.077*j,-1.446,.106,.033,.164,.007,'metal')
    # 首层两侧青篱，中间留净宽 12 m。保留日常通行与一辆靠边的车。
    trees=[]
    for side in (-1.,1.):
        x=20.469 if side<0 else 32.783
        b=x+side*(18.3 if side<0 else 21.57)
        if side<0:a=x-.497
        else:a=x+.579
        g.box(min(a,b),-3.68,-.213,max(a,b),-1.56,-.016,'topsoil',cap='mulch')
        for y in (-1.54,-3.736):g.box(min(a,b),y-.074,-.224,max(a,b),y+.089,.159,'curb',cap='concrete')
        for i in range(3):
            for j,d in enumerate(np.arange(.87,17.9 if side<0 else 21.34,.318)):
                if 7.69<d<9.774 or u(0,1)<.035:continue
                xx=x+side*d+u(-.061,.061);yy=-1.922-.577*i+u(-.109,.109)
                s=u(.844,1.144)
                g.instance('ChemHedge'+str(rng.randrange(7,12)),xx,yy,.019,u(0,360),(s*1.233,s*1.311,s*(1.013+.152*sin(d*.73))),u(0,400))
        for i in range(14):
            y=-2.15-.849*i
            xx=x+side*(1.72+u(-.38,.67))-.129*y
            if i in (5,6):continue
            g.instance('Garden' if i%3 else 'Bush',xx,y,-.092,u(-180,180),u(.567,1.015),u(0,340))
        g.instance('Walklight',x+side*.619+1.35,-10.359,-.131,23.88*side,.94,u(.1,8))
    for key,x,y,w,h in [('camphor1',17.61,-5.944,.697,.74),('broadR5',18.34,-12.57,.77,.799),
                           ('mango2',38.249,-6.213,.782,.922),('broadR1',39.109,-12.985,.648,.739)]:
        g.instance(key,x,y,-.099,u(-176,177),(w,w*u(.916,1.083),h),u(.1,350.))
        st.plants.append((*f.p(x,y),-.099,w,key));trees.append([key,x,y])
    g.instance('Bike2',31.583,-7.79,.098,-61.4,.977,25.74)
    sc.info['swLanding']={'original':sh.to_wkt(footprint(),rounding_precision=3),'built':sh.to_wkt(tile,rounding_precision=3),'moved':removed,'trees':trees}

