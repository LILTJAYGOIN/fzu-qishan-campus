"""益清湖。2024 版总图保留了水池外侧及围堤两条曲线，叠合卫星底图后分开取面。"""
from geo import *
def extract():
    import pickle
    ids=(39676,39843,40620,40621,40623)
    lines={i:p for i,c,w,b,p in pickle.load(open(CACHE/'vectors.pkl','rb')) if i in ids}
    assert len(lines[39676])==227 and len(lines[39843])==278
    (DATA/'pond.json').write_text(json.dumps(lines,separators=(',',':')),'utf8')
@lru_cache(None)
def lines():
    d=json.loads((DATA/'pond.json').read_text('utf8'))
    return {int(i):piecewise(p)for i,p in d.items()}
@lru_cache(None)
def pools():
    d=lines()
    a=d[39843]
    b=d[39676]
    lagoon=Polygon(a[141:]).buffer(0)
    main=Polygon(b+a[:134]).buffer(0)
    # 东面短岸，图上的两处水面被一条浅埂分开，秋冬卫片还能看到东南侧狭水。该处按浅滩及植被估计。
    east=Polygon(d[40621]+d[40623]+d[40620]).buffer(0)
    return main,lagoon,east
def contour():return union(pools())
def footway(s,st):
    # 环行靠近堤背，内侧紧邻池塘。每个截面的实际宽度随堤心收窄放宽。
    from baseplan import spline
    u,v,_=pools()
    a=lines()[39843]
    b=lines()[39676]
    mid=[]
    inner=LineString(a[206:])
    for x in b[5:66:3]:
        t=Point(x)
        q=inner.interpolate(inner.project(t))
        mid.append(lerp(x,q.coords[0],.5))
    ln=LineString(spline([xy(344.108,480.9),*mid,xy(311.23,527.07),xy(305.922,527.853)],False,1.318,True))
    poly=ln.buffer(.879,cap_style='flat')
    st.custom.append(poly)
    s.prism(poly,-.269,.022,'mooring','paver',True)
    rail=[]
    for k,(l,r) in enumerate([(0,ln.length)]):
        for j in (-1,1):
            edge=ln.offset_curve(.823*j,join_style='round')
            s.prism(edge.buffer(.073,cap_style='flat'),-.032,.107,'stoneGrey','curb')
    rng=random.Random(6357)
    for i in range(46):
        d=2.13+(ln.length-4.26)*i/45
        x,y=ln.interpolate(d).coords[0]
        a=direction(ln.interpolate(d-.56).coords[0],ln.interpolate(d+.56).coords[0])
        t=s.at(x,y,a)
        t.flat(-.016,-.77,.016,.77,.025,'slate')
        side=-1 if i%6<3 else 1
        dx=rng.uniform(1.177,1.617)*side
        w=Point(t.p(0,dx))
        if i%6==2 and st.lakes.distance(w)>.44:
            t.instance('Walklight',0,dx,-.127,-90,.823)
        elif i%10==4 and st.lakes.distance(w)>.18:
            t.instance(['willow0','broad0','yellow2','mango3','willow3'][i//10],0,dx,-.12,13.514*i,.812+rng.random()*.14,i*5.31)
        elif 'Bush'in s.scene.mesh and st.lakes.distance(w)>.21 and rng.random()<.51:
            for j in [-1,0,1]:
                t.instance('Garden' if i%8==0 else 'Bush',j*.733,dx,-.141,i*303.,rng.uniform(.482,.707),i*5.133)
        # 窄段设短石质挡墩，宽段留作缓坡。现有资料不能判定全线护栏样式。
        if min(v.distance(Point(x,y)),u.distance(Point(x,y)))<1.174:
            for j in [-1,1]:
                for l in [-.436,.516]:
                    t.tube(l,.826*j,.077,.441,.064,'grayframe',7,.046)
    return ln
def waterhouse(g,st):
    # 卫片中心位落在 326/494 左右，短桥朝北。上部屋面、檐架及坐凳为推测。
    t=g.at(*xy(326.16,493.77),7.18)
    t.footprint(rect(-3.38,-3.39,3.39,3.38),'池中方亭',1,4.69,False)
    t.box(-3.484,-3.484,-.236,3.484,3.484,.162,'plinth',cap='step')
    t.box(-3.366,-3.366,.133,3.366,3.366,.22,'slate',cap='paver')
    for x in (-2.795,2.795):
        for y in (-2.795,2.795):
            t.block(x,y,-2.361,.482,.482,2.47,'retaining')
            t.block(x,y,.206,.477,.477,.344,'slate')
            t.block(x,y,.537,.285,.285,2.856,'ivory')
            t.block(x,y,3.264,.462,.462,.172,'plinth')
    for a in range(0,360,90):
        r=t.at(0,0,a)
        r.beam((-2.921,-2.797,3.351),(2.921,-2.797,3.351),.255,.245,'ivory')
        r.beam((-3.456,-3.456,3.453),(3.456,-3.456,3.453),.118,.169,'cloud')
        for x in np.linspace(-2.718,2.718,10):
            r.block(x,-2.981,3.471,.094,1.051,.088,'iron')
        r.tri((-3.471,-3.471,3.53),(3.471,-3.471,3.53),(0,0,4.661),'stoneGrey')
        r.beam((-3.499,-3.492,3.537),(0,0,4.66),.129,.116,'slab')
        for j in range(1,13):
            h=j/13;w=3.454*(1-h)
            r.beam((-w,-w,3.548+h*1.12),(w,-w,3.548+h*1.12),.036,.039,'slate')
        if a!=180:
            handrail(r,[(-2.63,-2.974,.212),(2.63,-2.974,.212)],.942,1.55,'iron')
            for x in np.arange(-2.577,2.591,.187):r.block(x,-2.977,.264,.022,.033,.894,'metal')
            for x in [-1.79,1.79]:r.block(x,-2.543,.211,.316,.51,.359,'plinth')
            for y in np.arange(-2.781,-2.24,.141):r.block(0,y,.559,4.554,.119,.085,'wood')
        else:
            for j in [-1,1]:handrail(r,[(j*2.647,-2.979,.217),(j*1.152,-2.979,.217)],.922,1.4,'grayframe')
    t.tube(0,0,4.589,4.761,.167,'plinth',10,.119)
    for j in [-1.,1.]:
        handrail(t,[(1.164*j,3.21,.214),(1.164*j,10.579,.023)],.917,1.369,'grayframe')
        for y in [3.766,6.391,9.496]:
            t.block(.964*j,y,-2.528,.266,.31,2.536,'retaining')
    for j in range(37):
        r=t.at(0,3.45+j*.201,z=.211-.00499*j)
        r.block(0,0,-.25,2.451,.201,.209,'plinth')
        r.block(0,0,-.05,2.491,.195,.051,'step'if j%7 else 'pavement')
    t.flat(-1.26,10.722,1.26,13.98,.039,'paver')
    st.custom.append(t.poly(rect(-3.74,-3.74,3.74,13.985)))
if __name__=='__main__':extract()


def parterre(sc,st):
    """两侧成组的乔木与园路相邻，中央草地留给廊前视线。参考 A1 A2。"""
    s=sc.new('Pk05a','05 土木、建筑与益清湖','益清湖西岸花木和湖石',base(265,565).at(48.5,-8.98,75.83),kind='environment',src='P+B1+A1+A2')
    rng=random.Random(49362)
    plants=[(-18.41,-15.882,'mango5',.753),(-12.747,-13.419,'camphor1',.656),(-7.362,-10.658,'Avenue2',1.197),(-2.283,-8.817,'yellow0',.471),(4.913,-6.498,'camphor4',.528),(9.524,-7.083,'willow2',.648),(13.637,-8.331,'mango1',.587),(20.624,-6.811,'casia3',.735),(24.836,-6.425,'broad2',.652),(-5.424,-18.893,'yellow2',.429),(6.164,-16.419,'broad1',.391)]
    for i,(x,y,key,sz) in enumerate(plants):
        p=Point(s.p(x,y))
        if st.lakes.distance(p)<.108 or st.built.distance(p)<.521:continue
        z=.015 if st.apron.contains(p) else -.132
        s.tube(x,y,z-.021,z+.023,.898*sz,'natural',14,.729*sz)
        s.tube(x,y,z+.017,z+.031,.559*sz,'mulch',14)
        s.instance(key,x,y,z,rng.random()*360,(sz,sz*.993,sz*1.083),i*34.8)
        for j in range(7):
            a,b=polar(rng.uniform(.375,1.284),rng.random()*360)
            q=Point(s.p(x+a,y+b))
            if st.apron.distance(q)>.15 and st.lakes.distance(q)>.03:
                s.instance('Patch'+str(rng.choice([0,1,2,2])),x+a,y+b,z+.027,j*123.51,rng.uniform(.388,.791),i*14.7+j)
    for j in range(35):
        x=-17.455+1.132*j
        y=-12.471+.396*x+rng.uniform(-.261,.363)
        p=Point(s.p(x,y))
        if st.apron.distance(p)>.36 and st.built.distance(p)>.41:
            s.instance('Garden'if j in [0,1,2,15,17,18,30] else 'Bush',x,y,-.132,51.1*j,rng.uniform(.517,.889),rng.uniform(.4,28.11))

