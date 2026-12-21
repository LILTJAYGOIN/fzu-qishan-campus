"""东门校训水幕后的缓坡。HG04 与 EG26A 两个机位约束坡脚、矮箱和修剪面。
地面相对高程与弯坡为视觉推定。位置沿 JAX，坡从西向东上升。
"""
from geo import *
from grow import blade,shift
START=319.05
END=367.355
def smooth(t):
    t=max(0.,min(1.,t));return t*t*(3.-2.*t)
def margin(x):
    e=max(.0,2.764-(x-START))
    return 18.62+sqrt(max(0.,2.764**2-e*e))-2.764-.511*smooth((x-344.)/21.)
def rise(x,y):
    u=min(1.,max(.0,(x-START)/(END-START)))
    # 迎新正面照在 2666 px 原图上的草顶约 1320 行，近沿约 1435 行。
    high=.171+2.457*(1-(1-u)**2.55)
    bow=.165*max(0.,1.-(y/17.93)**2)*sin(pi*u)**2
    uneven=(.009*sin(.813*x+.624*y)+.0073*sin(2.312*y-.283*x)+.0037*cos(4.66*x+.31*y))
    # 临路边缘略折向收水沟，顶部不抬高白箱。
    return high+bow+uneven*sin(pi*u)-.074*smooth((abs(y)-15.83)/2.46)*sin(pi*u)
def sward(g):
    # 草坡、切边基层与沿路石材。弧形转角处改用较密的采样。
    xx=np.r_[np.linspace(START,START+2.76,19)[:-1],np.linspace(START+2.76,END,101)]
    def point(x,f):
        y=margin(x)*f
        return x,y,rise(x,y)
    strips=[[point(float(x),t/39)for t in range(-39,40)]for x in xx]
    for i,(a,b) in enumerate(zip(strips[:-1],strips[1:])):
        for j in range(len(a)-1):
            g.quad(a[j],b[j],b[j+1],a[j+1],'lawn')
        for v in (0,-1):
            p,q=(a[v],b[v]) if v==0 else (b[v],a[v])
            g.quad((*p[:2],.02),(*q[:2],.02),q,p,'soil')
    chain=list(reversed(strips[0]))+[row[0]for row in strips[1:]]
    def edge(a,b,delta):
        x1,y1,z1=a;x2,y2,z2=b
        long=hypot(x2-x1,y2-y1)
        if long<.01:return
        ux,uy=(y2-y1)/long,(x1-x2)/long
        def at(t,w,h):
            return (x1+(x2-x1)*t+ux*w,y1+(y2-y1)*t+uy*w,z1+(z2-z1)*t+h)
        c=at(.0,.148,-.034);d=at(1.,.148,-.034)
        material='slate' if delta%9==5 else 'stoneGrey'
        g.quad((*c[:2],.021),(*d[:2],.021),d,c,material)
        g.quad(c,d,at(1.,-.009,-.033),at(.0,-.009,-.033),'curb')
        if max(z1,z2)>.442:
            for z in np.arange(.272,max(z1,z2)-.1,.573):
                if z>min(z1,z2)-.062:continue
                c=at(0.,.149,-.052);d=at(1.,.149,-.052)
                g.quad((*c[:2],z),(*d[:2],z),(*d[:2],z+.016),(*c[:2],z+.016),'plinth')
        if long>.3 and delta%3==2:
            c=at(.955,.151,-.049);d=at(.982,.151,-.049)
            g.quad((*c[:2],.105),(*d[:2],.105),d,c,'plinth')
            g.quad(at(.955,.15,-.03),at(.982,.15,-.03),at(.982,.0,-.03),at(.955,.0,-.03),'plinth')
    side=[row[-1]for row in strips[::-1]]
    for points in [chain,side]:
        for i,(a,b)in enumerate(zip(points,points[1:])):edge(a,b,i)
    # 与照壁顶的折缝、挡水坎封口。
    for s in (-1.,1.):
        g.box(365.891,s*17.934,.038,367.394,s*19.341,2.583,'plinth',cap='slate')
        g.box(366.721,s*16.369,2.529,367.379,s*17.941,2.631,'slate')
    g.box(367.338,-18.131,.05,367.491,18.131,2.619,'soil',cap='slate')
def lawn(g):
    r=g.related('J03Sward','东门 · 校训水幕后草坡和侧沟',kind='detail',src='hg04+eg26A01')
    sward(r)
    # 追加可单独核对的园地范围。未改变校训墙基座。
    g.footprint(rect(START,-18.62,345.312,18.62),'门后连续草坡',0,2.63,False)
    # 铺地边缘留出缝隙。满铺盖板与篦子交替。
    for side in (-1,1):
        for i in range(49):
            x=319.84+i*.97
            y=side*(margin(x)+.412)
            r.block(x,y,.078,.942,.282,.052,'coping'if i%6 else 'iron')
            if i%6==0:
                for j in range(15):
                    r.block(x-.427+.061*j,y,.13,.027,.213,.005,'black')
    g.scene.info['J03ramp']=dict(依据=['hg04','eg26A01','eg26B01'],起止米=[START,END],
        说明='坡脚约束来自学校全景，坡面用入口正面照定比。非水准测量。花箱数量、草种及喷头分组为估计。')
def hedge(sc):
    for j in range(6):
        g=sc.new('J03Azalea'+str(j),'12 园林与水岸','东门 · 花箱常绿矮灌与残花 '+str(j+1),template=True,style=14,plant='leaflets')
        rng=random.Random(90147+j*9913);u=rng.uniform
        for n in range(14):
            a=n*2.398
            t=(-.211+n%5*.106+u(-.022,.022),u(-.187,.189),-.013)
            q=shift(t,u(.037,.111),a,u(.126,.179))
            g.rod(t,q,.009,'bark5',4,.0058)
            for k in range(5):
                h=a+1.2566*k+u(-.25,.25)
                p=shift(q,u(.053,.148),h,u(.091,.214))
                g.rod(q,p,.0048,'bark4',3,.0017)
                for z in range(8):
                    r=lerp(q,p,.076+.132*z)
                    phi=h+z*2.19
                    blade(g,r,u(.023,.053),u(.062,.112),phi,u(-.62,.91),u(-.881,.922),
                        rng.choice([214,216,217,215,213,218 if z>4 else 214]))
                if j>1 and rng.random()<.052*(j-1):
                    centre=shift(p,.0,.0,.013)
                    for v in range(5):
                        a0=1.2566*v+u(-.06,.06)
                        r0=shift(centre,.021,a0-.736,.007)
                        r1=shift(centre,.031,a0,u(.008,.031))
                        r2=shift(centre,.021,a0+.739,.009)
                        g.quad(centre,r0,r1,r2,rng.choice(['blossom','flower2','flower','blossom']))
def troughs(g):
    t=g.related('J03Blossom','东门 · 白色花箱与滴灌',kind='detail',src='eg26A01')
    hedge(g.scene)
    rng=random.Random(56221)
    front=366.913
    for side in (-1.,1.):
        for i in range(14):
            x=front-1.181*i-.588
            y=side*(15.754+.027*sin(1.83*i+side))
            z=rise(x,y)
            a=t.at(x,y,z=z)
            a.block(0,0,-.097,1.149,.695,.397,'steel')
            a.block(0,0,.268,1.057,.621,.061,'soil')
            a.block(0,0,.004,1.149,.688,.036,'vent')
            for s in (-1.,1.):
                a.block(.0,.353*s,.011,1.105,.041,.297,'porcelain')
                a.block(.0,.343*s,.31,1.168,.076,.031,'metal')
                a.block(.559*s,0,.01,.04,.698,.303,'ivory')
                a.block(.547*s,0,.31,.079,.68,.03,'metal')
                a.rod((-.604,.262*s,.347),(.604,.262*s,.347),.009,'ink',5)
                for v in (-1.,1.):a.block(.557*s,v*.337,-.04,.051,.082,.394,'coffee')
            for q in (-.276,.261):
                j=rng.randrange(6 if side>0 else 4)
                a.instance('J03Azalea'+str(j),q,.0,.307,rng.choice((0.,180.))+rng.uniform(-5.,5.),(1.021,1.03,rng.uniform(.794,1.067)),rng.uniform(.0,100.))
    g.scene.info['J03ramp'].update(白花箱=28,灌木组=56)
def grass(sc):
    # 坡脚、排水带偏湿，草稍长。每一撮独立落在坡面，不产生相机朝向的平片。
    for j in range(10):
        g=sc.new('J03Grass'+str(j),'12 园林与水岸','门后 · 修剪草芯 '+str(j+1),template=True,style=20,plant='herb',nocast=True)
        r=random.Random(71341+j*301);u=r.uniform
        for n in range(14+j%3):
            p=shift((0,0,-.022),u(.0,.111),u(0.,tau),0.)
            a=u(0.,tau)
            for b in range(r.randint(2,5)):
                d=a+2.397*b
                h=u(.022,.062)*(.673+.066*j)
                q=shift(p,.016,d,.019+.68*h)
                tip=shift(q,u(.007,.028),d+.211,u(-.07,.54)*h)
                w=u(.0028,.0058)
                color=r.choice(['lawn','lawn','grassdark','lawn2','lawn2','lawn'])
                def side(t,amount):return shift(t,w*amount,d+pi*.5,.0)
                g.quad(side(p,1.),side(p,-1.),side(q,-.683),side(q,.683),color)
                g.tri(side(q,.683),side(q,-.683),tip,color)
    from baseplan import JAX
    g=Draft(JAX,sc.mesh['J03Sward'],sc)
    rng=random.Random(682912);u=rng.uniform
    count=0
    for x0 in np.arange(START+.179,END-.193,.357):
        x0=float(x0)
        for y0 in np.arange(-18.37,18.412,.353):
            x=x0+u(-.169,.169);y=float(y0)+u(-.169,.169)
            edge=margin(x)-abs(y)
            if edge<.174 or (349.61<x and 15.29<abs(y)<16.27):continue
            modulation=.57+.293*sin(.451*x+1.23*y)+.141*cos(x*3.33+y*.17)
            if rng.random()>min(.97,.384+.537*modulation+max(0.,.7-edge)):continue
            j=int(min(9.1,u(.0,5.)+modulation*4.+max(0.,.7-edge)*2.5))
            s=u(.84,1.143)
            g.instance('J03Grass'+str(j),x,y,rise(x,y)-.003,u(0,360),(s,s,1.),u(0,100))
            count+=1
    sc.info['J03ramp']['割草簇']=count
    troughs(g)

def court(g):
    # HG04 可辨的是两层长方形分色嵌带。铺装与轮迹同一标高。
    def border(x0,x1,y0,y1,w,z,m):
        for y in (y0,y1-w):g.flat(x0,y,x1,y+w,z,m)
        for x in (x0,x1-w):g.flat(x,y0+w,x+w,y1-w,z,m)
    border(286.92,306.461,-15.867,16.373,.413,.116,'stoneGrey')
    border(287.489,305.892,-15.297,15.803,.085,.117,'plinth')
    border(292.286,301.23,-9.896,9.96,.368,.116,'stoneGrey')
    border(292.83,300.686,-9.352,9.416,.121,.117,'paver')
    for x in (287.04,301.318):
        for y in (-15.731,10.067):
            border(x,x+5.158,y,y+5.92,.197,.12,'slate')
            border(x+.29,x+4.868,y+.29,y+5.63,.068,.122,'paver')
    for y in (-16.896,17.5):
        for i in range(36):
            x=284.192+i*.876
            g.block(x,y,.091,.869,.239,.039,'curb',cap='coping')
            if i%7:continue
            g.block(x,y,.125,.778,.202,.009,'steel')
            for j in range(14):g.block(x-.359+j*.055,y,.134,.021,.171,.005,'ink')
    # 北侧接晋江楼、南侧接湖东路。标线贴着实际路面，向门房抬高 167 mm。
    a,b=337.1,352.
    def grade(x):return -.058+.167*min(1.,max(0.,(x-a)/(b-a)))
    def width(x):return 26.678-.702*min(1.,max(0.,(x-a)/(b-a)))
    for d in (-1.,1.):
        def strip(x0,x1,y0,y1,offset,material):
            ends=[x0]+[v for v in (a,b)if x0<v<x1]+[x1]
            for c,e in zip(ends,ends[1:]):
                points=[(x,d*y,grade(x)+offset)for x,y in ((c,y0),(e,y0),(e,y1),(c,y1))]
                if d<0:points.reverse()
                g.quad(*points,material)
        x0=284.917 if d>0 else 298.943
        for i in range(7):
            x=x0+i*.877
            strip(x,x+.424,19.727,26.253,.012,'lines')
        # 逐片拼接侧沟，接回既有岗亭外沿。
        x0=291.775 if d>0 else 305.628
        for x in np.arange(x0,353.27,5.623):
            strip(x,x+3.056,22.841,22.97,.009,'paint')
        strip(x0,351.99,19.712,19.801,.008,'paint')
        x0=286.824 if d>0 else 298.957
        for x in np.arange(x0,348.78,1.22):
            h=.106+.025*smooth((x-334.)/13.)
            g.box(x,d*19.301,-.059,x+1.208,d*19.485,h,'curb',cap='coping')
        t=[(a,d*19.42,grade(a)+.002),(b,d*19.42,grade(b)),(b,d*width(b),grade(b)),(a,d*width(a),grade(a)+.002)]
        if d<0:t.reverse()
        g.quad(*t,'road')
        for x in np.linspace(a,b,18)[:-1]:
            u=x+(b-a)/17.
            h=lambda v:max(.071,grade(v)+.067)
            t=[(x,d*width(x),grade(x)),(u,d*width(u),grade(u)),(u,d*width(u),h(u)),(x,d*width(x),h(x))]
            if d<0:t.reverse()
            g.quad(*t,'curb')
            t=[(x,d*width(x),h(x)),(u,d*width(u),h(u)),(u,d*(width(u)+.203),h(u)),(x,d*(width(x)+.203),h(x))]
            if d<0:t.reverse()
            g.quad(*t,'coping')
def sprays(t):
    # EG26A 两组错排的小水帽。以初速固定的重力下落截面近似水片。
    t.box(-9.782,-.073,2.567,9.782,1.496,2.641,'metal',cap='ripple')
    for i in range(19):
        x=(i-9)*.847
        y=.343 if i%2 else 1.078
        z=2.641
        rho=.23+.028*sin(3.074*i)+.02*cos(1.62*i)
        height=.246+.034*sin(1.151*i+.05)
        speed=rho*sqrt(9.81/(2.*height))
        t.tube(x,y,z-.067,z+height,.021,'bronze',9)
        t.tube(x,y,z-.003,z+.008,.044,'iron',9)
        t.tube(x,y,z+height-.043,z+height,.042,'brass',9)
        t.tube(x,y,z+height,z+height+.006,.031,'chrome',9)
        rings=[]
        for ri in np.linspace(.028,rho,6):
            points=[]
            for m in range(26):
                a=tau*m/26.
                radius=ri*(1.+.018*cos(6.*a+1.23*i))
                p=shift((x,y,z+height),radius,a,-4.905*(ri/speed)**2)
                points.append(p)
            if len(rings):
                for m in range(26):
                    t.quad(rings[m-1],points[m-1],points[m],rings[m],'ripple')
            rings=points
        for m in (0,5,11,18,22):
            a=rings[m]
            t.tube(a[0],a[1],z-.003,z+.01+.029*abs(sin(m*i)),.009,'ripple',4,.003)
    for d in (-1.,1.):
        ps=[]
        for a in np.linspace(.0,pi,12):
            ps.append((d*8.117+.087*cos(a),.781,2.627+.134*sin(a)))
        for v,w in zip(ps,ps[1:]):t.rod(v,w,.016,'chrome',8)

