"""以照片和总图分段复原图书馆、卧龙桥、嘉锡大道、晋江楼、东门。"""
from modules import *
LIB='10 图书馆与思勤湖'
TOWER='09 晋江楼与东门'
def granite(s,x0,x1,y,h,d,z0=.12,mat='lib',slot=None,slots_override=None):
    """竖向窄窗从石材墙中后退。L1 与 L2 都可见横缝在窗口两端中断。"""
    clock=slot is None
    center=0. if clock else slot
    l,r=center-.546,center+.546
    inset=.402 if not clock else .336
    if clock:
        slots=[(18.408,21.561),(22.638,25.886),(27.234,30.56),(31.429,33.938)]
    else:
        slots=[(.877,2.76)]+[(z-1.514,min(z+2.294,h-1.128)) for z in np.arange(4.94,h-1.,4.518)]
    if slots_override is not None:slots=slots_override
    s.box(x0,y,z0,l,y+d,h,mat,cap='metal')
    s.box(r,y,z0,x1,y+d,h,mat,cap='metal')
    s.box(l,y+inset+.071,z0,r,y+d,h,'iron')
    s.box(x0-.012,y-.062,z0-.041,x1+.012,y+.06,z0+.68,'plinth',cap='granite')
    zbase=z0
    for j,(a,b) in enumerate(slots):
        s.box(l,y,zbase,r,y+inset+.087,a,mat)
        glazed(s,l+.037,r-.037,y+inset,a+.045,b-.046,1,2,'steel',.073,.062,('night','smoked','navy'),1,.0)
        for e in (l+.018,r-.018):
            s.block(e,y+inset/2,a,.038,inset,b-a,'libshadow')
            s.block(e,y+inset-.116,a,.044,.043,b-a,'iron')
        s.box(l-.015,y-.021,a-.062,r+.015,y+inset,a+.012,'libshadow',cap='plinth')
        s.box(l-.003,y+.004,b-.049,r+.003,y+inset,b,'plinth')
        from stackskin import slit
        slit(s,l,r,y,a,b,inset)
        zbase=b
    s.box(l,y,zbase,r,y+inset+.081,h,mat)
    # 每条阴缝交至转角。以略有差别的真缝宽表现施工偏差。
    n=max(1,round((x1-x0)/1.074))
    for i in range(1,n):
        x=x0+i*(x1-x0)/n
        if l-.142<x<r+.142:continue
        s.panel(x-.008,x+.007,y-.006,z0+.68,h-.002,'libshadow')
    for i in range(1,round(h/.753)+1):
        z=.422+.753*i
        if z>=h:break
        spans=[(x0,l),(r,x1)] if any(a-.048<z<b+.048 for a,b in slots) else [(x0,x1)]
        for A,B in spans:
            if i%6==0 and not clock:
                s.box(A,y-.026,z-.082,B,y+.012,z+.032,'libshadow',cap='bronze')
                s.panel(A,B,y-.027,z-.042,z+.028,'dark')
            else:s.panel(A,B,y-.008,z-.013,z+.005,'libshadow')
def library_screen(g,a,b,levels,bays,outer=2.35,bevel=False,stations=None):
    # P 图南翼 47530，八跨各 7.51 左右，前突柱宽约 .91。北翼六跨，端部靠钟楼
    h=4.52*levels+.42
    H=h+4.07
    w=dist(a,b);d=outer
    s=g.at(*a,direction(a,b))
    edge=(w-7.516*bays)*.5
    if edge<6:edge=6
    if stations is not None:edge=stations[0]
    pitch=(w-edge*2)/bays
    for u,v in ([(0,edge),(w-edge,w)] if stations is None else []):
        mid=u+2.317 if u==0 else v-2.317
        short=bevel and u>0
        granite(s,u,v,-d,H-.118,1.602 if short else d+.212,-.083,'lib',mid)
        s.box(u,-d-.035,H-.127,v,-.75 if short else .16,H+.025,'topframe',cap='alloy')
        if short:
            s.box(u,-.772,.02,v-3.29,.516,H-.114,'lib')
            continue
        # 端墙延伸在屋顶以上，镜头能穿过中段顶廊
        s.box(u,.059,h-.215,v-.65,2.08,H-.168,'lib',cap='eave')
        s.box(u+.001,.11,.04,v-.65,2.062,h-.18,'lib')
        s.box(u+.002,.037,h-.08,v-.65,2.078,h+.237,'lib')
        s.box(u,-d-.034,.49,v,-d+.03,.692,'granite')
    from readingroom import plates
    plates(g,a,b,levels,bays,outer,stations)
    s.box(edge,-d+.082,h-.497,w-edge,3.11,h+.506,'lib',cap='paver')
    for i in range(bays+1):
        x=edge+i*pitch if stations is None else stations[i]
        s.block(x,-d/2-.1,-.05,.966,d+.358,H-.253,'lib')
        s.box(x-.474,-d-.363,.26,x+.474,-d-.161,H-.134,'slab')
        for j in range(1,(levels+1)*6):
            z=.42+.753*j
            s.panel(x-.477,x+.477,-d-.371,z-.014,z+.006 if j%6 else z+.037,'libshadow')
        for dy in (-d-.064,2.29):
            s.box(x-.36,dy,h+.17,x+.36,dy+.42,H-.221,'slab')
        s.box(x-.31,-d-.61,H-.726,x+.31,2.723,H-.141,'steel')
        from stackskin import post
        post(s,x,d,h,H,i)
    # 镂空防护栏与屋顶双排构架，顶部可见天沟
    s.box(edge,-d+.501,h+.14,w-edge,4.89,h+.49,'slab',cap='paver')
    for y in (-d+.412,4.171):
        for z in [.62,1.292,1.544]:
            s.box(edge,y,h+z,w-edge,y+.049,h+z+.048,'steel')
        for x in np.linspace(edge,w-edge,bays*6+1):
            s.box(x-.023,y-.013,h+.47,x+.023,y+.061,h+1.584,'metal')
    from libraryroof import screen
    screen(s,h,H,d,stations if stations is not None else list(np.linspace(edge,w-edge,bays+1)))
    for x in (edge-.86,w-edge+.9):
        s.tube(x,-d+.32,.71,H-.122,.076,'libshadow',8)
        for z in np.arange(1.34,h,1.744):s.tube(x,-d+.32,z,z+.09,.105,'steel',6)
def library_tip(g,a,b,levels):
    w=dist(a,b);h=levels*4.52+.42
    s=g.at(*a,direction(a,b))
    for j in range(levels):
        z=j*4.52+.42
        s.box(0,-.09,z+.1,w,.12,z+.23,'libshadow')
    if w>11:
        u=min(w*.332,8.29)
        for x in [u,w-u]:
            for j in range(levels):
                z=j*4.52+.42
                s.panel(x-.65,x+.65,-.108,z+.67,z+3.93,'smoked')
                s.box(x-.061,-.181,z+.52,x+.067,-.05,z+4.11,'metal')
                s.box(x-.67,-.247,z+.472,x+.67,-.05,z+.681,'granite')
    s.box(0,-.22,h,w,.24,h+.821,'lib',cap='metal')
    for x in np.arange(.69,w,1.254):s.panel(x,x+.012,-.019,.682,h+.02,'libshadow')
    for p in np.arange(.51,h,.753):s.panel(0,w,-.023,p,p+.017,'libshadow')
def library(sc):
    f=base(435,790,16.08)
    g=sc.building('L01',LIB,'旗山图书馆 · 南馆',f,'P+M+S42+L+L1+L2+L3+L4','5层。以 P 47530 对位八跨，按实景投影估檐高27.1 m，层距约4.52 m','西南翼另据 P77225 等九柱定向。端墙、竖窗、格栅与顶廊细部推定','B')
    # 南馆东翼沿约 45 度，西南翼按图示柱列转向，中央天井退台
    outline=[(-68.93,-4.23),(-4.77,-67.704),(-4.77,-54.2),(1.971,-54.2),(1.971,-67.469),(66.081,-1.88),(28.2,-4.1),(-1.4,-31.2),(-30.3,-4.4)]
    import librarywest
    sw=librarywest.outline()
    outline[0]=sw[0]
    p=Polygon([*sw,*outline[1:5],(64.424,-3.572),*outline[6:]])
    if not p.is_valid:raise ValueError('图书馆南馆边界')
    h=23.02
    g.footprint(p,'南馆斜翼',5,h+4.07)
    import weststacks
    weststacks.mass(g,p,h)
    import libraryroof
    librarywest.build(g)
    libraryroof.south(g,p)
    library_screen(g,outline[4],outline[5],5,8,bevel=True)
    from readingroom import east_bays
    east_bays(g)
    import libraryreturns
    libraryreturns.south(g,outline[8],outline[0])
    for i in (1,2,3,6,7):library_tip(g,outline[i],outline[(i+1)%len(outline)],5)
    for x1,x2 in [(-47,-30),(27,38.534)]:
        for j in range(5):
            glazed(g,x1,x2,-4.018,j*4.52+.85,j*4.52+4.3,6,2,'metal',.22,.11,('smoked','blue','glass'),2,.01)
            for x in np.linspace(x1,x2,4):g.block(x,-3.71,0,.55,.8,23.25,'lib') if j==0 else None
    # 面向采光中庭的阶梯体
    for i,(r,H) in enumerate([(28,8.9),(23.3,13.4),(15.8,17.95)]):
        p2=Polygon([(-1.5-r,-4.32),(-1.5,-31.8),(-1.5+r,-4.32)])
        g.prism(p2,0,H,'slab',cap='roof')
    g.stairs(-1.54,-72.09,9.27,30,.15,.43,rail=True)
    portals(g.at(-1.54,-54.2),8.6,4.45,3.75,'',False,'lib')
    for x in (-5.3,2.02):
        g.box(x-.45,-68,0,x+.45,-52,23.45,'lib')
    for i in range(17):
        g.box(-5.4,-66.4+i*.71,22.5,2.5,-66.2+i*.71,23.52,'steel')
    # 北馆顶部是两段较低的斜翼和中央回切入口
    g=sc.building('L02',LIB,'旗山图书馆 · 北馆和西翼',f,'P+M+S42+L1+L2+L4+福万A至D','东翼四层，檐高估22.5 m。西翼博学厅上方设露台，透光廊檐高估13.8 m','东北端塔楼和低翼相交，内院半圆边界按平面拟合','B')
    # P 47451 的内缘在东阶梯北侧，不能穿过扶手。46701 确定梯边到北墙约 1.2 m。
    import northstacks
    east=northstacks.wingtip()
    import fuwan
    west=fuwan.outline()
    for wing,n in [(east,4),(west,2)]:
        p=Polygon(wing)
        g.footprint(p,'北馆' if n==4 else '西翼',n,4.52*n+4.49 if n==4 else fuwan.H)
        if n==4:
            northstacks.mass(g,wing,18.50)
            northstacks.detail(g)
        else:
            fuwan.facade(g,p)
        for i in range(1 if n==4 else 0,3):library_tip(g,wing[i],wing[i+1],n)
        libraryroof.north(g,p,n)
    # 院内窗及北区内凹入口
    for x1,x2 in [(10,28.51),(-42,-24)]:
        for j in range(3 if x1>0 else 2):
            glazed(g,x1,x2,10.713 if x1>0 else 9.15,j*4.52+.81,j*4.52+4.3,10,2,'metal',.2,.09,('petrol','night','glass'),1,.01)
    g.prism([(-14,18),(-14,37),(-19,36),(-29,30),(-37,18),(-39,10),(-24,10)],-.1,9.08,'granite',cap='roofdark')
    for i in (0,1,2):
        g.box(8+i*3.8,10+i*2.8,14.3,23-i,24+i*2,18.8,'granite',cap='rooflight')
    # 中央共享空间、东西入口，斜向主桁架上托玻璃天棚
    g=sc.building('L03',LIB,'图书馆 · 共享中庭、门厅和采光顶',f,'P+M+L1+L2+L3+L4','中庭按图中柱网及航拍顶棚估高。东西贯通，十字柱依 P 和照片定位，内门及帆拱截面为估计','复建架空通道、大阶梯、钢桁架与天棚，内部仅表现门厅','B')
    g.footprint(rect(-32,-5,31,11),'门厅',2,9.18)
    g.box(-39,-6,-.12,33.3,11,4.55,'granite',cap='tile')
    from readingroom import eaststairs,rim_details
    eaststairs(g)
    rim_details(g)
    for a,b,d in [((-38,2.94),(-59.5,2.94),11.2),((-7.7,14),(-7.7,50.5),9.18)]:
        # 朝向外部看入口，第一段从室外最低处起步
        t=g.at(*b,direction(a,b)+90)
        t.stairs(0,-6,d,15,.15,.347)
        t.box(-d/2,-.8,.02,d/2,2.0,2.25,'granite',cap='step')
        t.stairs(0,2.0,d,15,.153,.347,2.25)
        t.box(-d/2,7.18,-.02,d/2,dist(a,b)+.45,4.54,'granite',cap='step')
        for x in (-d/2,d/2):
            t.box(x-.17,-.7,2.25,x+.17,2.12,3.12,'granite')
            t.box(x-.17,7.17,4.5,x+.17,dist(a,b)+.37,5.38,'granite')
        if b[1]>25:
            portals(t.at(0,dist(a,b)-1.06),d-.94,4.58,3.35,'',False,'granite')
            t.box(-d*.57,dist(a,b)-3,8.84,d*.57,dist(a,b)+.84,9.63,'libshadow')
            continue
        # 实景可透过中庭直接见对面亮地，东侧为过厅。上部架空廊桥承托书库之间的联系
        u=dist(a,b)-1.71
        t.box(-9.91,u-1.62,8.984,9.91,u+2.52,9.756,'granite',cap='pavement')
        for iy in (u-1.49,u+2.37):
            handrail(t,[(-9.28,iy,9.76),(9.28,iy,9.76)],1.27,1.1,'steel')
            t.box(-9.61,iy-.088,9.69,9.61,iy+.087,9.92,'slab')
        for h1 in [9.113,9.72]:t.panel(-9.743,9.732,u-1.651,h1,h1+.042,'libshadow')
        for x in (-d*.483,d*.483):
            t.block(x,u-.95,4.45,.436,.51,4.561,'granite')
            t.block(x,u+9.824,8.817,.416,20.131,.419,'lib')
            t.block(x,u+9.9,9.214,1.419,19.983,.347,'granite',cap='roof')
            k=x+(.604 if x<0 else -.604)
            t.block(k,u+9.87,9.557,.119,19.959,.217,'lib',cap='coping')
            handrail(t,[(k,u+2.425,9.738),(k,u+19.793,9.738)],.927,1.53,'metal')
            for j in range(5):
                y=u+4.93*j
                t.block(x,y,4.506,.318,.314,4.643,'slab')
                t.block(x,y,8.43,.42,.423,.141,'alloy')
                t.block(x,y,8.328,.36,.36,.116,'warmbulb')
            for z in (4.612,4.888):t.block(x,u+8.64,z,.322,17.43,.161,'granite')
        for j in range(11):
            t.block(.0,u+1.17*j,4.559,d-.62,.051,.011,'plinth')
    # 两侧内部门厅保留玻璃与廊柱，一楼过道贯通
    for y,ang in [(-4.41,0),(9.31,180)]:
        for x in (9.2,-20.,26.276):
            s=g.at(x,y,ang+180)
            glazed(s,-6.83,6.83,-.085,4.585,8.863,11,2,'steel',.125,.081,('navy','teal','glass','petrol'),1,.071)
            for v in (-6.93,6.93):s.block(v,-.15,4.51,.37,.611,4.54,'lib')
            s.block(0,-.326,8.761,14.31,1.01,.263,'metal')
    import reading_vault
    libraryroof.skylight(g)
    reading_vault.innerwalls(g)
    reading_vault.gables(g)
    # 钟楼可从四个方向读时，指针统一为傍晚
    g=sc.building('L04',LIB,'图书馆 · 钟塔',f.at(0.,55.86,-45.64),'P+L1+L2+L3+L4','P 图签8F。img02、06、hg02 投影拟合，估塔身约45 m。塔宽按平面和照片折中','方形钟楼、四面时标和细竖窗。钟针为情景时刻，天线高度暂估','C')
    g.footprint(rect(-4.217,-4.47,4.217,4.47),'钟塔',8,45.06)
    g.box(-3.532,-3.749,.034,3.532,3.749,44.91,'lib',cap='eave')
    g.box(-4.324,-4.568,44.891,4.324,4.568,45.06,'topframe',cap='metal')
    g.tube(-2.71,3.27,45.01,51.63,.075,'iron',10,.023)
    for z in [45.11,45.5,46.21]:g.tube(-2.71,3.27,z,z+.105,.101,'silvergrey',9)
    for d in range(4):
        w,D=(4.217,4.47)if d%2==0 else (4.47,4.217)
        t=g.at(0,0,d*90).at(0,-D)
        granite(t,-w,w,0.,44.91,.742,.082,'lib')
        f1=t.at(0,-.107,z=41.248)
        # 12 根立体时标，沿用约 18:08 的情景时间。四面读数相同。
        for k in range(12):
            a=tau*k/12
            sn,cs=sin(a),cos(a)
            r=1.311 if k%3 else 1.211
            f1.beam((r*sn,0,r*cs),(1.862*sn,0,1.862*cs),.137,.176,'iron')
            f1.beam((r*sn,-.084,r*cs),(1.856*sn,-.084,1.856*cs),.046,.137,'ink')
        for j,(a,r,w) in enumerate([(pi+.069813,1.167,.153),(.837758,1.67,.106)]):
            sn,cs=sin(a),cos(a)
            f1.beam((-.343*sn,-.147-j*.072,-.343*cs),(sn*r,-.147-j*.072,cs*r),.061,w,'ink')
        f1.rod((0,.085,0),(0,-.245,0),.244,'iron',24,.176)
        f1.rod((0,-.211,0),(0,-.293,0),.129,'brassLetters',21,.113)
def jiaxi(sc):
    f=base(503,765,16.88).at(.55,-1.91)
    g=sc.new('E01',LIB,'日晷广场和石栏',f,kind='environment',src='P+L1+L2+L3+L4')
    from wolong import terrace,edge,bridge,eastedge,SOUTH,NORTH
    terrace(g)
    from waterfront import plaza
    plaza(g)
    from waterfront import dial
    dial(g)
    edge(g)
    g.footprint(rect(-21,-20.9,20,20.2),'日晷广场',1,1)
    # P 定中心线，WL 图 8/9 和实景复核桥面及外倾主拱
    g=sc.new('E02',LIB,'卧龙桥 · 双幅中承式悬带拱桥',f,kind='environment',src='P+L1+L3+L4+BR+WL')
    for cy in [SOUTH,NORTH]:bridge(g,cy)
    # 图面五矩形花圃，实景中每块再分成深浅色绿植
    g=sc.new('E03',LIB,'嘉锡大道 · 五组花圃及两侧步道',f,kind='environment',src='P+M+L3+L4+JJ1+AX')
    g.box(46.25,-16.73,-1.8,287,17.5,.116,'retaining',cap='pavement')
    g.footprint(rect(46,-16.9,287,17.6),'长轴',1,.15)
    for y in (-13.5,-7.6,7.6,13.5):g.box(47,y,.118,275,y+.125,.123,'paver')
    for x in np.arange(49,279,2.78):g.flat(x,-16.65,x+.052,17.34,.126,'plinth')
    eastedge(g)
    from axisgarden import beds
    beds(g)
    for j in range(5):
        x=52.4+43.96*j
        for sig in (-1,1):
            g.flat(x,8.44*sig,x+37.1,11.51*sig,.138,'lawn2')
            for k in range(17):
                s=x+2.19*k
                for v in [8.72,10.12]:g.flat(s+.24,v*sig,s+.89,(v+1.1)*sig,.157,'pavement')
                g.flat(s,11.47*sig,s+1.,12.15*sig,.153,'lawn2')
    for sig in (-1,1):
        for k in range(34):
            x=52+6.48*k
            # 对岸树龄相近，根位保持，避开两排相同轮廓和转角
            r=random.Random(12716+k*31+sig*91)
            key='Avenue'+str(((k*3+sig*2+k//5)+r.randrange(3))%8)
            life=.04*sin(.62*k+sig*1.71)
            if key in sc.mesh:g.instance(key,x,sig*14.83,.16,r.uniform(.0,359.),(r.uniform(.934,1.081)+life,r.uniform(.89,1.089)+life,r.uniform(.919,1.082)+life),r.uniform(.1,137.01))
            g.block(x,sig*14.83,.12,1.67,1.74,.122,'curb',cap='soil')
            if k%4==0:
                g.block(x+2.01,sig*16.42,.1,.27,.21,3.56,'topframe')
                g.block(x+2.01,sig*16.42,2.44,.28,.22,1.16,'light')
                g.block(x+2.01,sig*16.42,3.63,.29,.26,.14,'alloy')
    for x in np.arange(65.,216.,2.22):
        if 'Garden' in sc.mesh:g.instance('Garden',x,-17.57,.05,x*40,.86,x*.17)
    g.flat(47,-16.2,48.85,16.2,.132,'plinth')
    for y in (-16.5,16.8):handrail(g,[(46.3,y,.12),(61.5,y,.12)],.91,1.35,'curb')

from terraces import jbay as jjrow,deck,podbase,planters
from jinjiang import tower,westdoor,broadstairs,northexhibit,highcourt,lookout
def jinjiang(sc):
    f=base(690,598,16.38)
    ctr=f.at(7.0,-4.34)
    g=sc.building('J01',TOWER,'晋江楼 · 研究生科研楼塔楼',ctr,'P+J+JJ1+JJ2+JA','A 竣工说明 21 层、总高 98.3 m。塔基按总图约36.7×36.3 m','塔楼三段窗带，错层空中厅，坡顶与红色机房。按四面照片校正窗列。窗高、后收距离、屋顶设备仍为估计','B')
    tower(g)
    b=sc.building('J02',TOWER,'晋江楼 · 围合裙房、报告厅与露台',f,'P+J+JJ1+JJ2+J3+JA','A 基建处竣工资料 2–4层。P 图标 11、21 m，按实景调整部分外挑','黑色基座、白色展廊、红色挑窗、双庭院和屋顶绿化。内庭开口估算','B')
    graphite=Bay('charcoal','charcoal','dark',('smoked','night','navy','petrol'),2.02,.76,1.1,1.23,.44,2,0,0,0,.97,quality=1,lamp=.003)
    white=Bay('new','new','metal',('smoked','night','navy','blue'),2.43,.51,1.35,1.32,.35,2,0,0,0,1.58,quality=1,lamp=.008,style=3)
    for key,x1,y1,x2,y2 in [('南',17.21,-58.24,66.1,-39.64),('东',42.57,-39.66,66.1,36.3),('北',-39.24,13.59,42.72,36.19)]:
        w=x2-x1;d=y2-y1
        if key=='北':
            b.footprint(rect(x1,y1,x2,y2),'北座',2,11.02)
            continue
        B=blockhouse(b,(x1+x2)/2,(y1+y2)/2,w,d,2,11.02,graphite,label=key+'座',ends=graphite,
                     plant=0,drains=False,roof='paver',cap=False)
        B.box(-w/2-.12,-d/2-.12,10.85,w/2+.12,d/2+.12,11.14,'charcoal',cap='plaza')
    # HZ01：楼名一侧挑出，首二层为可穿行的双层高架空前厅。
    b.box(-12.86,-59.02,10.43,19.14,-39.44,11.16,'new',cap='plaza')
    b.box(-11.47,-41.01,10.42,7.77,-22.09,11.16,'ivory',cap='plaza')
    b.footprint(rect(-12.78,-58.85,17.31,-39.6),'西南挑檐',2,11.16,False)
    for x,y,width,depth in [(-4.91,-53.,4.73,5.1),(-6.,-41.,4.36,4.12),(13.21,-44.32,2.31,2.41),(4.32,-27.61,2.26,2.2)]:
        b.block(x,y,.03,width,depth,10.48,'charcoal')
        b.block(x,y,.08,width+.21,depth+.24,.4,'plinth')
        for z in (2.47,5.04,7.69):b.block(x,y,z,width+.071,depth+.08,.045,'topframe')
    b.box(-19.64,-73.81,-.16,17.48,-35.,.124,'curb',cap='tile')
    b.box(-11.41,-39.68,.0,7.3,-35.6,10.61,'smoked',cap='roof')
    glazed(b,-11.4,7.28,-39.76,1.,10.33,12,4,'metal',.164,.094,('night','smoked','navy','petrol'),2,0)
    portals(b.at(-.2,-40.),10.41,.12,4.2,'',True,'charcoal')
    for i in range(4):b.block(14.1,-58.72+5.73*i,10.03,5.5,.213,.44,'ivory')
    b.box(-8.53,-58.96,.14,-3.16,-56.77,.61,'plinth',cap='hedges')
    for i in range(3):
        if 'Garden' in sc.mesh:b.instance('Garden',-7.63+i*1.81,-57.8,.42,i*19.,.947)
    podbase(b)
    from terraces import upperhall
    upperhall(b)
    b.footprint(rect(15.83,-73.1,70.32,-57.43),'东南展廊',2,11)
    westdoor(b)
    broadstairs(b)
    northexhibit(b)
    b.footprint(rect(66.05,-57.8,70.17,28),'东座外挑',2,10.98)
    # 两个内庭之间的过厅。实景高空图可见低于四层平台的连接屋盖
    corridor(b,(23.16,-17.11),(44.56,-17.11),9.47,5.2,10.95,True,1,'charcoal','plaza',3,'navy')
    b.box(25.61,-21.72,.0,42.97,-12.42,5.24,'charcoal')
    b.flat(7.03,-39.72,42.81,-20.84,.136,'tile')
    b.flat(24.68,-12.44,42.91,13.68,.154,'plaza')
    for x in (12.15,26.79,35.94):b.block(x,-31.62,.14,2.26,9.81,.57,'slate',cap='hedges')

    for name,x1,y1,x2,y2 in [('北',-38.66,19.51,45.91,36.45),('南',-12.61,-58.47,41.8,-40.35),('东',45.9,-21.44,64.87,36.45),('西',-11.36,-40.33,7.72,-22.2)]:
        u=(x1+x2)*.5;v=(y1+y2)*.5;w=x2-x1;d=y2-y1
        B=b.at(u,v)
        B.footprint(rect(-w/2,-d/2,w/2,d/2),name+'座平台',2,20.84,False)
        if name=='北':
            B.prism(rect(-w/2+.61,-d/2+.61,w/2-.61,d/2-.61).difference(rect(w/2-73.03,d/2-6.045,w/2-54.792,d/2)),11.16,20.83,'steel',cap='rooflight')
        else:B.box(-w/2+.61,-d/2+.61,11.16,w/2-.61,d/2-.61,20.83,'steel',cap='rooflight')
        B.box(-w/2,-d/2,10.891,w/2,d/2,11.227,'new')
        B.box(-w/2,-d/2,20.79,w/2,d/2,20.916,'new',cap='terrace')
        parapet(B,-w/2,-d/2,w/2,d/2,20.91,'new',.264,.251)
        for k,(r,m) in enumerate(sides(B,w,d)):
            if highcourt(b,name,k,r,m):continue
            n=round(m/4.571)
            for j in range(2):
                south=(k==0 and name=='南')
                omit=([0,1,2] if j else [0]) if south else ()
                jjrow(r,m,11.158+j*4.833,4.833,2*n,omit=omit,facade=(2+j if south else 3-j),plate=south)
                for a in np.arange(.12,m,.981):
                    for z,w1 in [(11.16+4.833*j,1.27),(14.75+4.833*j,1.23)]:r.panel(a,a+.012,-.008,z,z+w1,'cloud')
        deck(b,name,x1,y1,x2,y2)
    # 东南白墙折角和让出的露台，朝东窗带在深槽中折返
    p=Polygon([(41.78,-58.45),(64.84,-58.45),(64.84,-21.37),(45.91,-21.37),(45.91,-40.32),(41.78,-40.32)])
    b.footprint(p,'东南转角',2,21.47)
    b.prism(p,11.11,15.34,'new',cap='deck',bottom=True)
    b.prism(p.buffer(.11),14.83,15.27,'new',cap='pavement')
    b.box(41.64,-58.42,14.78,64.83,-47.33,20.88,'new',cap='rooflight')
    b.box(43.81,-49.11,14.81,50.13,-21.24,20.87,'new',cap='roof')
    b.box(45.92,-22.91,14.8,64.82,-21.29,20.88,'new')
    b.box(64.6,-47.81,14.82,64.92,-21.24,15.76,'new')
    for a,z0,z1 in [(b.at(64.98,-46.71,90),12.23,14.12),(b.at(50.19,-46.71,90),15.36,20.54)]:
        glazed(a,0,23.41,-.09,z0,z1,18,1,'black',.11,.067,('smoked','navy'),1,.0)
    glazed(b,43.01,52.11,-58.59,13.61,19.32,5,2,'dark',.21,.12,('night','gshade','smoked'),2,0)
    b.box(55.25,-58.78,12.44,56.22,-58.41,19.67,'night')
    b.box(43.01,-58.63,12.11,52.11,-58.4,12.88,'smoked')
    handrail(b,[(64.75,-46.77,15.55),(64.75,-21.44,15.55)],.67,1.5,'alloy')
    parapet(b,41.85,-58.55,64.94,-47.46,20.92)
    lookout(b)
    from jplate import letters
    jn=b.related('JID','晋江楼南侧金属立体题名',src='J3',kind='environment',check='字面据校方揭牌照轮廓，进深和表面处理为估计。')
    letters(jn,b)
    from roofscape import terraceplant
    terraceplant(b)
    from jinjiang import portalscape
    portalscape(b)
    for x in [12.15,26.79,35.94]:
        planters(b,int(321+x),x-1.04,-36.38,x+.988,-26.84,.71,.24,True,.81)
    for y in (-6.7,7.12):
        planters(b,int(773+y),29.62,y-1.82,38.1,y+1.821,.168,.37,True)
    for x in [43.02]:
        handrail(b,[(x,-39.66,11.18),(x,13.44,11.18)],1.13)


def east_gate(sc):
    f=base(503,765,16.88).at(.55,-1.91)
    g=sc.building('J03',TOWER,'东门 · 门廊、校名石和校训水幕',f,'P+M+JG+JJ1+EG25+EG26A+EG26B+L4',
        '门廊位置沿总图，墙宽约 38.6 m。依据两幅校方照片拟合，石宽约 6.36 m、高约 3.1 m，前坪低篱约 18.6×15.5 m。',
        '校名与篆体校训分别据 EG26B、EG26A 侧正面实景提取笔画。HG04 与 EG26A/B 估计门后约 48 m 草坡，金字深度、花箱株型、坡度和喷头为推算。迎新拱门、节庆旗不入片。','B')
    from gateway import east
    east(g)
