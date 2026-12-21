"""旗山图书馆屋面。坐标沿用 L01 基点。支座、板缝、检修通道是摄影推定。
南馆、北馆、玻璃格架和北馆绿化各自分离，实景对位见 roofsurvey。
"""
from geo import *

# x、y、玻璃平均高度、两向半跨、相对转角。四个机位联合拟合后取到厘米。
from reading_vault import GRID,G,DELTA
LID=(*G.p(*DELTA),25.04,19.74,18.35,GRID[2])
X,Y,Z,A,B,YAW=LID
LIDF=Frame(X,Y,YAW)
# LS06、LS03 共用屋盖拟合机位。外围格廊踏面约 23.02，内机房地面约低 1.8 m。
# 图中空调外机底高和小间进深不可同时唯一确定，复核见 deckcheck.py。
SOUTH=21.203
GALLERY=23.02
WEST=8.94
NORTH=18.50

def screen(s,h,H,d,stations):
    # 两条纵梁夹着略斜的条状遮阳板。框缘分跨，避免整块铺成铁丝网。
    y0=-d-.566;y1=.57
    for y in (y0,y1):
        s.box(stations[0]-.448,y-.152,H-.692,stations[-1]+.416,y+.171,H-.093,'steel',cap='grayframe')
        s.box(stations[0]-.46,y-.178,H-.13,stations[-1]+.429,y+.187,H+.016,'metal',cap='coping')
        s.box(stations[0]-.436,y-.165,H-.597,stations[-1]+.397,y+.184,H-.574,'iron')
    for x in stations:
        s.box(x-.326,y0-.168,H-.658,x+.326,2.789,H-.161,'steel')
        s.box(x-.272,y0-.143,H-.151,x+.272,y1+.174,H+.011,'metal',cap='coping')
        s.box(x-.214,1.51,H-.49,x+.214,2.762,H-.149,'steel',cap='iron')
        for u in (-.196,.196):
            s.block(x+u,y1,H+.009,.041,.041,.042,'silver')
    for j,(lo,hi) in enumerate(zip(stations,stations[1:])):
        a,b=lo+.28,hi-.28
        if b<=a:continue
        for y in (y0+.261,y1-.261):
            s.box(a,y-.065,H-.315,b,y+.054,H-.147,'iron')
        n=max(4,round((b-a)/.466))
        for i in range(n):
            x=a+(i+.54)*(b-a)/n
            # 翼板的上缘与侧面都有真实厚度。
            s.box(x-.064,y0+.103,H-.284,x+.052,y1-.096,H-.053,'steel',cap='eave')
            s.quad((x-.108,y0+.104,H-.047),(x+.069,y0+.104,H-.077),
                   (x+.069,y1-.098,H-.077),(x-.108,y1-.098,H-.047),'metal' if i%3 else 'iron')
    s.box(stations[0],2.286,H-.444,stations[-1],2.728,H-.196,'steel',cap='metal')
    for x in stations:
        s.block(x,2.502,H-.45,.832,.568,.296,'steel')
        s.block(x,2.502,h+.487,.853,.647,.137,'plinth')

def tiled(g,poly,h,origin,pitch=5.41):
    """水泥屋面的分仓缝、防水卷材收口与压边。沿各翼转向。"""
    a,b,c=origin
    f=Frame(a,b,c)
    inv=Frame(*f.local(0.,0.),-c)
    region=inv.poly(poly)
    t=g.at(a,b,c)
    edges=region.buffer(-.21,join_style='mitre')
    t.polygon(region.difference(edges),h+.013,'slate')
    t.polygon(edges.difference(edges.buffer(-.13,join_style='mitre')),h+.014,'stoneGrey')
    x0,y0,x1,y1=edges.bounds
    for i in range(floor(x0/pitch),ceil(x1/pitch)+1):
        x=i*pitch
        t.polygon(edges.intersection(rect(x-.053,y0,x+.061,y1)),h+.019,'roofdark')
        t.polygon(edges.intersection(rect(x-.012,y0,x+.018,y1)),h+.023,'plinth')
        for j in (1,2,3):
            u=x+j*pitch/4.
            t.polygon(edges.intersection(rect(u-.009,y0,u+.009,y1)),h+.009,'paver')
    for i in range(floor(y0/pitch),ceil(y1/pitch)+1):
        y=i*pitch
        t.polygon(edges.intersection(rect(x0,y-.042,x1,y+.06)),h+.017,'roofdark')
        t.polygon(edges.intersection(rect(x0,y-.009,x1,y+.016)),h+.021,'plinth')
        for j in (1,2,3):
            u=y+j*pitch/4.
            t.polygon(edges.intersection(rect(x0,u-.009,x1,u+.011)),h+.008,'paver')
    # 收水篦沿转折放置，侧边留一道浅色修补痕。
    for i in range(ceil(edges.exterior.length/11.64)):
        p=edges.exterior.interpolate(i*11.64)
        q=edges.exterior.interpolate(i*11.64+.16)
        s=t.at(p.x,p.y,direction((p.x,p.y),(q.x,q.y)))
        s.block(0,.0,h+.022,.528,.294,.013,'steel')
        for r in range(8):s.block(-.219+.061*r,.0,h+.034,.023,.287,.012,'metal')

def units(g,x,y,h,n,tall=1.09,pitch=1.48):
    for j in range(n):
        t=g.at(x+pitch*j,y,0,h)
        for a in (-.412,.402):
            t.block(a,.0,.0,.181,.813,.148,'concrete',cap='slate')
            t.block(a,.0,.147,.127,.733,.041,'ink')
        t.block(.0,.0,.18,1.071,.649,tall,'ac',cap='grayframe')
        t.block(.0,.0,tall+.174,1.093,.669,.053,'sash',cap='coping')
        t.block(-.119,-.334,.271,.659,.041,tall-.173,'vent')
        for i in range(12):
            t.block(-.119,-.367,.298+i*(tall-.224)/11,.654,.058,.027,'grayframe')
        for a in (-.351,.025,.16):t.block(a,-.382,.249,.021,.039,tall-.141,'sash')
        t.block(.409,-.334,tall-.039,.182,.021,.063,'cobalt' if j%2 else 'steel')
        for i in range(10):
            t.block(.543,.01,.359+i*(tall-.294)/10.,.016,.397,.034,'iron')
        for b,k in ((.21,'steel'),(.147,'linen')):
            t.rod((.512,b,.421),(.678,b,.378),.047,k,7)
            t.rod((.678,b,.378),(.68,b,.101),.047,k,7)
            t.rod((.68,b,.101),(.68,1.612,.101),.047,k,7)

def boxroom(t,x0,x1,y,h,top,depth,door):
    # 凸出的检修间，有小门、通风口、女儿墙和低坡泛水。
    u=t.at(x0,y)
    w=x1-x0;d=depth
    u.box(0.,-d,h,w,.085,top-.083,'whiteframe',cap='roofdark')
    u.box(-.093,-d-.083,top-.119,w+.085,.231,top+.073,'sash',cap='slate')
    u.box(-.096,-d-.151,top-.176,w+.084,-d-.032,top-.088,'steel')
    u.box(-.03,-d-.037,h+.481,w+.027,-d+.092,h+.536,'grayframe')
    for xx in (.114,w-.114):
        u.tube(xx,-d-.122,h+.031,top-.149,.071,'grayframe',10)
        for z in np.arange(h+.568,top-.218,1.17):u.block(xx,-d-.099,z,.179,.185,.042,'steel')
    for x in (.0,w):u.block(x,-d/2,top+.071,.132,d+.162,.112,'coping')
    u.block(w/2,-d,top+.071,w,.157,.117,'coping')
    u.box(-.02,-d-.072,h+.025,w+.025,-d+.023,h+.433,'plinth',cap='metal')
    for x in (.019,w-.023):
        u.block(x,-.5*d,h+.02,.103,d+.071,.431,'plinth',cap='iron')
    n=max(2,round(w/1.36))
    for i in range(n+1):
        x=w*i/n
        u.block(x,-d-.02,h+.436,.024,.054,top-h-.543,'alloy')
    if door:
        u.box(.448,-d-.109,h+.08,1.637,-d,top-.228,'metal')
        u.box(.536,-d-.131,h+.122,1.552,-d-.097,top-.307,'grayframe')
        for j in range(6):u.block(1.041,-d-.136,h+.419+.057*j,.689,.034,.034,'iron')
        u.block(1.428,-d-.17,h+.919,.045,.069,.12,'silver')
        u.block(1.06,-d-.239,h+.018,1.63,.421,.101,'paver')
    else:
        for j in range(6):u.block(w-.812,-d-.043,top-.472+j*.048,.872,.059,.031,'metal')

def curbside(s,w,ext,which):
    # 长边沿 x 正向，南馆屋面位于负 y。上返墙与采光顶下方有连续的低窗。
    t=s.at(0,-ext)
    h=SOUTH
    b=Z+.19
    t.box(-w,-4.16,h-.289,w,.571,h+.007,'pale',cap='rooflight')
    t.box(-w,.0,17.781,w,.359,b-.51,'whiteframe')
    t.panel(-w,w,-.026,b-.516,b-.029,'smoked')
    t.box(-w,-.043,b-.074,w,.219,b+.067,'sash')
    t.box(-w,-.038,h-.025,w,.014,h+.343,'plinth')
    for x in np.linspace(-w+.052,w-.043,round(2*w/1.373)+1):
        t.block(x,-.021,h,.035,.052,b-h-.071,'alloy')
        t.block(x,-.043,b-.513,.059,.09,.452,'metal')
    for z,dep in [(h+.241,-.136),(h+.316,-.157)]:
        t.rod((-w+.742,dep,z),(w-.543,dep,z),.031,'metal',8)
    for x in (-w+.661,w-.632):
        t.tube(x,-.119,h+.06,b-.119,.073,'grayframe')
        t.rod((x,-.111,b-.119),(x,.167,b+.023),.071,'grayframe')
        for z in [h+.451,b-.314]:t.tube(x,-.119,z,z+.049,.103,'steel')
    if which=='sw':
        boxroom(t,-w+.28,-7.29,.02,h,b+.187,3.328,False)
        boxroom(t,6.15,15.67,.01,h,b+.071,3.418,True)
        for x,y,n in [(-3.61,-1.268,2),(2.886,-1.237,1),(13.704,-4.219,1)]:
            units(t,x,y,h+.019,n,.806)
        units(t,3.61,-10.707,h+.029,2,1.38,1.951)
        for x in [-3.54,-2.11,2.917]:
            t.block(x,-1.516,h+.163,.379,.251,.118,'steel')
            t.tube(x+.287,-.581,h+.057,h+.614,.035,'sash',6)
        for x in [4.887,5.351]:
            t.block(x,-6.811,h+.018,.127,7.919,.201,'plinth')
            t.rod((x,-2.97,h+.267),(x,-10.71,h+.267),.062,'alloy',7)
            for i in range(7):
                t.block(x,-3.112-1.113*i,h+.208,.181,.072,.116,'steel')
        for y in (-5.26,-8.97,-11.865):
            t.block(4.958,y,h+.01,2.822,.561,.059,'concrete')
            t.block(4.921,y,h+.072,2.779,.512,.039,'paver')
        t.block(5.121,-6.814,h+.043,.328,7.943,.116,'metal',cap='alloy')
    else:
        boxroom(t,-w+.151,-10.404,.038,h,b+.089,2.189,True)
        boxroom(t,10.071,w-.431,.017,h,b+.277,2.715,False)
        units(t,-7.061,-1.411,h+.029,2,.931)
        units(t,4.464,-1.477,h+.03,3,.988)
    # 侧缘两端挡风石板，坡口朝天棚。
    for x in (-w+.118,w-.118):
        t.block(x,.368,h-.111,.227,1.021,b-h+.591,'lib',cap='coping')

def south(g,p):
    t=g.related('L01Deck','南馆 · 检修屋面及防水收边',kind='detail',src='P+LS03+LS06+鸟03')
    tiled(t,p,SOUTH,(-1.62,-31.044,-45.34),5.327)
    # 照片上两翼各有错位的小设备房，避开外侧的遮阳廊。
    s=t.at(X,Y,YAW)
    curbside(s,A,B,'sw')
    curbside(s.at(0,0,90),B,A,'se')
    v=t.at(-1.82,-61.128,0,z=GALLERY-SOUTH)
    v.block(0,.51,SOUTH+.048,8.717,3.433,2.569,'lib',cap='roof')
    v.block(0,.497,SOUTH+2.607,8.98,3.571,.14,'coping',cap='slate')
    for j in range(10):
        v.block(.0,-1.209,SOUTH+.861+j*.11,6.66,.127,.073,'vent',cap='alloy')
    for x,sig in ((-.5,-1),(.4,1)):
        v.block(x+sig*5.11,.971,SOUTH+.019,1.68,1.29,.212,'paver')
        v.block(x+sig*5.11,.971,SOUTH+.215,1.529,1.182,.895,'grayframe',cap='sash')
        for b in range(6):
            v.block(x+sig*5.11,.391,SOUTH+.31+b*.122,1.511,.187,.071,'vent')


# 西翼绿屋面的弧线采用 P 的内院弧，相片 LS06 可见绿化、曲边低墙及深色小径。
def garden_arc():
    p=[]
    for a in np.linspace(.0,pi/2.,48):
        p.append((-12.34-28.36*cos(a),10.11+28.077*sin(a)))
    return LineString(p)
def garden_field():
    return Polygon([*garden_arc().coords,(-12.34,22.53),(-24.13,10.11)])
def north(g,p,n):
    key='L02North' if n==4 else 'L02Garden'
    name='北馆 · 检修平台与设备' if n==4 else '西翼 · 曲墙花台和屋面花园'
    t=g.related(key,name,kind='detail',src='P+LS06+鸟03')
    if n==4:
        tiled(t,p,NORTH,(8.26,9.295,-44.47),4.794)
        r=t.at(8.18,33.47,-44.47)
        units(r,-1.384,.0,NORTH+.024,3,1.034,1.749)
        units(r,5.401,.0,NORTH+.024,2,1.188,1.571)
        r.block(2.161,1.352,NORTH+.05,18.411,.493,.228,'metal',cap='grayframe')
        return
    tiled(t,p,WEST,(-25.04,10.21,45.34),5.21)
    # 博学厅两层上方的露台，只在图示斜边与弧形绿地间作花带。
    arc=garden_arc()
    f=garden_field()
    inner=f.buffer(-.357,join_style='mitre')
    t.prism(f,WEST-.13,WEST+.235,'granite',cap='paver')
    t.prism(inner,WEST+.222,WEST+.281,'soil',cap='soil')
    turf=f.buffer(-1.126,join_style='mitre')
    t.prism(turf,WEST+.26,WEST+.309,'grassdark',cap='lawn')
    border=arc.buffer(.174,cap_style='flat')
    t.prism(border,WEST-.051,WEST+1.016,'lib',cap='concrete')
    t.prism(border.buffer(.039,join_style='mitre'),WEST+1.015,WEST+1.116,'slab',cap='coping')
    for a,b in zip(list(f.exterior.coords)[47:],list(f.exterior.coords)[48:]):
        t.beam((*a,WEST+.399),(*b,WEST+.399),.34,.828,'granite')
        t.beam((*a,WEST+.882),(*b,WEST+.882),.39,.144,'lib')
    for i,(a,b) in enumerate(zip(arc.coords,list(arc.coords)[1:])):
        if i%2==0:
            t.block(a[0],a[1],WEST+.413,.281,.281,.676,'lib')
        t.beam((*a,WEST+.191),(*b,WEST+.191),.72,.176,'soil')
        t.beam((*a,WEST+.257),(*b,WEST+.257),.382,.136,'plinth')
    # 屋面退让区保留检修路与狭长的种植槽。
    band=arc.buffer(1.49).difference(f).difference(border).intersection(p.buffer(-.378))
    t.prism(band,WEST+.166,WEST+.314,'granite',cap='soil')
    skirt=arc.buffer(1.617).difference(arc.buffer(1.482)).difference(f).intersection(p.buffer(-.421))
    t.prism(skirt,WEST+.02,WEST+.58,'lib',cap='slab')
    t.polygon(arc.buffer(2.531).difference(arc.buffer(1.663)).difference(f).intersection(p),WEST+.031,'paver')

def planting(sc):
    if 'Mondo1' not in sc.mesh:return
    rng=random.Random(728066)
    u,ch=rng.uniform,rng.choice
    t=base(435,790,16.08)
    n=0
    def place(k,x,y,z,s):
        nonlocal n
        f=t.p(x,y,z)
        sc.instance(k,*f,u(0,360),(s*u(.87,1.19),s*u(.84,1.13),s*u(.83,1.21)),u(.1,1))
        n+=1
    for j in range(68):
        a=(j+u(.36,.85))/68*pi/2.
        r=u(28.86,29.47)
        k=ch(['Bush','Scrub1','Scrub0','Garden','Boug4','Bush','Scrub1']) if j%7 not in (3,4) else ch(['Boug3','Garden'])
        place(k,-12.34-r*cos(a),10.11+(r-.283)*sin(a),WEST+.285,u(.39,.691))
        if j%5 not in [0,4]:
            r=u(27.41,27.71)
            place(ch(['Garden','Bush','Scrub0']),-12.34-r*cos(a),10.11+(r-.283)*sin(a),WEST+.237,u(.218,.492))
    f=garden_field().buffer(-.362)
    for j in range(114):
        a=u(0.,pi/2.);r=u(26.93,27.82)
        x=-12.34-r*cos(a);y=10.11+(r-.283)*sin(a)
        if f.contains(Point(x,y)):place(ch(['Mondo1','Mondo4','Mondo2']),x,y,WEST+.269,u(.51,1.218))
    for x,y,dx,dy in [(-39.64,10.723,14.296,.0),(-24.399,10.934,11.41,12.08),(-13.05,23.314,.0,13.341)]:
        for a in np.linspace(.0,1.,24):
            X=x+a*dx+u(-.253,.211);Y=y+a*dy+u(-.213,.233)
            if f.contains(Point(X,Y)):
                place(ch(['Bush','Scrub1','Scrub0','Mondo2','Garden','Boug3']),X,Y,WEST+.26,u(.31,.581))
    sc.info['L02terrace']={'count':n,'area_m2':round(garden_field().area,2)}

def skylight(g):
    # 四个角按图像估计。净跨范围内，主桁架下弦留出东西通视口。
    a=g.at(X,Y,YAW)
    def ht(y):return Z-y*.013
    from reading_vault import structure
    structure(g)
    # 夹胶玻璃分块、坡向压条和密封边。大面玻璃下保留可编辑的桁架。
    n=20;m=20
    for i in range(n+1):
        x=-A+2*A/n*i
        w=.114 if i%4==0 else .046
        a.beam((x,-B,ht(-B)-.027),(x,B,ht(B)-.027),w,.137,'grayframe' if i%4 else 'metal')
        if i==n:continue
        for j in range(m):
            y=-B+2*B/m*j;y1=y+2*B/m
            u=x+2*A/n
            a.quad((x,y,ht(y)),(u,y,ht(y)),(u,y1,ht(y1)),(x,y1,ht(y1)),'skyroof')
    for j in range(m+1):
        y=-B+2*B/m*j;w=.042 if j%4 else .081
        a.block(0.,y,ht(y)-.032,2*A,w,.107,'grayframe' if j%4 else 'metal')
    for side in [-1,1]:
        for off,k,mat in [(.112,.346,'whiteframe'),(.312,.067,'eave'),(.354,.035,'alloy')]:
            x=side*(A+off);y=side*(B+off)
            z=.531 if off<.21 else .134
            a.beam((x,-B-.241,ht(-B)-z*.287),(x,B+.244,ht(B)-z*.287),k,z,mat)
            a.block(0,y,ht(y)-z*.787,2*A+.779,k,z,mat)
        for dx in np.linspace(-A+.812,A-.812,16):
            y=side*(B+.296)
            a.block(dx,y,ht(y)-.314,.022,.071,.344,'metal')
        for dy in np.linspace(-B+.68,B-.68,16):
            x=side*(A+.284)
            a.block(x,dy,ht(dy)-.322,.029,.075,.351,'metal')
    a.footprint(rect(-A,-B,A,B),'中庭采光顶',1,Z+.339,False)
    g.scene.info['L03Roof']={'frame':'L01','lid':list(LID),'slope':-.013,'glass':n*m,'purlins':5}

