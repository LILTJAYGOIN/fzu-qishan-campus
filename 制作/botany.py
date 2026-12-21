"""三维植物：分枝、叶簇、弧形复叶、垂枝和水生群落。所有实例固定位置。"""
from streets import *
def offset(p,r,a,h):return (p[0]+r*cos(a),p[1]+r*sin(a),p[2]+h)
def leaf_cluster(g,root,w,l,az,tilt,dip,m):
    # 一片沿枝轴展开的叶簇。各簇在三维空间内有独立方向和倾角。
    a=cos(az);b=sin(az);t=cos(tilt);q=sin(tilt)
    x=cos(dip)*w*.5;y=sin(dip)*w*.5
    ax=-b*x-q*a*y;ay=a*x-q*b*y;az=t*y
    wx,wy,wz=a*l*t,b*l*t,q*l
    p=[(root[0]+u*ax+v*wx,root[1]+u*ay+v*wy,root[2]+u*az+v*wz) for u,v in [(-1,0),(1,0),(1,1),(-1,1)]]
    g.quad(*p,m)
def foliage(g,q,r,angle,rng,colors,n=6):
    u=rng.uniform
    for i in range(n):
        a=angle+tau*(i/n)+u(-.37,.37)
        h=u(-.78,1.21)
        w=r*u(.92,1.72)
        t=offset(q,r*u(-.25,.11),a,r*u(-.37,.17))
        leaf_cluster(g,t,w,r*u(.84,1.31),a,h,u(-1.7,1.7),rng.choice(colors))
    for i in range(2):
        a=angle+tau*rng.random()
        b=r*u(.57,.87)
        leaf_cluster(g,offset(q,-b,a,-.35*r),1.84*r,2.12*b,a,u(.1,.62),u(-1.,1.),rng.choice(colors))
from grow import tree,blade,bent,grow
def palm(g):
    rng=random.Random(719);u=rng.uniform
    g.tube(0,0,-.34,.83,.437,'bark',9,.273)
    for j in range(31):
        z=.79+j*.229;w=.218+.025*sin(j*.29)
        g.tube(0.,0.,z,z+.238,w,'bark3' if j%3 else 'bark2',8,w-.016,False)
    g.tube(.0,.0,7.64,8.55,.257,'bark',9,.48)
    g.tube(.0,.0,8.55,9.14,.46,'hedges',9,.28)
    # 羽轴下垂，羽片沿弧长展开，单面有独立覆盖贴图
    for j in range(22):
        a=2.4*j;f=j/22
        L=u(3.3,4.83)-f*1.33;H=3.55*f+.81;d=u(2.6,3.62)-f*2.6
        p=None
        for k in range(9):
            t=k/8;x=t*L;y=.18*t*sin(t*pi*2+j);z=8.64+H*t-d*(t**2)
            w=(.16+.91*sin(t*pi)**.55)*(.86-f*.23)
            def q(tip):return (x*cos(a)-(y+tip)*sin(a),x*sin(a)+(y+tip)*cos(a),z-.46*abs(tip))
            pts=q(0.),q(w),q(-w)
            if p:
                for side in (1,2):g.quad(p[0],p[side],pts[side],pts[0],'palm')
                g.rod(p[0],pts[0],.077-.059*t,'hedges',4,.073-.06*t)
            p=pts
    for i in range(14):
        q=offset((0,0,8.26),.55,i*2.4,-u(.25,1.41))
        g.rod((0,0,8.81),q,.17,'bark',5,.051)
def cluster(g,p,a,scale,color,rng):
    u=rng.uniform
    # 勒杜鹃一簇，纸质苞片绕短花梗聚生。花心的位置和小枝相接。
    q=offset(p,.183*scale,a,.181*scale)
    g.rod(p,q,.009,'bark2',4,.004)
    for k in range(rng.randint(4,8)):
        b=a+2.4*k
        tip=offset(q,u(.021,.105)*scale,b,u(-.026,.087)*scale)
        g.rod(q,tip,.0036,'green',3,.0016)
        right=rng.choice(color)
        for v in range(3):
            th=b+v*2.0944+u(-.233,.377)
            mat=right if v==1 else rng.choice(color)
            length=u(.027,.049)*scale
            dome=length*u(.174,.931)
            b1=offset(tip,length*.387,th-.815,dome*.867)
            b2=offset(tip,length*.676,th+.423,dome*.72)
            mid=offset(tip,length*.521,th,dome*.664)
            end=offset(tip,length,th,dome)
            g.quad(tip,b1,end,mid,mat)
            g.quad(tip,mid,end,b2,mat)
        if k%3==0:g.tri(tip,offset(tip,.006,b,.022),offset(tip,.012,b+1.,.023),'cream')
def shrub(g,seed,colors,flower=True,palette=0):
    rng=random.Random(82+seed);u=rng.uniform
    hue=[['flower2','flower','flower2','blossom'],['flower','flower2','red','flower2'],['cream','blossom','white','cream'],['red','tangerine','vermilion','scarlet']][palette]
    D=u(.82,1.24);beta=u(0,tau)
    for j in range(19 if flower else 16):
        a=beta+j*2.4+u(-.27,.29)
        f=j/18.
        r=u(.377,1.012)*(1.-f*.42)
        p=offset((0.,0.,0.),r*D,a,u(.217,.582)+f*.436)
        k=offset((0.,0.,0.),u(.03,.251),a,u(-.028,.03))
        g.rod(k,p,.021,'bark',4,.006)
        foliage(g,p,u(.266,.479),a,rng,colors,4)
        if flower and rng.random()<.647:
            s=offset(p,.286,a+u(-.7,.6),u(.078,.316))
            g.rod(p,s,.013,'bark3',4,.006)
            for n in range(4):blade(g,s,u(.122,.22),u(.19,.313),a+n*2.411,u(-.137,.67),u(-.8,1.2),rng.choice([202,211,200,203,81]))
            cluster(g,s,a,u(.921,1.336),hue,rng)
def undergrowth(g):
    rng=random.Random(4042);u=rng.uniform
    for i in range(72):
        a=tau*rng.random();r=u(.085,1.07);x=r*cos(a);y=r*sin(a)
        z=u(.33,1.33)
        q=offset((x,y,.0),u(.21,.66),a,z)
        for v in [-1,1]:
            p=offset((x,y,0.),.044,a+v,0.)
            g.tri((x,y,0.),p,q,rng.choice(['swamp','leaf7','willow','leaf6']))
        if i%4==0:g.rod((x,y,.0),q,.011,'swamp',3,.016)

def lotus(g):
    from nelumbo import clump
    clump(g,11)
VEG='16 植物与水生群落'
TAXA={'banyan':('榕树',6,9,5.17,10.37),'camphor':('樟树',7,9,4.21,10.03),'broad':('阔叶乔木',4,9,3.82,9.62),
      'yellow':('疏冠浅绿乔木',3,8,4.14,9.03),'willow':('垂柳',4,8,4.09,8.57),'forest':('山林乔木',7,7,4.72,9.14),
      'mango':('芒果树',6,9,4.02,8.86),'casia':('秋枫与疏叶乔木',5,9,4.24,10.87),'Avenue':('嘉锡大道修剪乔木',8,9,2.24,7.49)}
def templates(sc):
    idx=0
    for tax,(name,n,k,r,h) in TAXA.items():
        for i in range(n):
            key=tax+str(i);form=tax.lower()
            g=sc.new(key,VEG,name+str(i+1),template=True,style=1 if form!='willow' else 2,plant=form)
            t=None
            if form!='forest':
                t=sc.new(key+'_end',VEG,name+str(i+1)+' · 顶梢细叶',template=True,style=13,plant='terminal',parent=key)
            if form=='avenue':
                from axisgarden import pollard
                pollard(g,t,i)
            else:tree(g,t,idx,form,k,r,h)
            idx+=1
            g.mesh.bake()
            if t:t.mesh.bake()
    g=sc.new('Palm',VEG,'内弧园路 · 棕榈',template=True,style=3,plant='palm')
    palm(g)
    shrub(sc.new('Garden',VEG,'粉红花灌木',template=True,style=3,plant='shrub'),3,['leaf','leaf2','leaf3','leaf5','leaf7'])
    shrub(sc.new('Bush',VEG,'矮篱球',template=True,style=3,plant='shrub'),7,['camphor','leaf4','hedge','leaf3','leaf2'],False)
    undergrowth(sc.new('Reeds',VEG,'水生草甸',template=True,style=8))
    lotus(sc.new('Lotus',VEG,'水面浮叶',template=True,style=4,texcoords='NelumboUV'))

def scatter(sc,st):
    import cv2
    from terrain import hillz,hillring
    shape=(3630,3500);cx=1760;cy=2150;S=2.
    rng=random.Random(294281);u=rng.uniform
    coordinate=lambda x,y:(int(round(cx+x*S)),int(round(cy-y*S)))
    def mask(*ps):
        v=np.zeros(shape,np.uint8)
        for p in ps:
            for poly in polygons(p):
                rings2=[np.rint(np.asarray(a.coords)*[S,-S]+[cx,cy]).astype(np.int32)for a in rings(poly)]
                cv2.fillPoly(v,rings2,255)
        return v
    def distmap(*ps):
        a=mask(*ps)
        return cv2.distanceTransform(255-a,cv2.DIST_L2,3)/S
    # 用半米网格作大规模树位筛选，最后保留每棵树的变换、品种和编号
    built=distmap(st.built,st.track,*getattr(st,'cityblocks',[]))
    water=distmap(st.lakes)
    stop=mask(st.road,st.apron,*st.custom,st.parking.buffer(.83),*st.greens,*getattr(st,'citypave',[]))
    stop=cv2.dilate(stop,np.ones((3,3),'u1'))
    avoid=mask(*[Point(x,y).buffer(1.79,quad_segs=3)for x,y in st.lamps])
    buf=np.zeros(shape,np.uint8)
    plant=[]
    def legal(i,j):return 0<=i<shape[1] and 0<=j<shape[0]
    def spawn(kind,x,y,z,s,a=None,asp=1.,spacing=4.71):
        i,j=coordinate(x,y)
        if not legal(i,j):return
        if kind in TAXA:
            k=kind+str(rng.randrange(TAXA[kind][1]))
        else:k=kind
        if a is None:a=rng.random()*360
        sc.instance(k,x,y,z,a,(s,s*u(.88,1.15),s*asp),u(.13,917.1))
        if spacing>0:
            cv2.circle(buf,(i,j),max(1,round(spacing*s*S)),255,-1)
            plant.append((x,y,z,s,k))
    for kind,x,y,z,s,a in st.trees:spawn(kind,x,y,z,s,a)
    for t0 in ('Palm','Avenue0','Avenue1','Avenue2','Avenue3','Avenue4','Avenue5','Avenue6','Avenue7'):
        for x,y,z,a,*q in sc.mesh[t0].inst:
            cv2.circle(buf,coordinate(x,y),7,255,-1)
    for d in [-1,1]:
        for x in np.arange(51.,274.,9.6):
            j=JAX.p(x,18.6*d)
            i,y=coordinate(*j)
            if water[y,i]>1.54 and built[y,i]>1.13:spawn('Bush',*j,-.11,u(.91,1.18),spacing=0.)
    def ok(x,y,d=3.81,l=1.6,check=True,free=False):
        i,j=coordinate(x,y)
        if not legal(i,j):return False
        return built[j,i]>d and water[j,i]>l and not avoid[j,i] and (free or not buf[j,i]) and (not check or not stop[j,i])
    species=['mango','camphor','casia','broad','willow','yellow','mango','banyan','camphor']
    g=sc.new('TrP',VEG,'行道树树池与花带',kind='environment',src='L4+ds05+M+B1',check='按照片的行列与树高分布排布，非实地树木普查。')
    # 行道树长排，间距和树龄在路段内相关
    rows={'wen':(7.74,'camphor',1.12),'wenE':(8.31,'mango',.95),'west':(8.84,'mango',1.05),
         'east':(8.22,'camphor',1.16),'hill':(10.1,'casia',1.02),'inner':(9.81,'mango',.92),
         'qJ':(8.11,'broad',1.07),'north':(8.88,'camphor',1.04),'north2':(8.81,'casia',.94),
         'cityW':(8.56,'forest',1.23),'cityN':(8.55,'forest',1.23),'cityE':(7.88,'forest',1.38),
         'dorm':(8.88,'forest',1.16),'tail':(9.14,'banyan',1.05),'lakeR':(9.1,'camphor',1.01),
         'gate':(9.13,'camphor',.93),'admin':(8.36,'broad',.94),'downtown':(8.41,'camphor',1.06)}
    sh.prepare(st.street);sh.prepare(st.road)
    for k,s in graph().items():
        if k in ('ice','circle','hub','toGate','toGateS','jNear','arc03'):continue
        gap,kind,scale=rows.get(k,(10.39,rng.choice(species[:4]),u(.73,.94)))
        for sig in [-1,1]:
            if s.level==2 and k not in rows and rng.random()<.54:continue
            d=s.width*.5+s.foot+.94
            for n,(x,y,a) in enumerate(sample(s.L,gap,u(2.,5.),3.41)):
                desired=d+u(-.18,.45)
                if s.level in (0,3) and s.foot>2.74:desired=s.width*.5+s.foot-.51
                elif k in ['armE','armW','core1','core2','core3','core4']:desired=s.width*.5+s.foot+.13
                j=g.at(x,y,a);p=j.p(u(-.28,.29),desired*sig)
                x,y=p
                if not ok(*p,3.66*scale,1.23,False) or st.street.distance(Point(p))<1.45:continue
                zz=.069 if st.road.contains(Point(p)) else -.12
                i0,j0=coordinate(x,y)
                if zz<0 and stop[j0,i0]:continue
                if s.level==2 and rng.random()<.26:continue
                # 交叉口留净空。树穴沿道路法向转角
                if any(dist(c[:2],p)<c[-1]+2.09 for c in st.cross):continue
                f=u(.86,1.11)*scale
                spawn(kind if rng.random()<.88 else rng.choice(species),x,y,zz,f,asp=u(.92,1.16),spacing=5.9)
                # 路缘树池等树位确定后再建。这样候选停车格的变化不会把树池和树干分开。
                if zz<0 and rng.random()<.39:
                    spawn('Bush',x+.3,y-.4,-.12,u(.63,1.09),spacing=0.)
    # 文源路街心长花坛低灌木遮住泥土，留出航线中轴
    Smap=graph()
    for k,med in st.medians.items():
        if k in ('wen','wenE'):
            for n,(x,y,a) in enumerate(sample(Smap[k].L,2.73,6.,3.)):
                if not med.contains(Point(x,y)):continue
                if Point(x,y).distance(med.boundary)<.96:continue
                t=g.at(x,y,a)
                for sig in [-1,1]:
                    p=t.p(0,sig*(1.51 if k=='wen' else 1.04))
                    spawn('Garden' if (n//4)%3==1 else 'Bush',*p,.28,u(.87,1.28),spacing=0)
                if n%5==1 and k=='wen':spawn('broad',x,y,.29,.49,asp=1.16,spacing=0)
        else:
            for n,(x,y,a) in enumerate(sample(Smap[k].L,11.,6.,3.)):
                if med.contains(Point(x,y)):spawn('forest',x,y,.28,u(.64,.92),asp=1.19)
    # 沿湖乔木及桥边留出的观水缺口
    for name,poly in waters().items():
        for p in polygons(poly):
            for q in rings(p):
                for x,y,a in sample(q,6.67,u(.4,5.6)):
                    x,y=Frame(x,y,a).p(0,u(2.14,5.23)*(-1 if q.is_ccw else 1))
                    if not ok(x,y,3.7,1.31)or rng.random()<.24:continue
                    A,B=uv(x,y)
                    if 464<A<523 and 741<B<848 and rng.random()<.6:continue
                    spawn(rng.choice(['banyan','mango','camphor','casia','willow','willow','yellow']),x,y,-.11,u(.72,1.16),asp=u(.9,1.16))
    # 湖畔睡莲、蒲草。在内收后的水域种植，不穿桥台和石岸
    for name,p in waters().items():
        for poly in polygons(p.buffer(-2.43)):
            for l in rings(poly):
                for x,y,a in sample(l,4.91,1.1):
                    if not ok(x,y,.6,-.01,False,True)or rng.random()<.32:continue
                    if p.boundary.distance(Point(x,y))>4.5:continue
                    j=Frame(x,y,a);doLotus=rng.random()<(.39 if name=='思勤湖' else .21)
                    for i in range(rng.randint(1,4)):
                        v=j.p(u(-1.71,1.74),u(-.54,.54))
                        spawn('Lotus' if doLotus else 'Reeds',*v,-1.24 if doLotus else -1.58,u(.61,1.31),spacing=0.)

    # 大尺度空间分区与林冠团簇，以道路、建筑、湖面、铺地、停车和明确的草地为避让区
    extra=[Polygon(piecewise([(77,636),(361,368),(573,174),(615,162),(771,679),(833,978),(711,990),(576,923),(380,953),(260,1068),(180,1124),(122,1070)]))]
    campus=mask(*extra)
    hill=mask(hillring)
    ponds=mask(pt_park(444.,793.,113.))
    bounds=mask(Point(.0,.0).buffer(948.,quad_segs=18))
    # 内圈人工养护绿地
    def choose(x,y):
        return rng.choice(species) if rng.random()<.54 else ['banyan','mango','camphor','casia','camphor','yellow','banyan','mango'][int(10+sin(.014*x+.062*y)*2.+sin(y*.038)*2.)%8]
    ids=(campus>0)&(built>4.2)&(water>1.84)&(stop==0)&(avoid==0)&(hill==0)&(buf==0)
    by,bx=np.nonzero(ids)
    interior=0;exterior=0
    # 固定候选点次序。在未改动的区段保留已验过的分布，检查当前通行区域。
    slots=DATA/'canopy_sites.npz'
    if not slots.exists():
        idx=np.random.default_rng(180).permutation(len(bx))[:44600]
        np.savez_compressed(slots,x=bx[idx].astype('i2'),y=by[idx].astype('i2'))
    with np.load(slots)as sites:pool=np.stack([sites['x'],sites['y']],axis=1).astype(int).tolist()
    for i,j in pool:
        if not ids[j,i] or buf[j,i]:continue
        x,y=(float(i)-cx)/S,(cy-float(j))/S
        u1,v1=uv(x,y)
        if ponds[j,i] and rng.random()<.88:continue
        if 511<u1<675 and 604<v1<743 and rng.random()<.58:continue
        if ((u1-445.)/56.)**2+((v1-786.)/55.)**2<1.02:continue
        if 625<u1<698 and 600<v1<666 and rng.random()<.53:continue
        if (x+90)**2+(y-44)**2<60**2 and rng.random()<.61:continue
        if 480.<u1<522 and 750<v1<831:continue
        if 242<u1<369 and 878.<v1<949. and rng.random()<.78:continue
        kind=choose(x,y)
        s=u(.65,1.27)
        if built[j,i]<6:s=min(.84,s)
        b=.89+.17*sin(.098*x-.043*y)+.11*cos(.081*y)
        if ponds[j,i]:s*=.84
        spread=7.71+2.29*sin(.024*x-.073*y)+1.89*cos(.055*y)
        if 520<u1<710 and v1<350:spread+=2.
        spawn(kind,x+u(-.19,.19),y+u(-.2,.19),-.13,s*b,asp=u(.87,1.25),spacing=max(5.93,spread)/b)
        interior+=1
    # 山坡及周边。坡度大的地方让树根深入坡面
    ids=(bounds>0)&(built>3.68)&(water>2.1)&(stop==0)&(avoid==0)&(buf==0)&((hill>0)|(campus==0))
    by,bx=np.nonzero(ids)
    X=[];Y=[]
    for k in np.random.default_rng(154).integers(0,len(bx),67000):
        i,j=bx[k],by[k]
        if buf[j,i]:continue
        x,y=float(i-cx)/S,float(cy-j)/S
        if hill[j,i]:spacing=u(6.13,8.79)
        else:spacing=u(9.43,22.4)
        cv2.circle(buf,(int(i),int(j)),round(spacing*S),255,-1)
        X.append(x);Y.append(y)
    zs=hillz(np.asarray(X),np.asarray(Y))
    for x,y,z in zip(X,Y,zs):
        small=1 if z>.15 else .85
        kind='forest'
        spawn(kind,x,y,z-.21 if z>.0 else -.16,u(.894,1.714)*small,asp=u(.81,1.25),spacing=1.04)
        exterior+=1
    # 林下矮灌木和溅水带
    for j,(x,y,z,s,k) in enumerate(plant[:]):
        if k.startswith('forest') or z>.1:continue
        if rng.random()<.5:continue
        t=Frame(x,y,u(0,360.))
        for q in range(rng.randint(1,4)):
            x1,y1=t.p(q*1.32-1.4,u(.73,2.78))
            if ok(x1,y1,1.1,.76,True,True):spawn('Bush' if rng.random()<.74 else 'Garden',x1,y1,-.16,u(.43,1.38),spacing=0)
    # 图书馆周围单独保留视廊
    f=st.book
    for a in np.arange(0,360.,5.92):
        if min(a%90.,90-a%90.)<12.51:continue
        p=f.p(*polar(u(61.,70.),a))
        if ok(*p,3.72,1.74,True):spawn('mango' if a<171 or a>271 else 'banyan',*p,-.059,u(.55,.881),asp=.98)
    for a in np.arange(0,360.,2.66):
        if min(a%90.,90-a%90.)<8.4:continue
        p=f.p(*polar(68.22,a))
        if ok(*p,2.,1.23,True,True):spawn('Bush' if a%37>12 else 'Garden',*p,-.068,u(.73,1.08),spacing=0.)
    # 由东门和两座院门的正照复核树穴以外的开敞空间，保留庭园人工栽植。
    plazas=[JAX.poly(rect(304.1,-19.73,426.,19.73)),base(150,750,16.53).poly(rect(62.,48.63,105.,71.72)),
            base(490,358).poly(rect(-18.737,-59.04,10.41,-11.6)),base(490,358).poly(rect(-130.51,-59.87,-52.2,-37.86))]
    plazas.append(base(645,414).poly(rect(-63.02,87.32,-42.,127.82)))
    plazas.append(base(645,414).poly(rect(-72.08,96.31,-58.,117.72)))
    plazas.append(base(265,565).at(48.5,-8.98,75.83).poly(rect(-18.81,-20.27,21.74,.0)))
    keepclear=union(plazas)
    sh.prepare(keepclear)
    for m in sc.mesh.values():
        if m.meta.get('plant') and m.meta.get('plant')!='terminal' and m.inst:
            m.inst=[x for x in m.inst if x[2]>.2 or not sh.contains_xy(keepclear,x[0],x[1])]
    plant=[v for v in plant if v[2]>.2 or not sh.contains_xy(keepclear,v[0],v[1])]
    from nursery import align
    plant=align(sc,st)
    extras(sc,st,plant,ok)
    from publicrealm import curbgarden
    curbgarden(sc,st)
    from axisgarden import tips
    tips(sc)
    variation(sc)
    from yiqing import parterre
    parterre(sc,st)
    from nameplate import detail_gardens
    detail_gardens(sc)
    from waterfront import pads
    pads(sc)
    edge=st.lakes.buffer(-5.4)
    sh.prepare(edge)
    m=sc.mesh['Reeds']
    m.inst=[v for v in m.inst if not sh.contains_xy(edge,v[0],v[1])]
    from firstgarden import cultivate
    plant=cultivate(sc,st,plant)
    from readingroom import garden
    plant=garden(sc,st,plant)
    from arts_garden import replant
    plant=replant(sc,st,plant)
    from zijin import streetgarden
    plant=streetgarden(sc,plant)
    from roofscape import sedum
    sedum(sc)
    tie(sc)
    st.plants=plant
    sc.info['woody']=dict(large=len(plant),interiorScatter=interior,far=exterior)
    sc.note('乔木',sc.info['woody'])
def pt_park(u,v,r):return Point(*xy(u,v)).buffer(r,quad_segs=24)

def tie(sc):
    for obj in sc.mesh.values():
        if obj.meta.get('plant')=='terminal':
            obj.inst=sc.mesh[obj.meta['parent']].inst
def extras(sc,st,plant,ok):
    from wetland import complete
    complete(sc,st,plant,ok)

def variation(sc):
    # 同一片花篱采用近似花色，实际长度由栽培修剪和树丛大小决定。
    variants=[]
    for i in range(6):
        g=sc.new('Boug'+str(i),VEG,'三角梅枝簇 '+str(i+1),template=True,style=3,plant='shrub')
        shrub(g,65+i,[203,199,95,84,82,199,211],True,palette=[1,0,2,0,3,1][i])
        g.mesh.bake()
        variants.append(g.mesh)
    plant=sc.mesh['Garden'];keep=[]
    for a in plant.inst:
        x,y,z,r,s,t,u,w=a
        if not sh.contains_xy(SITE,x,y):
            keep.append(a);continue
        rng=random.Random(stable(('花',round(x,2),round(y,2))))
        if z>.23:
            f=(sin(x*.091+y*.092)+.49*cos(.062*y-.073*x))
            i=rng.choice([1,3,0]) if f<.24 else (2 if f<.83 else 5)
        elif rng.random()<.26:
            keep.append(a);continue
        else:i=rng.randrange(6)
        variants[i].inst.append(a)
    plant.inst=keep

