"""北环路、益清湖及第二至第四学科群。平面坐标均以米计。"""
from modules import *
CIVIL='05 土木、建筑与益清湖'
ENGINE='06 紫金、机械与北门'
ART='07 文科楼群与环岛'
EAST='08 第三学科群'
def ribbon(g,x0,x1,z0,z1,n=9,nv=3,y=0,clr='teal'):
    glazed(g,x0,x1,y,z0,z1,n,nv,'alloy',.158,.103,(clr,clr,'blue','greenGlass','smoked'),2,.006)
def holes(g,x,y,z,n=3,m=3,p=.84,size=.42):
    for i in range(n):
        for j in range(m):
            u=x+(i-(n-1)*.5)*p
            v=z+(j-(m-1)*.5)*p
            g.panel(u-size*.5,u+size*.5,y,v-size*.5,v+size*.5,'night')
            ledge(g,u-size*.52,u+size*.52,y,v+size*.5,.072,.047,'buffgrey')
def gridglass(g,x,y,w,h,F,letters,kind='arch',depth=1.75):
    t=g.at(x,y)
    t.box(-w/2,-.17,0,w/2,.38,h,kind)
    ribbon(t,-w*.47,w*.47,.51,h-.74,round(w/1.48),F*2,-.202,'blue')
    for z in np.linspace(.1,h,F+1):ledge(t,-w/2,w/2,-.23,z,.18,.186,'silvergrey')
    portals(t.at(0,-.18),min(w*.66,9.6),.42,3.66,letters,True,kind,depth)
    t.stairs(0,-2.17,w*.76,3,.142,.55)
def civil(sc):
    f=base(265,565,16.3)
    narrow=Bay('stone','latte','steel',('smoked','gshade','glass','aqua','blind','navy'),2.76,.491,.62,.54,.312,2,.0,0,.17,.85,False,2,.012)
    tall=vary(narrow,ratio=.71,pitch=5.42,ac=.018,head=1.54,sill=3.6,hood=.25,trim='beige',mull=4)
    # P 图号 39069、39082、39447。每幢有高跨和面朝南的附楼。
    for i,(name,x0,x1,y0,y1,xa,xb,F,body,cap,h) in enumerate([
        ('土木工程学院一号实验馆',-170.6,-98.28,-4.34,14.4,-158.4,-92.4,3,'latte','rooflight',14.42),
        ('土木二号实验馆 · 结构工程馆',-98.97,-14.72,34.44,56.55,-92.8,-8.81,3,'beige','cobalt',15.76),
        ('北侧综合实验馆 · 63 号楼',-21.4,44.95,76.26,95.28,-15.1,51.03,3,'khaki','sandstone',15.68)]):
        g=sc.building('C0%d'%(i+1),CIVIL,name,f,'P+M+B1+S42+S82','P 1层大跨和3层南翼。63号楼局部5层。高跨参照屋脊与办公层之比',
                      '确认长边和双排关系。屋面色参考卫星，内部跨度和设备待核','B' if i<2 else 'C')
        W=x1-x0;D=y1-y0
        s=blockhouse(g,(x0+x1)/2,(y0+y1)/2,W,D,1,h,vary(tall,body=body,head=2.87,sill=h-5.79),label='大跨厂房',
                     ends=vary(tall,body=body,ratio=.66,head=2.6,sill=h-6.56),cols={2:round(W/6.4)},plant=0,roof=cap,trim=.24,drains=False)
        for j in range(2):
            tr=s if j==0 else s.at(0,0,180)
            skin_roof(tr,-W*.5-.16,-D*.5-.22,W*.5+.17,.04,h+.39,h+1.26,cap,'silvergrey' if i!=1 else 'cobalt',round(W/.99),2)
        for sign in [-1,1]:
            t=s.at(W*.502*sign,0,90*sign)
            t.box(-2.82,-.12,0,2.82,.28,6.5,'metal')
            for j in range(22):t.box(-2.71,-.22,j*.28+.04,2.71,-.1,j*.28+.102,'alloy')
            ledge(t,-3.2,3.2,-.26,6.79,1.86,.18,'silvergrey')
            holes(t,5.43,-.09,6.38,3,3,.77,.39)
        p=blockhouse(g,(xa+xb)*.5,y0-4.31,xb-xa,9.05,F,12.34,vary(narrow,body=body),label='试验管理用房',blank=(2,),plant=1)
        gridglass(p,0,-4.55,9.,12.33,F,'',kind='ivory',depth=2.98)
        if i==2:blockhouse(g,39.02,84.23,12.14,17.59,5,20.18,vary(narrow,body='honey',ac=.024),label='东侧高段',ends=vary(narrow,edge=1.2),plant=0)
        for x in (xa+1.8,xb-1.6):
            g.block(x,y0-8.58,.25,1.4,1.36,12.57,'latte')
    # 卫星可见的院内条形低屋和转角
    g=sc.building('C04',CIVIL,'第四学科群内院低层实验房',f,'B1+S82+P','一层。影像读取折线边界和相对院门高度','总图空场与卫星不一致。屋檐、用途、保留状态待核','C')
    blockhouse(g,-55.6,9.1,43.72,8.15,1,5.16,vary(narrow,ratio=.68),door=0,plant=0,roof='rooflight')
    blockhouse(g,-40.82,-2.1,9.34,15.1,1,5.17,vary(narrow,ratio=.68),label='东折低跨',plant=0,door=1,roof='rooflight')
    g.flat(-77.4,-13.6,-36.28,13.45,.082,'concrete')
    # 土木：西侧大开口可穿见中庭。顶部窄窗带跨越两侧端墙。
    g=sc.building('C05',CIVIL,'土木工程学院 · 土木馆',f,'P+O+M+B1+S42','图签5层、限高 H2 21.8 m。横梁和玻璃角楼以P42比例调整',
                  '南北翼、院内短廊和西侧架空。蓝顶及东侧弧形部分资料弱','B')
    office=vary(narrow,pitch=3.59,ratio=.696,body='honey',hood=.12,sill=1.01,ac=.077,head=.61,style=2,trim='beige',mull=3)
    blockhouse(g,-72.91,-31.53,39.19,16.12,5,20.74,office,ends=vary(office,ratio=.84),label='北楼',plant=2,blank=(3,),door=1)
    blockhouse(g,-66.96,-67.17,35.79,12.55,5,20.68,vary(office,ratio=.73,style=1),ends=vary(narrow,body='honey'),label='南楼',plant=1,blank=(3,),door=0,letters='土木工程学院')
    s=g.at(-100.01,-48.6,-82.42)
    for sig in [-1,1]:
        t=blockhouse(s,sig*19.64,5.63,12.18,12.56,5,20.74,vary(narrow,body='honey',ratio=0),label='端墙',ends=vary(narrow,body='honey',ratio=.62),plant=0,blank=(0,))
        ribbon(s,sig*13.85-2.92,sig*13.85+2.92,.71,15.68,4,4,-.84,'teal')
        s.block(sig*10.83,1.54,.17,1.14,2.9,16.05,'honey')
        s.block(sig*11.1,8.32,.18,1.09,1.29,16.08,'honey')
        for z in [4.1,8.14,12.1]:
            s.box(sig*13.85-3.1,-.99,z,sig*13.85+3.12,1.05,z+.25,'grayframe')
    s.footprint(rect(-14.,-.7,14.,11.47),'顶部跨廊',1,20.78,ground=False)
    s.box(-13.98,-.65,15.7,13.98,11.93,20.64,'honey',cap='roof')
    s.box(-25.42,-.96,15.57,25.42,1.03,21.39,'honey',cap='rooflight')
    for x in np.linspace(-17.1,17.1,22):
        s.panel(x-.406,x+.406,-1.,16.81,19.55,'petrol')
        s.panel(x-.406,x+.406,-1.03,18.,18.083,'metal')
        ledge(s,x-.46,x+.46,-.97,19.64,.13,.14,'stone')
    s.box(-24.08,.1,20.56,24.17,11.6,20.99,'khaki',cap='roof')
    for y in [.4,10.94]:s.block(0,y,20.98,48.36,.57,.55,'honey',cap='eave')
    s.box(-12.2,1.46,.16,12.2,12.6,.63,'plinth',cap='plaza')
    s.stairs(0,-.56,19.8,4,.151,.53)
    s.box(-11.87,-5.87,.16,11.48,2.44,.53,'slate',cap='plaza')
    s.footprint(rect(-11.87,-5.87,11.48,2.44),'前庭基座',1,.53)
    s.stairs(0,-7.67,20.31,3,.171,.61)
    g.box(-88.3,-61,.2,-56.4,-39.2,.32,'slate',cap='plaza')
    s=g.at(-73.92,-50.18)
    skin_roof(s,-14.39,-9.66,12.16,9.93,16.84,17.19,'cobalt','alloy',16,8)
    for x in [-13.3,11.2]:
        for y in [-8.63,8.92]:s.block(x,y,.24,.61,.61,16.61,'cloud')
    pergola(g,(-89.64,-38.78),(-87.62,-61.56),3.2,4.33)
    corridor(g,(-49.8,-35.),(-58.25,-66.14),5.54,4.16,16.66,False,3,'honey','roof',3)
    # 图面椭圆形门厅及与建筑学院的连廊
    s=g.at(-45.41,-50.24,-14.86)
    edge=affine_transform(Point(0,0).buffer(1,quad_segs=18),[10.41,0,0,8.81,0,0])
    s.footprint(edge,'椭圆厅',1,5.24)
    s.prism(edge,.07,5.08,'petrol',cap='rooflight')
    for k in range(32):
        x,y=polar(1,360*k/32);s.block(x*10.43,y*8.84,.02,.28,.28,5.26,'alloy')
    corridor(g,(-55.91,-31.4),(-11.23,-31.4),7.97,8.05,20.75,True,3,'honey','roofdark',(1.,15.22,25.04,34.66,43.68))
    blockhouse(g,-40.68,-32.03,9.84,13.49,5,20.58,vary(office,ratio=.45),label='跨廊梯楼',plant=0)
    # 从东向益清湖看到建筑学院门面。中间约3/5为玻璃，顶部19个狭窗
    arch(sc,f,office,narrow)
    staff(sc)


def arch(sc,f,office,narrow):
    g=sc.building('C06',CIVIL,'建筑与城乡规划学院 · 黄廷方楼',f,'P+M+O+B1+A1+A2+A3','总图5层。东西翼及斜切端墙按图定位，窗带按学院正照和水面倒影定分格',
                  '临湖面横梁上19条窄窗，退进幕墙、花架，三角台及双跑直梯。西侧连体处待核','B')
    tan=vary(office,body='honey',ratio=.696,ac=.13)
    blockhouse(g,9.83,-28.43,45.48,14.42,5,20.89,tan,label='南翼',blank=(1,),door=0,plant=1)
    blockhouse(g,19.92,11.73,42.88,11.16,5,20.88,vary(tan,ratio=.648,mull=4),label='北翼',blank=(1,),plant=1)
    blockhouse(g,-8.83,-1.13,12.45,30.,1,7.17,vary(office,body='sand',ratio=.69,sill=2.09),a=-14.1,label='报告厅',roof='rooflight',plant=0)
    blockhouse(g,5.11,-6.55,15.73,16.4,1,6.15,vary(office,body='beige',ratio=.82),a=-28.9,label='内庭',plant=0,door=0)
    corridor(g,(-14.,-24.93),(-.44,-7.02),4.15,4.43,8.79,True,1,'pale','rooflight',2)
    s=g.at(48.5,-8.98,75.83)
    body=vary(tan,pitch=5.5,edge=.89)
    s.footprint(rect(-26.99,-.3,26.99,15.41),'临湖主楼',5,21.71)
    s.box(-26.93,.06,.12,26.93,15.33,4.21,'beige',cap='plaza')
    s.box(-26.79,2.36,4.22,26.79,15.46,20.87,'honey',cap='roof')
    for i in [-1,1]:
        t=s.at(26.93*i,0,90*i)
        p=t if i>0 else t.at(-15.38,0)
        facade(p,15.43,5,20.89,vary(body,pitch=4.92,ratio=.733),columns=3)
        for k in range(4):holes(p,1.5,-.051,k*4.19+2.04,3,3,.528,.28)
        s.block(21.44*i,1.19,.08,11.31,3.28,21.53,'honey')
    from collegefront import architect
    architect(s)
    p=s.at(26.91,15.51,180)
    facade(p,53.79,5,20.94,vary(narrow,body='sand',ratio=.72,trim='stone',pitch=4.2,ac=.111),drains=True)
    parapet(s,-27.,-.39,27.,15.73,21.57,'honey',.48)
    for x in [-19.31,18.02]:roofplant(s,x,10.,21.65,.96,0)
    s.block(-1.8,9.99,21.68,11.48,4.91,1.72,'plinth',cap='roofdark')
    skin_roof(s,-7.89,7.3,4.22,12.59,23.37,23.62,'skyroof','alloy',9,3)
    t=g.at(-42.28,-61.67,15.6)
    g.flat(-61.,-66.31,-33.31,-39.,.114,'paver')
    # 临湖一层已经计入临湖侧平台
    pergola(g,(14.62,1.6),(39.84,1.57),4.41,4.19,5.21,True)
    g.flat(-15.84,-47.,42.94,-34.97,.134,'plaza')


def sector(g,c,r1,r2,a0,a1,F,H,body,roof,tag,bays,glass='glass',z=0):
    n=max(bays,round(abs(a1-a0)/5.12))
    def curve(r,a=a0,b=a1,k=n):return arc(*c,r,a,b,k)
    pp=Polygon(curve(r2)+curve(r1,a1,a0))
    g.footprint(pp,tag,F,H,z==0)
    g.prism(pp.buffer(-.29),z,H,body,roof,True)
    g.prism(pp.buffer(.49,join_style=2),H-.09,H+.118,'pale',roof,True)
    g.prism(pp.buffer(.177).difference(pp.buffer(-.18)),H+.09,H+.79,body,'eave')
    for u,r in enumerate((r2,r1)):
        pts=curve(r) if not u else curve(r,a1,a0)
        for i,(a,b) in enumerate(zip(pts,pts[1:])):
            s=g.at(*a,direction(a,b));w=dist(a,b)
            for j in range(F):
                v=(H-z)/F;h=j*v+z
                s.box(0,.01,h,w,.51,h+v*.23,body)
                s.box(0,.01,h+v*.84,w,.51,h+v,body)
                glazed(s,.045,w-.045,.144,h+v*.23,h+v*.84,max(2,round(w/1.32)),1,'grayframe',.124,.076,(glass,'aqua','teal','gshade'),1,.003)
                ledge(s,0,w,0,h+v-.11,.237,.14,'cloud')
            s.block(.07,.04,z,.24,.58,H-z+.03,'ivory' if i%2==1 else body)
    for a in [a0,a1]:
        s=g.at(*c,a)
        s.box(r1,-.12,z,r2,.12,H,body)

def staff(sc):
    f=base(329,454)
    g=sc.building('C07',CIVIL,'教职工活动中心 · 教工餐厅',f,'P+M+B1','弧段按图面一至三层，内庭圆心和附属长翼按P定位','湖岸弧形连体与圆庭。面饰、屋顶和侧窗估算','C')
    sector(g,(-6.3,1.88),13.23,31.,25.8,98.,3,12.81,'beige','rooflight','主楼东弧',14)
    sector(g,(-6.3,1.88),13.22,24.84,97.7,185.6,3,12.31,'beige','rooflight','主楼西弧',14)
    sector(g,(-6.3,1.88),21.46,30.51,92.,109.,2,9.45,'porcelain','roof','楼梯间',5)
    sector(g,(13.52,-19.6),.92,16.9,178.,361.,1,5.53,'beige','roofdark','半圆临水厅',17)
    g.tube(-6.3,1.88,.04,.22,15.75,'tile',48)
    g.tube(-6.3,1.88,.22,.43,7.75,'paver',48,cap=True)
    # 校图显示白色圆顶。与外围扇形翼之间保留弧形缝和采光
    g.tube(-6.3,1.88,.43,11.17,12.47,'teal',54)
    for z in [.45,4.53,8.38,11.02]:g.tube(-6.3,1.88,z,z+.47,12.76,'porcelain',54)
    g.footprint(Point(-6.3,1.88).buffer(12.78),'圆形大厅',3,13.74)
    for i in range(24):
        x,y=polar(12.59,i*15)
        s=g.at(-6.3+x,1.88+y,90+i*15)
        s.block(0,.0,.09,.33,.41,11.29,'ivory')
        for z in [4.15,8.17]:s.panel(.13,2.97,-.093,z,z+.21,'alloy')
    for i in range(8):g.tube(-6.3,1.88,11.36+(.24*i),11.6+.24*i,12.8*cos(i*pi/16),'rooflight',48,12.8*cos((i+1)*pi/16))
    g.tube(-6.3,1.88,13.26,13.53,1.83,'ivory',24)
    blockhouse(g,13.65,-3.36,17.17,15.33,2,8.12,Bay('cloud',ratio=.78),label='东南厅',door=0,plant=0)
    blockhouse(g,2.54,-14.43,18.62,11.31,1,5.18,Bay('ivory',ratio=.71),label='南部低厅',door=3,plant=0)
    blockhouse(g,21.58,17.55,16.42,10.09,2,9.47,Bay('ivory',ratio=.71,ac=.0),a=-37.,label='中段',door=1,plant=0)
    blockhouse(g,29.18,24.71,16.94,12.1,1,5.15,Bay('latte',ratio=.7,ac=.0),a=-37.,label='入口小厅',door=2,plant=0)
    g=sc.building('C08',CIVIL,'教职工活动中心 · 临湖南翼',f,'P+M+B1','P 3层，楼面标高和雨棚目估','条形附楼。东、西出入口位置待核','C')
    blockhouse(g,46.65,-15.65,56.47,9.53,3,11.86,Bay('stone',glass=('greenGlass','blue','teal'),ratio=.84,hood=.45,ac=.03),label='餐厅',plant=1,blank=(3,),door=1)
    blockhouse(g,32.,1.06,10.6,23.24,1,4.87,Bay('latte',ratio=.8),18.,label='连接厅',plant=0)
    pergola(g,(18.,-21.5),(74.46,-21.5),1.92,3.36,4.1)
    pergola(g,(14.48,4.76),(34.85,6.17),3.67,3.66)
    pergola(g,(-6.28,-11.12),(3.33,-21.5),3.55,3.57)


def north(sc):
    f=base(490,358)
    g=sc.building('N01',ENGINE,'紫金地质与矿业学院 · 紫金楼',f,'P+M+B1+Z1+Z2+Z3+Z4','P 图注5层 H1 20.40 m，平面按中空院和东西两块分区。学院公布约8000平方米与报批总面积口径不同',
                 '总图主阶双跑、中间平台、两处内院。入口按 Z2、Z3、Z4 重建。入口右窗外开扇和穿孔罩参照 Z4，二层以上的开合和室内布置推定。红字屏内容为片中定制。屋顶、北立面及东翼待核。排除上杭教学基地照片','B')
    orang=Bay('granite','latte','steel',('smoked','glass','gshade','greenGlass','petrol','night'),3.63,.694,1.04,.79,.334,3,.175,.184,.042,.99,False,2,.008,True,False,1)
    darker=vary(orang,body='terra',trim='granite',ratio=.813,pitch=4.13,style=0,ac=.019)
    # 西半体围合中空庭院，主梯通向二层。
    blockhouse(g,-107.93,-4.97,45.68,10.11,5,20.39,orang,label='西楼北翼',ends=vary(orang,ratio=.67),plant=1,door=2)
    blockhouse(g,-126.05,-20.26,9.21,20.94,5,20.38,darker,label='西楼西侧',ends=vary(darker,ratio=.68,ac=.13),plant=0,blank=(0,2))
    blockhouse(g,-89.79,-19.9,9.52,19.99,5,20.36,darker,label='西楼东侧',ends=vary(orang,ratio=.745,ac=.026),plant=0,blank=(0,2))
    from zijin import make as make_zijin, east
    make_zijin(g,orang,darker)
    east(g,orang,darker)
    g.flat(-122.56,-31.3,-94.,-8.48,.111,'plaza')
    g.box(-120.5,-25.4,.13,-96.3,-13.98,1.04,'pale',cap='hedges')
    s=g.at(-110.17,-18.8)
    # 俯视校图西楼为开敞院，保留中空
    pergola(s,(-9.59,-11.88),(-9.59,7.71),3.44,3.49,5.23)
    pergola(s,(10.78,-11.83),(10.78,8.93),3.82,3.73,5.27)
    # 教研楼两组错开的体量。圆角外皮和蓝玻璃据泉港楼实景。
    quangang(sc,f)
    mechanical(sc,f)
    practice(sc,f)

def quangang(sc,f):
    g=sc.building('N02',ENGINE,'化工学院 · 泉港楼',f,'P+M+B1+Q1+Q2','P 西北端6层、主体3至4层，其中H1 15.90 m。层高依竣工报道与照片推算',
                 '斜北翼、阶梯连廊、圆角橙色外皮和深蓝窗带。门厅右侧门、格栅、对楼外廊据Q2。日常灯屏、门跨、北楼外梯定位和西北角暂估','B')
    bt=Bay('apricot','amber','steel',('blue','navy','blue','teal','gshade'),3.45,.86,.98,.57,.29,3,.22,.15,.015,.74,False,2,.005)
    t=g.at(-116.64,46.55,25.73)
    blockhouse(t,0,0,28.42,14.67,6,23.97,bt,label='六层西北段',ends=vary(bt,ratio=.55),plant=2,door=1,roof='roofdark')
    u=g.at(-67.38,69.77,25.73)
    blockhouse(u,0,0,21.63,15.48,4,15.91,vary(bt,body='amber'),label='东端',ends=vary(bt,ratio=.58),door=3,plant=1)
    s=g.at(-88.67,59.29,25.73)
    corridor(s,(-17.73,.06),(15.41,.06),10.04,4.32,12.07,True,2,'apricot','roofdark',4,'teal')
    corridor(g,(-76.08,44.5),(-82.65,62.42),9.82,4.47,12.29,False,2,'stone','rooflight',3)
    g.flat(-118.24,23.51,-70.5,49.71,.112,'stoneGrey')
    from entryways import glazed_gate,labyard
    # 南面按两次转折放样，每一层做圆角挑檐。
    def rounded(s,w,d,F,H,stem=0,label='圆角楼'):
        z=stem;h=(H-z)/F;r=2.98
        shell=rect(-w/2+r,-d/2+r,w/2-r,d/2-r).buffer(r,quad_segs=7)
        s.footprint(shell,label,F,H)
        if stem:
            s.prism(shell.buffer(-2.41).difference(rect(-5.11,-8.,5.069,8.)).difference(rect(4.94,-4.506,10.816,3.987)),.1,stem,'plinth',cap='metal')
            glazed_gate(s)
            labyard(s)
            for x in [-w*.31,w*.31]:
                s.tube(x,-d*.231,.11,stem+.14,.47,'concrete',10)
            s.prism(shell.buffer(-.12),z-.89,z+.42,'amber','honey',True)
        for i in range(F):
            zz=z+i*h
            s.prism(shell.buffer(-.28),zz+.28,zz+h-.46,'navy','blue',True)
            s.prism(shell.buffer(.13),zz-.156,zz+.62,'apricot','terra',True)
            s.prism(shell.buffer(.053),zz+h-.96,zz+h,'amber','apricot',True)
            if i%2==0:
                for dz in [.87,1.09,1.31,1.53]:s.prism(shell.buffer(.16).difference(shell.buffer(-.03)),zz+dz,zz+dz+.131,'grayframe',bottom=True)
            else:
                s.prism(shell.buffer(.04),zz+1.86,zz+2.04,'steel',bottom=True)
            for lx in np.arange(-w*.5+r,w*.5-r+.33,1.29):
                for sa in [-1,1]:s.block(lx,sa*(d*.5-.273),zz+.59,.089,.17,h-1.41,'steel')
            for y in np.arange(-d/2+r,d/2-r+.11,1.44):
                for sa in [-1,1]:s.block(sa*(w*.5-.26),y,zz+.56,.13,.088,h-1.45,'metal')
        s.prism(shell,H-.08,H+.29,'apricot','roofdark')
        s.prism(shell.difference(shell.buffer(-.48)),H+.27,H+.86,'apricot','honey')
        for x in [-w*.27,w*.19]:roofplant(s,x,.41,H+.39,.78,0)
    rounded(g.at(-102.51,29.87,24.95),45.5,13.72,3,15.86,4.16,'南楼斜段')
    rounded(g.at(-70.03,30.07,.61),29.43,18.81,4,15.92,0,'南楼东段')
    rounded(g.at(-127.36,44.88,25.7),12.41,16.43,6,23.95,0,'圆角楼梯')
    s=g.at(-121.46,33.23,25.74)
    s.prism(rect(-7.,-1.92,1.48,8.65).buffer(2.33),.17,23.94,'apricot','roof')
    s.at(-9.44,2.43,-90).write('泉港楼',0,-.035,18.,1.46,'gold','simkai',1.85,True)
    for i in range(5):s.box(-7.1,-4.34,3.11+i*3.97,1.33,-4.21,3.15+i*3.97,'terra')
    blockhouse(g,-80.12,29.7,11.03,18.34,4,15.92,vary(bt,ratio=.59),label='折点',plant=0)


def mechanical(sc,f):
    off=Bay('beige','cloud','silver',('teal','aqua','navy','petrol','blue','gshade'),3.8,.82,.93,.61,.345,3,.153,.263,.077,.8,False,2,.011,True,True)
    cl=vary(off,body='cloud',ratio=.698,pitch=3.96,style=2,screen=False)
    g=sc.building('N03',ENGINE,'机械楼 · 西实验厅',f,'P+M+B1+MX','P 一层高跨。大门口高度参公示实拍','西立面、装卸门及屋面大跨估，自用教学空间归属待核','C')
    blockhouse(g,-22.02,-15.3,18.85,33.64,1,9.28,vary(off,sill=4.34,head=2.08),label='高跨',
               ends=vary(cl,sill=5.08,head=1.86,pitch=6.6,ratio=.85),plant=0,door=0,roof='rooflight',cols={3:6})
    skin_roof(g,-31.32,-32.23,-12.68,1.78,10.05,9.98,'rooflight','alloy',16,4)
    g=sc.building('N04',ENGINE,'机械工程及自动化学院 · 北楼及院门',f,'P+M+B1+MX+MX2+FZP','P 五层北楼、西侧二层低翼和前坪。据 MX 与 MX2 推算入口门柱和玻璃面','门厅、标志柱和低翼依学院正面照片定位。左跨架空与一层高跨交界、后门尚待核','B')
    blockhouse(g,22.78,-2.32,68.18,21.22,5,20.88,off,label='五层研究翼',door=[2],plant=2,rooftype=2,ends=vary(cl,style=1))
    blockhouse(g,63.39,-2.23,13.05,21.22,2,8.93,vary(cl,ratio=.73),label='退台实验翼',door=1,plant=1,roof='roofdark')
    g.block(17.13,-12.35,.04,5.98,2.34,21.45,'ivory')
    corridor(g,(-13.6,-3.),(-8.61,-3.),7.28,4.25,12.69,False,2,'cloud','roof')
    corridor(g,(18.1,-12.91),(18.1,-32.94),4.18,4.25,8.49,True,1,'pale','roof',2)
    from foyer import hall
    hall(g)
    g=sc.building('N05',ENGINE,'机械工程及自动化学院 · 南楼',f,'P+M+B1+MX','4层。按 P 修正西端缺角','西端两段折角。背面及南向外窗按校图暂估','B')
    s=blockhouse(g,40.84,-42.79,57.27,21.11,4,16.72,cl,label='南楼',ends=off,door=1,plant=2,cols={0:12},rooftype=1)
    blockhouse(g,53.55,-23.74,11.13,22.17,4,16.56,vary(off,ratio=.74,style=1),label='东侧连接翼',ends=off,plant=0,blank=(0,2))
    blockhouse(g,9.611,-38.215,5.187,12.317,4,16.669,vary(cl,ratio=.694,edge=.289),label='南楼西端',ends=vary(off,edge=.748,ac=.026),blank=(1,),plant=0,drains=False)
    corridor(g,(62.04,-13.103),(62.04,-31.98),5.178,4.181,8.53,False,1,'pale','rooflight')
    g.flat(19.5,-31.95,48.614,-12.524,.126,'plaza')
    g.box(24.455,-28.3,.127,43.374,-15.384,.418,'curb',cap='lawn')
    if 'Bush'in sc.mesh:
        for i in range(8):g.instance('Garden' if i%3==1 else 'Bush',25.366+i*2.314,-18.877+sin(i*1.71)*2.723,.412,57.6*i,.85+.203*sin(i*2.4),i*9.173)
def practice(sc,f):
    b=Bay('cloud','ivory','grayframe',('petrol','gshade','aqua','smoked','greenGlass'),5.96,.78,1.06,.73,.26,4,.38,.19,.048,.68,False,1,.006,False,True)
    h=vary(b,body='pale',trim='cloud',head=2.2,sill=3.93,ac=.0,ratio=.87,mull=5)
    def workshop(g,x,y,w,d,H,kind,bt=h):
        s=blockhouse(g,x,y,w,d,1,H,bt,label=kind,ends=vary(bt,ratio=.58,screen=False),
                     plant=0,door=-1,roof='rooflight',cols={0:max(round(w/6),2),2:max(round(w/6),2)},drains=False)
        for sig in (-1,1):
            q=s if sig<0 else s.at(0,0,180)
            skin_roof(q,-w*.5,-d*.5,w*.5,0,H+.42,H+1.14,'rooflight','silvergrey',round(w/1.69),3)
        for x1 in ([-w*.32,w*.32] if w>22 else [0]):
            t=s.at(x1,-d/2-.17)
            t.box(-2.44,-.21,.09,2.44,.27,4.92,'alloy')
            for z in np.linspace(.26,4.92,18):t.panel(-2.43,2.43,-.25,z,z+.077,'metal')
            t.box(-3.45,-2.42,4.94,3.46,.47,5.21,'ivory',cap='roofdark')
        from training_bays import clerestory
        clerestory(s,w,d,H)
        return s
    g=sc.building('N06',ENGINE,'机电工程实践中心 · 西段',f,'P+M+B1+N1','P 北跨1层、南侧2至3层。层高按报告厅比例估','跨间天窗、正面装卸门和庭院。机电各馆名称归属待核','C')
    workshop(g,-.07,86.13,58.23,18.96,9.82,'北厂房')
    workshop(g,-17.99,65.12,21.6,24.81,8.92,'西实验车间')
    blockhouse(g,-.04,42.05,58.2,25.12,2,9.12,vary(b,body='stoneGrey'),label='实践中心',door=0,letters='机电工程实践中心',plant=1)
    blockhouse(g,1.56,74.96,17.13,4.28,1,4.25,vary(b,body='beige',sill=.93,head=.47),label='低跨',plant=0)
    g=sc.building('N07',ENGINE,'机械工程实践中心 · 东段',f,'P+M+B1+N1','P 东北高跨1层，折线辅助部分3层','天窗长翼与南部凹角。侧向开口估算','C')
    workshop(g,50.79,97.75,42.96,23.69,10.55,'机械厂房',vary(h,body='linen'))
    blockhouse(g,51.78,81.61,41.25,9.44,3,12.92,b,label='实验楼',plant=1,door=0)
    blockhouse(g,49.9,66.09,11.57,27.15,3,12.61,vary(b,ratio=.81),label='东侧连接楼',ends=b,plant=0)
    g=sc.building('N08',ENGINE,'生命科学研究所及机电南段',f,'P+M+B1+N1+N3','图签3至4层。门廊和设备高度推定','P38485、38483 与 38486 约束入口、凸窗及东跨。P标注生命科学研究所。与实践中心同楼的记录见 N3。门牌及实验室分界暂估','C')
    from entryways import practice_gate,landing
    blockhouse(g,49.153,45.004,38.844,19.995,4,16.83,vary(b,body='beige',pitch=4.22,hood=.42,quality=2),label='实验翼',plant=2,rooftype=1)
    blockhouse(g,70.442,41.196,3.80,8.418,3,12.73,vary(b,body='beige',pitch=3.762,ratio=.716),label='东侧三层短跨',plant=0,blank=(3,))
    practice_gate(g)
    g=sc.new('N09',ENGINE,'实践中心院坪与雨棚',f,kind='environment',src='P+B1')
    g.flat(-27.9,23.09,72.75,75.41,.12,'concrete')
    landing(g,.123,21.99,26.437,10.21,'paver',-.042)
    landing(g,.123,22.094,31.424,6.553,'paver',42.44)
    # 三层侧跨东端台地和北侧的窄路。与沿楼边的铺砖取齐。
    g.box(72.714,45.63,-.17,75.672,56.383,.016,'retaining',cap='paver')
    g.box(75.558,45.812,.006,75.718,56.181,.081,'curb')
    pergola(g,(-6.63,73.87),(43.85,73.87),3.27,3.26)
    g.tube(17.34,64.25,.11,.64,4.98,'pale',26,cap=True)
    g.tube(17.34,64.25,.628,.91,4.58,'lawn2',52)
    from training_bays import court
    court(g)
    # 北端仍是低层合院和场地，图面科研楼 3、4-1、4-2、5 没有当作既有建筑。
    t=base(580,245)
    g=sc.building('N10',ENGINE,'车辆工程实验中心 · 南车间',t,'P+M+B1+N2','图签双一层高跨，屋脊按同类厂房估','两条并列屋脊、吊装门。结构和层高待核','C')
    workshop(g,17.27,-73.43,48.57,16.92,8.52,'南跨',vary(h,body='beige'))
    workshop(g,17.75,-59.,47.89,12.51,8.94,'北跨',vary(h,body='linen'))
    workshop(g,-14.78,-71.51,13.16,19.32,9.21,'西短跨')
    g=sc.building('N11',ENGINE,'车辆实验中心 · 北翼',t,'P+M+B1','2层北侧长翼。非对称凹角由图纸提取','屋脊和车库入口暂估','C')
    blockhouse(g,18.98,-24.37,85.56,12.13,2,8.76,vary(b,body='beige',pitch=4.71),label='北翼',door=2,plant=2)
    blockhouse(g,-4.22,-39.27,23.63,17.87,2,9.02,vary(b,ratio=.78),label='西侧',plant=0,blank=(2,))
    blockhouse(g,-11.03,-55.41,10.08,14.03,1,5.45,b,label='西部连跨',plant=0)
    g=sc.building('N12',ENGINE,'车辆实验中心 · 东侧试验厅',t,'P+M+B1','总图2层。取平面长度估算开间','车间、低跨和退台。南端门开口待核','C')
    s=blockhouse(g,58.79,-55.06,11.64,53.48,2,9.11,vary(b,body='linen'),label='东侧翼',ends=vary(b,ratio=.77,pitch=4.91),door=1,plant=0)
    blockhouse(g,47.41,-64.9,12.46,14.17,1,7.28,vary(b,ratio=.82),label='连接段',plant=0,blank=(1,3))
    g.flat(-8.23,-63.,58.72,-23.64,.085,'pavement')
    pergola(g,(-19.84,-31.56),(-19.84,-62.48),3.93,4.57)


def humanities(sc):
    f=base(508,476)
    tan=Bay('honey','ivory','alloy',('lightGlass','gshade','aqua','blind','glass','greenGlass'),3.26,.58,.91,.75,.367,2,.095,.09,.068,.82,False,1,.007,True,False,1)
    cler=vary(tan,body='buff',trim='stone',ratio=.51,pitch=2.18,mull=1,style=0,hood=0,ac=.013)
    white=vary(tan,body='beige',ratio=.816,edge=.57,style=0,mull=3,screen=True,hood=.24)
    # 图面文科1、2号楼和南端方院，内院开天井，上部悬挑框架
    for i,(name,x,y) in enumerate([('法学院 · 法学楼',-83.54,-28.36),('文科一号楼',-33.36,-55.64),('文科二号楼',16.74,-82.11)]):
        g=sc.building('H0%d'%(i+1),ART,name,f.at(x,y),'P+M+B1+O'+('+H3+H4+H5+H6' if not i else ''),'图面 4 层，院子平面约26 × 17 m。外墙参考校图与经管侧翼',
                      '按校照保留开敞木中庭、围合廊柱和白梁金字。门向、屋顶设备、树高估计。' if not i else '方院、临路窄窗和跨院玻璃桥。内部办公室和院区划分为暂估','B' if not i else 'C')
        from lawyard import law,roofs
        if not i:
            law(g,tan,cler)
            continue
        for k in [-1,1]:
            p=g.at(0,k*14.92,0 if k<0 else 180)
            blockhouse(p,0,0,40.02,9.16,4,16.73,vary(tan,body=['beige','latte','honey'][i]),
                       ends=vary(cler,ratio=.73),label='南楼' if k<0 else '北楼',plant=0,drains=False)
            for x1 in np.linspace(-17.88,17.9,10):
                p.block(x1,-4.78,.22,.23,.49,15.49,'ivory')
                for z in (1.13,5.26,9.51):p.box(x1-1.81,-4.96,z,x1+1.86,-4.32,z+.19,'pale')
            p.box(-19.41,-5.29,16.62,19.41,-4.13,17.18,'whiteframe')
            p.panel(-19.2,19.2,-4.67,15.74,16.28,'pale')
            blockhouse(g,k*17.11,0,5.86,21.32,4,16.73,cler,label='窄跨',ends=vary(cler,pitch=2.44,ratio=.48,edge=1.06),plant=0,blank=(0,2))
            # 设备平台按各栋屋面分开，留下检修间距。
            if k<0:
                p0=g.at(-2.79,-19.63)
                portals(p0,6.2,.46,3.04,'',True,'ivory')
                p0.stairs(0,-1.61,6.65,3,.15,.5)
        g.flat(-14.54,-11.2,14.54,11.2,.126,'tile')
        # 两栋方院的台地与树池在 arts_garden 中组合。
        roofs(g,i)
    from entryways import lawcourt
    g=sc.building('H04',ART,'模拟法庭',f.at(-73.68,16.44),'P+M+B1','P43328、52186、52187 主厅一层。P42481至42497 南向连接段。高度估计',
                  '按总图不对称曲线和北面外梯排布。走廊顶、正门、侧窗及屋面做法推定','C')
    lawcourt(g)
    # 三列院楼中间主干东西两侧开间有区别
    for k,(key,name,x0,x1,y,d,F,door) in enumerate([
            ('H05','外国语学院',-36.98,29.31,72.93,16.75,4,0),
            ('H06','人文社会科学学院',35.82,96.52,73.45,17.69,4,2),
            ('H07','经管楼群 · 总图八方物流学院段',-14.5,39.72,29.06,15.87,4,3),
            ('H08','经管楼群 · 总图公共管理学院段',39.43,95.81,30.37,16.28,4,1),
            ('H09','文科三号楼 · 西段',10.84,36.45,-12.38,17.76,3,3),
            ('H10','文科三号楼 · 经管北翼',36.22,85.963,-12.79,16.17,4,1)]):
        g=sc.building(key,ART,name,f,'P+M+B1+O'+('+H1' if k==5 else '+H7' if k in (2,3) else ''),'P43653、43695 梯厅5层，主体4层。东侧玻璃据H1' if k==5 else '按图签3或4层，主轴东西折进。据总图院别和卫星注记分段',
                      '转角玻璃厅、挑梁和窄窗按正照推算。顶层设备与后廊待核。' if k==5 else 'P 标注原院名。按校方沿革归于经管楼群，不推断门楣文字。内部划分与雨棚待核' if k in (2,3) else '院名沿用坐标对应。现行楼层分配、雨棚及准确门位待核','B' if k==5 else 'C')
        b=vary(tan,body=['buff','honey','beige','latte','honey','buff'][k],screen=k%2==0,style=k%3,ratio=.714 if k!=0 else .59,ac=.119 if k<2 else .075,mull=3)
        s=blockhouse(g,(x0+x1)/2,y,x1-x0,d,F,F*4.11,b,door=door,letters=name if k<2 else '',ends=vary(cler,ratio=.63,edge=1.81),label='主体',plant=1,rooftype=2 if k in [1,4] else 0)
        if k in (0,1,2,3):
            side=s.at((x1-x0)*(.5 if k%2 else -.5),0,90 if k%2 else -90)
            side.box(-4.44,-.4,2.87,4.46,.11,14.7,'ivory')
            ribbon(side,-3.91,3.91,3.1,14.42,5,4,-.47,'teal')
            for z in [3.,6.97,10.85,14.65]:ledge(side,-4.27,4.26,-.42,z,.36,.17,'porcelain')
        if k==5:
            from commerce_return import east
            east(g)
    g=sc.building('H11',ART,'经济与管理学院 · 斜轴主楼',f.at(65.1,-50.3,45.26),'P+O+M+B1+H1+H2','中间3层，折角4至5层。P42392–42442 柱列，43648–43655 半圆后跨。正面校照',
                 '五跨白框、方孔墙与金色窗间墙。圆端用途、屋面和顶部框架标高为推算','B')
    from commerce import main as build_commerce
    build_commerce(g,tan,cler,white)
    from commerce_return import returns
    returns(g)
    g=sc.new('H12',ART,'文科天桥、轴廊与内院',f,kind='environment',src='P+M+B1')
    for a,b in [((-64.,-42.16),(-51.94,-42.16)),((-14.45,-67.47),(-2.39,-67.47))]:
        corridor(g,a,b,8.71,4.12,8.83,True,1,'porcelain','rooflight',2)
    corridor(g,(29.1,72.63),(36.71,72.63),13.86,4.03,20.58,True,4,'cloud','rooflight',2)
    for x,k in [(32.8,0),(88.68,1)]:
        for ya,yb in [(-6.,22.71),(37.72,65.02)]:
            if not k:
                from arts_stairs import bounds as hbounds
                stairbox=hbounds()[int(ya<.0)]
                gap=(yb-stairbox[3]+.227,yb-stairbox[1]-.227)
                corridor(g,(x,ya),(x,yb),5.63,4.19,16.57,False,3,'beige','roofdark',4,left_open=gap)
                blockhouse(g,44.18,(ya+yb)*.5,16.21,16.08,2,8.24,vary(white,pitch=3.05),label='中庭讲堂',door=1,plant=0,rooftype=1)
            else:pergola(g,(x,ya),(x,yb),4.12,3.75)
    from arts_stairs import add as stairs_west
    stairs_west(g)
    # 内院边界沿用总图的原始折线，见 arts_garden.layout。


def eastern(sc):
    f=base(645,414)
    office=Bay('khaki','porcelain','grayframe',('gshade','glass','aqua','petrol','blind','blue','glass'),4.31,.812,.89,.58,.276,3,.28,.137,.144,.86,True,1,.009,True)
    hall=vary(office,body='cloud',pitch=3.95,ratio=.903,screen=True,ac=.025,hood=.24)
    end=vary(office,ratio=.425,pitch=3.83,edge=1.41,mull=2,lips=False,ac=.033,hood=0,style=3,trim='khaki')
    # 新楚楼。南北两排分开，西侧多层架空、长廊与双侧梯筒形成门厅。
    for k,yy in enumerate((126.93,88.35)):
        g=sc.building('R0'+str(k+1),EAST,'电气学院 · 新楚楼'+('北翼' if not k else '南翼'),f,'P+O+M+B1+D1+D2','P 图西段4层，东段3层，院内附楼1至2层，门厅依实景',
                     '外墙窄窗、实验室高窗、连廊。屋顶设备和后部落位为估算','B')
        blockhouse(g,-13.7,yy,57.91,16.99,4,17.17,vary(office,body='beige',hood=.24,ac=.112),label='西段',
                   ends=end,door=0 if not k else 2,plant=2,blank=(1,3),cols={k*2:11})
        blockhouse(g,34.95,yy-(1.78 if not k else .35),39.14,20.8 if not k else 12.78,3,13.36,
                   vary(hall,body='stone',style=1,pitch=4.21),label='东段',ends=end,door=1,plant=1,blank=(3,))
        if k:
            blockhouse(g,29.64,95.41,28.84,6.24,1,5.66,vary(office,ratio=.8),label='内院平房',plant=0)
        else:
            blockhouse(g,8.65,106.86,17.4,12.18,2,9.44,vary(hall,body='pale'),label='讲堂',door=3,plant=0,rooftype=1)
    g=sc.new('R03',EAST,'新楚楼西门、玻璃厅和中庭',f,kind='environment',src='P+D1+D2+M+D3+D5',check='西门位置和连廊对照正面和仰视，立柱、横幅、铭牌与树位据图估算')
    t=g.at(-42.03,107.52,-90.)
    t.footprint(rect(-17.8,-1.5,17.8,12.73),'新楚楼门厅',4,17.52)
    g.flat(-56.,87.,-39.,128.43,.109,'tile')
    g.flat(-40.72,96.,48.5,118.1,.116,'paver')
    from collegefront import electric
    electric(t)
    from east_flanks import return_gallery,stepped_wing
    return_gallery(g)
    g.tube(-10.84,107.84,.11,.58,6.68,'plinth',32)
    g.tube(-10.84,107.84,.58,.68,6.14,'hedges',32)
    g.footprint(Point(-10.84,107.84).buffer(6.75),'庭院小景',0,.73)
    corridor(g,(10.19,96.38),(10.19,119.01),7.86,4.31,17.22,False,3,'cloud','roof',3)
    corridor(g,(51.49,94.32),(51.49,116.16),6.6,4.11,12.79,True,2,'beige','roof',3)
    for y in (94.89,116.61):pergola(g,(14.5,y),(49.24,y),2.74,3.77)
    # 第三学科群。总图六排条形楼的东西段分别为六层、五层；高端梯间和各塔顶单独出网格。
    specs=[
        ('R04','物理实验教学中心',42.43,-39.47,47.03,19.82,1,'beige','ivory','P+O+M+B1'),
        ('R05','电气工程与自动化学院 · 南楼',-2.76,-39.67,47.41,20.57,0,'khaki','beige','P+O+M+B1+D1'),
        ('R06','物理与信息工程学院 · 北楼',-45.32,-39.61,47.42,15.13,3,'slab','pale','P+O+M+B1'),
        ('R07','物理与信息工程学院 · 南楼',-94.38,-39.36,48.12,15.71,2,'latte','cloud','P+O+M+B1'),
        ('R08','计算机与大数据学院 · 北楼',-138.08,-38.71,49.01,19.76,4,'stone','ivory','P+M+O+B1+PC'),
        ('R09','计算机与大数据学院 · 南楼',-181.62,-38.62,49.22,20.29,5,'khaki','ivory','P+M+O+B1+PC')]
    for i,(key,name,cy,x0,x1,d,kind,mc,tr,src) in enumerate(specs):
        g=sc.building(key,EAST,name,f,src,'总图注西段6层、东段5层，部分3至4层。楼高按3.98至4.12 m每层取值',
                      '高低翼、实墙端部、楼梯间和外机。校内职能调整后的楼名和分配待核','B' if i==5 else 'C')
        side=i%2
        b=vary(office,body=mc,trim=tr,ac=[.212,.134,.167,.194,.211,.263][i],ratio=[.73,.79,.872,.765,.823,.867][i],pitch=[4.28,4.01,4.36,3.76,3.59,4.33][i],screen=kind in (1,2,4),quality=2 if i>=4 else 1,style=(i+1)%3 if i<4 else 0)
        if i>=4:b=vary(b,screen=False,hood=.085,mull=4,frame='whiteframe',edge=.62,floorband=.57)
        joint=14.62+side*1.12
        mid=(joint+x0)/2
        # 中段由贯通蓝窗带划分，六层一端暗部楼梯和实墙。
        blockhouse(g,mid,cy,joint-x0,d,6,24.28+.1*side,b,label='西六层',ends=vary(end,body=mc),blank=(1,),plant=2,
                   door=0 if side else 2,roof='roofdark' if i in [2,3] else 'roof',rooftype=2 if i<4 else 0)
        ex,ey0,ey1=stepped_wing(g,i,joint,b,end)
        s=g.at(joint,cy)
        for sig in [-1,1]:
            u=s.at(0,sig*d*.5,0 if sig<0 else 180)
            u.box(-3.79,-1.36,.04,3.84,.75,24.38,tr,cap='rooflight')
            for j in range(6):
                ribbon(u,-3.77,3.81,j*4.01+.98,j*4.01+3.34,6,2,-1.429,'blue')
                if j>0:u.panel(-3.77,3.8,-1.45,j*4.01+.96,j*4.01+1.35,'navy')
        p=g.at(x0+3.22,cy)
        p.block(0,0,.14,7.41,d+.38,24.62,mc,cap='rooflight')
        for j in range(6):
            for v in [-1,1]:
                q=p.at(0,v*(d/2+.31),0 if v<0 else 180)
                ribbon(q,-2.28,2.28,j*4.04+1.46,j*4.04+2.79,4,1,-.024,'aqua')
                if j%2==0:condenser(q,2.52,j*4.04+.63)
        if i==5:
            p.write('计算机与大数据学院',23.39,-d*.5-.94,24.96,1.08,'gold','simkai',1.46)
            p.box(11.86,-d*.5-.29,24.34,35.27,-d*.5-.19,24.64,'metal')
            for x in [13.,17.,22.,27.,32.,34.3]:p.block(x,-d*.5-.28,24.32,.09,.25,1.34,'alloy')
        # 端头玻璃楼梯，屋顶绿玻檐、成组热泵
        t=g.at(ex-1.831,.5*(ey0+ey1))
        td=ey1-ey0
        t.block(0.,0,.18,4.047,td-.16,21.89,'silver',cap='roof')
        ribbon(t.at(2.105,0,90),-(td-.36)*.5,(td-.36)*.5,.94,21.34,9,10,-.015,'aqua')
        for yy in [-1.,1.]:
            ribbon(t.at(0,yy*(td+.016)*.5,0 if yy<0 else 180),-2.073,2.073,.31,21.51,4,10,-.013,'petrol')
        t.block(0.,0,21.91,4.819,td+.85,.26,'lightGlass')
        for x in [-2.2,0,2.2]:t.block(x,0,22.11,.154,td+.97,.11,'alloy')
        if side==0:
            # P 这一侧为短凸间，至下一排由一条窄空廊相接。留出下方出入口。
            blockhouse(g,ex+2.192,ey0+1.403,4.406,8.431,4,16.68,vary(b,ratio=.574,edge=.629,hood=.108,ac=.0),label='东端小跨',ends=vary(hall,screen=False),plant=0,blank=(3,))
        else:
            blockhouse(g,ex-1.317,ey1+6.224,11.082,12.651,4,16.83,vary(hall,body='beige'),label='东侧转角',ends=vary(b,ratio=.69),plant=0,blank=(0,))
            blockhouse(g,ex+2.11,ey1-4.246,4.36,8.684,4,16.787,vary(b,edge=.617,ac=.0,hood=.128),label='东端翼墙',ends=vary(end,body='beige'),blank=(2,3),plant=0)
    eastlinks(sc,f,office,hall,end)


def eastlinks(sc,f,b,hall,end):
    g=sc.new('R10',EAST,'第三学科群 · 跨院长廊、门厅与内坪',f,kind='environment',src='P+M+B1+D1')
    for i,(a,c) in enumerate([(34.2,6.56),(-12.,-38.1),(-52.,-87.3),(-101.,-128.8),(-147.3,-172.8)]):
        corridor(g,(-42.41,c-5.2),(-42.41,a+4.9),5.96,4.16,12.41 if i%2==0 else 8.25,i%2==0,2 if i%2==0 else 1,'cloud','rooflight',4)
        if i%2==1:
            corridor(g,(17.33,c-.32),(17.33,a+.5),4.36,4.19,8.46,False,1,'pale','rooflight',3)
        else:
            p,q=[((43.228,20.56),(43.36,36.01)),((43.217,-69.51),(43.279,-54.069)),((43.771,-159.412),(43.746,-144.18))][i//2]
            corridor(g,p,q,2.574,4.18,12.64,True,2,'beige','roof',2)
            t=g.at(-45.31,(a+c)*.5,-90)
            t.box(-7.02,-.46,3.82,7.04,.51,12.51,'alloy')
            ribbon(t,-6.97,6.97,4.31,12.1,8,4,-.53,'teal')
            for x0 in [-6.87,0]:
                for z in [4.39,12.13]:t.beam((x0,-.87,z),(x0+6.87,-.87,16.52-z),.21,.21,'silver')
        g.flat(-46.23,c,47.9,a,.105,'paver')
        for x,y,d in [(-25.,(a+c)*.5,17.),(5.,(a+c)*.5,18.71),(30.,(a+c)*.5,10.36)]:
            g.block(x,y,.11,d,(a-c)*.52,.21,'curb',cap='lawn')
        if i%2==0:
            g.tube(-15.11,(a+c)*.5,.12,.52,6.32,'plaza',20)
            g.tube(-15.11,(a+c)*.5,.52,.64,4.92,'hedges',20)
    pergola(g,(-42.,40.3),(-42.,-186.8),5.171,3.73,6.88)
    g=sc.building('R11',EAST,'第三学科群三号楼 · 西附房',f,'P+O+B1','P 2层。外窗参照邻近教学楼','轮廓与空中短桥。现行功能待核','C')
    blockhouse(g,-70.17,-138.22,31.68,16.78,2,8.79,vary(b,body='beige',ratio=.531),door=3,ends=vary(b,ratio=.737),plant=1)
    corridor(g,(-55.31,-133.1),(-42.6,-133.1),4.43,4.16,8.55,True,1,'pale','rooflight',2)
    g=sc.building('R12',EAST,'省超级计算中心及数学研究所一带',f,'P+M+B1','P 4层。图注超算中心，卫星注记数学研究所，功能归属未确认',
                  '内凹梯厅与西端退台。屋顶设备依据同类建筑估算','C')
    blockhouse(g,-77.51,-182.46,45.14,20.19,4,16.73,vary(hall,body='beige',pitch=4.18,screen=False),label='主楼',door=0,ends=end,plant=3)
    g.box(-96.9,-181.93,16.85,-61.14,-174.,17.68,'cloud',cap='roofdark')
    for x in np.arange(-94.,-61.,4.12):roofplant(g,x,-178.,17.72,1.16,0)
    corridor(g,(-55.4,-182.21),(-42.22,-182.21),5.24,4.11,12.38,True,2,'cloud','roof',2)
    g=sc.building('R13',EAST,'第三学科群西端小楼 · 马克思主义学院附近',f,'P+B1','图签3层。卫星覆荫下小楼按轮廓和相邻窗高估','院名归属、入口位置及窗格待核','C')
    blockhouse(g,-109.7,-186.38,8.21,12.31,3,12.52,vary(b,ratio=.617),label='西端',door=0,plant=0)
    pergola(g,(-106.4,-186.13),(-98.02,-186.13),4.1,3.84)

