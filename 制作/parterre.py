"""日晷花台。bird_02 确认四个对称外轮廓，hg02 见深色边篱和浅色内芯。
高度和株数按广场比例与斜视图估计，红花檵木与小叶常绿灌木为拟配的物种。
"""
from geo import *
from grow import blade,grow,shift
def templates(sc,zone):
    # 同一株上有直出的主枝和下缘侧枝，叶群顺枝条生长，在修剪面下渐密。
    import budtips
    budtips.templates(sc,zone)
    for i in range(10):
        g=sc.new('Parterre'+str(i),zone,('花台外缘 · 红花檵木' if i<4 else '花台内层 · 小叶常绿')+str(i+1),
                 template=True,style=3,plant='shrub')
        r=random.Random(10091+527*i);u=r.uniform
        mature=['kermes','kermes','kermes','leaf3','kermes'] if i<4 else ['ficus','camphor','ficus2','leaf2','laurel','leaf5']
        tips=(['kermes','kermes','kermes','russet'] if i<4 else [
              ['greenbud','ficus2','laurel2'],['leaf7','laurel2','leaf2'],['shoot','greenbud','camphor'],['laurel2','low','leaf7'],
              ['greenbud','laurel','camphor'],['laurel2','shoot','leaf7']][i-4])
        if i==1:
            tips=['kermes','leaf3','ficus','russet']
            mature=['kermes','leaf3','ficus','manga']
        if i==3:tips=['kermes','kermes','russet','russet']
        if i==4:tips=['ficus','camphor','ficus2','leaf2']
        if i==8:tips=['manga2','ficus','laurel']
        p=(u(-.037,.039),u(-.029,.027),.124)
        grow(g,[(.0,.0,-.018),p],[.017,.013],'bark2',4)
        for j in range(8):
            theta=j*2.395+u(-.286,.238)
            radius=(j+.5)/8
            bend=shift(p,.094*radius,theta-.34,.103)
            end=shift(p,radius*.191,theta,.317-.067*radius**2+u(-.016,.041))
            grow(g,[p,bend,end],[.0073,.0041,.0016],'wetbark',3)
            for k in range(5):
                a=theta+2.394*k
                c=lerp(bend,end,k*.239)
                size=u(.133,.222)
                blade(g,c,size*.89,size,a,u(-.887,.337)+.137*k,u(-.81,.76),r.choice(mature if k<3 else tips))
            # 修枝后沿剪口长出的几簇嫩叶
            for b in range(3):
                a=theta+2.09*b
                L=u(.079,.158)
                blade(g,end,L*1.079,L,a,u(.034,.576),u(-1.12,.93),r.choice(tips))
def curb(s,plot):
    soil=plot.buffer(-.249,join_style='mitre')
    s.prism(plot,.107,.303,'plinth','concrete')
    # 伸出 14 mm 的压顶，两层收边。拼缝沿实体边缘及内弧布置。
    lip=plot.buffer(.014,join_style='mitre')
    s.prism(lip.difference(soil),.286,.344,'curb','pavement')
    s.prism(soil,.301,.326,'topsoil','mulch')
    def seam(x,y,a):
        z=s.at(x,y,a)
        z.flat(-.014,-.005,.248,.005,.3455,'plinth')
        z.box(-.0152,-.004,.291,-.0148,.004,.345,'slate')
    for a,b in zip(plot.exterior.coords,list(plot.exterior.coords)[1:]):
        L=dist(a,b)
        if L<1.:continue
        for step in range(1,round(L/.932)):
            h=lerp(a,b,step/round(L/.932));angle=direction(a,b)+90.
            dx,dy=polar(.04,angle)
            if not plot.contains(Point(h[0]+dx,h[1]+dy)):angle-=180.
            seam(*h,angle)
    return soil
def quadrant(s,sx,sy,plot):
    soil=curb(s,plot)
    for deg in np.linspace(20.,70.,9):
        a=degrees(atan2(sy*sin(radians(deg)),sx*cos(radians(deg))))
        seam=s.at(*polar(8.077,a),a)
        seam.flat(-.011,-.004,.247,.004,.3455,'plinth')
    # 低处有真实的深色枝叶层，最外圈比中间高。留缺株、土隙和弧形修边。
    outer=soil.buffer(-.116)
    inner=soil.buffer(-.524)
    canopy=soil.buffer(-.731)
    edge=outer.difference(inner)
    rng=random.Random(stable(('花台',sx,sy)));u=rng.uniform
    gaps=[]
    # 同一段修剪带内的浇灌和新梢进度相近，跨段有生长高差和枯色。
    age=u(0,tau)
    def season(x,y):
        return .393*sin(x*2.213+y*.917+age)+.22*sin(y*3.27-.775*x)+.387*sin(1.33*y-1.605*x-.93*age)
    debris=random.Random(stable(('檵木',sx,sy)))
    import budtips
    budtips.detail(s,soil,inner,sx,sy,age)
    for _ in range(16):
        t=debris.random()
        for k in range(debris.randrange(3,11)):
            g=plot.exterior.interpolate((t+debris.gauss(0,.006))%1.,normalized=True)
            x=g.x+debris.gauss(0,.148); y=g.y+debris.gauss(0,.132)
            q=Point(x,y)
            if soil.distance(q)<.089:continue
            if plot.contains(q):
                if plot.exterior.distance(q)<.059:continue
                z=.348
            else:
                if plot.distance(q)<.063:continue
                z=.131
            q=s.at(x,y,debris.random()*360.,z)
            w=debris.uniform(.011,.022);d=debris.uniform(.031,.053)
            m=debris.choice(['mulch','fallen','fallen2','slip','russet'])
            for sign in [-1.,1.]:
                q.quad((-d,.0,.002),(-.257*d,sign*w,.007),(d,0,.006),(.217*d,.0,.0),m)
    for j in range(rng.randrange(12,18)):
        d=u(.0,1.)
        p=outer.exterior.interpolate(d,normalized=True)
        gaps.append(p.buffer(u(.244,.579)))
    gaps=sh.union_all(gaps)
    # 让真实的交错枝叶和土隙决定剪影，不留连续色块。
    # 植株沿修剪线排列并有自然偏位，内侧梅花形错列。
    for j in range(2):
        line=soil.buffer(-.157-j*.237,join_style='mitre').exterior
        n=round(line.length/.235)
        for k in range(n):
            g=line.interpolate((k+j*.5)/n,normalized=True)
            x=g.x+u(-.028,.029);y=g.y+u(-.033,.032)
            bare=sh.contains_xy(gaps,x,y)
            if bare and rng.random()<.672:continue
            h=(.856+.189*season(x,y)+.032*sin(2.49*x+1.973*y)+u(-.116,.128))*(.67 if bare else 1.)
            shade=season(x,y)+u(-.39,.37)
            key=1 if shade<-.31 else (3 if shade>.517 else rng.choice([0,0,1,2,2,2,3]))
            s.instance('Parterre'+str(key),x,y,.324,u(0,360),(u(.657,.945),u(.671,.901),h),u(0,41.))
    for ia,a in enumerate(np.arange(2.859,9.612,.251)):
        for b in np.arange(2.896,9.601,.274):
            x,y=sx*(a+u(-.064,.062)),sy*(b+.137*(ia%2)+u(-.066,.053))
            if not sh.contains_xy(inner,x,y):continue
            patch=.206*sin(x*2.03+y*1.53)+.171*sin(4.53*y-.883*x)+.623*season(-x,y)
            if patch<-.431 and rng.random()<.54:continue
            h=.736+patch*.194+u(-.132,.151)
            z=rng.choice([4,8]) if patch<-.071 else (rng.choice([5,6,9]) if patch>.449 else rng.randrange(4,10))
            s.instance('Parterre'+str(z),x,y,.325,u(0,360),(u(.739,1.162),u(.749,1.067),h),u(0,41.))

