"""公共教学楼中楼。X 向福万广场，Y 向东楼群。所有尺寸用同一米制基准。
P 定平面，两侧斜拍和旗台正面的照片约束高差。荷载和结构做法未经工程核实。
"""
from modules import *
from midmarks import P
from midservices import mount,terrace,shoulder
F=Frame(-207.13,110.72,-28.08)
H=Frame(191.844,481.421,16.3)
Z=3.418
PAVE=.064
C=2.055
REAR=23.37
STAGE=12.58
HIGH=21.426
LOW=17.566
BEAM=9.469
RIDGE=31.279
EAVE=17.964
BACK=-19.891
FRONT=26.467
WIDTH=14.296
ROOF=lambda x:EAVE+(FRONT-x)*(RIDGE-EAVE)/(FRONT-BACK)
def along(g,a,b,offset=0.):
    f=g.at(*a,direction(a,b))
    return f.at(0,offset),dist(a,b)
def aabb(points):
    return sh.orient_polygons(Polygon(points))
def frontRuns():
    # 用图上实际画出的线作竖面上缘，相邻线间是水平踏面，较大的留空是休息台。
    A=[P[i] for i in range(45373,45396)]+[P[47043]]
    B=[P[i] for i in range(45398,45422)]+[P[47044][1:]]
    return A,B
def pads():
    # 中央榕荫向下连到雨水花坛。沿两条踏步内缘建地植区。
    A,B=frontRuns()
    return aabb([A[-1][1],*P[159058],B[-1][0]])
def plinth():
    return aabb([(26.91,-20.88),P[47119][1],*P[47043],*P[47044][1:],P[46877][1],(26.91,24.9)])
def lane():
    return aabb([(49.02,-19.51),(56.9,-19.1),(57.7,-6.69),(65.84,-6.54),(67.91,-6.27),
        (68.72,-6.26),(68.62,9.97),(57.91,10.45),(56.53,23.46),(49.24,23.75)])
def westway():
    return aabb([(-49.68,-8.015),(-45.59,-8.016),(-27.54,-8.09),(-27.52,12.226),(-45.78,12.15),(-49.79,12.08)])
def hhall():return rect(-.094,-3.196,3.397,3.196)
def gaps():
    # 保留两侧路边停车，中央无障碍净宽留到路缘。
    return union([F.poly(rect(-49.88,-8.17,-34.,12.23)),F.poly(rect(63.,-6.64,69.13,10.22)),H.poly(hhall())])
def exclusion():
    A,B=frontRuns()
    stairs=[aabb([*R[0],*R[-1][::-1]])for R in [A,B]]
    a=union([*stairs,westway(),plinth(),lane(),rect(-25.44,-24.,-12.72,28.1),
       rect(-27.77,-9.32,27.07,13.67),rect(-4.7,-20.82,13.21,24.67),rect(12.3,-19.57,27.79,23.52),
       pads()]).buffer(.257,quad_segs=3)
    from arcfront import no_green
    from entryways import pass_zones
    from teaching_passage import clear
    return pass_zones()+[('T09',clear()),('T04',F.poly(a).union(no_green())),('H08',H.poly(hhall().buffer(.118,quad_segs=3)))]
def link(g,a,b,left,right,h0,h1):
    """沿一段楼梯砌矮挡墙，压顶及拉丝钢栏相互独立。"""
    if dist(a,b)<.023:return
    s,l=along(g,a,b)
    # 用三角和四边面封闭侧面，压顶沿实际坡度倾斜。
    s.box(0,left,-.164,l,right,min(h0,h1)+.111,'retaining')
    for y in (left,right):
        points=[(0,y,h0+.161),(l,y,h1+.161),(l,y,min(h0,h1)+.094),(0,y,min(h0,h1)+.094)]
        if y==left:points.reverse()
        s.quad(*points,'stoneGrey')
    s.beam((0,(left+right)*.5,h0+.165),(l,(left+right)*.5,h1+.165),right-left+.062,.136,'curb')
def caprail(g,nodes,r=.028):
    def up(a,h):return (*a[:2],a[2]+h)
    for j,(a,b) in enumerate(zip(nodes,nodes[1:])):
        if dist(a,b)<.05:continue
        count=max(1,round(dist(a,b)/1.34))
        for i in range(count+int(j==len(nodes)-2)):
            p=lerp(a,b,i/count)
            g.rod(up(p,.183),up(p,1.068),.035,'steel',8)
            g.tube(*p[:2],p[2]+.223,p[2]+.261,.079,'alloy',10)
        for h in (.421,.632,1.064):
            g.rod(up(a,h),up(b,h),r if h>1 else .011,'alloy',8)
def paired(g):
    for j,run in enumerate(frontRuns()):
        n=len(run)-1
        rise=(Z-PAVE)/n
        levels=[PAVE+i*rise for i in range(n+1)]
        resting=[]
        for i,(low,high) in enumerate(zip(run,run[1:])):
            level=levels[i+1]
            step=aabb([*low,*high[::-1]])
            assert step.is_valid
            long=dist(low[0],high[0])>1.8
            if long:resting.append(i)
            g.prism(step,-.161,level,'step',cap='granite'if long else 'step')
            # 金刚砂防滑条和板石的拼缝。上下段的缝位错半格。
            t,w=along(g,*low)
            t.flat(.172,.042,w-.172,.084,level+.004,'stoneGrey')
            t.flat(.172,.092,w-.172,.103,level+.004,'slate')
            for u in np.arange(.081+.031*(i%2),.97,1/9.):
                a=lerp(*low,u);b=lerp(*high,u)
                g.beam((*a,level-.007),(*b,level-.007),.012,.017,'stoneGrey')
            if long:
                for u in (.314,.654):
                    g.beam((*lerp(low[0],high[0],u),level),(*lerp(low[1],high[1],u),level),.017,.008,'stoneGrey')
        assert len(resting)==1
        split=resting[0]
        for side in (0,1):
            pts=[(*run[k][side],levels[k]+(.067 if k in (0,split) else .0))for k in (0,split,split+1,n)]
            for a,b in zip(pts,pts[1:]):link(g,a[:2],b[:2],-.128,.128,a[2],b[2])
            caprail(g,pts)
            if side==j:
                a=pts[-1]
                b=(*P[47119 if not j else 46877][1],Z)
                link(g,a[:2],b[:2],-.117,.117,Z,Z);caprail(g,[a,b])
        # 台阶与下沿小沟，泄水篦居中。楼梯两侧在总图中并非镜像。
        t,w=along(g,*run[0])
        t.box(.217,-.271,PAVE-.084,w-.22,-.096,PAVE+.007,'stoneGrey',cap='iron')
        for x in np.arange(.261,w-.231,.082):
            t.block(x,-.181,PAVE+.006,.022,.132,.008,'alloy')
def patterned(g,region,z,grid,gap,mat='tile',across='stoneGrey'):
    g.prism(region,-.176,z,'concrete',cap=mat)
    g.polygon(region.difference(region.buffer(-gap,join_style='mitre')),z+.003,'granite')
    x0,y0,x1,y1=region.bounds
    for i in range(floor(x0/grid),ceil(x1/grid)):
        x=grid*i
        g.polygon(region.intersection(rect(x-.042,y0-.01,x+.042,y1+.01)),z+.005,across)
    for j in range(floor((y0-C)/grid),ceil((y1-C)/grid)):
        y=grid*j+C
        g.polygon(region.intersection(rect(x0-.01,y-.029,x1+.01,y+.029)),z+.007,across)


def lobby(g):
    # 西口五层框景。P42 可辨的四列、四排白色窗格间隔紧贴两侧褐色墙垛。
    a=-25.41;b=-12.89
    for sig,ya,yb in [(-1,-23.8,-8.08),(1,12.18,27.93)]:
        shell=rect(a,ya,b,yb)
        g.footprint(shell,'西楼梯塔',5,REAR)
        g.prism(shell.buffer(-.424,join_style='mitre'),-.19,REAR-.53,'plinth',cap='roofdark')
        terrace(g,shell,REAR-.53,-1)
        front=g.at(a,yb,-90)
        width=yb-ya
        front.box(0,-.11,-.165,width,.568,3.092,'slab')
        front.box(-.04,-.24,-.186,width+.04,.009,.569,'plinth')
        flank=Bay('slab','pale','whiteframe',('petrol','smoked','gshade','blue','greenGlass'),
                  4.29,.899,.602,.448,.391,4,.256,.145,.023,.46,False,2,.002,True)
        facade(front,width,4,REAR-3.486,flank,3.09,n=3,drains=False)
        front.box(0,-.162,REAR-3.486,width,.61,REAR-2.87,'pale')
        glazed(front,.774,width-.772,.127,REAR-2.89,REAR-1.22,14,1,'alloy',.094,.063,('glass','smoked','gshade'),1,.0)
        front.box(0,-.111,REAR-1.22,width,.583,REAR,'honey',cap='slab')
        front.box(-.044,-.296,REAR-.271,width+.044,.61,REAR+.048,'ivory',cap='stone')
        for x in (.321,width-.321):
            front.block(x,.018,.19,.757,1.43,REAR-.39,'buff')
        for i in range(4):
            z=3.08+((REAR-3.486-3.09)/4)*(i+1)
            front.box(.33,-.292,z-.183,width-.33,-.02,z+.064,'pale')
        outer=ya if sig<0 else yb
        inside=yb if sig<0 else ya
        # 山墙仅保留一条竖缝。内立面向穿楼门洞和大阶梯开门。
        t=g.at(a if sig<0 else b,outer,0 if sig<0 else 180)
        t.box(0,0,-.24,b-a,.57,REAR,'buff',cap='stone')
        t.box(.0,-.137,.1,.291,.41,REAR,'honey')
        t.box(0,-.123,REAR-.233,b-a,.483,REAR+.042,'ivory')
        for j in range(5):
            z=4.08*j+1.79
            glazed(t,b-a-2.13,b-a-1.47,-.043,z,z+2.661,1,2,'grayframe',.123,.071,('smoked','night'),1,.0)
        t=g.at(b if sig<0 else a,inside,180 if sig<0 else 0)
        t.box(0,.021,-.169,b-a,.58,REAR,'honey',cap='pale')
        for j in (0.,b-a):
            t.block(j,-.931,.017,.54,2.052,REAR-.061,'buff')
        t=g.at(b,ya,90)
        facade(t,width,5,REAR-.51,vary(flank,body='buff',frame='alloy',ratio=.714),.0)
        t.box(0,-.091,REAR-.516,width,.63,REAR,'honey',cap='pale')
        for yy in [inside,outer]:
            g.box(a,yy-.145,REAR-.241,b,yy+.145,REAR+.063,'stoneGrey')
    # 额梁与穿楼空间，桥体架空。沿折线留出中间两排窗的竖向进深。
    g.footprint(rect(-27.78,-8.08,b,12.18),'过街门廊及上部教室',3,REAR)
    t=g.at(-25.58,C,-90)
    g.box(-25.64,-8.08,9.744,b+.173,12.18,REAR-.601,'plinth',cap='roofdark')
    for y in (-10.294,10.294):
        t.box(y-.549,-2.272,-.139,y+.549,2.42,REAR+.088,'honey',cap='slab')
        t.box(y-.66,-2.371,.076,y+.66,.257,.57,'plinth')
        t.box(y-.487,-2.376,Z+.287,y+.487,-2.261,REAR-.578,'buff')
    def floorlight(t,z0,z1):
        for j in range(15):
            x=-9.655+j*(19.31/15)
            glazed(t,x,x+19.31/15,-.158,z0,z1,1,2,'grayframe',.148,.081,('smoked','petrol','glass','gshade'),1,.0)
    t.box(-10.9,-.586,9.34,10.9,12.73,9.806,'buff',cap='honey')
    for a,b in [(9.742,13.2),(13.835,16.823)]:
        floorlight(t,a,b)
        t.box(-9.81,-.396,b,9.81,.074,b+.753,'buff')
    t.box(-9.9,-.764,17.474,9.9,.04,18.026,'slab')
    for x in np.arange(-8.95,9.3,1.289):
        t.block(x,-.44,9.832,.156,.416,7.586,'honey')
    for i in range(8):
        t.box(-9.887,-.307,18.113+i*.274,9.887,.03,18.247+i*.274,'alloy')
    t.box(-9.972,-1.823,20.361,9.972,.52,REAR-.339,'honey')
    t.box(-10.95,-2.413,REAR-.536,10.95,2.5,REAR+.112,'honey',cap='pale')
    t.write('中 楼',0,-1.841,21.053,.946,'gold','simkai')
    for x in np.linspace(-8.1,8.1,6):
        t.box(x-.037,-1.864,20.357,x+.037,.16,REAR-.452,'buff')
    # 过街门架的另一面和梁底。吊杆和筒灯有独立立面。
    back=g.at(-12.646,C,90)
    for j in range(3):
        z=9.921+4.261*j
        back.box(-10.121,.036,z,10.121,-.264,z+1.27,'buff')
        glazed(back,-9.416,9.416,-.073,z+1.27,z+4.,15,2,'alloy',.133,.075,('smoked','glass','gshade'),1,.0)
    back.box(-10.121,.05,22.118,10.121,-.25,REAR,'buff',cap='slab')
    for x in (-24.14,-19.362,-14.332):
        g.box(x-.153,-8.09,9.047,x+.153,12.197,9.502,'ivory')
        for y in (-4.428,1.963,8.512):
            g.tube(x,y,8.957,9.078,.221,'grayframe',12)
            g.tube(x,y,8.943,8.976,.183,'light',12)
def wings(g,ochre):
    # 内侧以低层开敞廊相连。向东墙沿 P 46883、46884、47106 的斜线逐段收回。
    colors1=('glass','gshade','petrol','blue','greenGlass','smoked')
    gl=vary(ochre,body='buff',glass=colors1,head=.65,hood=.116,lips=True,quality=2,mull=3,
           ratio=.739,edge=.72,trim='pale',pitch=3.839,ac=.021)
    for sig in (-1,1):
        inside=-8.092 if sig<0 else 12.192
        pts=([(-12.91,-16.865),(-4.691,-16.354),(-4.57,-20.48),(11.825,-19.435),(27.76,-18.48)]
             if sig<0 else[(-12.91,20.93),(-4.82,20.47),(-4.51,24.57),(11.95,23.56),(27.78,22.5)])
        for j in range(3):
            a,b=pts[0 if j==0 else j+1],pts[1 if j==0 else j+2]
            x0,x1=a[0],b[0]
            start=(x0 if j!=1 else pts[1][0],inside)
            end=(x1 if j!=2 else (27.11 if sig<0 else 27.14),inside)
            z=[HIGH-.859,HIGH,STAGE][j]
            patch=aabb([a,b,end,start])
            if j==1:patch=aabb([a,b,end,start,pts[1]])
            g.footprint(patch,'阶梯侧翼' if j else '西端回折',4 if j!=2 else 3,z)
            g.prism(patch.buffer(-.344,join_style='mitre'),-.144,z-.394,'plinth',cap='roofdark')
            terrace(g,patch,z-.394,j)
            rim=patch.difference(patch.buffer(-.412,join_style='mitre'))
            g.prism(rim,z-.565,z,'buff',cap='slate')
            g.prism(patch.boundary.buffer(.076,join_style='mitre'),z-.047,z+.066,'pale')
            t,w=along(g,a,b)if sig<0 else along(g,b,a)
            t.box(-.08,-.021,-.166,w+.06,.639,.561,'plinth')
            if j==2:
                # 公共廊最后一跨与玻璃楼梯塔连接，水平窗缝后退到墙面以内。
                t.box(0,.006,.445,w,.47,z-.549,'buff')
                for v in (4.724,8.896):
                    for x in (2.722,w-3.029):
                        glazed(t,x-.51,x+.51,-.091,v,v+1.423,2,1,'grayframe',.106,.09,colors1,1,.0)
            else:
                facade(t,w,4,z-.823,vary(gl,ratio=.672 if j==1 else .551,ac=.049 if j==1 else .012),.517,n=4 if j else 2,drains=True)
                t.box(0,-.01,z-.861,w,.413,z-.502,'buff')
            t,w=along(g,end,start)if sig<0 else along(g,start,end)
            t.box(-.071,.156,-.142,w+.081,.719,z-.463,'buff')
            for k in range(3 if j<2 else 2):
                baseZ=BEAM if k==1 and j==2 else Z+k*4.281
                t.box(-.08,-.144,baseZ-.07,w+.08,.33,baseZ+.31,'ivory')
                glazed(t,.426,w-.443,.041,baseZ+.693,min(z-.556,baseZ+3.633),max(3,round(w/1.21)),2,'alloy',.134,.075,colors1,1,.006)
                if k==0:
                    x=w*(.713 if j==1 else .421)
                    for y in (-.651,.651):
                        t.box(x+y-.647,-.271,Z+.007,x+y+.647,.061,Z+2.623,'grayframe')
                        glazed(t,x+y-.572,x+y+.572,-.299,Z+.174,Z+2.483,2,1,'alloy',.051,.052,('smoked','petrol'),1,.0)
                        t.rod((x+y*.339,-.395,Z+.943),(x+y*.339,-.395,Z+1.369),.023,'alloy',8)
                elif j==2:
                    shoulder(t,w,Z,BEAM,z,sig)
                else:
                    t.box(.112,-1.56,baseZ-.22,w-.116,.149,baseZ,'ivory',cap='stone')
                    handrail(t,[(.122,-1.483,baseZ),(w-.122,-1.483,baseZ)],.996)
            if j==1:
                # 层级转折处，S42 上下两道深退台校正，东西两侧高墙都封口。
                for side,point,yy in [(1,a,start[1]),(-1,b,end[1])]:
                    S=(point[0],yy)
                    p,d=along(g,point,S)if side*sig>0 else along(g,S,point)
                    p.box(0,-.063,.086,d,.49,z-.24,'buff')
                    p.box(0,-.161,LOW-.23,d,.17,LOW+.091,'slab')
                    for k in range(3):
                        glazed(p,.792+3.327*k,3.419+3.327*k,-.106,LOW+.637,LOW+2.372,3,1,'alloy',.136,.062,colors1,1,.002)
                t,w=along(g,pts[1],a)
                t.box(-.08,-.386,-.174,w+.19,.415,z-.322,'buff')
            elif j==2:
                # 整面端塔玻璃，背后的梯梁和短平台均从门口标高起。
                p,d=along(g,b,end)if sig<0 else along(g,end,b)
                p.box(-.066,.62,-.036,d+.057,1.141,z-.252,'plinth')
                for x in (.181,d-.183):
                    p.block(x,.233,0,.436,.78,z+.104,'honey',cap='pale')
                p.box(.158,-.045,Z-.487,d-.16,.281,Z+.157,'buff')
                p.box(.16,-.024,z-.545,d-.15,.585,z-.163,'honey')
                for i in range(2):
                    q0=Z+.163 if i==0 else BEAM+.065
                    q1=BEAM-.043 if i==0 else STAGE-.407
                    glazed(p,.439,d-.433,.038,q0,q1,8,4 if i==0 else 2,'grayframe',.101,.071,('glass','greenGlass','gshade','blue'),1,.0)
                    p.box(.428,-.152,q1-.199,d-.443,.09,q1+.027,'alloy')
                for j1 in (1,2,3,4):
                    p.block(1.131*j1,.158,Z+.41,.045,.054,z-Z-.532,'steel')
                for z1 in [Z+.493,BEAM-.3]:
                    h=(2.72 if z1<6. else 1.236)
                    p.beam((.71,.226,z1+.04),(d*.465,.226,z1+h),.218,.282,'slab')
                    p.beam((d*.54,.227,z1+h),(d-.701,.227,z1+2*h),.218,.282,'slab')
                    p.box(d*.45,.201,z1+h-.143,d*.56,.347,z1+h+.054,'slab')
            if j==0:g.box(x1-.38,b[1],.39,x1+.155,inside,z-.51,'buff')


def atrium(g):
    # 四柱和白梁在平台上，屋架借两侧支座跨越中部，没有从空气中起步的细杆。
    t=g.at(21.147,C,90)
    for x in [-9.588,-3.181,3.199,9.582]:
        t.block(x,0.,Z-.017,.637,.817,BEAM-Z+.067,'pale')
        t.block(x,.008,Z-.019,.789,.966,.274,'granite')
        t.block(x,0,BEAM-1.313,.883,.972,.757,'slab')
    t.box(-10.286,-.576,BEAM-.901,10.286,7.813,BEAM,'ivory',cap='plaza')
    t.box(-9.954,-.623,BEAM-.864,9.954,-.61,BEAM-.813,'stoneGrey')
    handrail(t,[(-9.56,-.406,BEAM),(9.56,-.406,BEAM)],1.064)
    for j in range(23):
        x=-9.12+j*.832
        t.box(x-.395,-.457,BEAM+.132,x+.398,-.429,BEAM+.918,'balustrade',(0,))
    for x in (-8.957,-4.484,0.,4.484,8.957):
        t.box(x-.074,1.736,BEAM-.982,x+.074,6.972,BEAM-.854,'alloy')
    # 东西贯通的高厅和上部教学空间，前室两侧有凹入门扇。
    h=g.at(13.96,C,90)
    h.box(-10.58,.41,BEAM-.597,10.58,6.213,14.133,'buff',cap='roof')
    h.box(-10.381,-.108,BEAM,10.381,.27,BEAM+.658,'slab')
    glazed(h,-9.521,9.521,.059,BEAM+.658,13.587,14,3,'grayframe',.106,.067,('glass','smoked','gshade'),1,.0)
    back=g.at(7.447,C,-90)
    glazed(back,-9.469,9.469,-.456,BEAM-.27,13.612,14,3,'alloy',.117,.085,('glass','smoked','gshade'),1,.0)
    for sig in (-1,1):
        x=8.64*sig
        h.box(x-.359,-.324,Z-.01,x+.357,5.942,BEAM,'buff')
        h.box(x-1.449,-.437,Z+.088,x+1.442,-.294,6.839,'slab')
        glazed(h,x-1.236,x+1.236,-.465,Z+.114,6.601,4,2,'alloy',.098,.075,('smoked','night'),1,.0)
        handrail(h,[(x-sig*1.107,-.786,Z+.061),(x+sig*1.115,-.786,Z+.061)],.061,3,'steel',False)
        g.box(-12.87,C+sig*8.34,7.389,7.764,C+sig*10.164,7.681,'slab',cap='plaza')
        handrail(g,[(-12.7,C+sig*8.47,7.681),(7.71,C+sig*8.47,7.681)],1.078)
        for x in (-11.98,-5.639,.841,7.318):
            g.block(x,C+sig*8.916,Z-.101,.518,.466,10.917,'pale')
    g.footprint(rect(-12.89,-8.08,21.16,12.21),'二层中庭与过厅',2,14.133)
def truss(g):
    t=g.related('T04Roof','中楼 · 倾斜采光顶、钢弦杆与玻璃',kind='detail',src='midA02、福万A04、P42_643',
        check='宽 28.59 m，斜面水平投影 46.36 m。端标高和分格为三幅影像的估读。')
    # 约 16 道纵缝。下层方钢、斜腹杆、口部天沟及外沿均有真实剖面。
    cols=np.linspace(C-WIDTH,C+WIDTH,17)
    rows=np.linspace(BACK,FRONT,29)
    for i,x in enumerate(rows):
        if i+1<len(rows):
            end=rows[i+1]
            for a,b in zip(cols,cols[1:]):
                t.quad((x,a,ROOF(x)),(end,a,ROOF(end)),(end,b,ROOF(end)),(x,b,ROOF(x)),'balustrade')
        t.beam((x,cols[0],ROOF(x)-.022),(x,cols[-1],ROOF(x)-.022),.078,.111,'alloy')
        if i%4:continue
        low=ROOF(x)-.476
        t.beam((x,cols[0],low+.185),(x,cols[-1],low+.185),.209,.247,'whiteframe')
        for sig in (-1,1):
            y=C+sig*10.91
            mount(t,x,y,i//4,low)
        if i%8==0:
            for j in range(16):
                d1=(x,cols[j],low+.124 if j%2 else low-1.06)
                d2=(x,cols[j+1],low-1.06 if j%2 else low+.124)
                t.rod(d1,d2,.056,'whiteframe',7)
            t.rod((x,cols[0],low-1.06),(x,cols[-1],low-1.06),.087,'alloy',9)
    for j,y in enumerate(cols):
        def pt(a,dz):return (a,y,ROOF(a)+dz)
        t.beam(pt(BACK,.041),pt(FRONT,.041),.164 if j%4==0 else .089,.113,'sash')
        t.beam(pt(BACK,-.098),pt(FRONT,-.098),.112,.179,'grayframe')
        if j in (0,16):
            t.beam(pt(BACK,-.194),pt(FRONT,-.194),.321,.608,'slab')
            t.beam(pt(BACK,.137),pt(FRONT,.137),.39,.053,'sash')
        if j%4==0:
            for a in rows[1:-1:2]:
                t.block(a,y,ROOF(a)+.076,.183,.206,.051,'alloy')
                t.tube(a,y,ROOF(a)+.102,ROOF(a)+.141,.041,'steel',6)
            if j in (0,16):
                t.beam(pt(BACK,.204),pt(FRONT,.204),.062,.088,'alloy')
    t.block(FRONT+.057,C,EAVE-.373,.697,2*WIDTH+.236,.327,'pale',cap='grayframe')
    t.block(FRONT+.368,C,EAVE-.144,.075,2*WIDTH+.411,.202,'slab')
    for y in [C-11.431,C+11.431]:
        t.tube(FRONT+.236,y,STAGE-.454,EAVE-.278,.094,'pipe',10)
        t.tube(FRONT+.236,y,STAGE-.424,STAGE-.089,.171,'slate',12)
        for v in (STAGE+.57,EAVE-1.063):
            t.tube(FRONT+.236,y,v,v+.066,.124,'metal',10)
            t.rod((FRONT+.236,y,v),(FRONT,C+10.91*(1 if y>C else -1),v),.026,'steel',6)
    # 梁下交叉钢索和靠近侧面的检修步道
    for j in range(0,24,8):
        for sign in (-1,1):
            x=rows[j];a=rows[j+4]
            t.rod((a,C+sign*10.91,ROOF(a)-.385),(x,C-sign*10.91,ROOF(x)-.385),.027,'steel',6)
    t.footprint(rect(BACK,cols[0],FRONT,cols[-1]),'钢玻璃顶',0,RIDGE+.18,False)
def gate(g):
    t=g.related('T04Fore','中楼 · 上下平台、东西台阶和树庭',kind='environment',
        src='P45373—45423、46877—47119、159009、159016、159058 + midA02、福万A04')
    A=plinth()
    # 西门厅下的连续石坪，前台露明处为石贴面，台心分缝。
    podium=rect(-27.74,-8.077,27.12,12.19).union(A)
    patterned(t,podium,Z,3.225,.231,'plaza')
    for x in [-25.938,-17.27,-5.882,2.021,10.084,21.057,27.911,33.249]:
        t.flat(x-.131,-7.684,x+.131,11.892,Z+.009,'sandstone')
    for y in (-6.217,10.31):
        t.flat(-27.41,y-.216,34.725,y+.216,Z+.016,'slate')
    a,b=P[47044][0],P[47044][1]
    e,d=along(t,a,b)
    for x in np.arange(.387,d,2.836):
        e.block(x,-.085,-.084,.415,.26,Z+.232,'granite',cap='slab')
        e.box(x+.524,-.061,.238,x+1.774,.104,1.153,'plinth')
        for i in range(7):
            e.box(x+.552,-.113,.298+i*.123,x+1.76,-.041,.378+i*.123,'alloy')
    e.box(.0,-.192,Z-.276,d,.066,Z+.112,'ivory',cap='granite')
    handrail(e,[(.081,.0,Z+.114),(d-.081,.0,Z+.114)],1.032,1.318)
    # 西入口两段，休息平台与车道之间留有行走缓冲。西部各踏面数由总高和坡度推算。
    s=t.at(-40.294,C,-90)
    run=12.613
    xx=9.589;gap=2.033;pitch=(run-gap)/22;dz=(Z-PAVE)/22
    s.stairs(0,0,2*xx,11,dz,pitch,PAVE,rail=False)
    s.box(-xx,11*pitch,-.154,xx,11*pitch+gap,PAVE+11*dz,'step',cap='granite')
    s.stairs(0,11*pitch+gap,2*xx,11,dz,pitch,PAVE+11*dz,rail=False)
    for i in range(22):
        y=i*pitch+(gap if i>10 else .0)
        s.flat(-xx+.131,y+.043,xx-.131,y+.078,PAVE+(i+1)*dz+.002,'stoneGrey')
    # 中央双道扶手。位置据 19 米宽踏段推定。扶手强调红线内这处开口的两段高差。
    for x in (-.16,.16):
        nodes=[(x,y,z) for y,z in [(-.41,PAVE+.004),(.0,PAVE+.062),(pitch*11,PAVE+11*dz),
             (pitch*11+gap,PAVE+11*dz),(run,Z),(run+.468,Z)]]
        for a,b in zip(nodes,nodes[1:]):
            for inc in (.711,1.009):s.rod((*a[:2],a[2]+inc),(*b[:2],b[2]+inc),.044 if inc>.8 else .034,'steel',9)
        for j in (0,3,6,9,11,14,17,20,21):
            y=(j+.452)*pitch+(gap if j>=11 else 0)
            z=PAVE+(j+1)*dz
            s.tube(x,y,z-.026,z+.939,.033,'steel',8)
            s.tube(x,y,z-.021,z+.048,.084,'alloy',10)
        for v in (-.314,11*pitch+.143,11*pitch+gap-.242,run+.326):
            s.tube(x,v,PAVE-.141,(PAVE if v<.0 else Z if v>run else PAVE+11*dz)+1.016,.036,'steel',8)
    for sign in (-1,1):
        nodes=[(sign*xx,y,z) for y,z in [(0,PAVE+.069),(pitch*11,Z*.5+.081),(pitch*11+gap,Z*.5+.082),(run,Z)]]
        for a,b in zip(nodes,nodes[1:]):link(s,a[:2],b[:2],-.166,.166,a[2],b[2])
        caprail(s,nodes)
    patterned(t,westway().intersection(rect(-50.,-10.,-40.273,12.33)),PAVE,3.22,.281,'paver')
    # 消除西口台阶和侧翼间夹缝，地坪仅接到现有路缘。
    for sign in (-1,1):
        ya=sign*xx+C
        t.box(-40.276,ya-.656 if sign<0 else ya,-.172,-27.754,ya if sign<0 else ya+.654,PAVE,'curb',cap='paver')
    paired(t)
    t.footprint(podium,'中楼台基',1,Z)
    t.footprint(rect(-40.294,C-xx,-27.71,C+xx),'中楼西阶',1,Z)
    for r in frontRuns():t.footprint(aabb([*r[0],*r[-1][::-1]]),'中楼东阶',1,Z)
    v=pads()
    soil=Polygon(P[159058]).buffer(-.452,join_style='mitre')
    paved=lane().union(v).difference(soil)
    patterned(t,paved,PAVE,3.448,.237,'paver')
    t.prism(soil,-.21,.203,'soil',cap='mulch')
    kerb=soil.buffer(.346,join_style='mitre').difference(soil)
    t.prism(kerb,-.051,.376,'granite',cap='stone')
    t.prism(soil.buffer(.372,join_style='mitre').difference(soil.buffer(-.029,join_style='mitre')),.368,.441,'slab',cap='granite')
    for y in (-4.937,8.97):
        for x in (41.601,45.819):
            for i in range(4):t.block(x,y+i*.158-.23,.461,2.073,.132,.054,'wood')
            for dx in (-.834,.843):t.block(x+dx,y,PAVE,.132,.592,.411,'alloy')
def build(sc,zone,ochre):
    g=sc.building('T04',zone,'公共教学楼 · 中楼',F,'P+S42+T1+T2+midA02+福万A04+M',
        'P 图上 2、3、4、5 层分段。玻璃顶及门厅高度按三方向照片估读。','总图双翼、两段式外阶、四柱架空廊和斜顶。门窗和钢构节点为拟配','B')
    lobby(g);wings(g,ochre);atrium(g);truss(g);gate(g)
    from teaching_passage import transitions
    transitions(g)
    g.footprint(rect(BACK,C-WIDTH,FRONT,C+WIDTH),'倾斜玻璃顶',0,RIDGE+.18,False)
    h=sc.new('H08Entry','07 文科楼群与环岛','经管楼群东口 · 人行道至首阶石坪',H,kind='environment',
        src='P + 场景路缘',check='通行断面推算，台阶和两侧墙柱不动。')
    patterned(h,hhall(),.062,1.623,.137,'paver')
    h.box(.136,-2.937,.051,.294,2.92,.074,'iron')
    for y in np.arange(-2.92,2.896,.071):h.block(.216,y,.073,.127,.017,.008,'alloy')


def court_tree(sc,st):
    from shoretrees import form_tree
    from botany import tie
    rng=random.Random(792449)
    soil=Polygon(P[159058]).buffer(-.458,join_style='mitre')
    origins=[]
    # 航拍中两团冠交叠，正面旗台机位能看见多支主干。榕、樟作工作假设。
    for j,(kind,x,y,r,fork,R,h,az,n)in enumerate([
        ('banyan',52.921,-.842,.445,1.821,7.35,14.173,187.,9),
        ('camphor',53.752,5.281,.321,2.91,5.799,13.462,56.,8)]):
        x0,y0=F.p(x,y)
        tag='T04Tree'+str(j)
        g=sc.new(tag,'16 植物与水生群落','中楼树庭 · '+['低分杈榕','合冠樟'][j],template=True,style=1,plant=kind)
        t=sc.new(tag+'_end',g.mesh.zone,'中楼坡道末梢叶 '+str(j+1),template=True,style=13,plant='terminal',parent=tag)
        form_tree(g,t,kind,(kind,x0,y0,r,fork,R,h,az,n),92922+j*127,F.a)
        sc.instance(tag,x0,y0,.198,F.a,1.,.824+4.157*j)
        st.plants.append((x0,y0,.198,1.,tag))
        origins.append((x,y))
    tie(sc)
    u=rng.uniform
    count=0
    for j in range(500):
        x,y=u(49.82,56.62),u(-5.95,10.04)
        if not sh.contains_xy(soil,x,y):continue
        r=soil.boundary.distance(Point(x,y))
        if min(dist((x,y),o)for o in origins)<.795:continue
        if r<.213 or (r>1.72 and rng.random()<.595):continue
        key=rng.choice(['BankFern'+str(rng.randrange(5)),'BankSprout'+str(rng.randrange(3))])
        scale=u(.543,1.21)*(.78 if r<.526 else 1.)
        sc.instance(key,*F.p(x,y),.201,u(.0,360.),(scale,scale*u(.748,1.133),scale*u(.68,1.04)),u(.0,9.29))
        count+=1
    sc.info['midcourt']=dict(tree_xy=origins,under=count,datum=[F.x,F.y,F.a],step_id=[45373,45423],glass_z=[EAVE,RIDGE])

