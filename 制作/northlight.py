"""紫金楼南侧窗。Z2 和校友会 zn8101 可见门右第一跨。其余开合、玻璃和室内状态为推定。
基准为外墙完成面，局部 +Y 进屋。实际窗框、窗扇、金属罩和布帘都进入场景和投影。
"""
from modules import *
PIN=.047
COVER=.246
JAMB=.244
FIRST=(1.989,5.266)
def pairs():
    l,r=FIRST;mid=(l+r)*.5
    return [(l+.091,l+.86-.057),(l+.86+.057,mid-JAMB*.5-.024),(mid+JAMB*.5+.024,r-.868-.057),(r-.868+.057,r-.092)]
def hung(g,x0,x1,y,z0,z1,angle=0.,side=1,clear=False,pane='gshade'):
    """以合页中心为轴。side=1 时合页在窗扇左端，负值时在右端。"""
    w=x1-x0
    h=z1-z0
    pivot=g.at(x0 if side>0 else x1,y-PIN,-side*angle,z0)
    a=pivot.at(.0,PIN)
    l,r=(.0,w)if side>0 else(-w,.0)
    a.panel(l+.017,r-.017,.0,.025,h-.029,'balustrade' if angle or clear else pane)
    for t in (l+.019,r-.019):
        a.block(t,-.012,.002,.041,.063,h-.004,'topframe')
        a.block(t+.026*(1 if t<.5*(l+r) else -1),-.016,.048,.009,.029,h-.098,'jet')
    for z in [.022,h-.024]:a.block((l+r)/2,-.013,z-.022,w,.064,.044,'metal')
    for z in [.179,h-.221]:
        pivot.tube(.0,.0,z,z+.093,.015,'alloy',9)
        pivot.block(.027*side,.0,z+.018,.057,.009,.041,'metal')
        g.block((x0 if side>0 else x1)-.018*side,y-PIN,z0+z+.061,.051,.013,.026,'alloy')
    x=side*(w-.084)
    a.rod((x,.027,h*.445),(x,.103,h*.445),.011,'metal',6)
    a.rod((x,.103,h*.445),(x,.101,h*.445-.127),.013,'metal',7)
    if angle:
        u=side*w*.41
        xy=a.p(u,.038,.065)
        anchor=g.local(*xy[:2])
        g.beam((*anchor,z0+.065),((x0 if side>0 else x1)+.193*side,y+.057,z0+.056),.019,.013,'alloy')
        # 窗台上的限位槽
        a.box(min(.0,u),.015,.047,max(.0,u),.044,.068,'iron')
def drape(g,x0,x1,y,z0,z1,mat,rng,openL,openR):
    """帘脚有轻微内卷，窗内与墙芯留缝。开口两边是同一房间的一副帘。"""
    w=x1-x0
    for side,q in ((1,openL),(-1,openR)):
        if q<.02:continue
        folds=max(3,round(12*sqrt(q)))
        count=folds*7
        phase=rng.uniform(0.,tau)
        for j in range(count+1):
            t=j/count
            x=(x0 if side>0 else x1)+side*t*q*w
            rad=phase+t*tau*folds
            depth=y+(.021+.006*cos(3.*rad/folds))*sin(rad+.31*sin(rad*.233))
            low=z0+.073+.019*sin(rad*.271)+.031*t
            row=[(x,depth+.006,z1-.039),(x+.005*side*t,depth-.007,z0+.451*(z1-z0)),
                 (x+.023*side*t,depth+.014*cos(rad),low)]
            if j:
                for i in (0,1):
                    pts=[old[i+1],row[i+1],row[i],old[i]]
                    g.quad(*(pts if side==1 else pts[::-1]),mat)
            old=row
    g.rod((x0,y,z1-.036),(x1,y,z1-.036),.014,'grayframe',6)
def shutter(g,w,z0,z1):
    """穿孔盖板。Z2 中正面三列孔，侧面孔和安装间距据窗宽估算。"""
    def skin(s,n,y):
        pitch=(w-.078)/(n-1)
        holes=[]
        for q in np.arange(z0+.062,z1-.033,.0812):
            for i in range(n):
                holes.append(list(Point(.039+pitch*i,q).buffer(.0207,quad_segs=3).exterior.coords))
        polygon=Polygon([(0,z0),(w,z0),(w,z1),(0,z1)],holes)
        assert polygon.is_valid
        for group in triangles(polygon):
            for f in group:s.tri(*[(x,y,z)for x,z in f],'alloy')
        for h in holes:
            for ((x,z),(a,b)) in zip(h,h[1:]):
                s.quad((x,y,z),(a,y,b),(a,y+.006,b),(x,y+.006,z),'metal')
        s.panel(.009,w-.009,y+.021,z0+.008,z1-.008,'vent')
    # 左右窄面与正面折边。正面和侧面均穿孔，内层网罩较深。
    skin(g,3,.0)
    skin(g.at(w,.0,90.),3,.0)
    skin(g.at(.0,w,-90.),3,.0)
    for z in [z0,z1]:
        g.box(-.008,-.006,z-.009,w+.008,w+.016,z+.009,'grayframe')
        g.box(.032,w-.07,z-.017,w-.032,w+.302,z+.012,'metal')
def firstbay(s,j):
    """二层门洞右手边窗；上层延用同一结构，具体分隔待证。"""
    z0=4.232+j*3.862;z1=z0+3.862
    sill=z0+.751;head=z1-.483;split=head-.632
    l,r=FIRST;mid=(l+r)*.5
    deep=.323
    s.box(.0,.0,z0,7.178,deep,sill,'terra')
    s.box(.0,.0,head,7.178,deep,z1,'terra')
    for a,b in [(0.,l),(r,5.642),(6.982,7.178)]:s.box(a,.0,sill,b,deep,head,'terra')
    # 百叶下另有墙身，避免从栅间望穿。
    louvre(s,6.312,.136,sill+.062,1.27,head-sill-.124,17,'iron')
    s.box(l-.031,-.094,sill-.064,r+.031,deep,sill+.017,'granite')
    s.box(l-.018,-.098,sill-.063,r+.018,-.054,sill-.042,'steel')
    # 窗外的竖向穿孔罩，窗的左右两半仍可独立开闭。
    for x in [l+.034,l+.86,mid,r-.868,r-.034]:s.block(x,.099,sill,JAMB if x==mid else .073,.134,(head if x in (l+.034,mid,r-.034) else split)-sill,'topframe')
    for z in [sill+.038,split,head-.035]:s.block(mid,.084,z-.037,r-l,.125,.074,'metal')
    s.panel(l,r,.389,sill,head,'black')
    drape(s,l+.017,r-.017,.334,sill,head,'winter',random.Random(414+j),.304 if not j else .061,.452 if not j else .17)
    s.panel(l+.017,r-.018,.157,split+.038,head-.023,'balustrade'if not j else 'glass')
    for i,(a,b) in enumerate(pairs()):
        hung(s,a,b,.092,sill+.079,split-.038,51. if i==1 and not j else 0.,1 if i<2 else -1,True)
    shutter(s.at(mid-COVER*.5,-.358),COVER,sill-.047,head+.13)
    ledge(s,.0,7.178,.0,z1-.047,.112,.051,'granite')
def southern(s,x1,x2,bot,top,bt,tint,seed):
    """上两层的外框沿用原有窗心和砖墙。压条、帘盒、侧开扇分别制作。"""
    rng=random.Random(seed)
    c=.5*(x1+x2);w=x2-x1
    i=int((c-.98)/3.65);j=0 if bot<15. else 1
    model={(1,1):4,(2,0):1,(2,1):2,(3,0):3,(3,1):2,(4,0):3,(4,1):2,(5,0):2,(5,1):1,(6,1):3,
           (7,0):4,(7,1):3,(8,1):2,(9,0):3,(10,0):4}
    inside=model.get((i,j),0)
    # 每间独立设置半开的帘、推开的外扇。保留大面积连续的对楼倒影。
    openmap={(1,1):(0,29.),(6,1):(2,37.),(8,1):(0,19.),(9,0):(2,15.),(3,0):(0,6.)}
    drapes={(1,0):(.08,.193),(2,1):(.128,.309),(3,0):(.151,.248),(4,1):(.243,.419),(5,0):(.079,.212),
            (6,1):(.106,.065),(7,0):(.054,.26),(8,1):(.521,.329),(10,1):(.189,.084),(11,0):(.282,.194)}
    drapes.update({(3,0):(.267,.117),(4,1):(.257,.171),(7,1):(.321,.627),(4,0):(.034,.132),(6,1):(.07,.2),(8,1):(.516,.281)})
    opening,angle=openmap.get((i,j),(-1,0.))
    screen=drapes.get((i,j))
    sy=top-.622
    d=bt.depth-.047
    s.box(x1-.039,-.102,bot-.079,x2+.04,d+.106,bot+.011,'granite')
    s.box(x1-.017,-.112,bot-.092,x2+.016,-.045,bot-.072,'metal')
    if inside:
        from studyrooms import alcove
        alcove(s,x1,x2,d,bot,top,i,j,inside,screen)
    else:
        s.panel(x1,x2,.448,bot,top,'black')
        if screen:
            dt=rng.choice(['winter','top','linen','silvergrey'])
            drape(s,x1+.021,x2-.021,.372,bot,top,dt,rng,*screen)
    for k,zz in enumerate([bot+.04,sy,top-.031]):
        s.block(c,d-.006,zz-.038,w,.118,.077,'topframe')
        s.block(c,d-.055,zz+.036,w,.014,.008,'steel')
    for k in range(4):
        x=x1+w*k/3.
        s.block(x,d-.011,bot,.071 if k in (0,3)else .065,.129,top-bot,bt.frame)
        for a in (.041,-.041):s.block(x+a,d-.015,bot+.069,.012,.033,top-bot-.146,'ink')
    for k in range(3):
        a=x1+w*k/3.+.056;b=a+w/3.-.112
        shade=tint if k!=1 or rng.random()<.693 else rng.choice(['teal','petrol','gshade'])
        s.panel(a-.025,b+.025,d+.028,sy+.037,top-.041,'balustrade' if inside and ((i+j)%3 or inside==1) else shade if shade not in ('warmglass','lit')else 'smoked')
        if k!=1:
            hinged=k==opening
            hung(s,a,b,d,bot+.084,sy-.044,angle if hinged else .0,-1 if k==0 else 1,
                 inside or screen and (k==0 and screen[0]>.181 or k==2 and screen[1]>.162),shade)
        else:
            s.panel(a-.025,b+.025,d+.031,bot+.071,sy-.027,'balustrade' if inside else shade)
        for left in [a+.047,b-.103]:
            s.box(left,-.113,bot-.055,left+.052,-.071,bot-.031,'dark')

