"""第一田径场与致知湖畔素拓。"""
from modules import *
from campus import sector,ribbon
ATH='01 第一田径场'
SU='02 素拓与致知湖'
def goal(s):
    for x in [-3.66,3.66]:
        s.rod((x,0,0),(x,0,2.44),.066,'whiteframe',8)
        s.rod((x,0,2.44),(x,1.4,2.3),.043,'alloy')
        s.rod((x,1.4,2.3),(x,2.2,0),.04,'whiteframe')
        s.rod((x,0,0),(x,2.2,0),.04,'whiteframe')
    s.rod((-3.66,0,2.44),(3.66,0,2.44),.067,'whiteframe',8)
    s.rod((-3.66,2.2,.15),(3.66,2.2,.15),.051,'whiteframe')
    # 上网、后网、两侧。网门中央沿横向有挠度，底部收进斜撑。
    def net(u,v):
        dz=.151*(1.-u*u)
        if v<=.0:
            a=v+1.
            return (3.645*u,1.4*a,2.41-.11*a-dz*a-.138*sin(pi*a))
        belly=.119*sin(pi*v)*(1.-u*u)
        return (3.645*u,1.4+.794*v+belly,2.297-2.161*v-dz*(1.-v))
    def lace(seq,thick=.0037):
        for a,b in zip(seq[:-1],seq[1:]):
            s.rod(a,b,thick,'linen',3)
    for u in np.linspace(-1,1,57):lace([net(u,v)for v in (-1.,-.66,-.33,0.,.329,.671,1.)])
    for v in np.r_[np.linspace(-.91,0,11),np.linspace(.056,1.,18)]:
        lace([net(u,v)for u in np.linspace(-1.,1.,12)],.0056 if abs(v)<.01 else .0038)
    for x in (-3.645,3.645):
        for z in np.linspace(.138,2.277,17):
            s.rod((x,.0,z),(x,2.201-.808*(z-.138)/2.16,z),.0038,'linen',3)
        for y in np.linspace(.13,2.068,16):
            h=2.416-.117*y/1.4 if y<1.4 else 2.314-(y-1.4)*2.172/.8
            s.rod((x,y,.095),(x,y,h),.0038,'linen',3)
        s.tube(x,0.,.005,.133,.088,'alloy',10)
        s.tube(x,2.17,.027,.112,.081,'steel',9)
def race_numbers(s,x,j):
    # 依前版本的位置放样为连续笔画，不引入额外字库。
    data=np.array(glyph('simhei',str(j+1)))
    lo=data.min(axis=(0,1));hi=data.max(axis=(0,1))
    u=((data-(lo+hi)*.5)/(hi-lo))*np.array([.359 if j==0 else .587,1.437])+np.array([x,58.991])
    for a,b,c in u:s.tri((*a,.145),(*b,.145),(*c,.145),'lines')
def goal_drain(g):
    # 按内圆半径和两段直道接出连续排水带，盖板沿程分缝，弧直段共用端点。
    def walk(d,r):
        straight=84.39;arcLen=pi*36.29;length=straight+arcLen
        if d>=2.*length-1.e-7:d=.0
        h=d%length
        if h<straight:x,y=r,h-42.195
        else:
            a=(h-straight)/36.29
            x,y=r*cos(a),42.195+r*sin(a)
        sign=1 if d<length else -1
        return x*sign,y*sign
    length=84.39+pi*36.29
    count=round(length/1.324)
    def cap(d,e,r,b,z,m):
        g.quad((*walk(d,r),z),(*walk(d,b),z),(*walk(e,b),z),(*walk(e,r),z),m)
    for i in range(count*2):
        d=i*length/count;e=(i+1)*length/count
        cap(d,e,36.156,36.46,.125,'steel')
        cap(d+.009,e-.009,36.169,36.427,.132,'coping' if i%11 in (1,4,7) else 'alloy')
        for j in range(8):
            x=d+(e-d)*(j+.51)/8
            cap(x-.026,x+.026,36.218,36.375,.144,'slateblue')
        cap(d+.007,e-.007,36.424,36.464,.143,'whiteframe')
        g.quad((*walk(d,36.464),.112),(*walk(d,36.464),.143),(*walk(e,36.464),.143),(*walk(e,36.464),.112),'pale')
def track(sc):
    # 由 P 45172 和 75916 两个端弧分别最小二乘拟合。外缘 45173 R46.44。
    a=base(180,1000,7.)
    t=a.at(5.44,-.36,.224)
    g=sc.new('S01',ATH,'第一田径场 · 八道环场',t,kind='environment',src='P+B1+M+F1+F2+F3',check='绿地端弧与跑道内线有间距。按400 m常用几何在总图内配准。内线非认证丈量。')
    def stad(r):return LineString([(0,-42.195),(0,42.195)]).buffer(r,quad_segs=55)
    def paint(pts,w=.095,m='paint',z=.119):
        g.polygon(LineString(pts).buffer(w/2,cap_style='flat',join_style='mitre'),z,m)
    g.prism(stad(47.04),-.19,.086,'curb','paver')
    g.prism(stad(46.61),.08,.104,'track','track')
    g.polygon(stad(36.43),.112,'track2')
    g.polygon(stad(35.26).intersection(rect(-35.2,-53.18,35.2,53.18)),.122,'field')
    for j in range(18):
        g.flat(-33.81,-52.5+j*105/18,33.81,-52.5+(j+1)*105/18,.128,'field' if j%2==0 else 'field2')
    for i in range(9):
        r=36.5+i*1.22
        g.polygon(stad(r+.032).difference(stad(r-.032)),.135,'paint')
        for side in [-1,1]:
            if i<8:
                t0=360*(i*1.22-.1 if i else 0)/(36.8+max(i-.05,0)*1.22)
                x,y=polar(r+.61,180+t0)
                s=g.at(x*side,(-42.195+y)*side,180+t0+(180 if side<0 else 0))
                s.flat(-.612,-.04,.612,.03,.141,'lines')
                for k in (7,18,31,55):
                    x,y=polar(r+.61,180+t0+k)
                    g.at(x*side,(-42.195+y)*side,t0+k).flat(-.22,-.06,.22,.06,.14,'traffic')
    for sig in [-1,1]:
        s=g if sig>0 else g.at(0,0,180)
        s.flat(-46.31,41.91,-36.56,68.01,.112,'track')
        for i in range(9):
            x=-36.5-i*1.217;s.flat(x-.027,41.98,x+.027,68.01,.135,'paint')
        for yy in [-42.22,57.78,67.78]:s.flat(-46.33,yy,-36.42,yy+.103,.137,'paint')
        for j in range(8):
            sx=-36.97-j*1.22
            race_numbers(s,sx,j)
        s.flat(-50.75,-35.12,-47.67,35.4,.094,'track2')
        s.flat(-49.61,-29.01,-48.47,34.52,.128,'track')
        s.flat(-50.74,-42.19,-47.64,-34.29,.103,'sandstone')
        s.flat(-50.49,-41.91,-47.84,-34.61,.13,'straw')
    # 105 × 68 m 球场，禁区和球门独立
    green='lines'
    paint([(-33.91,-52.5),(33.91,-52.5),(33.91,52.5),(-33.91,52.5),(-33.91,-52.5)],.142,green,.148)
    paint([(-33.91,0),(33.91,0)],.124,green,.148)
    paint(arc(0,0,9.15,0,360,58),.119,green,.148)
    g.tube(.0,.0,.139,.153,.19,'lines',12)
    for sig in (-1,1):
        for w,d in [(20.16,16.5),(9.16,5.5)]:
            paint([(-w,52.5*sig),(-w,(52.5-d)*sig),(w,(52.5-d)*sig),(w,52.5*sig)],.126,green,.148)
        paint(arc(0,41.5*sig,9.15,-143*sig,-37*sig,24),.113,green,.148)
        g.tube(0,41.5*sig,.139,.155,.17,green)
        for x in [-33.91,33.91]:
            p=0 if x<0 else 90
            paint(arc(x,52.5*sig,1.,(-p)*sig,(-p-90)*sig,12),.103,green,.148)
        goal(g.at(0,52.5*sig,0 if sig>0 else 180,.123))
    goal_drain(g)
    sc.info['track']={'source':'P 45172/75916/45173','p_center_local':(5.44,-.36),'inner_radius_nominal':36.5,'straight_nominal':84.39,'lane_count':8,'lane1':84.39*2+tau*36.8}
    sc.info['track_area']=sh.to_wkt(t.poly(stad(49.24)),rounding_precision=3)
    # 西侧主席台和两座露天看台
    g=sc.building('S02',ATH,'第一田径场 · 主席台',t.at(-49.29,0,90.),'P+B1+M+F1+F2','图面约32 × 16 m，主台及遮雨顶参照校运会正照','钢架薄檐、后墙、阶梯和球场界面。未搭设运动会临时舞台和横幅','B')
    g.footprint(rect(-16.,0,16.,15.9),'主看台',1,10.96)
    g.box(-16.,-.12,-.15,16.,15.8,2.38,'ivory',cap='plaza')
    g.box(-15.82,13.92,2.38,15.82,15.7,9.29,'latte',cap='roof')
    g.panel(-13.51,13.51,13.81,3.52,8.51,'porcelain')
    for side in [-1,1]:
        g.stairs(17.29*side,-.23,2.34,14,.17,.43)
        for y in [2.28,13.29]:g.block(15.42*side,y,2.1,.43,.56,7.42,'whiteframe')
        g.block(15.49*side,10.21,2.31,.68,8.24,6.95,'ivory')
        g.box(16.01*side if side>0 else -18.38,5.87,0,18.38 if side>0 else -16.01,13.4,2.41,'plinth',cap='plaza')
    for j in range(5):
        y=4.36+1.46*j;z=2.38+.32*j
        g.box(-14.21,y,2.13,14.21,y+1.43,z+.31,'step')
        for col in range(37):
            if col in [9,18,27]:continue
            g.block(-13.09+col*.731,y+.64,z+.47,.52,.44,.22,'garnet')
            g.block(-13.09+col*.731,y+.83,z+.62,.52,.083,.35,'red')
    handrail(g,[(-15.91,.23,2.41),(15.91,.23,2.41)],1.06,1.3,'metal')
    for j in range(12):
        y=-.74+j*1.46;z=lambda v:10.66-((v-6.)/9.7)**2*1.52
        g.quad((-17.,y,z(y)),(17.,y,z(y)),(17.,y+1.46,z(y+1.46)),(-17.,y+1.46,z(y+1.46)),'rooflight')
        g.beam((-17.,y,z(y)),(17.,y,z(y)),.23,.29,'terra' if j==0 else 'alloy')
        for x in [-16.82,-15.4,-10.,-6.,-2.,2.,6.,10.,15.4,16.82]:
            g.beam((x,y,z(y)-.16),(x,y+1.46,z(y+1.46)-.16),.14,.27,'whiteframe')
    for n,y in enumerate([-31.78,31.43]):
        g=sc.building('S0%d'%(n+3),ATH,'田径场'+('南' if n==0 else '北')+'侧观众席',t.at(-49.05,y,90),'P+B1+F1+F3','图示约24米。阶数和局部蓝顶按照片','独立露天席位。座位色、遮阳构造为估算','C')
        g.footprint(rect(-12.5,0,12.5,7.9),'观众席',1,4.88)
        for yy in range(9):
            z=yy*.387
            g.box(-12.5,.8*yy,-.17,12.5,.8*yy+.8,z+.38,'concrete',cap='pale')
            for k in range(34):
                if k not in (0,1,16,17,32,33):
                    g.block(-11.91+k*.721,.8*yy+.47,z+.37,.562,.45,.19,'teal' if yy>4 else 'beige')
        handrail(g,[(-12.41,7.1,3.53),(12.41,7.1,3.53)],.98)
        if n==0:
            for x in [-12.24,-7.44,-2.44,2.44,7.44,12.24]:
                for yy in [2.5,7.28]:g.block(x,yy,.12,.21,.21,5.92+.2*yy,'ivory')
            skin_roof(g,-12.53,.03,12.5,7.82,6.011,7.63,'cobalt','alloy',10,5)
    # 南侧入口是低门架，未与 P 上重叠的拟建 7 层科研楼混用
    g=sc.building('S05',ATH,'第一田径场南口与管理用房',t.at(0,-92.61,180),'B1+M+F3','按图示宽度和比赛背景照片估，2层门架，1层小房','位置及式样有证据。与规划科研楼范围叠合，现状待现场复核','C')
    for x in [-5.33,5.33]:
        blockhouse(g,x,0,4.03,5.85,2,7.44,Bay('beige',ratio=.53,ac=.0),plant=0)
    g.box(-5.18,-2.89,4.52,5.18,2.89,7.42,'beige',cap='roof')
    ribbon(g,-3.01,3.01,4.96,6.72,4,1,-2.91,'petrol')
    blockhouse(g,16.72,1.7,18.01,8.23,1,4.28,Bay('stone'),door=0,plant=0,label='管理用房')
    g=sc.new('S06',ATH,'运动场灯架、围网与沙坑',t,kind='environment',src='M+F1+F2+F3')
    for x in [-52.11,51.48]:
        for y in [-51.7,52.7]:
            g.tube(x,y,.1,24.8,.324,'ivory',10,.188)
            s=g.at(x,y,direction((x,y),(0,0))+90)
            s.block(0,0,23.67,5.41,.28,2.57,'alloy')
            for i in range(6):
                for j in range(3):
                    s.block(-2.26+i*.91,-.24,23.84+.799*j,.72,.51,.67,'grayframe')
                    s.panel(-2.56+i*.91,-1.98+i*.91,-.52,23.94+.799*j,24.44+.799*j,'silvergrey')
    for a,b in [((51.44,-65.),(51.44,60.11)),((-48.,49.),(-48.,70.)),((-48.,-65.),(-48.,-49.))]:
        handrail(g,[(*a,.04),(*b,.04)],1.68,3.15,'green')
    for sig in [-1,1]:
        for start,stop in [(12,79),(101,168)]:
            pts=[(x,y*sig,.09)for x,y in arc(0,42.,48.03,start,stop,22)]
            handrail(g,pts,1.71,3.2,'green')


def sutuo(sc):
    f=base(298,993,10)
    g=sc.building('S07',SU,'俊枝楼 · 临水弧廊',f,'P+M+B1+F4+bird_15','前沿由 P 77484 圆弧拟合，4层。两端收口、钢架和分格依校图估算',
                  '两段弧接入口，南侧临水台基，浅色屋盖。外墙颜色及玻璃开间为推算','C')
    # 以南立面檐线及背侧台阶定外弧，约75.6m 长
    sector(g,(25.86,68.26),52.03,61.27,-135.24,-60.56,4,16.79,'cloud','paver','主楼正弧',25,'aqua')
    for aa in np.linspace(-127.5,-75.88,11):
        p=g.at(25.86,68.26,aa+90)
        p.block(0,-55.43,16.92,.31,.36,2.74,'whiteframe')
        p.block(0,-58.91,16.93,.34,.41,2.82,'whiteframe')
        p.block(0,-57.07,19.61,.43,5.53,.36,'ivory')
    for r in [55.41,58.86]:
        g.strip([(*p,19.61)for p in arc(25.86,68.26,r,-127.79,-75.71,24)],.28,.32,'ivory')
    for i in range(2):
        x=14.29+i*21.79
        g.block(x,13.3,16.87,3.9,3.87,2.07,'beige',cap='roof')
    for a in [-125.,-117.,-109.,-101.,-93.,-85.,-77.]:
        p=g.at(25.86,68.26,a+90)
        p.tube(0,-60.71,-1.67,.23,.47,'plinth')
    t=g.at(25.86,68.26,-10.5)
    t.write('俊枝楼',0,-61.38,14.36,.94,'gold','simkai')
    from courtyard import cover
    cover(g)
    g=sc.building('S08',SU,'素拓中心 · 后环及西入口',f,'P+M+B1+bird_15','P 77461、77462、77497折线。后弧2层，西入口3层','门廊、台阶与内庭。内庭按航拍露天树冠复建，底标高、是否有部分架空暂不确定','C')
    sector(g,(9.74,4.22),34.56,42.19,22.,142.18,2,8.63,'khaki','roof','后环',21,'petrol')
    sector(g,(9.74,4.22),26.34,41.32,141.8,195.72,3,12.73,'khaki','roof','西侧',14,'greenGlass')
    sector(g,(9.74,4.22),27.83,41.32,195.72,215.,2,8.58,'beige','roof','短翼',7,'gshade')
    blockhouse(g,-35.42,7.93,10.08,21.32,3,12.51,Bay('beige',ratio=.79),label='西入口',door=3,letters='大学生素质拓展中心',plant=0)
    g.flat(-48.,-3.,-33.97,20.48,.12,'plaza')
    g.box(-13.64,21.43,.15,34.41,34.43,.27,'step',cap='plaza')
    from courtyard import inner,hall
    p=Polygon([(-14.67,26.41),(-8.66,32.48),(1.83,37.56),(13.1,38.99),(22.16,36.79),(31.76,31.21),(38.83,21.03),(32.88,17.14),(16.54,16.86),(.6,22.91)])
    inner(g,p)
    g=sc.building('S09',SU,'素拓中心 · 圆厅',f.at(12.31,1.92),'P+B1+M+bird_15+bird_16','图上约19 m直径、2层。管柱和幕墙依校图估','两侧轻桥与圆形出挑。窗下实墙高度为暂估','B')
    g.footprint(Point(0,0).buffer(9.74),'圆厅',2,8.59)
    g.tube(0,0,-1.56,.17,8.57,'plinth',40)
    g.tube(0,0,.17,8.45,9.47,'gshade',44)
    for z in [.07,4.06,8.16]:g.tube(0,0,z,z+.47,9.95,'porcelain',46,cap=True)
    g.tube(0,0,8.62,8.73,9.6,'rooflight',44)
    for aa in np.linspace(0,360,39,endpoint=False):
        p=g.at(*polar(9.49,aa),aa+90)
        p.block(0,0,.1,.16,.26,8.3,'alloy')
        for z in [1.01,5.14]:p.block(0,0,z,1.56,.156,.145,'alloy')
    hall(g)
    g=sc.building('S10',SU,'致知湖 · 水上亭及栈道',f,'P+B1+M+bird_15+bird_16','图面2层。桩基、桥面、栏杆及小亭高度估算','岸线处的弧栈道、下水台阶。亭顶细部待核','C')
    g.footprint(rect(8.,-32.88,13.16,-26.47),'水亭',2,7.87)
    g.box(4.2,-35.96,-.24,18.02,-22.31,.18,'mooring',cap='deck')
    for x in [8.41,13.11]:
        for y in [-32.41,-26.98]:
            g.block(x,y,-1.79,.43,.43,9.42,'ivory')
    for z in [3.69,7.53]:g.box(7.42,-33.17,z,14.22,-26.31,z+.32,'pale',cap='roof')
    for z in [.18,4.01]:handrail(g,[(8.21,-27.53,z),(8.21,-32.81,z),(13.37,-32.81,z),(13.37,-27.53,z)])
    for pts,width in [([(-17.,6.23),(5.78,3.47)],2.47),([(-19.1,-14.12),(-14.7,-19.28),(-6.19,-25.17),(.3,-27.81),(8.62,-29.92)],2.3),
                      ([(11.,-5.1),(10.83,-10.06),(3.62,-11.09),(1.22,-12.48),(4.7,-16.26),(.82,-19.76),(1.72,-26.54)],1.71)]:
        path=LineString(pts)
        g.prism(path.buffer(width*.5,join_style=2,cap_style=2),-.21,.17,'wood','deck',True)
        for u in [-1,1]:
            s=path.offset_curve(u*width*.468,join_style=2)
            handrail(g,[(x,y,.18) for x,y in s.coords],.94,1.3,'metal')
        for d in np.arange(.2,path.length,4.5):
            p=path.interpolate(d)
            g.tube(p.x,p.y,-1.87,.01,.33,'mooring',8)
    g.box(15.7,-34.07,-.45,20.07,-26.78,.02,'wood',cap='deck')
    t=g.at(20.1,-30.51,90.)
    t.stairs(0,-3.07,6.5,9,.147,.344,-1.3,m='wood',rail=False)

