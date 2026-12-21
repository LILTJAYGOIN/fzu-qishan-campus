"""旗山东门。相对轴线以图书馆东为正 X，北为正 Y。东望的门匾局部 XY 为北、西。
依据 P、JG、EG25 及 EG26A、EG26B。去掉临时拱门、迎新板和节庆旗。
"""
from geo import *
from nameplate import entrance_name

ROCK=395.54
SHIFT=.58
WALL=368.86
BRINK=403.24
BACK=387.74
WIDTH=9.3
ALIGN=-.37
def cut_face(t,outline,glyph,depth):
    # 用二维轮廓实际开槽。石面与内侧槽壁用同一条边，贴金面较石面低约 14 毫米。
    sh.prepare(outline)
    shape=glyph.buffer(.0079,quad_segs=2)
    geom=outline.difference(shape)
    def carve(poly,surf,offset=0.,falloff=None):
        grid=.113
        x0,y0,x1,y1=poly.bounds
        x=np.arange(floor(x0/grid),ceil(x1/grid),dtype=float)*grid
        y=np.arange(floor(y0/grid),ceil(y1/grid),dtype=float)*grid
        # 单元边界使用公共坐标。只在边缘处细分，避免笔画周围出现长条三角形
        cell=sh.box(x[:,None],y[None,:],x[:,None]+grid,y[None,:]+grid)
        keep=sh.intersects(poly,cell)
        pieces=sh.intersection(poly,cell[keep])
        triangles=sh.get_parts(sh.constrained_delaunay_triangles(pieces))
        for P in triangles:
            if P.area<1.e-10:continue
            v=[]
            for a,b in list(P.exterior.coords)[:3]:
                h=depth(a,b)+offset
                if falloff is not None:h+=falloff(a,b)
                v.append((a,h,b))
            t.tri(*v,surf)
    carve(geom,'gneiss')
    sh.prepare(glyph)
    def width(a,b):return .0137*max(0.,1.-glyph.distance(Point(a,b))/.0079)
    carve(shape.difference(glyph),'bronze',0.,width)
    carve(glyph,'gilt',.0137)
def jamb_stone(s):
    rng=random.Random(6317);u=rng.uniform
    # EG26B 题名石的粗坯边线。保留左顶崩口和右侧收肩，单位换算取总图与两机位拟合。
    points=[(102,412),(98,319),(87,286),(90,211),(82,151),(78,107),(67,79),(74,62),(106,49),(129,48),(154,57),
      (198,55),(238,64),(282,61),(305,54),(352,66),(389,66),(410,75),(452,71),(478,68),(520,57),(542,57),
      (586,64),(614,54),(663,50),(702,49),(737,45),(768,51),(781,66),(810,88),(818,107),(840,120),(847,140),
      (849,161),(869,198),(879,235),(888,270),(893,312),(899,362),(895,412)]
    outline=Polygon([((x-483.)*.00779,.637+(365.-y)*.00779)for x,y in points])
    outline=sh.segmentize(outline,.091)
    ar=list(outline.exterior.coords)[:-1]
    def depth(x,z):
        edge=(max(0.,(abs(x)-2.476)/.76)**2+.93*max(0.,(z-2.518)/.61)**2)
        return (-.971+.0231*sin(1.049*x+.52*z)-.0147*cos(x*3.51-z*1.73)+.0073*sin(6.391*x+5.8*z)+
             .0031*sin(x*13.4+3.3*z)*cos(31.*z-15.103*x)+edge*(.127+.031*cos(x*3.11+z*12.41)+.0181*cos(x*19.31-z*6.72)))
    q=entrance_name()
    assert outline.contains(q.buffer(.024))
    cut_face(s,outline,q,depth)
    # 五层曲肩折线连接石头背面，不让三角扇的长棱延伸到字面
    rim=[(x,depth(x,z),z)for x,z in ar]
    for j,(h,scale)in enumerate([(-.746,1.016),(-.541,1.033),(-.026,1.019),(.36,.994),(.67,.929),(.82,.813)]):
        A=[]
        for x,z in ar:
            c=.009*sin(6.*x-4.*z+j)+u(-.007,.008)
            a=x*(scale+c)+.046*sin(z*6.+h)
            b=h+.038*cos(4.8*x-z)+.029*sin(8.12*z+x)+u(-.035,.044)
            d=1.63+(z-1.63)*(scale+c)+.017*sin(x*13.-h*7.)+u(-.011,.017)
            A.append((a,b,d))
        for i,p in enumerate(A):
            s.tri(rim[i-1],rim[i],p,'gneiss')
            s.tri(p,A[i-1],rim[i-1],'gneiss')
        rim=A
    for i,p in enumerate(rim):s.tri(rim[i-1],p,(0.,1.06,1.764),'gneiss')
    # 三块卧石，从 A、B 的相对宽度和露出高度估算
    for x,y,r,w,H in [(-7.45,-.47,.91,.59,.532),(-5.34,1.767,.714,.538,.219),(5.612,-1.019,1.145,.842,.266)]:
        prev=None
        for r0,h in [(1.09,-.253),(1.,.04),(.985,.41),(.837,.896),(.741,.971),(.364,1.)]:
            row=[(x+r0*r*cos(a)*u(.91,1.064)-.151*h,y+r0*w*sin(a)*u(.8,1.132),.618+H*h+u(-.041,.034))for a in np.arange(17)*tau/17.]
            if prev:
                for i,p in enumerate(row):
                    s.quad(prev[i-1],prev[i],p,row[i-1],'gneiss')
            prev=row
        for i,p in enumerate(row):s.tri(row[i-1],p,(x-.192,y,.631+H),'gneiss')
    # 投光筒四盏。雨后未到亮灯时间
    for i,x in enumerate([-2.097,-.61,.798,2.113]):
        t=s.at(x,-1.839+(i%2)*.058)
        t.block(0,0,.446,.174,.23,.131,'steel')
        t.rod((0,0,.56),(0,0,.672),.028,'black',8)
        t.rod((0,-.137,.637),(0,.098,.686),.101,'iron',18)
        t.rod((0,.1,.686),(0,.129,.697),.11,'charcoal',18)
        t.rod((0,.129,.697),(0,.132,.698),.089,'smoked',18)
        for d in [-1,1]:t.rod((d*.11,-.061,.62),(d*.11,.031,.715),.014,'steel',6)
def waterwall(g):
    # P 的深色总宽近 39 m，中央为逐级外挑的黑石水幕，两边为校训板
    t=g.at(WALL,0,90.)
    t.box(-19.37,-.03,.05,19.37,1.57,2.561,'charcoal',cap='paver')
    t.box(-19.43,.021,2.558,19.43,1.513,2.618,'topframe',cap='iron')
    from entrygreen import lawn,sprays
    lawn(g)
    for d in (-1.,1.):
        for i in range(16):
            x=d*(18.99-i*.608)
            for j in range(2):
                # 字与分石居中。两排湿石面前后退让 3-8 毫米。
                y=-.13+.0045*cos(9.3*x+17.*j)
                t.block(x,y+.054,.32+1.119*j,.593,.108,1.096,'cascade')
                t.block(x,y-.001,.331+1.119*j,.576,.012,1.069,'cascade')
    from nameplate import motto
    motto(t)
    # 中部 46 级黑石，上窄下宽
    for j in range(46):
        h=.336+j*.0492
        dx=2.856-2.786*j/46.
        w=12.28-2.443*j/46.
        t.box(-w,-dx,h,w,.014,h+.0494,'ripple',faces=(0,1,3,4))
    sprays(t)
    t.box(-19.21,-3.417,.059,19.21,-.147,.257,'metal',cap='ripple')
    for i in range(32):
        t.box(-19.284+i*1.204,-3.594,.103,-18.089+i*1.204,-3.417,.316,'charcoal',cap='stoneGrey')
    for i in [-1,1]:
        t.box(i*19.226,-3.461,.071,i*19.414,.046,.317,'charcoal',cap='stoneGrey')
        for j in [13.513,16.732,18.199]:t.block(j*i,-.32,.29,.4,.341,.193,'black')
    # 原照壁和水池基底保留。HG04 上延伸到广场的绿地单独登记。
    g.footprint(rect(WALL-23.6,-19.411,WALL+3.49,19.411),'校训照壁与水幕',1,2.628)


def fence(g,x,y,L,r=0):
    t=g.at(x,y,r)
    n=max(1,round(L/1.94))
    for j in range(n+1):
        v=L*j/n
        t.block(v,0,.119,.257,.399,.107,'jet')
        t.block(v,0,.19,.079,.085,.78,'whiteframe')
        t.tube(v,0,.956,.988,.058,'silvergrey',8,.022)
        t.block(v,-.044,.76,.047,.007,.163,'orange')
        if j<n:
            for z in [.336,.873]:t.beam((v,0.,z),(v+L/n,0.,z),.044,.055,'whiteframe',False)
            for i in range(1,12):t.block(v+L*i/n/12.,0.,.328,.021,.021,.539,'whiteframe')
def notice(g,x,y,a):
    s=g.at(x,y,90+a)
    s.block(0,0,.115,.368,.266,.078,'retaining')
    s.tube(0,0,.181,1.439,.021,'steel',8)
    s.block(0.,0.,.663,.578,.061,.726,'alloy')
    s.panel(-.273,.273,-.038,.68,1.371,'deepblue')
    t=s.at(0,0,0)
    for i in range(28):
        u=tau*i/28;v=tau*(i+1)/28
        p=lambda a,r:(r*cos(a),-.045,1.18+r*sin(a))
        t.quad(p(u,.141),p(v,.141),p(v,.113),p(u,.113),'scarlet')
        t.tri(p(u,.113),p(v,.113),(0.,-.045,1.18),'white')
    t.write('停',0,-.048,1.18,.178,'jet')
    t.beam((-.096,-.052,1.276),(.096,-.052,1.084),.019,.021,'scarlet')
    t.write('禁止',0,-.049,.944,.166,'white','simhei',1.117)
    t.write('停车',0,-.049,.764,.166,'white','simhei',1.117)
def pavilion(g,d):
    from modules import glazed
    # 一边为门卫室，向内留出人行闸口，车行口留空
    t=g.at(361.36,26.69*d,90.)
    t.box(-2.82,-1.51,.103,2.82,4.86,.174,'curb',cap='tile')
    t.box(d*.13,-.991,.183,d*2.761,4.29,1.039,'steel')
    t.box(d*.13,-.978,1.034,d*2.718,4.212,3.454,'night')
    glazed(t,-2.71 if d<0 else .152,-.152 if d<0 else 2.71,-1.007,1.052,3.27,4,2,'iron',.084,.056,('glass','petrol','night'),0,.003)
    glazed(t.at(d*.084,1.7,-90 if d>0 else 90),-2.61,2.62,-.001,1.008,3.26,5,2,'iron',.091,.064,('greenGlass','petrol','aqua'),0,.003)
    for y in [-1.28,4.421]:
        for x in [-2.74,2.74]:t.block(x,y,.131,.166,.212,3.37,'garnet')
        t.block(0.,y,3.431,5.69,.224,.234,'garnet')
    t.box(-2.869,-1.39,3.414,2.844,4.538,3.639,'garnet',cap='roofdark')
    for x in (-2.675,2.675,.0):
        t.block(x,1.6,3.314,.108,5.64,.128,'dark')
        t.block(x*.862,-.113,3.31,.373,.364,.06,'whiteframe')
    for x in [-2.44,-1.205,-.208]:
        t.block(x*d,-.057,.181,.243,1.71,.884,'alloy')
        t.block(x*d,-.058,1.07,.251,1.67,.063,'jet')
        t.block(x*d,-.527,1.12,.13,.24,.38,'topframe')
        t.block(x*d,-.651,1.294,.105,.024,.161,'smoked')
    t.block(.001,-1.211,.17,.144,.178,3.326,'garnet')
    t.panel(-2.42 if d>0 else .12,-.12 if d>0 else 2.42,-1.376,2.363,3.241,'deepblue')
    for z,word in [(3.011,'福州大学'),(2.643,'东门')]:
        t.write(word,-1.266*d,-1.389,z,.224,'white','simhei',1.31)
    g.footprint(rect(355.891,26.69*d-2.85,362.871,26.69*d+2.85),'东门门卫及两侧门廊',1,3.64)
    # 相邻车辆口、人行栏、限速牌、锥形桶
    fence(g,365.21,24.31*d,22.147)
    fence(g,387.62,24.31*d,15.18)
    for x in [352.63,367.964,387.8]:
        s=g.at(x,23.714*d)
        s.block(0.,0.,.098,.461,.357,.175,'concrete')
        s.tube(0,0,.182,10.602 if x==352.63 else 6.799,.069,'alloy',10,.05)
        s=s.at(z=3.804 if x==352.63 else 0.)
        s.rod((0,0,6.786),(.232,-.379*d,7.14),.041,'alloy',8)
        s.block(.112,-.331*d,7.129,.441,.411,.095,'topframe')
        for j in [-1,1]:
            s.block(.193+j*.16,-.343*d,7.2,.286,.316,.264,'iron')
            s.block(.34+j*.16,-.343*d,7.214,.017,.262,.188,'pale')
    s=g.at(363.86,23.432*d,90.)
    s.tube(0,0,.112,3.406,.046,'whiteframe',7)
    for i in range(4):s.tube(0,0,.36+.513*i,.617+.513*i,.049,'scarlet',7)
    for z in [2.576,3.313]:
        s.rod((0,0,z),(0,-.093,z),.371,'scarlet',28)
        s.rod((0,-.093,z),(0,-.097,z),.317,'white',28)
        if z>3.:s.write('15',.021,-.111,z,.368,'jet','simhei',.613)
        else:
            s.rod((-.156,-.11,z),(.137,-.11,z),.052,'jet',8)
            s.block(.027,-.11,z-.077,.168,.025,.133,'jet')
            s.beam((-.24,-.166,z+.24),(.24,-.166,z-.24),.059,.051,'scarlet')
    for x in [355.13,361.09]:
        t=g.at(x,19.937*d)
        t.block(0,0,.114,.48,.471,1.027,'orange')
        t.block(0,0,1.14,.49,.484,.136,'steel')
        t.tube(0,0,1.27,2.283,.045,'iron')
        t.block(.0,.0,2.151,.291,.212,.332,'black')
        t.block(.151,0,2.196,.011,.144,.077,'green')
        for i in range(6):
            t.block(0,d*(.341+.582*i),1.09,.064,.583,.131,'whiteframe')
            t.block(.04,d*(.375+.582*i),1.103,.024,.26,.106,'red')
    for i in range(6):
        t=g.at(363.74+1.52*i,20.016*d)
        t.block(0.,.0,.124,.393,.393,.047,'black')
        t.tube(0.,.0,.17,.741,.167,'scarlet',12,.047)
        t.tube(0.,.0,.368,.481,.131,'white',12,.106,False)
        t.tube(0.,.0,.59,.643,.086,'white',12,.077,False)
    t=g.at(373.71,17.987*d,90.)
    for x in (-1.433,0,1.433):
        t.block(x,.0,.128,.127,.613,.081,'metal')
        t.beam((x,-.231,.221),(x,.0,.948),.051,.065,'traffic')
        t.beam((x,.231,.221),(x,.0,.948),.052,.062,'traffic')
    for a in range(16):
        t.rod((-1.614+a*.201,0.,.911),(-1.413+a*.201,0.,.911),.041,'traffic'if a%2 else 'jet')
        t.rod((-1.614+a*.201,0.,.291),(-1.413+a*.201,0.,.291),.044,'traffic'if a%2 else 'jet')
def east(g):
    # 东门地坪从嘉锡大道连续过渡，前限保留在原圈定区域内
    g.box(283.01,-19.43,-.16,352.08,19.43,.11,'curb',cap='plaza')
    g.box(352.,-26.01,-.18,403.3,26.11,.109,'retaining',cap='pavement')
    g.box(351.,-27.68,-.19,373.11,-25.94,.106,'retaining',cap='slate')
    g.box(351.,26.04,-.19,373.11,27.56,.106,'retaining',cap='slate')
    from entrygreen import court
    court(g)
    for d in [-1.,1.]:
        # 雨水导沟、两列灯杆和缘石
        g.box(306.4,d*18.841,.109,318.39,d*18.213,.23,'curb',cap='lawn')
        for x in (308.,326.,346.):
            t=g.at(x,d*(18.45 if x<312 else 19.13))
            t.block(0.,0.,.098,.44,.454,.178,'plinth',cap='concrete')
            t.tube(0.,.0,.216,9.359+.071*(346.-x),.096,'pale',9,.047)
            t=t.at(z=1.08+.071*(346.-x))
            for i in (-1,1):
                t.rod((0,0,8.213),(.0,.466*i,8.444),.036,'metal',6)
                t.block(0.,.466*i,8.417,.44,.324,.133,'metal')
                t.block(0.,.466*i,8.378,.394,.294,.064,'pale')
        for x in [385.826,402.649]:
            g.flat(x,-26.08,x+.083,26.041,.114,'iron')
            for j in range(62):
                g.flat(x+.011,d*.419*j,x+.073,d*(.419*j+.392),.118,'charcoal')
        for i in range(19):
            t=g.at(375.94+i*1.445,25.981*d)
            t.block(0.,0.,.024,1.433,.181,.191,'paver')
        for x in [387.415,401.951]:notice(g,x,d*10.119,1.288*d)
        pavilion(g,d)
    waterwall(g)
    s=g.at(ROCK-.97,SHIFT,90.)
    jamb_stone(s)
    g.box(BACK,ALIGN-WIDTH,.108,BRINK,ALIGN+WIDTH,.188,'plinth',cap='soil')
    g.box(BACK+.045,ALIGN-WIDTH+.041,.189,BRINK-.046,ALIGN+WIDTH-.041,.514,'hedges',cap='boxwood')
    g.footprint(rect(BACK,ALIGN-WIDTH,BRINK,ALIGN+WIDTH),'校名石与金叶绿篱',1,3.17)
    g.footprint(rect(346.,-26.,403.28,26.11),'入口花岗岩铺装',0,.112,ground=False)


def detail_gardens(sc):
    from baseplan import JAX,SITE
    from grow import blade
    rng=random.Random(11734);u=rng.uniform
    g=Draft(JAX,sc.mesh['J03'],sc)
    for asset in ('Lantern','LampBase','Grate','Litterbin'):
        m=sc.mesh.get(asset)
        if m is not None:
            for i,v in enumerate(m.inst):
                x,y=JAX.local(*v[:2])
                if 284.<x<300. and abs(y)<8.:
                    m.inst[i]=(*JAX.p(x,16.124+(y-2.68)*.443),.109 if asset!='Grate' else .102,JAX.a-90.,*v[4:])
    # 轴线前坪清除曾按通用建筑墙角布置的树穴、草与孤植。保留车道以外原有绿化。
    paving=JAX.poly(union([rect(284.,-18.36,346.,18.36),rect(318.4,-19.14,345.92,19.14),rect(345.67,-25.947,403.31,26.122)]))
    paving=paving.intersection(SITE)
    sh.prepare(paving)
    for k,m in sc.mesh.items():
        if not m.meta.get('plant')or m.meta.get('plant')=='terminal' or not m.inst:continue
        m.inst=[f for f in m.inst if f[2]>.35 or not sh.contains_xy(paving,*f[:2])]
    from entrygreen import grass
    grass(sc)
    # 修剪面分成顶梢、侧梢和内层小枝。暗绿心叶间有浅黄新梢。
    for j in range(4):
        t=sc.new('Privet'+str(j),'12 园林与水岸','东门低篱 · 新梢 '+str(j+1),template=True,style=14,plant='leaflets')
        flank=j==3
        for k in range(92 if flank else 116):
            x=u(-.454,.454);y=u(-.026,.022)if flank else u(-.454,.45)
            z=u(-.191,.193)if flank else u(-.046,.023)
            a=u(.0,tau);angle=u(.23,1.463)
            ground=(x,y,z)
            m=rng.choice(([87,89,93,235,95] if flank else [87,237,211,207,208,93,216] if j==1 else [87,237,237,211,207,95,237,207,207]if j==2 else [89,95,93,207,216,93]))
            for b in range(3):
                L=u(.079,.177)
                blade(t,ground,L*u(.74,1.27),L,(-pi*.5+u(-1.12,1.12))if flank else a+2.094*b,.12*u(-1,1)+(.37 if flank else angle),u(-1.34,1.17),m)
            if k%4==1:
                t.rod((x+.045,y+.035,z-.087),ground,.0053,'bark3',4,.0037)
                for b in range(3):blade(t,(x,y,z+.034),.083,.103,a+2.1*b,1.33,u(-.84,1.14),207 if j==0 else 237)
    for x in np.linspace(BACK+.447,BRINK-.438,19):
        for y in np.linspace(ALIGN-WIDTH+.433,ALIGN+WIDTH-.449,23):
            if ROCK-1.446<x<ROCK-.125 and abs(y-SHIFT)<2.72:continue
            factor=.6+.27*cos(x*1.74)+.37*sin(2.28*y+.562*x)+u(-.42,.45)
            index=2 if factor>.725 else (1 if factor>.25 else 0)
            z=.495+.0124*cos(4.*x+2.38*y)+.0183*factor
            g.instance('Privet'+str(index),x+u(-.02,.02),y+u(-.025,.025),z,rng.choice([0,90,180,270])+u(-4.44,4.69),(u(.94,1.016),u(.947,1.042),u(.84,1.046)),u(.0,12.))
    for t in (g.at((BACK+BRINK)*.5,ALIGN-WIDTH),g.at((BACK+BRINK)*.5,ALIGN+WIDTH,180),g.at(BACK,ALIGN,-90),g.at(BRINK,ALIGN,90)):
        w=(BRINK-BACK)if abs(t.a-JAX.a)%180<.1 else 2.*WIDTH
        for x in np.linspace(-w*.5+.425,w*.5-.425,round(w/.854)):
            t.instance('Privet3',x,.069,.359,u(-3.,3.),(1.012,1.,.85),u(.0,1.))
    # 露出学生活动的两个普通通行口。人物在接受固定物件相交测试后才加入样片
    for x,y,z,a,key in [(378.,23.16,.111,-161,0),(381.36,-20.17,.111,17,2),(380.491,-19.11,.111,11,5),(315.188,13.513,.112,16,4),(315.998,13.908,.111,-155,3)]:
        g.instance('Student'+str(key),x,y,z,a,u(.944,1.025),u(.0,1.))
    for x,y,a in [(385.6,-23.087,180),(379.11,22.671,153)]:
        g.instance('Bike3',x,y,.11,a,.934,u(.0,1.))

