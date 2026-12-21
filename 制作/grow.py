"""热湿地区乔木。枝条拓扑、半径与叶簇层级在世界坐标中固定。
梢端独立叶片只负责近距离边缘和透光。中远景保留同一棵树的枝杈和叶簇。
"""
from geo import *
def shift(p,r,d,h):
    return (p[0]+cos(d)*r,p[1]+sin(d)*r,p[2]+h)
def rot(p,a,b,d):return p[0]+a,p[1]+b,p[2]+d
def V(a,b):return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def grow(g,v,R,m,n=8,seed=.0,flute=.076):
    # 沿不规则轴线作收梢连续放样，顺端部保持切向。基部可有沟槽
    u=None;last=None
    for i,(p,r)in enumerate(zip(v,R)):
        w=vec(v[max(i-1,0)],v[min(len(v)-1,i+1)])
        if u is None:u=norm(cross(w,(0.,1.,0.)if abs(w[2])>.52 else (0.,0.,1.)))
        v2=norm(cross(w,u));u=cross(v2,w)
        pts=[]
        for k in range(n):
            a=k*tau/n+seed
            coeff=(.62*cos(3*a+seed)+.26*cos(5*a+1.57*seed+i*.32)+.4*sin(2*a+.14*i))
            b=r*(1+flute*coeff)
            x=b*cos(a);y=b*sin(a)
            pts.append((p[0]+u[0]*x+v2[0]*y,p[1]+u[1]*x+v2[1]*y,p[2]+u[2]*x+v2[2]*y))
        if last:
            for j in range(n):g.mesh.face(last[j-1],last[j],pts[j],pts[j-1],m)
        last=pts
def blade(g,p,W,L,A,T,D,m):
    ca=cos(A);sa=sin(A);ct=cos(T);st=sin(T)
    sn=.5*W*sin(D);cs=.5*W*cos(D)
    x=-sa*cs-ca*sn*st;y=ca*cs-sa*sn*st;z=sn*ct
    v=rot(p,ca*ct*L,sa*ct*L,st*L)
    g.mesh.face(rot(p,-x,-y,-z),rot(p,x,y,z),rot(v,x,y,z),rot(v,-x,-y,-z),m)
def bent(g,a,b,r,R,rng,m,n=5,steps=2):
    L=dist(a,b)
    v=[a]
    rad=[r]
    swing=rng.uniform(-.091,.101)*L
    angle=rng.uniform(0,tau)
    for k in range(1,steps):
        f=k/steps
        v.append(shift(lerp(a,b,f),swing*sin(f*pi)+rng.uniform(-.026,.029)*L,angle+.52*k,rng.uniform(-.033,.057)*L))
        rad.append(r+f*(R-r)+r*.051)
    grow(g,v+[b],rad+[R],m,n,angle)
    return v[len(v)//2]
def twig(tip,p,d,tilt,rng,form):
    u=rng.uniform
    mango=form=='mango';fine=form=='casia';n=rng.randint(7,15)
    L=u(.263,.56) if not mango else u(.28,.46)
    q=shift(p,L*cos(tilt),d,L*sin(tilt))
    g=rng.choice([213,214,215,216,217])
    for i in range(n):
        k=(i+1)/n
        r=lerp(p,q,k)
        ang=d+(-1. if i%2 else 1.)*u(.18,1.54)
        t=u(-1.25,.28) if mango else tilt+u(-.97,.98)
        size=u(.145,.266) if mango else u(.084,.173)
        scale=u(.28,.466) if mango else u(.37,.652)
        if fine and i%3==1:
            blade(tip,r,.127,.237,ang,t,rng.uniform(-.73,.98),219)
        else:
            mat=rng.choice((g,g,g,216 if mango else 215,218 if k>.74 else 213))
            blade(tip,r,scale*size,size,ang,t,u(-1.32,1.27),mat)
    tip.rod(p,q,.0068,223,3,.0024)

species={
    'banyan':([202,202,203,95,199,211,203],.28,1.21,.78,.016),
    'camphor':([199,199,200,199,203,81,211],.32,1.,.86,.11),
    'broad':([83,84,199,199,202,203,90],.31,1.021,.849,.06),
    'mango':([204,205,205,204,205,85,204,204,206],.32,1.11,.83,-.263),
    'casia':([207,208,209,200,208,210,207],.36,.988,.91,.125),
    'yellow':([207,208,200,84,209,81,210],.34,1.06,.875,.076),
    'willow':([199,200,208,211,209,207],.28,.98,.78,.02),
    'forest':([211,211,199,82,202,203,199,95],.24,1.04,.91,.05),
    'avenue':([204,199,203,207,204,95,83],.56,1.,.532,.09)
}
def tree(g,tip,idx,form,k,R,H):
    rng=random.Random(10509+idx*773+stable(form)%9999);u=rng.uniform
    rng2=random.Random(5515+idx*321)
    leaves,ratio,spread,apical,dangle=species[form]
    banyan=form=='banyan';willow=form=='willow';mango=form=='mango'
    far=form=='forest';avenue=form=='avenue';slim=form in ('casia','yellow')
    mature=u(.924,1.078)
    radius=(.063 if banyan else .05 if not slim else .044)*R*mature
    if avenue:radius=.176
    stem=ratio*H*u(.86,1.08)
    bark=rng.choice([222,223,224,133,134,135] if not banyan else [222,223,224,225])
    # 地面上先收束基根，再分叉，避免等角锥形“支架”
    hip=u(.18,.61);az=u(0,tau)
    trunk=(u(-.14,.14),u(-.12,.12),hip)
    upper=shift(trunk,u(.028,.48) if not avenue else .072,az,stem-hip)
    middle=shift(lerp(trunk,upper,.51),u(-.11,.073),az-1.2,u(-.04,.11))
    crotch=shift(upper,u(.029,.29),az+.36,stem*.151)
    if far:
        grow(g,[(0.,0.,-.81),upper,crotch],[radius*1.24,radius*.83,radius*.41],bark,6,az)
    else:
        grow(g,[(.0,.0,-.49),(.0,.0,.007),lerp((0.,0.,0.),trunk,.49),trunk,middle,upper,crotch],
             [radius*1.84,radius*1.56,radius*1.22,radius*1.08,radius*.9,radius*.91,radius*.53],bark,15,az,.18)
        for j in range(rng.randint(6,11)):
            a=az+2.39996*j+u(-.49,.48)
            D=radius*u(2.15,4.7)
            p=shift((0.,0.,0.),radius*1.36,a,u(.087,.226))
            q=shift((0.,0.,0.),D*.71,a+u(-.21,.15),u(-.027,.051))
            r=shift((0.,0.,0.),D*1.22,a+u(-.21,.224),-.123)
            grow(g,[lerp((0.,0.,0.),trunk,.82),p,q,r],[radius*.48,radius*.36,radius*.207,.017],bark,6,a)
        if banyan:
            # 靠近老干的缠绕气根
            for j in range(6):
                phase=u(0,tau);d=u(.46,1.7)
                v=[shift(lerp((0.,0.,-.14),upper,j/7),radius*(.92+.28*(1.-j/7)),phase+d*j/6,.01)for j in range(8)]
                grow(g,v,[radius*(.11+.16*sin(j*pi/8)) for j in range(8)],bark,5,phase)
    # 侧枝斜向外伸，顶部主枝更竖直。使同一树种也有偏冠和不同层次。
    glow=u(-.1,.06);skew=u(-.18,.211);slant=u(.0,tau)
    high=max(H-stem,1.)
    for i in range(k):
        f=(i+.11)/k
        a=2.39996*i+u(-.408,.426)
        bias=(1.+skew*cos(a-slant)+.052*sin(3*a+slant))
        length=R*spread*(.78-.54*f**1.24)*u(.78,1.133)*bias
        height=(.255+.77*f)*high*u(.77,1.02)
        if banyan or willow:height*=.94
        if avenue:height=(.36+.59*f)*high
        p0=lerp(middle,crotch,min(1.18,u(.53,.92)+.32*f))
        p1=shift(p0,length*.231,a-.34,height*.389)
        p2=shift(p0,length*.517,a+u(-.23,.16),height*.667)
        p3=shift(p0,length*.91,a,height*.92)
        rw=radius*(.584-.122*f)*u(.84,1.12)
        grow(g,[p0,p1,p2,p3],[rw,rw*.86,rw*.564,rw*.247],bark,4 if far else 8,a,.113)
        if banyan and i in (0,2,4,5):
            # 数股下垂气根末端高度不同
            knot=lerp(p1,p2,u(.33,.98))
            end=.72 if i in (2,4) else -.11
            if end<0.:
                x,y,z=knot
                r=u(.05,.126)
                grow(g,[(x-.21,y+.078,-.3),(x-.23,y+.05,z*.28),(x,y+.05,z*.77),knot],[1.46*r,r,r*.68,r*.82],bark,7,a)
            for n in range(rng.randint(4,11)):
                v=shift(knot,.16*u(.1,1.2),2.4*n,u(-.021,.018))
                h=u(end,knot[2]-.3)
                t=shift(v,u(.033,.17),u(.0,tau),h-knot[2])
                bent(g,v,t,u(.009,.024),.004,rng,bark,3,3)
        bits=3 if far else (4 if not avenue else 3)
        for j in range(bits):
            a1=a+(-1 if j%2 else 1)*u(.79,1.89) if j<bits-1 else a+u(-.48,.54)
            b=lerp(p1,p2,u(.41,.94))if j==0 else lerp(p2,p3,u(.15,.97))if j<bits-1 else p3
            m=shift(b,R*u(.166,.389),a1,high*u(.012,.19))
            if i>k-3:m=shift(m,.04,a1,-.086*high)
            if far:g.rod(b,m,.053,bark,3,.021)
            else:bent(g,b,m,rw*.356,.019,rng,bark,5,3)
            sub=2 if far else (3 if avenue else 4)
            for n in range(sub):
                a2=a1+u(-.39,.43)+n*2.4
                dx=R*u(.098,.237)
                dy=u(-.084,.135)*high
                q=shift(lerp(b,m,u(.69,1.1)),dx,a2,dy)
                if not far:
                    start=lerp(b,m,u(.51,.89))
                    bent(g,start,q,.0235,.0095,rng,bark,3,2)
                clr=rng.choice(leaves)
                size=R*(u(.14,.258) if not far else u(.29,.433))
                if form=='camphor':size*=1.091
                if slim:size*=.98
                if form=='casia':
                    # 同一侧枝留出成片的枝隙，避免均匀削薄整个树冠。保持骨架和树木位置。
                    hole=.533*sin(2.*a1+i*.671+idx)+.267*cos(a2*2.19+j*.923)+.20*cos(4.5*a2)
                    size*=.417 if hole<-.46 else .723 if hole<-.131 else .911
                if avenue:size*=1.12
                count=(8 if not far else 7) if not mango else 7
                if j%2==1:count+=rng.randint(0,3)
                for qn in range(count):
                    azimuth=a2+2.39996*qn+u(-.57,.57)
                    elev=u(-.91,1.25)+dangle
                    if qn==0:elev=1.23-.61*f+dangle
                    if willow and qn>3:elev-=.29
                    l=size*u(.67,1.33)
                    w=l*u(.73,1.37)
                    if form in ('banyan','casia'):elev=elev*.71+.14
                    root=shift(q,u(-.21,.112)*l,azimuth,u(-.13,.041)*w)
                    color=rng.choice(leaves) if rng.random()<.59 else clr
                    blade(g,root,w,l,azimuth,elev,u(-1.49,1.43),color)
                    if not far and qn%3==0:
                        d=shift(root,l*.733*cos(elev),azimuth,l*.733*sin(elev))
                        if form=='casia':tip.rod(q,d,.0063,bark,3,.0024)
                        twig(tip,d,azimuth,elev*.54,rng2,form)
                if willow and i<6 and not far:
                    for l in range(3):
                        d=shift(q,u(.062,.59),l*2.4,u(-.15,.1))
                        length=max(.58,min(d[2]-.5,u(1.58,4.91)))
                        blade(g,d,u(.377,1.05),length,a1+u(-.81,.61),u(-1.51,-1.18),u(-1.4,1.4),rng.choice([220,221]))
                if mango and i<6 and n==1:
                    for l in range(rng.randint(1,4)):
                        v=shift(q,u(.076,.237),u(0.,tau),u(-.75,-.39))
                        tip.rod(q,v,.006,222,3,.002)
                        tip.rod(v,shift(v,.019,a,-.086),.037,193 if i%3==1 else 192,6,.029)
                        tip.rod(v,shift(v,.011,a,.071),.037,192,6,.011)

