"""嘉锡大道。P 五座矩形花床，L4 航拍的中槽、层次及步道，AX 和 EG26A 正面修剪高度。"""
from geo import *
from grow import blade,grow,shift,twig,bent
from baseplan import JAX
# 从西向东数，最高两端浅色，迎新时的斜旗、欢迎字为临时布置。
SEQUENCE=((2,1,2),(0,1,2),(0,1,0),(2,1,2),(0,1,2))
def arches():
    for row in range(5):
        start=52.4+43.96*row
        for k in range(3):
            xx=start+.264+12.23*k
            last=xx+11.973
            kind=SEQUENCE[row][k]
            for side in (-1,1):
                yield xx,last,side,kind,row,k
def crown(x,t,xc,row,k):
    v=min(1.,max(.0,t))
    s=sin(pi*v)**.586
    edge=max(0.,abs(x-xc)-5.51)/.477
    return (.946+.412*s+.067*sin(row*22.+k*3.)-.239*edge**1.7
          +.0341*sin(.913*x+t*13.)+.019*sin(4.31*x+t*3.2)+.0168*sin(19.11*t+3.7*x))
def beds(g):
    for x0,x1,side,kind,row,k in arches():
        if side<0 and k==0:
            t=g.at(x0-.264,0)
            t.box(.0,-7.28,.117,37.,7.48,.243,'curb',cap='soil')
            for i in range(31):
                for y in [-7.23,7.43]:t.block((i+.5)*37./31.,y,.23,1.178,.18,.092,'paver')
            for v in [0.,36.85]:
                for j in range(12):
                    t.block(v+.074,-6.55+1.207*j,.23,.148,1.193,.081,'curb')
            t.box(.258,-.023,.224,36.742,.215,.275,'wetedge')
        # 两侧和顶面连续起拱，边缘沿高度向内回缩
        m=['tea','maroon','goldleaf'][kind]
        xc=(x0+x1)*.5
        def vertex(x,t):
            return (x,.094+side*(.188+t*6.831),crown(x,t,xc,row,k))
        grid=[[vertex(x,t)for t in np.linspace(.0,1.,22)]for x in np.linspace(x0,x1,22)]
        for a,b in zip(grid[:-1],grid[1:]):
            for j in range(21):
                g.quad(a[j],b[j],b[j+1],a[j+1],m)
        for ar in (grid[0],grid[-1],[r[0]for r in grid],[r[-1]for r in grid]):
            for a,b in zip(ar[:-1],ar[1:]):
                def corner(v,d,h):
                    return (xc+(v[0]-xc)*d,.094+side*3.6+(v[1]-.094-side*3.6)*d,h)
                p,q=corner(a,1.014,a[2]-.18),corner(b,1.014,b[2]-.18)
                g.quad(a,b,q,p,m)
                g.quad(p,q,corner(b,.983,.22),corner(a,.983,.22),m)
def tips(sc):
    rng=random.Random(327);u=rng.uniform
    for x0,x1,side,kind,row,k in arches():
        g=Draft(JAX,sc.mesh['E03'],sc)
        for x in np.linspace(x0+.34,x1-.34,12):
            for y in np.linspace(.061,.937,7):
                dx=x+u(-.077,.078);dy=y+u(-.009,.009)
                z=crown(dx,dy,(x0+x1)*.5,row,k)
                g.instance('Cushion'+str(kind),dx,.094+side*(.188+dy*6.831),z-.049,u(.0,360.),(u(.86,1.202),u(.91,1.149),u(.616,.965)),u(.0,37.))
        for x in [x0+.018,x1-.018]:
            for y in np.linspace(.058,.936,9):
                z=crown(x,y,(x0+x1)*.5,row,k)
                g.instance('Cushion'+str(kind),x,.094+side*(.188+y*6.831),z-.164,u(-5.,5.),(.274,.876,.959),u(.0,97.))
    for sign in [-1,1]:
        for j in range(34):
            x=52+6.48*j
            t=g.at(x,14.83*sign)
            for i in [-1,1]:
                t.block(0.,.831*i,.129,1.689,.081,.152,'curb')
                t.block(.811*i,0.,.131,.071,1.612,.142,'curb')
            for i in range(5+(j%5)):
                a=2.4*i+u(-.27,.21)
                q=polar(u(.493,.763),degrees(a))
                t.instance('Mondo'+str((j+i)%5),*q,.229,u(0.,360.),u(.48,.74),u(0.,37.))
            if j%2==0:t.instance('Shed1',0.,-.488*sign,.235,u(.0,360.),(.74,.556,.74),u(.0,13.))
    mulch_axis(sc)
    flush(sc)
    # 白叶路灯位于两列乔木以外，留出树列内侧行人通道。
def pollard(g,tip,i):
    # 有偏心、缺冠与修剪后的次生枝。上下冠幅分别变化，不使用实心冠球。
    rng=random.Random(13177+i*18127);u=rng.uniform
    layers=(3.274,3.417,3.73,3.381,3.793)
    H=layers[i%5]*u(.933,1.017)
    az=u(0.,tau);bark=rng.choice([222,133,225,223])
    p=(.0,.0,.0);q=shift(p,u(.011,.149),az,H)
    top=shift(q,.099,az+1.2,1.27)
    grow(g,[(0.,0.,-.24),(.0,.0,.104),shift(p,.036,az,.59),lerp(p,q,.719),q,top],[.384,.283,.214,.189,.156,.087],bark,18,az,.174)
    for j in range(8):
        a=az+j*2.399
        grow(g,[lerp(p,q,.174),shift(p,.253,a,.117),shift(p,u(.442,.717),a+.14,-.01)],[.117,.075,.012],bark,8,a)
    center=shift(q,u(.051,.308),az,2.649)
    radius=u(2.23,2.625)
    high=u(2.443,2.926)
    leaf=[82,95,199,204,199,203,202,211,199] if i%3 else [211,204,203,95,199,204,81,203,209]
    # 保持照片中整齐的树列，枝内有弯折的老枝、侧枝萌发和透光缝。
    rq=random.Random(54031+i*4813);v0=rq.uniform
    aperture=az+v0(.0,tau)
    def edge_dist(a,z):
        hollow=max(.0,cos(a-aperture))**7*(.77-.21*z)
        return 1.+.051*sin(3*a+2*z)+.041*cos(4.*z-2.*a)-.214*hollow
    for j in range(5+i%3):
        a=az+2.399*j
        p0=lerp(p,q,v0(.657,.985))
        p1=shift(p0,v0(.189,.253),a,v0(.061,.173))
        p2=shift(p1,v0(.016,.053),a-.08,v0(.018,.052))
        grow(g,[p0,p1,p2],[.098,.062,.039],bark,9,a)
        g.rod(p2,shift(p2,.005,a,.004),.042,'bark4',9,.036)
        if j%3:continue
        end=shift(p1,v0(.38,.668),a,.427)
        mid=shift(lerp(p1,end,.51),.075,a+1.31,-.061)
        grow(g,[p1,mid,end],[.013,.008,.003],bark,4,a)
        for z in range(4):
            w=lerp(mid,end,.31+.215*z)
            blade(g,w,v0(.138,.218),v0(.193,.291),a+(z%2-.5)*1.71,v0(-.64,.33),.41,rq.choice(leaf))
    for j in range(15):
        a=j*2.39996+az+u(-.31,.263)
        f=(j+.52)/15.
        z=-.756+1.751*f
        upper=lerp(q,top,.2+.72*f)
        r=sqrt(1.-z*z)*radius
        # 相邻主枝倾向同一光缝，保留修剪后向上折转的枝势
        eta=edge_dist(a,z)
        dest=shift(center,r*.724*eta,a,high*z*.814)
        joint=lerp(q,top,.051+f*.712)
        elbow=shift(lerp(joint,dest,.238),v0(.047,.149),a+1.61,-.099)
        mid=shift(lerp(upper,dest,.476),.211,a-.55,.073)
        out=shift(lerp(mid,dest,.707),.087,a+.94,-.086)
        grow(g,[joint,elbow,mid,out,dest],[.096-.031*f,.084-.029*f,.064,.042,.025],bark,9,a)
        for sign in (-1.,1.):
            side=shift(lerp(elbow,mid,.869),.31,a+sign*.917,.222)
            if rq.random()<.24:continue
            w=shift(side,v0(.234,.634),a+sign*.587,v0(.19,.709))
            grow(g,[lerp(elbow,mid,.56),side,w],[.033,.019,.006],bark,5,a)
            for l0 in range(5):
                b0=lerp(side,w,.421+l0*.1421)
                aa=a+l0*2.399
                v1=shift(b0,v0(.147,.269),aa,v0(-.089,.174))
                g.rod(b0,v1,.0071,bark,3,.0029)
                for l1 in range(3):
                    blade(g,v1,v0(.213,.351),v0(.268,.434),aa+1.911*l1,v0(-.927,.729),v0(-.91,.868),rq.choice(leaf))
        for n in range(5):
            t=min(.988,z+u(-.19,.21))
            a0=a+(n-2)*.351+u(-.122,.13)
            h0=sqrt(1.-t*t)
            v=shift(center,h0*radius*u(.802,1.107)*edge_dist(a0,t),a0,high*t*(1.+.06*sin(az+a0)))
            bent(g,lerp(mid,dest,u(.42,1.)),v,.043,.013,rng,bark,5,3)
            for b in range(5):
                a1=a0+2.41*b+u(-.63,.56)
                w=shift(v,u(.073,.362),a1,u(-.37,.448))
                g.rod(lerp(mid,v,.91),w,.013,bark,4,.0047)
                m=rng.choice(leaf)
                for c in range(8 if eta<.913 else 11):
                    ang=a1+2.399*c
                    l=u(.256,.712);angle=u(-1.046,1.319)
                    blade(g,w,l*u(.875,1.298),l,ang,angle,u(-1.41,1.341),m if c%2 else rng.choice(leaf))
                    if c in (0,5):twig(tip,shift(w,l*.53,ang,l*.54*sin(angle)),ang,angle*.4,rng,'avenue')

def flush(sc):
    # 一平方米一组新梢。种植基部在色块之内，轻微露出下层修剪叶簇。
    # 同一条花床的两半分开生成。保留中轴排水细槽，天际线来自照片的修剪轮廓。
    r=random.Random(582013);u=r.uniform
    for k in range(12):
        b=sc.new('BudAxis%02d'%k,'16 植物与水生群落','嘉锡大道修剪面 · 新梢 %02d'%(k+1),template=True,style=15,plant='leaflets')
        for i in range(18+k%5):
            x,y=u(-.51,.51),u(-.488,.482)
            a=u(0,tau)
            p=(x,y,-.071)
            h=u(.103,.199)+(.064 if k%4==2 and i%7==0 else .0)
            q=shift(p,u(.017,.093),a,h)
            b.rod(p,q,u(.0027,.0043),'bark5',3,.00118)
            pairs=r.randint(3,5)
            for j in range(pairs):
                f=(j+.94)/pairs
                d=a+.441+j*1.791
                s=lerp(p,q,.243+.754*f)
                for sign in [0.,pi]:
                    phi=d+sign+u(-.29,.22)
                    slope=u(.09,.789)+.38*f
                    length=u(.057,.104)*(1.068-.24*f)
                    # 叶片根端着枝，叶尖略翘。新长的小叶短一些。
                    blade(b,s,length*u(.447,.782),length,phi,slope,u(-.488,.574),r.choice([213,214,215,216,217]))
        b.mesh.bake()
    g=Draft(JAX,sc.mesh['E03'],sc)
    total=0
    for x0,x1,side,kind,row,k in arches():
        for i in range(12):
            for j in range(7):
                x=x0+(x1-x0)*(i+u(.286,.711))/12.
                t=(j+u(.367,.611))/7.
                y=.094+side*(.188+t*6.831)
                dense=.51+.187*sin(.822*x+.94*y)+.14*sin(2.833*x-2.24*y)+.13*cos(row*3.811+.755*y)
                if dense<.233 and r.random()<.81:continue
                z=crown(x,t,(x0+x1)*.5,row,k)
                # 第一和最后一排向内收，侧面不伸入中槽
                w=u(.84,.996) if 0<j<6 else u(.72,.873)
                h=.64+.53*dense+u(-.161,.163)
                seed=100*kind+u(.22,44.)
                g.instance('BudAxis%02d'%r.randrange(12),x,y,z+u(-.043,.016),u(0.,360.),(w,u(.96,1.083)*w,h),seed)
                total+=1
    sc.info['axis_beds']=dict(花床=5,半幅=30,新梢组=total,原型=12,树池=68,依据='EG26A、L4、AX 确认修剪面和色带。叶芽、材质与缺株分布为估计。')


def mulch_axis(sc):
    rng=random.Random(6290)
    u=rng.uniform;g=Draft(JAX,sc.mesh['E03'],sc)
    for side in [-1,1]:
        for i in range(34):
            t=g.at(52.+6.48*i,14.83*side)
            if 'Chip0' in sc.mesh:
                t.instance('Chip'+str(rng.randrange(5)),.0,.0,.19,90.*rng.randrange(4),u(.91,.983),u(.11,19.))
            for k in range(21):
                a=i+2.399*k
                d=u(.312,.689)
                p=(d*cos(a),d*sin(a),.187)
                s=u(.016,.058);q=shift(p,s,a,u(.0,.015))
                m=rng.choice(['fallen','fallen2','mulch','wetedge','mossbark','sprout','bark4'])
                t.tri(shift(p,s*.332,a-1.48,.006),shift(p,s*.457,a+1.79,.004),q,m)
            # 钢边下少量生出的杂草与泥线
            for j in range(4):
                rim=rng.choice([-1,1])*.712
                x=u(-.598,.598)
                t.block(x,rim,.178,u(.11,.27),.079,u(.021,.044),'mulch')
                for k in range(rng.randint(3,9)):
                    p=(x+u(-.072,.082),rim+u(-.047,.028),.19)
                    a=u(.0,tau)
                    t.tri(p,shift(p,.012,a-1.5,.026),shift(p,u(.031,.073),a,u(.031,.103)),rng.choice(['leafgreen','natural','tea','boxwood']))

