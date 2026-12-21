"""素拓中心。按航拍 bird_15、16，放样弧形顶、步道和环厅周围的扇形院落。"""
from modules import *
def fan(c,r,R,a,b,n=30):
    return Polygon(arc(*c,R,a,b,n)+arc(*c,r,b,a,n))
def cover(g):
    # 立面上的双排顶架，上置弧形立边金属瓦，跨中的纵向采光带
    c=(25.86,68.26)
    inner=50.884;outer=62.123
    def at(r,ang,H=None):
        x,y=polar(r,ang)
        v=sin(pi*(r-inner)/(outer-inner))
        z=19.932+.863*v if H is None else H
        return c[0]+x,c[1]+y,z
    A=-130.44;B=-68.041
    for i in range(75):
        a=A+(B-A)*i/75;b=A+(B-A)*(i+1)/75
        for j in range(10):
            r=inner+(outer-inner)*j/10;l=r+(outer-inner)/10
            mat='coping' if (i//12)%2==1 else 'cloud'
            if i%12==0:mat='silvergrey'
            if j in [4,5] and 9<=i<=64 and (i-9)%12<8:mat='lightGlass'
            g.quad(at(r,a),at(l,a),at(l,b),at(r,b),mat)
            g.beam(at(r,a),at(l,a),.033,.121,'porcelain',False)
            if i%6==0:g.beam(at(r,a),at(l,a),.173,.217,'ivory',False)
        for s in [inner,outer]:
            g.quad(at(s,a),at(s,b),at(s,b,19.54),at(s,a,19.54),'ivory')
            g.beam(at(s,a,19.534),at(s,b,19.534),.177,.202,'silvergrey',False)
        if i%6==0:
            for s in [52.83,60.55]:
                g.rod(at(s,a,16.85),at(s,a,19.998),.157,'alloy',8)
                g.rod(at(s,a,18.37),at(s-1.913 if s<54 else s+1.41,a,19.871),.08,'steel',6)
    for a in (A,B):
        for j in range(10):
            r=inner+(outer-inner)*j/10;l=r+(outer-inner)/10
            g.quad(at(r,a),at(l,a),at(l,a,19.53),at(r,a,19.53),'whiteframe')
    # 横向开缝幕墙、下挂铝板及检修槽
    for r in (52.26,61.45):
        for z in [4.07,8.27,12.47,16.727]:
            g.strip([(*p,z)for p in arc(*c,r,-135.14,-60.56,44)],.373,.173,'cloud')
    for i,a in enumerate(np.linspace(-134.81,-60.87,22)):
        s=g.at(*c,a+90)
        if i%3==0:
            for x in [0.,.204]:s.tube(x,-61.643,.174,17.06,.081,'metal',8)
            for z in np.arange(.44,16.11,1.389):s.block(.11,-61.614,z,.438,.248,.049,'steel')
        if i%2==1:
            s.block(0,-61.408,.219,.164,.264,16.71,'whiteframe')
def hall(g):
    # 圆厅实景有径向混凝土压梁、边缘检修环和深色平屋面。保留雨后色差
    rng=random.Random(6322)
    for r,z,h,col in [(9.626,8.608,.397,'slab'),(9.606,8.989,.122,'coping'),(8.85,8.721,.088,'curb'),(8.22,8.79,.072,'concrete')]:
        for m in polygons(Point(0,0).buffer(r,quad_segs=25).difference(Point(0,0).buffer(r-.166,quad_segs=25))):g.prism(m,z,z+h,col)
    g.tube(0,0,8.723,8.78,8.72,'roofdark',78)
    for i in range(6):
        theta=11.73+i*60.
        g.prism(fan((0,0),.27,8.367,theta+.81,theta+59.2,15),8.775,8.793,rng.choice(['roof','roofdark','mooring','slate']))
        s=g.at(0,0,theta)
        s.box(.037,-.145,8.781,9.72,.145,9.04,'paver',cap='curb')
        for y in (-.196,.196):s.box(.47,y-.018,8.808,9.36,y+.018,8.846,'metal')
        for t in range(3):
            r=g.at(0,0,theta+7.5+17.32*t)
            r.box(8.261,-.31,8.793,8.721,.411,8.878,'iron')
            for x in np.arange(8.274,8.706,.062):r.box(x,-.27,8.863,x+.032,.371,8.891,'alloy')
    g.tube(0,0,8.78,9.08,.299,'plinth',12)
    for a in np.linspace(0,360,39,endpoint=False):
        s=g.at(*polar(9.49,a),a+90)
        for dz in (0.,4.106):
            s.box(-.711,-.155,1.88+dz,.72,-.062,1.956+dz,'alloy')
            s.box(-.714,-.132,.48+dz,.717,-.046,.832+dz,'slate')
        s.block(0,-.19,.133,.122,.223,8.38,'ivory')
def inner(g,p):
    # 总图只显示覆盖范围。bird_15 可见植被，没有可证实的整片玻璃屋面
    g.footprint(p,'弧间平台和下沉庭园',1,1.22)
    g.prism(p,-.2,.813,'beige',cap='paver')
    bed=p.buffer(-1.88)
    g.prism(bed,.812,1.161,'curb',cap='mulch')
    g.prism(bed.buffer(-.2),1.152,1.217,'soil',cap='lawn')
    for l in [LineString([(-10.,26.),(8.,27.13),(30.32,22.868)]),LineString([(8.,26.9),(11.,36.6)])]:
        g.prism(l.buffer(.74).intersection(bed),1.208,1.233,'curb',cap='paver')
    for i,(x,y) in enumerate([(-3.32,28.81),(2.36,31.57),(9.47,22.43),(16.44,29.7),(22.1,28.5),(28.01,23.11),(16.03,20.27)]):
        key=['banyan2','Palm','mango1','casia3','camphor1','Palm','broad2'][i]
        if key in g.scene.mesh:
            s=[.784,1.15,.873,.817,.93,.94,.742][i]
            g.instance(key,x,y,1.202,i*138.88,s,.431*i)
    rng=random.Random(390);u=rng.uniform
    for j in range(74):
        x=u(-10.,32.);y=u(18.,37.)
        if sh.contains_xy(bed,x,y) and 'Garden' in g.scene.mesh:
            g.instance('Bush'if j%3 else 'Garden',x,y,1.213,u(.0,360.),u(.62,1.269),u(.0,.81))
    g.stairs(.0,19.21,4.39,5,.151,.356,.066,m='pavement')
def fanwalk(sc,st):
    f=base(298,993,10)
    g=sc.new('SuAccess','02 素拓与致知湖','扇形阶带、树池与过街支路',f,kind='environment',src='P+B1+bird_15+bird_16',check='沿图上背弧，取航拍近似宽度。阶高、石材和花池推算。')
    c=(9.74,4.22)
    outline=fan(c,41.92,56.12,46.4,142.77,66)
    g.prism(outline,-.127,.067,'plinth',cap='pavement')
    st.custom.append(f.poly(outline))
    # 浅石面阶带，分瓣压缝。宽平台两边分别通向斑马线与园路
    for i in range(13):
        r=55.28-i*.7637
        q=fan(c,r-.78,r,56.84,132.58,64)
        h=.154+.131*i
        g.prism(q,.043,h,'curb',cap='paver'if i%3==0 else 'step')
        for j in range(38):
            a=56.9+(132.53-56.9)*(j+.387*(i%2))/38.
            s=g.at(*c,a)
            s.flat(r-.721,-.01,r,.01,h+.004,'stoneGrey')
        g.strip([(*p,h-.023)for p in arc(*c,r,56.84,132.58,64)],.055,.067,'slate')
    g.prism(fan(c,41.92,45.45,56.84,132.58,54),-.04,1.736,'plinth',cap='tile')
    for a in [56.84,132.58]:
        s=g.at(*c,a)
        s.beam((45.42,0,1.721),(55.39,0,.16),.253,.33,'pavement',False)
        handrail(s,[(45.42,0,1.82),(55.28,0,.241)],.907,1.327,'steel')
    for a in (66.26,81.43,95.29,113.18,125.21):
        s=g.at(*c,a-90)
        for dz in [.24,.409]:s.block(.0,42.812,dz+1.48,4.15,.549,.197,'iron',cap='deck')
        for dx in (-2.79,2.79):
            s.block(dx,43.279,1.722,.597,.612,.592,'curb',cap='hedges')
            if 'Bush'in sc.mesh:s.instance('Bush',dx,43.279,2.25,a,.456)
    for p,w in [([(33.,37.),(39.,47.),(40.,66.)],5.18),([(-21.,29.),(-33.,37.9),(-58.,47.8)],5.94),([(-32.,12.),(-56.,10.),(-72.,-1.3)],5.01),([(-27.,-14.),(-45.,-22.),(-65.,-16.)],2.227)]:
        q=LineString([f.p(*x)for x in p]);st.paving.append(q.buffer(w*.5,quad_segs=6))
    for x,y,a in [(-42.,36.,33.),(46.,38.,-58.),(-45.,-7.6,-21.)]:
        s=g.at(x,y,a)
        s.block(0.,0.,.041,3.24,1.34,.442,'plinth',cap='mulch')
        for j in range(3):
            if 'Garden'in sc.mesh:s.instance('Garden',1.11*j-1.,.0,.462,13.6*j,(.714,.671,.55))

