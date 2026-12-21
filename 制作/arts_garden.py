"""文科庭院。原总图的线号只作平面控制。路缘、植物和材料据院照及场地推断。"""
from geo import *

def layout():
    raw=json.loads((DATA/'文科庭院.json').read_text('utf8'))
    f=base(*raw['origin'])
    def path(i):return raw['paths'][str(abs(i))][::1 if i>0 else -1]
    def chain(*parts):return Polygon([p for k in parts for p in (path(k) if type(k)==int else k)]).buffer(0)
    def disc(x,y,r):return Point(x,y).buffer(r,quad_segs=24)
    # 两个相反方向的折带。东北两条边是断开的圆弧，顺向连到轴上。
    a=chain(159371,43556,[(-24.221,47.462),(-25.572,45.558),(-19.329,45.458),(-20.289,42.047),(-29.286,39.281)])
    a=a.difference(disc(-21.113,46.755,2.74)).buffer(0)
    b=chain(159394,43327)
    c=chain(159399,43290)
    d=chain(43558,-43559)
    e=chain(159404,[(57.651,19.741),(53.991,19.812),(54.103,21.051),(86.512,21.07)])
    h=chain(159409,[(86.32,-2.994),(37.97,-2.757)]).intersection(rect(58.,-2.46,85.803,17.))
    # 东南三叶轮廓，图面有四个小断口。避开主楼圆端和连廊投影。
    petals=[chain(43789,159333,159332),chain(159334,159418),chain(159335,159417),chain(159323)]
    lawn=Polygon([(-4.55,-62.32),(31.984,-62.32),(32.31,-30.36),(-5.36,-30.404)])
    spine=union([disc(22.804,-38.321,3.085),disc(10.116,-57.369,3.106),rect(10.1,-58.077,33.756,-56.679)])
    south=chain(159411,[(32.1,-62.59)]).intersection(lawn).difference(spine)
    mid=chain(159328,[(32.294,-38.807),(25.736,-38.767)]).intersection(lawn).difference(spine)
    north=chain(159415,[(25.752,-37.548),(32.085,-37.515)]).intersection(lawn).difference(spine)
    islands=[a,chain(159406),chain(159405),chain(159402),b,c,d,chain(159398),e,h,*petals,north,mid,south]
    # 梯间墙体优先。分出窗下散水地带，避免苗木和楼角重叠。
    from arts_stairs import bounds
    x0,y0,x1,y1,tip,_,_=bounds()[0]
    islands[3]=islands[3].difference(rect(tip-.541,y0-.563,x1+.132,y1+.519))
    # 小开口为楼前台阶和无障碍通道。南侧圆形段保留可坐的矮台。
    apron=union([Polygon([(-40.539,61.277),(-30.561,37.82),(30.026,37.794),(30.03,65.315),(-39.751,65.313)]),
                 rect(52.,38.162,86.833,64.681),rect(52.37,-4.558,86.833,22.3),rect(-5.74,-63.149,35.872,-28.698),
                 Polygon([(35.213,-21.241),(79.114,-21.109),(78.982,-27.811),(45.266,-60.942),(35.237,-60.971)])])
    return f,apron,islands

def makebed(g,p,z=.132,rise=.113,cap='lawn',kerb='curb',wide=.164):
    p=p.buffer(-.086,join_style=2).buffer(.086,quad_segs=3).simplify(.013)
    q=p.buffer(-wide,quad_segs=3).simplify(.015)
    g.prism(p.difference(q),z-.046,z+rise,kerb,cap='granite')
    g.prism(q,z-.031,z+rise-.046,'soil',cap=cap)
    dusty=q.difference(q.buffer(-.136,quad_segs=2)).simplify(.032)
    g.polygon(dusty,z+rise-.042,'mulch')
    return q.buffer(-.15,quad_segs=3),z+rise-.043

def replant(sc,st,plant):
    f,apron,islands=layout()
    front=f.at(65.1,-50.3,45.26)
    inside=[(-33.36,-55.64),(16.74,-82.11)]
    law=f.at(-83.54,-28.36)
    central=Frame(*xy(607.25,483.45))
    clear=union([law.poly(union([rect(-14.11,-9.54,14.21,8.09),rect(-29.85,-5.78,-17.,4.41)])),f.poly(apron.buffer(.58)),*[f.at(x,y).poly(rect(-14.497,-10.45,14.48,10.46))for x,y in inside],
                 front.poly(rect(-35.544,-23.651,34.817,-3.017)),central.poly(Point(0,0).buffer(12.01))])
    sh.prepare(clear)
    removed=0
    for k,m in sc.mesh.items():
        if not m.meta.get('plant') or m.meta.get('plant')=='terminal' or not m.inst:continue
        v=np.array(m.inst)
        keep=~sh.contains_xy(clear,v[:,0],v[:,1])
        if not keep.all():
            removed+=len(v)-int(keep.sum())
            m.inst=[tuple(x) for x in v[keep].tolist()]
    # 路缘改动后，把旧灯和停车落回真实铺地。保留同一模板与动作索引。
    for k,m in sc.mesh.items():
        if not k.startswith(('Grate','Walklight','Student','Bike')):continue
        for j,v in enumerate(m.inst):
            x,y=f.local(*v[:2])
            if k.startswith('Bike') and 75<x<84 and 13.1<y<15:
                a=15.22-(x-76.5)*.945
                m.inst[j]=(*f.p(53.793+.17*sin(a*3.),a,.14),v[3]+95.,*v[4:])
            if k.startswith('Student') and sh.contains_xy(apron,x,y):
                m.inst[j]=(*v[:2],.139,*v[3:])
            if k in ('Walklight','Grate') and -8<x<-5 and 47<y<50:
                m.inst[j]=(*f.p(-6.355 if k=='Walklight'else -5.188,42.527,.136),*v[3:])
    plant=[q for q in plant if not sh.contains_xy(clear,*q[:2])]
    g=sc.new('HP01','07 文科楼群与环岛','文科组团 · 折线庭、扇庭与后园',f,kind='environment',src='P+M+B1+H1+H2',
        check='P159371、159394–159418 等庭院折线与圆弧。花池高度、材料、植物及小品为推算。')
    rng=random.Random(35489);u=rng.uniform;ch=rng.choice
    def shrub(t,k,x,y,z,s,aspect=1,a=None):
        t.instance(k,x,y,z,u(0,360) if a is None else a,(s,s*u(.81,1.101),s*aspect),u(.016,.983))
    def tree(t,k,x,y,z,w,h):
        t.instance(k,x,y,z-.028,u(0,360),(w,w*u(.931,1.04),h),u(.02,.98))
        plant.append((*t.p(x,y),z-.028,w,k))
        if w>.38:
            p=Point(x,y).buffer(w*u(.738,1.11),quad_segs=8)
            t.polygon(p,z+.009,'mulch')
        for _ in range(rng.randrange(2,6)):
            a=u(0,360);dx,dy=polar(w*u(.45,1.3),a)
            shrub(t,ch(('Mondo0','Mondo1','Mondo4','Chip2','Chip0')),x+dx,y+dy,z+.01,u(.441,.85))
    def patch(t,q,z,density=1.,hedging=.0):
        if q.is_empty:return
        sh.prepare(q)
        x0,y0,x1,y1=q.bounds
        for _ in range(int((x1-x0)*(y1-y0)*.244*density)):
            x,y=u(x0,x1),u(y0,y1)
            if not sh.contains_xy(q,x,y):continue
            k=ch(('Mondo0','GrassB','Chip4','Mondo1','Patch1','Patch0','GrassB','Patch2','Mondo2','Chip3','Mondo1','Chip1'))
            shrub(t,k,x,y,z+.014,u(.337,.809),u(.49,1.08))
        if hedging:
            for poly in polygons(q):
                if poly.area<1.25:continue
                edge=poly.exterior
                i=u(.06,1.)
                while i<edge.length:
                    if rng.random()<hedging:
                        k=ch(('Ixora1','Bush','Cushion2','Ixora0','Cushion1','Cushion0','Cushion2','Boug4'))
                        for _ in range(rng.randrange(3,9)):
                            p=edge.interpolate(i);s=u(.489,.761)
                            if k.startswith(('Bush','Boug')):s*=.742
                            shrub(t,k,p.x+u(-.1,.1),p.y+u(-.1,.1),z+.017,s,u(.68,1.191))
                            i+=s*u(.625,.969)
                            if i>=edge.length:break
                    i+=u(1.67,4.18)
    # 旧通道上方重新铺设可行走的地面。局部薄面分区，不改道路拓扑和红线外种植。
    g.prism(apron,-.117,.129,'plinth',cap='paver')
    for i,p in enumerate(islands):
        h=.184 if i in (3,6,7,10,11,12,13) else .119
        q,z=makebed(g,p,.129,h,'grassdark' if i in (4,6,7,11,13) else 'lawn2' if i in (0,2,8,10,12,15)else'lawn')
        patch(g,q,z,1.16,.65 if i in (1,3,5,6,7,9,10,11,12,16)else .251)
        if i in (4,5,8):continue
        # 庭内幼树较矮，南庭靠道路的一带留给树冠更大的乔木。
        sel=q.buffer(-1.59 if i in (14,15,16) else -1.17)
        if sel.is_empty:continue
        picks=[]
        for x,y in [(u(sel.bounds[0],sel.bounds[2]),u(sel.bounds[1],sel.bounds[3]))for _ in range(65)]:
            if not sh.contains_xy(sel,x,y) or any(dist((x,y),p)<5.46 for p in picks):continue
            if i in (10,11,12,13) and (x-y)>99.3:continue
            if i==9 and y>10.9:continue
            picks.append((x,y))
            if i in (6,7,10,11,12,13) or rng.random()<.24:
                v=rng.randrange(6);sx=u(.687,1.);sz=u(.81,1.219)
                if v==2:tree(g,'WPhotinia'+str(v),x,y,z,sx,sz)
                else:tree(g,('camphor1','broadR4','broadR3','mango2','broadR6','mango1')[v],x,y,z,sx*.551,sz*.617)
            else:
                tree(g,ch(('broadR7','mango5','broadR4','casia1','yellow1','broadR2','camphor2','camphor1','mango2','broadR0')),x,y,z,u(.447,.72),u(.53,.929))
            if len(picks)>=1+int(sel.area/44.):break
    for x,y,r in [(-21.11,46.755,2.517),(22.822,-38.321,2.938),(10.116,-57.37,2.974),(53.304,-35.712,6.433)]:
        t=g.at(x,y)
        disk=Point(0,0).buffer(r,quad_segs=24)
        t.polygon(disk,.133,'granite')
        t.polygon(disk.buffer(-.177),.137,'tile')
        t.polygon(disk.buffer(-.463).difference(disk.buffer(-.535)),.142,'plinth')
        for a in np.arange(0.,360.,15.):t.at(0,0,a).flat(r-.494,-.008,r-.011,.008,.143,'slate')
    for x,y,a in [(-23.532,45.861,-69.),(10.072,-60.046,180.),(20.53,-39.661,-51.),(49.983,-40.143,-40.),(57.58,-31.739,136.),(26.771,42.663,0.),(11.027,42.319,0.),(63.157,51.782,0.)]:
        g.instance('Bench',x,y,.139,a,.98)
    for x,y in [(-22.042,41.17),(2.181,42.344),(53.344,48.029),(56.067,17.567),(32.74,-48.321),(38.103,-45.612),(42.273,-24.518)]:g.instance('Walklight',x,y,.141,0,.782)
    for x,y in [(6.682,-40.813),(20.424,-50.623),(52.821,46.724),(-18.31,45.421)]:g.instance('Litterbin',x,y,.133,90,.826)
    # 轴线两侧低层方院。原平面仅标院口，内侧浅廊、高树及组团灌木为估计。
    for j,(x,y)in enumerate(inside):
        t=g.at(x,y)
        t.flat(-12.732,-9.664,12.53,9.381,.134,'tile')
        p=rect(-9.871,-6.736,9.875,6.81)
        path=union([rect(-5.01,-8.71,-3.08,7.885),rect(-11.637,-1.63,5.469,.149),rect(3.193,-1.63,5.469,9.222)])
        p=p.difference(path)
        if j:p=affine_transform(p,[-1,0,0,-1,0,0])
        q,z=makebed(t,p,.135,.274,'lawn2' if j else 'grassdark',wide=.261)
        patch(t,q,z,1.453,.59)
        for a,b in [(-7.63,3.251),(-.779,-4.155),(7.558,2.792),(1.173,4.395)]:
            if j:a,b=-a,-b
            tree(t,ch(('broadR3','camphor0','broadR9','mango1')),a,b,z,u(.451,.626),u(.549,.871))
        for x in [-6.901,.41,4.623]:t.instance('Bench',x,-7.557,.144,180,.817)
    # 法学院。P43755 中心为校庆照中的环树座椅，H6 背景有第二丛较高绿化。
    t=g.at(-83.54,-28.36)
    tree(t,'broadR2',-2.361,-.542,.639,.558,.715)
    patch(t,Point(-2.361,-.542).buffer(1.858),.641,4.22,.402)
    for sign in [1,-1]:
        y=6.021 if sign>0 else -7.091
        for x in np.arange(-11.993,12.06,.686):
            shrub(t,ch(('Scrub0','Cushion1','Bush','Ixora1','Mondo1','Ixora0')),x,y,.349,u(.419,.703),u(.681,1.054))
    for x,y in [(-8.218,4.772),(8.267,-5.698)]:
        t.tube(x,y,.23,.589,.764,'slate',32,cap=True)
        t.tube(x,y,.572,.596,.681,'mulch',32)
        tree(t,'broadR1' if x<0 else 'mango3',x,y,.598,.345,.483)
    t.flat(-33.311,-5.483,-27.461,3.786,.067,'paver')
    for sign in [-1,1]:
        y=-5.341 if sign<0 else 3.654
        t.flat(-33.305,y-.11,-23.051,y+.117,.078,'slate')
        for x in [-32.141,-31.041,-29.941]:
            t.tube(x,y,.033,.573,.081,'steel',9)
            t.tube(x,y,.552,.608,.089,'silver',9)
    # H1 所见路外侧是两列相近高度的幼乔木，冠宽约为前庭每跨的一半至三分之二。
    # 沿用底图树位和树型，按地段限树高，不依照相机是否入镜做显隐处理。
    edge=front.poly(rect(-16.432,-48.19,24.913,-35.212))
    for k,m in sc.mesh.items():
        if m.meta.get('plant') not in ('camphor','broad','yellow','mango','banyan') or not m.inst:continue
        for idx,v in enumerate(m.inst):
            if not edge.contains(Point(*v[:2])):continue
            x,y=front.local(*v[:2])
            h=.517+.113*(.5+.5*sin(x*3.118+1.62*y))
            width=.499+.068*cos(x+y)
            m.inst[idx]=(*v[:4],width,width*(v[5]/v[4]),h,v[7])
    plant=[(x,y,z,.499+.068*cos(sum(front.local(x,y))),k) if edge.contains(Point(x,y)) else(x,y,z,s,k)for x,y,z,s,k in plant]
    h11(sc,front,patch,tree,shrub,u,ch)
    traffic_island(sc,central,tree,shrub,u,ch)
    sc.info['artsYards']=dict(contours=len(islands),replaced=removed,hard=round(apron.area,2),soft=round(sum(q.area for q in islands),2))
    return plant

def h11(sc,f,patch,tree,shrub,u,ch):
    g=sc.new('HP11','07 文科楼群与环岛','经管前庭 · 石径与行列树',f,kind='environment',src='P+H1+H2',
        check='按总图内退的绿地线，按 H1 低树和人行道。立石比例、花木种类与具体栽植位置为估计。')
    # 南侧人行道接小广场。铺地的两侧均留浅排水沟，免得石材直接接入草皮。
    apron=Polygon([(-34.369,-23.493),(32.683,-21.866),(34.323,-18.898),(34.645,-6.333),(-34.596,-6.19)])
    g.prism(apron,-.221,.121,'granite',cap='pavement')
    g.flat(-17.242,-22.382,19.356,-6.668,.134,'plaza')
    for x in [-16.971,-11.794,9.652,19.094]:
        g.flat(x-.043,-22.259,x+.043,-10.256,.139,'plinth')
    for x in np.arange(-15.222,19.336,2.147):
        g.flat(x-.005,-22.261,x+.005,-10.12,.138,'slate')
    for y in np.arange(-21.64,-10.483,2.11):
        g.flat(-16.91,y-.007,19.03,y+.007,.143,'plinth')
    for x in [-17.446,19.579]:
        g.flat(x-.082,-20.747,x+.082,-9.916,.145,'slate')
        for a in [-19.614,-14.843,-10.344]:
            for y in np.arange(a-.593,a+.6,.049):
                g.flat(x-.059,y-.013,x+.059,y+.014,.15,'metal')
    for j,(x0,x1) in enumerate([(-34.387,-17.688),(19.865,34.03)]):
        shape=rect(x0,-17.383,x1,-10.239).buffer(-.236).buffer(.236)
        q,z=makebed(g,shape,.131,.126,'lawn2',wide=.146)
        patch(g,q,z,2.97,.53)
        for t,(x,y) in enumerate([(-32.558,-13.261),(-27.626,-14.169),(-22.799,-13.993)]if not j else [(28.364,-13.847),(32.644,-14.413)]):
            tree(g,('broadR6','mango3','broadR5','camphor5','broadR1')[t+3*j],x,y,z,u(.321,.379),u(.426,.528))
        for v in range(2):
            a=x1-1.929 if j else x0+1.94
            for x in np.arange(a-1.157,a+1.256,.676):
                shrub(g,ch(('Garden','Bush','Scrub1')),x,-11.17-v*.692,z,u(.427,.659),u(.926,1.194))
        for x,y in [((x0+x1)*.5,-18.158),(x0+.687,-18.463)]:g.instance('Bench' if x>x0+2 else 'Litterbin',x,y,.135,0,.963)
        for b in range(8):
            x=u(x0,x1)
            shrub(g,ch(('Chip1','Chip0','Chip2','Chip3')),x,u(-18.529,-17.803),.144,u(.449,.828))
    # 总图的斜立景石不带可辨文字。底部有插槽和两只固定墩。
    t=g.at(23.567,-13.5,-48.)
    t.box(-2.77,-.413,.219,2.768,.413,.4,'slate',cap='granite')
    t.box(-2.55,-.274,.36,2.545,.284,1.429,'stone',cap='granite')
    t.box(-2.448,-.281,.535,2.464,-.276,1.333,'stoneGrey')
    for x in [-1.977,1.974]:t.block(x,0,.224,.254,.867,.448,'plinth')
    for s in [-1,1]:
        for x in np.arange(-2.358,2.547,.4):
            shrub(t,ch(('Ixora1','Mondo0','Ixora2','Mondo1')),x,s*u(.462,.846),.232,u(.541,.806))
    for k,x,y,a,s in [(5,-15.567,-11.22,13.,1.),(2,-14.032,-11.681,57.,.944),(4,-13.177,-11.744,69.,.964),(1,16.236,-11.462,99.,.967),(6,17.137,-11.273,74.,.974),(7,17.989,-11.615,-83.,1.04),(3,18.863,-11.141,94.,.906)]:
        g.instance('Bike'+str(k),x,y,.139,a,s,u(.027,.939))
    # 立面后退处两边留陶盆和遮阴植物，门口与坡道仍有通路。
    for x,y in [(-5.492,-9.071),(7.129,-9.493),(7.798,-9.329),(-18.195,-8.111),(19.297,-8.291)]:
        g.tube(x,y,.132,.564,.242,'buff',14,.352)
        g.tube(x,y,.543,.614,.366,'slab',14)
        g.tube(x,y,.591,.627,.322,'mulch',15)
        shrub(g,'Garden'if x<0 else 'Boug5',x,y,.62,u(.481,.716))
        for a in range(0,360,70):
            dx,dy=polar(.217,a)
            shrub(g,ch(('Mondo1','Mondo0','Ixora0')),x+dx,y+dy,.613,.382)
    for x,y in [(-17.286,-21.238),(19.478,-20.37)]:
        g.instance('Walklight',x,y,.146,0,.933)

def traffic_island(sc,f,tree,shrub,u,ch):
    t=sc.new('HP04','07 文科楼群与环岛','东侧环岛 · 花叶与缘石',f,kind='environment',src='P+H1+B1',
         check='总图中央树池，参照经管校照红叶与弧形草带。保留当前环岛路网。')
    tree(t,'camphor3',.327,-.173,.567,.793,.779)
    for y,x in [(-.82,2.396),(.545,-2.133),(-1.857,-1.8)]:
        shrub(t,'Bush',x,y,.591,u(.741,1.331))
    for r,n,z,k,w,height in [(2.94,23,.583,['Boug3','Bush','Garden'],.668,.944),
                       (4.,42,.579,['Cushion1','Cushion0','Mondo0'],.723,.91),
                       (6.431,64,.302,['Ixora0','Cushion1','Ixora2'],.759,1.0),
                       (7.028,58,.311,['Scrub1','Scrub0','Garden','Bush'],.547,1.477),
                       (9.945,96,.227,['Ixora2','Ixora0','Cushion0'],.643,1.141),
                       (10.544,98,.226,['Cushion0','Cushion2','Cushion1'],.762,1.092),
                       (11.105,99,.228,['Cushion2','Cushion2','Ixora1'],.712,1.187)]:
        for i in range(n):
            a=360*(i+u(-.182,.141))/n
            x,y=polar(r+u(-.165,.152)+.12*sin(8*radians(a)),a)
            shrub(t,k[int((a+27)*.022)%len(k)],x,y,z,w*u(.829,1.23),height*u(.896,1.07))
    for a in range(0,360,6):
        t.at(0,0,a).flat(11.741,-.014,12.291,.014,.149,'slate')
        for ix in range(2):
            x,y=polar(u(7.878,9.169),a+u(-3.,3.))
            shrub(t,ch(('Chip0','GrassB','Mondo0','Patch2')),x,y,.272,u(.426,.693),.718)

