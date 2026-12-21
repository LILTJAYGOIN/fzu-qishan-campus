"""中楼与旗杆相接的内弧。路弧按总图 P45621、P159056 所夹净宽修正。
只改变这个小段的实体、铺装和碰撞。保留其它路口、灯具间距和种植的既有随机序列。
"""
from geo import *
from fuwansquare import axis,FX
A=axis.at(FX,0.)
def weight(y):
    u=np.clip((abs(y)-9.57)/19.074,.0,1.)
    return 1.-u*u*(3.-2.*u)
def old(y):
    return 3.292+.0021*y-.00386*y*y
def offset(x,y):
    t=x-old(y)
    # 两道边线由原间隔 7.21 m 变为轴线处 6.32 m，接近岔路时逐渐复原。
    taper=np.clip((15.67-x)/7.25,.0,1.)*np.clip((x+9.12)/3.28,.0,1.)
    return weight(y)*(3.962+.00289*y*y-.12344*t)*taper
def transform(xy):
    x,y=A.local(*xy.T)
    return np.column_stack(A.p(x+offset(x,y),y))
def bend(x,y,az):
    X,Y=A.local(x,y)
    if X< -9.12 or X>15.67 or abs(Y)>28.644:return x,y,az
    xa,ya=A.p(X+offset(X,Y),Y)
    u,v=polar(.287,az)
    p,q=A.local(x+u,y+v)
    return xa,ya,direction((xa,ya),A.p(p+offset(p,q),q))
def patch(road,walk):
    region=A.poly(rect(-9.31,-28.92,15.82,28.92))
    def correct(p):
        local=sh.segmentize(p.intersection(region),.433)
        arc=sh.transform(local,transform)
        if not arc.is_valid:arc=arc.buffer(.0)
        return p.difference(region).union(arc).buffer(.0)
    r=correct(road)
    w=correct(walk)
    # 原人行道拓宽成旗台侧坪。沿用步行线西缘，保留双侧坡道的通行余地。
    y=np.linspace(-28.644,28.644,137)
    x=old(y)
    extra=Polygon([*zip(x-4.915,y),*zip((x-4.19+offset(x-4.19,y))[::-1],y[::-1])])
    w=w.union(A.poly(extra)).difference(r)
    return r,w
@lru_cache(1)
def no_green():
    y=np.linspace(-28.52,28.52,115)
    x=old(y)
    u=x+5.11+offset(x+5.11,y)
    return A.poly(Polygon([*zip(x-5.01,y),*zip(u[::-1],y[::-1])])).buffer(.145)
def finish(sc,st):
    # 旧中心线附近的灯和线盒按同一变换处理。广场前后不增加成排路灯。
    r,w=st.redrawn
    st.carriage=r;st.walks=w
    band=A.poly(rect(-9.29,-28.91,15.78,28.91))
    st.street=st.street.difference(band).union(r.intersection(band))
    st.road=st.road.difference(band).union(w.union(r).intersection(band))
    counts={}
    for key in ('Lantern','LampBase','Grate','Manhole','Walklight','Litterbin','Ribbon'):
        m=sc.mesh.get(key)
        if not m or not m.inst:continue
        moved=0
        for j,v in enumerate(m.inst):
            p,q=A.local(*v[:2])
            if abs(q)>28.644 or p< -9.12 or p>15.67:continue
            x,y,a=bend(*v[:2],v[3])
            if abs(q)<2.31 and 7.1<p<8.5 and key in ('Lantern','LampBase'):
                x,y=A.p(10.988,-7.934);a=60.83
            m.inst[j]=(x,y,v[2],a,*v[4:]);moved+=1
        if moved:counts[key]=moved
    sc.info['innerCorrection']={'origin_m':A.p(),'angle':A.a,'changed':counts,'reach_m':28.644,'references':[45621,159056,159105]}


def footprint():
    return union([rect(-4.795,-4.691,4.164,4.711),rect(-5.88,-1.21,-4.67,1.21),
       rect(-1.274,-5.673,.949,5.734)])

def pole(sc,t,start,H=19.06):
    # 旗台包角的坡面石、底栓与锥管。柱芯在原点，平台边线略偏心。
    t.block(-.109,.0,start,1.471,1.479,.242,'granite',cap='slab')
    b=t.at(-.073,.0)
    for j in range(4):
        p=b.at(.0,.0,j*90)
        p.quad((-.758,-.758,start+.235),(.758,-.758,start+.235),(.369,-.369,start+.479),(-.369,-.369,start+.479),'tile')
        for sign in [-1,1]:
            p.tube(.213*sign,-.244,start+.478,start+.529,.026,'steel',6)
    b.block(0.,0.,start+.453,.756,.756,.041,'alloy')
    t.tube(.0,.0,start+.478,start+.769,.225,'steel',20,.159)
    t.tube(.0,.0,start+.752,H-.194,.152,'alloy',24,.063)
    t.tube(.0,.0,H-.195,H,.12,'gold',18,.04)
    for z in [start+1.26,6.32,12.11,H-.647]:
        r=.165-.09*z/H
        t.tube(.0,.0,z,z+.063,r,'steel',18)
    for a,b in zip([2.163,8.42,14.33],[8.42,14.33,H-.197]):t.rod((-.213,.0,a),(-.213,.0,b),.006,'slab',4)
    fabric=sc.new('LG05Flag','12 园林与水岸','福万广场 · 旗面和包边',template=True,style=22)
    sc.instance('LG05Flag',*A.p(.077,.0,H-.453),-19.,1.,91.)
    # 同一曲面上分色三角化，五星与底布共用边界和风场。
    dx=.102
    marks=[]
    for x,z,r in [(5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)]:
        ang=-pi*.5 if r==3 else atan2(5.-z,5.-x)
        marks.append(Polygon([((x+(1. if i%2==0 else .381966)*r*cos(ang+i*pi/5.))*dx,(z+(1. if i%2==0 else .381966)*r*sin(ang+i*pi/5.))*dx)for i in range(10)]))
    stars=union(marks)
    def textile(x,z):
        a=x/(30.*dx)
        return x*.925,.091*sin(x*3.51+.55*z)*a+.073*sin(x*2.67-.14*z)*a,-z-.296*a**1.54+.039*a*sin(z+4.*x)
    for i in range(30):
        for j in range(20):
            tile=rect(i*dx,j*dx,(i+1)*dx,(j+1)*dx)
            for m,p in [('gold',stars.intersection(tile)),('scarlet',tile.difference(stars))]:
                for series in triangles(p):
                    for tri in series:fabric.tri(*[textile(u,v)for u,v in tri],m)
    for j in range(20):fabric.rod(textile(0.,j*dx),textile(0.,(j+1)*dx),.014,'linen',5)

def grille(g,track,h,outer=True):
    seen=set()
    for a,b in zip(track,track[1:]):
        count=max(1,round(dist(a,b)/(1.561 if outer else 1.42)))
        pieces=[lerp(a,b,j/count) for j in range(count+1)]
        for x,y in pieces:
            if (round(x,5),round(y,5)) in seen:continue
            seen.add((round(x,5),round(y,5)))
            t=g.at(x,y)
            t.block(0.,0.,h-.016,.331,.328,.183,'granite',cap='tile')
            t.block(0.,0.,h+.151,.241,.243,.782,'tile')
            t.block(0.,0.,h+.873,.295,.296,.102,'tile')
            t.block(0.,0.,h+.951,.217,.217,.294,'tile')
            t.block(0.,0.,h+1.237,.251,.253,.047,'tile')
            for k in range(4):
                side=t.at(0.,0.,90*k)
                side.panel(-.077,.077,-.109,h+.984,h+1.195,'slab')
                side.panel(-.061,.061,-.111,h+.998,h+1.18,'tile')
        for a1,b1 in zip(pieces,pieces[1:]):
            w=dist(a1,b1);s=g.at(*a1,direction(a1,b1))
            s.box(.102,-.092,h+.072,w-.102,.092,h+.256,'tile')
            s.box(.102,-.081,h+.746,w-.102,.081,h+.911,'tile')
            s.box(.112,-.074,h+.225,w-.112,.074,h+.582,'tile')
            for xx in (.242,w*.5,w-.242):
                s.block(xx,.0,h+.535,.084,.093,.249,'tile')
                s.block(xx,.0,h+.701,.15,.123,.057,'slab')
            for sign in [-1,1]:
                s.block(w*.5,.075*sign,h+.294,w-.441,.009,.223,'slab')
                s.block(w*.5,.082*sign,h+.317,w-.484,.007,.179,'tile')

def dais(sc,t,z):
    # 两层围合。外栏与 P45602/08/20/21 对应，内栏 P45611/13/16，侧梯 P45603/04/22/23。
    top=z+.473
    t.box(-4.738,-4.611,z-.101,4.091,4.576,top-.087,'granite')
    t.box(-4.774,-4.652,top-.096,4.11,4.613,top,'slab',cap='tile')
    for y in np.arange(-3.698,4.29,.934):t.flat(-4.724,y,4.103,y+.012,top+.002,'slab')
    for x in np.arange(-4.216,4.,1.233):t.flat(x,-4.579,x+.012,4.541,top+.003,'slab')
    for s in (-1,1):
        grille(t,[(-4.58,s*1.287),(-4.58,s*4.424),(-1.437,s*4.424)],top)
        grille(t,[(-2.155,s*.782),(-2.155,s*2.004),(-.904,s*2.004)],top,False)
    grille(t,[(1.291,4.434),(3.941,4.434),(3.941,-4.382),(1.286,-4.382)],top)
    grille(t,[(.62,1.982),(1.829,1.982),(1.829,-1.972),(.62,-1.972)],top,False)
    for x,y,ang,L,w in [(-5.853,.0,-90,1.141,2.271),(-.17,5.694,180,1.122,2.061),(-.17,-5.641,.0,1.061,2.061)]:
        u=t.at(x,y,ang)
        for j in range(3):
            k=j*L/3;h=z+(j+1)*.473/3.
            u.box(-w*.5,k,z-.048,w*.5,L+.091,h,'step',cap='tile')
            u.flat(-w*.5+.079,k+.052,w*.5-.079,k+.077,h+.003,'stoneGrey')
    pole(sc,t,top+.003)

