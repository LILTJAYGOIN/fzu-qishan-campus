"""卧龙桥。P 控两幅人行桥中轴，WL 图 8/9 控 30 m 桥面、25 m 主跨和 6 m 桥宽。
主拱矢高 4 m，拱冠比铺面高 0.75 m。以图面比例估算外倾、管径、墩台、台阶与铺装。
朝东为 x 正向。原点在桥面中点，路面局部标高和湖水共用标尺。
"""
from geo import *
NORTH=11.192
SOUTH=-10.35
SPAN=30.
CENTER=.5*(19.805+46.718)
X0=CENTER-SPAN*.5
SPRING=-1.047
RISE=4.
TOP=SPRING+RISE-.75
GRADE=.153
DECK_FALL=(TOP-GRADE)/225.
LENGTH=4.94
NSTEP=11
RUN=LENGTH/NSTEP
def plane(x):return TOP-DECK_FALL*x*x
def deck(t):return plane(30.*max(-.5,min(.5,t-.5)))
def stepping(t):
    u=SPAN*max(0.,min(t,1.-t))
    return plane(15.-RUN*(floor(u/RUN)+1.)) if u<LENGTH else deck(t)
def hand(x):return plane(x)+1.071
def topchord(x,s):
    a=1.-(x/12.5)**2
    return (x,s*(2.493+2.401*a),SPRING+RISE*a)
def lowchord(x,s):
    k=(x/9.325)**2
    return (x,s*(3.522+.033*k),plane(x)-.606-.031*k)
def sweep(g,fn,lo,hi,radius,m,ns,nr=24,cap=False,seams=()):
    """连续圆管。截面法线沿曲线切向，首尾共环。环缝用实凸缘。"""
    def ring(x):
        u=norm(vec(fn(x-.0001),fn(x+.0001)))
        v=norm(cross((0.,0.,1.),u))
        w=norm(cross(u,v))
        cx,cy,cz=fn(x)
        r=radius
        for weld in seams:
            d=abs(x-weld)
            if d<.023:r+=.0056*cos(d/.023*pi*.5)**2
        out=[]
        for i in range(nr):
            b=r*cos(i*tau/nr);c=r*sin(i*tau/nr)
            out.append((cx+v[0]*b+w[0]*c,cy+v[1]*b+w[1]*c,cz+v[2]*b+w[2]*c))
        return out
    A=ring(lo)
    if cap:
        for i in range(nr):g.tri(fn(lo),A[i],A[i-1],'steel')
    for x in sorted(set([lo+(hi-lo)*i/ns for i in range(1,ns+1)]+[s+k for s in seams for k in (-.023,0.,.023)])):
        B=ring(x)
        for i in range(nr):g.quad(A[i-1],A[i],B[i],B[i-1],m)
        A=B
    if cap:
        for i in range(nr):g.tri(fn(hi),A[i-1],A[i],'steel')
def skin(g):
    # 中跨随桥面纵坡，端部为浅梯，两侧留推行带。
    def laps(y1,y2,h1,h2,m):
        g.quad((a,y1,za+h1),(b,y1,zb+h1),(b,y2,zb+h2),(a,y2,za+h2),m)
    A=15.-LENGTH
    for i in range(120):
        a=-15.+i*.25;b=a+.25
        za=plane(a);zb=plane(b)
        laps(-3.,3.,-.358,-.358,'plinth')
        for sg in [-1,1]:
            y=sg*3.
            g.quad((a,y,za-.358),(b,y,zb-.358),(b,y,zb+.02),(a,y,za+.02),'concrete')
            g.quad((a,y+sg*.003,za-.324),(b,y+sg*.003,zb-.324),(b,y+sg*.003,zb-.302),(a,y+sg*.003,za-.302),'slate')
            g.quad((a,y,za-.056),(b,y,zb-.056),(b,y+sg*.009,zb+.036),(a,y+sg*.009,za+.036),'step')
            laps(2.977*sg,3.009*sg,.061,.036,'curb')
            laps(2.741*sg,2.977*sg,.061,.061,'tile')
            laps(2.741*sg,2.713*sg,.061,.043,'step')
            laps(2.713*sg,2.713*sg,.043,-.013,'stoneGrey')
            laps(2.173*sg,2.713*sg,.001,-.011,'pavement')
            laps(2.143*sg,2.184*sg,.019,.012,'curb')
            laps(2.143*sg,2.143*sg,.019,-.016,'slate')
            if not i%3:
                g.beam((a,sg*2.173,za+.003),(a,sg*2.71,za-.009),.008,.006,'plinth',False)
                g.beam((a,sg*3.001,za-.322),(a,sg*3.001,za-.055),.009,.007,'stoneGrey',False)
    # 中段板块绕开中央拼缝，不穿出纵坡
    for i in range(32):
        a=-A+i*2*A/32;b=a+2*A/32
        za=plane(a);zb=plane(b)
        laps(-2.164,2.164,.0,.0,'pavement')
        for j in range(-2,2):
            y=(j+.5*(i%2))*1.074
            if abs(y)<2.144:laps(y-.004,y+.004,.0016,.0016,'slate')
        if i:g.beam((a,-2.147,za+.0007),(a,2.147,za+.0007),.013,.004,'slate',False)
    for ss in [-1,1]:
        for j in range(NSTEP):
            outer=15.-j*RUN
            inner=outer-RUN
            z=plane(inner)
            g.box(ss*outer,-2.142,plane(outer)-.226,ss*inner,2.142,z-.035,'plinth')
            g.box(ss*(outer+.014),-2.156,z-.038,ss*inner,2.156,z,'curb',cap='step' if j%5 else 'pavement')
            for d in [.022,.039,.056]:
                g.flat(ss*(outer-d),-2.096,ss*(outer-d-.007),2.096,z+.0015,'stoneGrey')
            for y in [-1.433,-.716,0.,.716,1.433]:
                g.flat(ss*(outer+.012),y-.004,ss*inner,y+.004,z+.0016,'stoneGrey')
        g.box(ss*15.022,-2.162,.135,ss*15.18,2.162,.157,'slate')
        g.box(ss*15.04,-2.162,.151,ss*15.12,2.162,.16,'iron')
        for v in np.arange(-2.132,2.14,.063):g.flat(ss*15.05,v,ss*15.11,v+.027,.162,'dark')
def ribs(g):
    shade='bridgeCoat'
    for s in (-1.,1.):
        sweep(g,lambda x:topchord(x,s),-12.59,12.59,.217,shade,148,32,seams=[-9.57,-4.76,0,4.76,9.57])
        sweep(g,lambda x:lowchord(x,s),-9.387,9.387,.179,shade,120,24,seams=[-4.635,0,4.635])
        # 水平联结下弦与桥板。斜向吊板面向主拱，翼缘与受力板分开。
        for x in np.linspace(-9.31,9.31,9):
            _,a,h=lowchord(x,s)
            g.beam((x,s*2.51,h),(x,a,h),.22,.255,'cobalt')
            if abs(x)>8.65:continue
            _,b,z=topchord(x,s)
            g.beam((x,a,h+.065),(x,b,z-.044),.154,.161,'cobalt')
            for sign in [-1.,1.]:
                dx=sign*.083
                g.beam((x+dx,a,h+.065),(x+dx,b,z-.044),.014,.204,shade)
            g.beam((x,a,h),(x,a+.247*s,h+.179),.188,.17,shade)
    for x in np.linspace(-9.31,9.31,9):
        z=plane(x)
        g.beam((x,-2.984,z-.525),(x,2.984,z-.525),.189,.33,'steel')
        g.beam((x,-3.,z-.678),(x,3.,z-.678),.267,.024,'cobalt')
    for i in range(120):
        a=-15.+i*.25;b=a+.25
        za=plane(a);zb=plane(b)
        for y in [-1.148,1.148]:
            g.beam((a,y,za-.39),(b,y,zb-.39),.316,.121,'plinth',False)
def railing(g,s):
    Y=s*2.872
    for x in [-14.983,14.983]:
        g.block(x,Y,plane(x)+.025,.085,.09,1.049,'cobalt')
    # 纤细钢栏，压脚、底条、基座和接头独立成形，供低机位辨别。
    sweep(g,lambda x:(x,Y,hand(x)),-15.035,15.035,.048,'bridgeCoat',128,14,True)
    for i in range(90):
        a=-15.+i/3.
        b=a+1./3.
        za=plane(a);zb=plane(b)
        for dh,w,h in [(.187,.041,.051),(.99,.047,.036)]:
            g.beam((a,Y,za+dh),(b,Y,zb+dh),w,h,'cobalt',False)
    for i in range(1,216):
        x=-15.+i*30./216.
        h=plane(x)
        if i%12==0:
            g.block(x,Y,h+.041,.055,.066,.998,'cobalt')
            g.block(x,Y,h+.058,.121,.125,.032,'metal')
            for u in [-.044,.044]:g.tube(x+u,Y+s*.041,h+.085,h+.102,.009,'alloy',6)
        else:
            g.block(x,Y,h+.163,.029,.034,.848,'cobalt')
def abutments(g):
    for ss in [-1.,1.]:
        t=g.at(0,0,0 if ss>0 else 180)
        # 桩台在水位下，斜台座与钢拱脚相接，端横梁支承铺面。
        t.box(11.697,-3.572,-1.932,16.633,3.572,-1.457,'mooring')
        for j in range(4):
            for y in [-2.431,2.431]:
                t.tube(12.559+3.*(j%2),y+(j//2-.5)*.867,-3.39,-1.916,.342,'retaining',16)
        x1=12.167;x2=13.53
        outline=[(x1,-1.523),(15.127,-1.52),(15.127,-.19),(14.878,-.122),(13.482,.032),(13.077,-.178),(11.956,-1.084)]
        for y in [-3.21,3.21]:
            for i in range(1,len(outline)-1):
                t.tri(*[(x,y,z)for x,z in [outline[0],outline[i],outline[i+1]]],'retaining')
        for j,(x,z)in enumerate(outline):
            a,h=outline[j-1]
            t.quad((a,-3.21,h),(a,3.21,h),(x,3.21,z),(x,-3.21,z),'retaining'if j else 'mooring')
        t.box(11.963,-3.264,-1.439,15.832,3.264,-1.137,'mooring')
        for s in [-1,1]:
            # 受力构件在斜台座上收口，朝水面留出锚板、焊缝和滴水口
            for a,b,r,mat in [(11.711,11.939,.243,'slateblue'),(11.909,11.963,.327,'alloy'),(11.954,11.97,.323,'iron'),(11.962,12.021,.329,'slateblue'),(11.69,11.721,.227,'alloy'),(12.024,12.295,.314,'steel')]:
                t.rod(topchord(a,s),topchord(b,s),r,mat,32)
            d=norm(vec(topchord(11.85,s),topchord(11.98,s)))
            e=norm(cross((0.,0.,1.),d));h=cross(d,e)
            hub=topchord(11.908,s)
            for i in range(10):
                a=tau*i/10.
                def off(r,v):
                    return tuple(hub[j]+v*d[j]+r*(cos(a)*e[j]+sin(a)*h[j])for j in range(3))
                t.rod(off(.283,-.008),off(.283,.006),.031,'iron',12)
                t.rod(off(.283,-.043),off(.283,-.003),.023,'alloy',6)
                if not i%2:t.beam(off(.239,-.177),off(.274,.003),.02,.051,'slateblue')
            # 与倾斜混凝土座接触的一段钢套及承垫，倒水缝留在砌体外面。
            t.beam(topchord(12.019,s),topchord(12.343,s),.666,.649,'plinth')
            t.beam(topchord(12.033,s),topchord(12.066,s),.706,.669,'retaining')
            t.block(12.552,s*2.502,-1.21,1.072,.923,.307,'plinth')
            t.block(12.485,s*2.522,-.922,.695,.712,.047,'iron')
            for j in [-1,1]:
                for k in [-1,1]:t.tube(12.485+j*.244,s*2.522+k*.263,-.88,-.834,.029,'alloy',6)
        t.box(13.582,-3.199,-.186,14.989,3.199,-.048,'concrete')
        for y in (-1.13,1.13):
            t.beam((12.655,y,-1.118),(14.67,y,-.249),.271,.288,'stoneGrey')
def bridge(g,y):
    s=g.at(CENTER,y)
    s.footprint(rect(-15,-3.,15.,3.),'北桥' if y>0 else '南桥',1,hand(0)+.05)
    skin(s)
    ribs(s)
    for sign in [-1,1]:railing(s,sign)
    abutments(s)

def terrace(g):
    # wl_arch11 仅供构造辨别。实景 campus_ccds3 中东边檐下可看见水、桩和承台阴影。
    g.box(-21.,-20.89,-2.27,14.387,20.15,.11,'retaining',cap='tile')
    g.box(14.387,-20.89,-.335,20.,20.15,.11,'concrete',cap='tile')
    for y in [-19.081,-15.127,-6.381,-2.402,1.609,5.59,15.774,19.483]:
        g.tube(18.317,y,-3.,-.31,.342,'retaining',28)
        g.tube(18.317,y,-1.47,-1.116,.35,'mooring',28)
        g.tube(18.317,y,-.518,-.324,.351,'retaining',28,.469)
        g.block(17.374,y,-.431,4.392,.597,.113,'plinth')
    # 水线下的旧岸在挑板后面。断面在梁间可见。
    g.box(14.304,-20.782,-1.31,14.424,19.997,-1.121,'mooring')
    for y in [-20.883,20.154]:
        g.block(-.49,y,-.338,41.022,.023,.363,'retaining')
        g.block(-.49,y-.012,.025,41.002,.056,.078,'slate')
        for x in np.linspace(-20.817,19.981,24):
            g.block(x,y,-.33,.013,.076,.425,'plinth')
    for h,depth in [(.031,.017),(-.308,.014),(-.023,.014)]:
        g.box(19.983,-20.899,h,20.001+depth,20.161,h+.013,'stoneGrey')
    for x in np.arange(-20.81,14.379,1.616):
        for y in [-20.908,20.167]:
            g.block(x,y,-1.247,.013,.023,1.27,'slate')
    for z in [-1.17,-.75]:
        for y in [-20.895,20.162]:g.block(-3.328,y,z,35.386,.02,.03,'mooring')
    for j,y in enumerate(np.linspace(-20.095,19.271,22)):
        if min(abs(y-NORTH),abs(y-SOUTH))<3.32:continue
        g.block(20.003,y,-.33,.015,.019,.418,'plinth')
        if j%4==1:
            g.block(20.041,y,-.233,.113,.362,.151,'stoneGrey')
            g.block(20.102,y,-.207,.019,.254,.104,'dark')
def parapet_line(g,l):
    """花岗石栏板的柱头、榫缝、压顶、两道透空，沿湖一面有条状水锈。"""
    n=max(1,round(l/2.099))
    span=l/n
    rng=random.Random(int(abs(g.x+g.y)*1009.))
    g.box(0,-.141,.102,l,.141,.274,'curb')
    for i in range(n+1):
        x=i*span
        g.block(x,0,.179,.263,.269,.213,'pavement')
        from incise import pier
        g.block(x,0,.342,.175,.175,.764,'pavement')
        g.block(x,0,1.074,.215,.216,.069,'step')
        g.block(x,0,1.127,.21,.21,.189,'step')
        g.block(x,0,1.315,.26,.26,.01,'tile')
        pier(g,x)
        if i==n:break
        mid=x+.5*span
        g.block(mid,0,.324,span-.159,.135,.098,'step')
        g.block(mid,0,.508,span-.152,.12,.397,'tile' if rng.random()>.26 else 'step')
        g.block(mid,0,.982,span-.13,.153,.114,'tile')
        g.block(mid,0,1.071,span-.141,.185,.043,'step')
        g.block(mid,0,.424,.069,.089,.117,'pavement')
        g.block(mid,0,.883,.069,.089,.109,'pavement')
        from incise import frieze
        if span>1.15:frieze(g,mid,span)
        for side in (-1,1):
            y=.061*side
            g.block(mid,y,.549,span-.398,.007,.026,'curb')
            g.block(mid,y,.823,span-.398,.007,.026,'curb')
            g.block(mid,y*.97,.566,span-.416,.002,.26,'pavement')
            if span>1.3:
                for dx in (-1,1):g.block(mid+dx*(.5*span-.188),y,.54,.017,.007,.308,'curb')
def edge(g):
    # 廊桥基座外边保留约 6.4 m 宽开口
    for y in (-20.696,19.995):parapet_line(g.at(-20.884,y),40.687)
    for a,b in [(-20.696,SOUTH-3.179),(SOUTH+3.179,NORTH-3.179),(NORTH+3.179,19.995)]:
        parapet_line(g.at(19.803,a,90),b-a)
def eastedge(g):
    for a,b in [(-16.544,SOUTH-3.167),(SOUTH+3.167,NORTH-3.167),(NORTH+3.167,17.279)]:
        parapet_line(g.at(46.439,a,90),b-a)
    for h in np.arange(-1.204,.002,.264):g.box(46.23,-16.731,h,46.254,17.497,h+.021,'mooring')
    for y in np.linspace(-16.27,17.02,26):g.block(46.233,y,-1.208,.044,.018,1.214,'plinth')

