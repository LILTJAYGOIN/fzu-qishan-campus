"""思勤湖、致知湖的荷花。叶脉坐标固定在叶面。出水茎和水面浮叶分别放样。
荷塘范围由 BIRD02 和沿岸照片判断，花期参考福州新闻网 2024-06，具体叶种、密度和花色为情景估计。
"""
from geo import *
from grow import shift
from math import atan,exp,tanh
def stalk(g,p1,r,ang,rng,top,mat='green'):
    # 从水下分叉，末梢与叶背相接
    u=rng.uniform
    root=shift(p1,r,ang,-p1[2]-.135)
    drift=u(-.078,.071)
    last=root
    n=11 if p1[2]>.39 else 8
    phi=(ang+.95)+sin(p1[0]*111.+p1[1]*31.)*.823
    sag=min(.184,p1[2]*.312)
    bias=sin(ang*1.6+drift*108.)*.366
    for k in range(1,n+1):
        f=k/n
        S=sin(f*pi)
        w=S*drift*(1.277-.51*f)+.15*sag*sin(f*tau)
        t=sag*S*(bias+.18*f)+.138*sag*sin(f*tau-.166)*S
        q=lerp(root,p1,f)
        q=(q[0]+w*cos(ang-.84)+t*cos(phi),q[1]+w*sin(ang-.84)+t*sin(phi),q[2])
        w1=top*(1.225-.327*(k-1)/n+.13*max(0.,(k-1)/n-.85)*6.1)
        w2=top*(1.225-.327*f+.13*max(0.,f-.85)*6.1)
        g.rod(last,q,w1,mat,7,w2)
        if last[2]<=.004<q[2]:
            g.mesh.meta.setdefault('rootline',[]).append([round(x,6)for x in (*last,*q,w1)])
        last=q
def pad(g,fields,C,r,angle,up,young,rng):
    u=rng.uniform
    # 成熟叶、碗状叶、反卷叶、未完全展开的新叶和将沉水的残叶分开取样。
    age=rng.random()
    old=age>.818 and not young
    m=rng.choice(['lotusWax']*5+['lotusBlue']*4+['lotusLime'])
    if young:m='lotusLime'
    arc_count=64 if up else 43
    T=u(.0,tau)
    h=rng.choice([u(-.136,.013),u(.085,.351),u(-.049,.177)]) if up else u(-.056,.038)
    dy=u(.821,1.052)
    dip=u(-.679,.571) if up else u(-.074,.067)
    roll=0.
    if young:
        dip=u(-1.053,1.129);h=u(.307,.792)
        roll=rng.choice([u(.672,.892),u(.296,.598),u(.611,1.11)])
        dy*=u(.456,.697)
    elif old and up:
        h=u(-.35,-.04)
        dip=u(-.712,.869)
    # 不等宽的几个褶区，加上鞍状的大弯曲，避免所有叶缘呈相同的小锯齿。
    lobes=[]
    for _ in range(rng.randint(2,5)):
        lobes.append((u(0,tau),u(.24,.953),u(-.254,.269) if up else u(-.033,.056)))
    waves=rng.choice([6,8,9,11])
    tilt=u(-.211,.236) if up else u(-.016,.034)
    pinch=u(-.025,.152)
    edge=u(-.145,.061) if up else u(-.024,.011)
    if old:edge-=u(.082,.281) if up else u(.015,.064)
    crumple=u(.0036,.036) if up else u(.0013,.012)
    tone=u(.807,.979)if old else u(.092,.667)
    phase=u(.0,tau)
    theta=u(0.,tau)
    split=rng.choice([0,0,0,1,1,2])if not old else rng.randint(2,5)
    torn={rng.randrange(arc_count):u(.156,.486) for _ in range(split)}
    damaged={i:u(.076,.241) for i in torn}
    # 旧种子的边缘破损由角度重投影，增加采样不会挪动下株叶子。
    rate=arc_count
    # 立叶迎着低角度视线，放密靠近叶缘的采样。折痕沿主脉两侧弯曲。
    arc_count=(144 if r>.216 else 122) if up else 74
    torn={round(i*arc_count/rate)%arc_count:v for i,v in torn.items()}
    damaged={round(i*arc_count/rate)%arc_count:v for i,v in damaged.items()}
    # 保留落点和主裂位置。旧版深缺口在外圈会沿半径倒折。
    # 依瓣面展宽断缘，旧叶有不对称虫蚀，初叶以皱褶为主。
    rng2=random.Random(f'Nelumbo-rim/{phase:.8f}/{angle:.5f}')
    tears=[]
    for ix,depth in torn.items():
        scale=(.213 if young else .394 if not old else .552)
        tears.append((ix+rng2.uniform(-.317,.312),min(.173,depth*scale),
                      rng2.uniform(.72,2.71),rng2.uniform(.63,2.02),damaged[ix]))
    if not young:
        for j in range(rng2.randrange(1,7 if old else 4)):
            tears.append((rng2.uniform(0,arc_count),rng2.uniform(.012,.059) if old else rng2.uniform(.004,.031),
                          rng2.uniform(.67,1.56),rng2.uniform(.55,1.89),rng2.uniform(.018,.049)))
    def rim(i):
        bite=0.;bruise=0.;shift=0.
        for ix,d,left,right,damage in tears:
            dx=(i-ix+.5*arc_count)%arc_count-.5*arc_count
            a=dx/(left if dx<0 else right)
            if abs(a)>3.142:continue
            erode=exp(-1.44*abs(a)**1.546)
            bite=max(bite,d*erode)
            bruise=max(bruise,damage*exp(-.681*a*a))
            shift+=d*.91*a*exp(-.692*a*a)
        return (min(.208,bite),bruise,shift)
    tone=round(tone*255.)/255.
    ribs=floor(17+tone*8.)
    seam=tone*13.121
    # 荷叶盾状，叶柄附近凹，弧长到边缘分成数个相对舒展的瓣。
    # 大叶向阳时像浅盘，老叶外侧下垂，新叶沿中轴卷起。
    tilt0=atan(dip)
    wobble=.621+.38*cos(theta-1.371)
    if up:
        h=.48*h+.156+.133*sin(phase*1.88) if not young and not old else h*.88
        if old:h+=.141-.091*wobble
    levels=[.0,.027,.054,.084,.127,.19,.278,.381,.481,.57,.653,.725,.789,.848,.897,.937,.972,1.] if up else [.0,.062,.117,.192,.364,.513,.667,.784,.861,.935,1.]
    def curve(a,q,i):
        bite,dimple,rimcurl=rim(i)
        # 每个扇区与叶缘连续相接。径脉到达叶缘前分叉并伴有窄褶。
        b=sin(3.*a+T)+.39*cos(5.*a+phase)+.41*cos(4.*a+2.*phase)
        w=.41*b+.092*sin(7*a+phase)
        wave=sin(waves*a+T+.79*b)
        rib_phase=a*ribs+.47*sin(3.*a)+.41*cos(2.*a+tone*7.)+seam
        # 主脉终点只在局部形成褶区。逆光看轮廓，允许连续六七根脉都不掀起叶缘。
        pinch_zone=.5+.5*tanh(1.326*(sin(2.*a+phase)+.733*cos(4.*a+theta)+.291*sin(7.*a-T)))
        ripple=sin(rib_phase+.33*cos(6.*a+phase))+.233*cos((ribs+8)*a+theta)
        rise=(.0017+.013*wobble)*(.159+.891*pinch_zone) if up else .0028
        primary=(.108+.135*wobble)*w if up else .038*w
        amp=(.014+crumple)*(.47+.518*cos(4.*a+phase)+.34*sin(3.*a)+.293*pinch_zone) if up else crumple
        bent=(q+edge)*(.814 if up else .657)
        R=1.+.091*w+.027*sin(2.*a+.7)+.011*wave
        if up:R-=.235*(h+primary+bent)**2
        lean=cos(tilt0);pitch=sin(tilt0)
        ca,sa=cos(a),sin(a)
        aa=cos(angle);bb=sin(angle)
        pts=[]
        for v in levels:
            # 缺刻为向心细裂口。两侧只在外缘收缩，不造出笔直的折面。
            m=v-bite*v**2.68
            roughEdge=.0043*sin(32.*a+phase+cos(8.*a))+.0068*cos(21.*a-T)
            s=m*(R-.007*m**5*(1.-ripple)+roughEdge*(1.47 if old else .922)*m**6)
            z=(h*(m+.719*m*(1.-m)*(.124-m))+
               tilt*sin(2.*a+theta)*m**1.915+primary*m*m+
               bent*m**3.628+amp*wave*m**3.34+rise*ripple*m**4.27-
               .216*dimple*m**5.1+rimcurl*m**4.94)
            z+=.0082*m**1.921*cos(rib_phase+.57*m)*(.43+.57*wobble) if up else .0
            # 同一叶内的弯折并不从中心齐发。渐变的曲率打破照明上的三角亮条。
            z+=(.019 if up else .0039)*m*m*sin(5.*a+1.576*m+phase)*sin(2.37*m-.16+a)
            z+=.0071*m**2.47*cos((ribs-3)*a+3.*m+theta) if up else .0
            x=s*ca
            y=s*sa
            if young:
                curl=(1.24+roll)*y
                z+=.42*(1.-cos(curl))+.168*m*y
                y=sin(curl)/(1.24+roll)
            z-=.055*max(0.,1.-m*6.8)**2
            z+=.021*exp(-((m-.073)*16.)**2)
            x=x*(1.-pinch*abs(y))+.044*m*m
            y*=dy
            x,z=x*lean-z*pitch,z*lean+x*pitch
            X=aa*x-bb*y;Y=bb*x+aa*y
            height=C[2]+z*r
            if not up:height=.015+.042*tanh((height-.015)*23.86)
            pos=C[0]+X*r,C[1]+Y*r,height
            pts.append((pos,(.5+.5*ca*m,.5+.5*sa*m,tone)))
        return pts
    loops=[]
    for i in range(arc_count):
        a=tau*i/arc_count
        q=0.
        for center,width,amp in lobes:
            da=min(abs(a-center),tau-abs(a-center))
            if da<width:q+=amp*cos(.5*pi*da/width)**2
        loops.append(curve(a,q,i))
    # 保存叶脉坐标，不更改既有的人物图集通道
    for i in range(arc_count):
        left,right=loops[i-1],loops[i]
        for j in range(1,len(levels)):
            verts=[left[j-1],left[j],right[j],right[j-1]if j>1 else right[j]]
            g.quad(*(pt for pt,uv in verts),m)
            fields.append([uv for pt,uv in verts])
    if up:stalk(g,loops[0][0][0],u(.063,.204),angle-.74,rng,u(.0039,.0063))
def calyx(g,p,r,ang,stage,flavor,bend):
    # 花萼包裹未开的花苞。尖端偏向一侧，初开时向外反折。
    u=.5+.5*sin(flavor*1.413)
    roundness=.73+.17*u
    n=4 if stage==0 else 3
    for i in range(n):
        a=ang+tau*i/n+.115*cos(i*2.1)
        height=(.625-.19*stage+.367*cos(1.7*i+ang)+.14*u)*r
        height=max(.224*r,height)
        curve=[]
        for j in range(10):
            v=j/9.
            row=[]
            for t in np.linspace(-1.,1.,7):
                h=height*(v-.044)+r*.048*t*t*sin(pi*v)
                rad=r*(.047+.313*sin(v*(.641+.194*u)*pi)**.849*roundness+.059*v+.267*stage*v*v)
                da=t*(.962 if stage==0 else .684)*sin(pi*v)**.471
                q=shift(p,rad,a+da+.088*v,h)
                q=shift(q,h*bend,ang,.0)
                row.append(q)
            curve.append(row)
        for b in range(9):
            for k in range(6):
                g.quad(curve[b][k],curve[b][k+1],curve[b+1][k+1],curve[b+1][k],'green')
def blossom(g,fields,p,r,ang,stage,rng,flavor):
    u=rng.uniform
    stalk(g,p,u(.096,.244),ang,rng,.0059)
    n=21 if stage==2 else 15 if stage==1 else 10
    bend=u(-.207,.293)
    slump=u(-.311,.134)
    spread=u(.79,1.082)
    bend+=.113*sin(flavor*1.13)
    if flavor==7:bend=-.368
    if flavor==16:bend=.232
    if flavor==18:bend=.055
    if flavor==9:spread*=1.223
    calyx(g,p,r,ang,stage,flavor,bend)
    # 每瓣都是弯曲的两侧薄片，与中肋有轻微折角。花托、芯和露出的黄蕊分开。
    hue=u(.131,.89)
    # 外瓣平伸，内瓣直立。基部靠近花托，瓣片中间拱起、两侧略向内抱。
    petals=13 if stage==2 else 12 if stage==1 else 10
    bands=8
    for j in range(n):
        a=ang+2.4*j+u(-.158,.136)
        f=j/n
        opening=((1.096-.721*f) if stage==2 else (.634-.543*f)if stage==1 else .047)*spread
        opening*=u(.91,1.133)
        if flavor==16:opening=(.357-.341*f)*(1.+.381*cos(a+1.1))
        wing=u(.923,1.187)
        lift=u(.971,1.1)
        side=u(-.118,.201)
        fold=u(.167,.258)
        V=[]
        for i in range(petals+1):
            v=i/petals
            bulge=sin(v*pi)
            body=bulge**.781*(1.-.104*v+.058*sin(2.*v*pi))
            width=(.07*(1.-v)+.004+(wing*.332 if stage else .183)*(1-f*.251)*body)*r
            x=r*(.114+.191*sin(.874*pi*v)+opening*v-(.088 if stage else .167)*v**4)
            if not stage:
                # 上端收成一束尖头。不同花龄的萼片高度和向光偏转不同。
                x=r*(.029+.32*sin(pi*(.958*v+.038))**.718*(1.02-.147*f)+.016*(1.-v))
                width=r*.247*(sin(pi*v)**.726+.008)*(1.-.396*v)
            h=r*lift*((1.193-.553*opening)*v+.116*v**.661+(.117+slump*(1.-f))*v*v)
            h-=r*max(opening-.881,.0)*.733*v**3.368
            if not stage:h=r*(1.052+.401*f+.051*cos(a))*v*(.86 if flavor==7 else 1.13)
            if flavor==16:h*=.871+.243*f
            base=shift(p,x,a+side*v*v,h)
            base=shift(base,h*bend,ang,.0)
            row=[]
            for step in range(bands+1):
                d=2.*step/bands-1.
                curl=r*fold*d*d*body
                mid=shift(base,-curl*(.79-.472*opening),a,curl*(.364+.316*opening))
                point=shift(mid,width*d,a+1.571,r*(.079*abs(d)**1.3+.14*side*d)*body)
                row.append((point,(d*.5+.5,v,hue*.527+.469*(1.-f))))
            V.append(row)
        for l in range(petals):
            for t in range(bands):
                corners=[V[l][t],V[l+1][t],V[l+1][t+1],V[l][t+1]]
                g.quad(*(x for x,v in corners),'lotusPetal')
                fields.append([v for x,v in corners])
    if stage>0:
        g.tube(*p[:2],p[2]+.05*r,p[2]+r*.394,.094*r,'yellow',14,.167*r)
        for j in range(34):
            az=tau*j/34.
            q=shift(p,(.116+.018*sin(2.73*j))*r,az,r*.103)
            end=shift(q,(.089+.058*sin(1.31*j))*r,az+.11*sin(j),r*(.314+.035*cos(j*2.41)))
            g.rod(q,end,.00116,'yellow',4,.00144)
            g.rod(end,shift(end,.014*r,az,.043*r),.00183,'yellow',4,.0011)

def clump(g,k):
    fields=[]
    rng=random.Random(61781+k*513)
    u=rng.uniform
    n=[14,16,16,15,11,8,11,13,13,8,7,9,5,6,4,13,16,11,15,11][k]
    # 面范围包含柄、叶片和蕊。在纹理坐标第三分量的整数位保存单茎号，风动可各自偏移。
    first=[]
    # 在簇内错落开叶。小株、较密的成株和疏落的浮叶分开组合。
    for j in range(n):
        a=j*2.399963+k+.216*sin(j)
        offset=sqrt((j+.61)/n)*u(.883,1.432)
        up=rng.random()<[.65,.42,.491,.56,.18,.061,.383,.697,.271,.816,.51,.078,.0,.264,.0,.79,.371,.564,.767,.355][k]
        young=up and rng.random()<.117
        h=u(.186,.694) if up else u(.006,.042)
        if k in [3,9,15] and up:h+=u(.038,.189)
        r=(u(.153,.356)if up else u(.123,.311)) if not young else u(.094,.196)
        if k in [12,13,14]:r*=.874
        C=shift((0.,0.,0.),offset,a,h)
        first.append(sum(len(a)for a,b in g.mesh.arr)+len(g.mesh.faces))
        pad(g,fields,C,r,rng.uniform(.0,tau),up,young,rng)
    # 六月初的开花量克制。多数为花苞或初放。
    if k in (0,3,7,9,16,18):
        a=u(0,tau)
        h={0:.629,3:.719,7:.581,9:.855,16:.408,18:.973}[k]
        C=shift((0,0,0),u(.274,.964),a,h+u(-.085,.083))
        first.append(sum(len(a)for a,b in g.mesh.arr)+len(g.mesh.faces))
        blossom(g,fields,C,u(.078,.124)*{7:.908,16:1.144,9:1.071}.get(k,1.),a,{0:1,3:2,7:0,9:1,16:1,18:0}[k],rng,k)
    p,m=g.mesh.asarray()
    UV=np.zeros((len(m),4,3),'f')
    idx=np.isin(m,[98,141,144,145])
    UV[idx]=np.asarray(fields,'f')
    assert np.min(UV)>=-.000001 and np.max(UV[:,:,2])<1.
    first.append(len(m))
    for i,(a,b)in enumerate(zip(first,first[1:])):UV[a:b,:,2]+=i+1
    g.mesh.meta['shoot_count']=len(first)-1
    g.mesh.outfit=UV
def families(sc):
    for k in range(20):
        g=sc.new('Nelumbo'+str(k),'16 植物与水生群落','荷叶与初花 '+str(k+1),template=True,style=4,plant='floating',texcoords='NelumboUV')
        clump(g,k)

