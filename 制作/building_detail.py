"""可更换的外墙与屋面设备原型。管线走向与机位为照片约束下的推断。"""
from geo import *
GEAR="16 设施 · 建筑机电"
def duct(g,line,r=.026,m='pipe',n=6):
    for a,b in zip(line[:-1],line[1:]):
        if dist(a,b)>.0001:g.rod(a,b,r,m,n)
def rim(s,x,y,z,r,mat='alloy',n=16,k=1.,wide=.014,side=True):
    pts=[(x+u,y,z+v*k)if side else(x+u,y+v*k,z) for u,v in circle(0,0,r,n)]
    s.strip(pts,wide,wide,mat,True)
def fan(g,x,y,z,r,front,m='pipe',mode=0,n=18):
    def t(u,v,w):return (x+u*r,y-w*r,z+v*r) if front else (x+u*r,y+v*r,z+w*r)
    c=t(0,0,0)
    disc=[t(a,b,0)for a,b in circle(0,0,1,n)]
    for j,p in enumerate(disc):g.tri(c,disc[j-1],p,'dark' if mode else 'steel')
    for j in range(5):
        a=j*tau/5
        def pt(theta,d):return t(cos(a+theta)*d,sin(a+theta)*d,.016)
        g.quad(pt(.1,.155),pt(-.41,.8),pt(.27,.85),pt(.5,.16),'iron')
    rim(g,*t(0,0,.03),r,m,n,wide=.057*r,side=front)
    rim(g,*t(0,0,.05),.57*r,m,12,wide=.023*r,side=front)
    rim(g,*t(0,0,.06),.81*r,m,n,wide=.022*r,side=front)
    for i in range(4 if mode else 3):
        co,si=cos(i*pi/(4 if mode else 3)),sin(i*pi/(4 if mode else 3))
        g.beam(t(-co,-si,.048),t(co,si,.048),.029*r,.024*r,m)
    disc=[t(a,b,.077) for a,b in circle(0,0,.19,8)]
    for j,p in enumerate(disc):g.tri(t(0,0,.077),disc[j-1],p,m)
def louvre(g,x,y,z,w,h,slats=9,metal='alloy',sides=True):
    g.panel(x-w/2,x+w/2,y,z,z+h,'vent')
    for j in range(slats):
        zz=z+h*(j+.05)/slats
        g.quad((x-w/2,y-.053,zz),(x+w/2,y-.053,zz),(x+w/2,y-.01,zz+.48*h/slats),(x-w/2,y-.01,zz+.48*h/slats),metal)
    if sides:
        for xx in [x-w/2,x+w/2]:g.box(xx-.026,y-.066,z,xx+.026,y+.01,z+h,metal,(0,1,3))
        for zz in [z,z+h]:g.box(x-w/2,y-.073,zz-.015,x+w/2,y+.01,zz+.016,metal,(0,4,5))
def bracket(g,x,z,m='metal'):
    g.box(x-.024,-.59,z-.066,x+.024,-.01,z-.009,m)
    g.box(x-.025,-.092,z-.37,x+.025,.02,z+.16,m)
    g.beam((x,-.55,z-.04),(x,-.055,z-.37),.035,.038,m,False)
def ac_proto(sc,j,shell=False):
    s=sc.new(('ChemAC%d' if shell else 'ExtAC%d')%j,GEAR,('化学学院 · 室外机箱体 %d' if shell else '分体空调 · 室外换热单元 %d')%(j+1),template=True)
    m=['ac','cloud','silvergrey','linen','ivory','ac'][j]
    s.box(-.453,-.494,.031,.453,-.086,.68,m)
    s.box(-.465,-.509,.67,.465,-.078,.701,m,cap=['coping',m,m,'linen',m,'alloy'][j])
    for x in [-.304,.317]:
        if not shell:bracket(s,x,0,'metal' if j%3 else 'iron')
        s.box(x-.049,-.438,-.012,x+.049,-.123,.036,'black')
    if j==4:louvre(s,-.107,-.501,.091,.559,.508,12,m,False)
    else:fan(s,-.119,-.50,.347,.269,True,'whiteframe' if j%2 else m,j%2,16)
    s.panel(.208,.219,-.497,.06,.653,'grayframe')
    s.panel(.253,.397,-.502,.489,.536,['cobalt','red','dark','green','deepblue','slateblue'][j])
    s.panel(.265,.382,-.504,.451,.465,'metal')
    s.box(.444,-.39,.113,.477,-.227,.38,'grayframe')
    for i in range(7):
        s.box(-.46,-.447,.097+i*.071,-.446,-.159,.124+i*.071,'vent',(3,))
    if shell:
        # 化院近窗的几种箱体有各自的进风形式和检修面。底脚位置与托座共用。
        case(s,j,m)
        return s
    # 短折、滴水弯、穿墙套管
    duct(s,[(.47,-.27,.178),(.536,-.27,.19),(.593,-.227,.32),(.61,-.172,.714),(.57,-.123,.91),(.56,.079,.97)],.036,'pipe' if j in (1,3)else 'linen')
    duct(s,[(.499,-.23,.257),(.52,-.211,.351),(.508,-.163,.669),(.542,-.037,.768),(.503,.04,.781)],.013,'ink',5)
    if j in (0,1,5):
        duct(s,[(.27,-.32,.06),(.283,-.366,-.207),(.343,-.341,-.268),(.461,-.261,-.247),(.587,.022,-.154)],.018,'slip',5)
def case(s,j,m):
    if j in (0,3,5):
        # 井字格或纵向格栅。保持圆形风口和叶轮露出，中央固定帽有反光。
        for along in ([0,1] if j==3 else [j%2]):
            for r in np.linspace(-.247,.247,[23,0,0,13,0,19][j]):
                e=sqrt(.263**2-r*r)
                if along:pts=[(-.119+r,-.535,.347+t*e)for t in [-1,1]]
                else:pts=[(-.119+t*e,-.538,.347+r)for t in [-1,1]]
                s.beam(*pts,.0065 if j==3 else .009,.0065 if j==3 else .009,'linen' if j==3 else 'silver')
    if j in (1,5):
        s.box(-.464,-.528,.045,.178,-.512,.059,m)
        s.box(-.459,-.528,.633,.186,-.514,.656,m)
        for x in (-.439,.173):
            s.box(x-.018,-.53,.048,x+.016,-.511,.649,m)
    if j in (0,2):
        s.box(-.166,-.537,.302,-.072,-.524,.391,'grayframe' if j else 'linen')
    if j in (2,4):
        for k in range(8):s.panel(.261,.397,-.505,.216+k*.018,.224+k*.018,'slate' if j==2 else 'metal')
    # 设备上的合格贴和固定螺丝，不写无法核对的型号。
    x=.239+(.034 if j%3 else .029)
    z=.191 if j in (0,3) else .351
    s.panel(x,x+.059,-.505,z,z+.065,'pale')
    for k in range(4):s.panel(x+.006,x+.047,-.506,z+.007+k*.013,z+.01+k*.013,'vent')
    for x in (-.429,.188,.423):
        for z in (.058,.627):s.rod((x,-.493,z),(x,-.505,z),.006,'metal',6)
def condenser(g,x,z,near=True):
    seed=stable((g.mesh.key,round(g.x+x,2),round(g.y+z,2)))
    j=[0,1,2,0,5,3,1,4,0][seed%9]
    key='ExtAC%d'%j
    if key not in g.scene.mesh:ac_proto(g.scene,j)
    g.instance(key,x,-.016,z,0,[(.96,1,.91),(1.06,.98,1.02),(1,1,1),(.94,1.04,1.04),(1,1,.92),(1.11,1.09,1.1)][j],seed%164)
def roof_proto(sc,j):
    k='RoofHV%d'%j
    g=sc.new(k,GEAR,['多联机 · 双出风','洗涤塔及旁通管','排风筒 · 风帽','分体式冷凝器','实验排风机','送风盘管及百叶','水箱与检修梯'][j],template=True)
    if j in (0,3,5):
        w,d,h,shell={0:(2.83,1.63,1.58,'alloy'),3:(1.43,1.42,1.37,'ac'),5:(2.56,1.29,1.46,'pipe')}[j]
        for a in (-1,1):
            g.block(a*.353*w,0,0,.21,d+.26,.197,'concrete')
            g.block(a*.353*w,0,.192,.169,d+.12,.07,'iron')
        g.block(0,0,.25,w,d,h-.25,shell)
        for a in (0,180):
            q=g.at(0,0,a)
            louvre(q,0,-d/2-.01,.32,w-.14,h-.406,13 if j!=3 else 17,'grayframe' if j!=5 else 'alloy')
            if j!=3:q.box(-.04,-d*.5-.07,.34,.04,-d*.5,h-.07,shell)
        if j==5:
            g.block(0,0,h,.74,.89,.62,'vent')
            g.block(.6,0,h+.57,1.93,1.08,.19,'alloy')
        else:
            for x in ([0.]if j==3 else [-.69,.69]):
                g.tube(x,0,h-.01,h+.108,.589,'alloy',18)
                fan(g,x,0,h+.114,.546,False,'metal',1,18)
        for i in range(2):
            duct(g,[(-w*.5,.05+.193*i,.78),(-w*.5-.176,.05+.193*i,.73),(-w*.5-.226,.05+.193*i,.27),(-w*.5-.226,.05+.193*i,.116),(-w*.5+.58,.05+.193*i,.115)],.043,'slip' if i else 'black')
    elif j in (1,6):
        r=.788 if j==1 else 1.08
        h=2.48 if j==1 else 1.89
        g.tube(0,0,0,.188,r+.141,'concrete',16)
        g.tube(0,0,.18,h,r,'pipe' if j==1 else 'ac',22)
        g.tube(0,0,h,h+.27,r,'coping',22,.31*r)
        for level in np.linspace(.23,h-.04,5):g.tube(0,0,level,level+.051,r+.042,'metal',22,cap=False)
        if j==1:
            g.tube(0,0,h+.24,h+1.64,.25,'alloy',12)
            g.tube(0,0,h+1.61,h+1.66,.29,'steel',12)
            g.tube(0,0,h+1.659,h+1.668,.223,'jet',12)
            g.box(r-.05,-.45,.27,r+.64,.22,1.14,'metal')
            g.rod((r*.85,0,1.39),(r+.244,0,1.39),.204,'alloy',9)
            g.tube(r+.244,0,.37,1.413,.19,'alloy',10)
        else:g.tube(0,0,h+.269,h+.35,.223,'dark',10)
        for xx in [-.21,.21]:g.tube(xx,-r-.12,.15,h+.356,.026,'steel',5)
        for z in np.arange(.33,h+.27,.318):
            g.rod((-.21,-r-.12,z),(.21,-r-.12,z),.021,'iron',5)
        duct(g,[(-r,.12,.44),(-r-.17,.12,.44),(-r-.26,.12,.35),(-r-.26,.12,.12),(-r*.53,.12,.09)],.072,'iron')
    elif j==4:
        g.block(-.15,0,.0,1.75,1.23,.171,'concrete')
        g.block(.17,0,.169,.938,.841,.81,'filter')
        g.rod((-.09,-.48,.83),(-.09,.46,.83),.46,'metal',15)
        g.block(-.511,0,.93,.539,.668,.57,'alloy')
        g.tube(-.534,0,1.44,3.22,.252,'pipe',12)
        for zz in [1.56,2.06,3.14]:g.tube(-.534,0,zz,zz+.05,.291,'grayframe',12)
        g.tube(-.534,0,3.219,3.224,.218,'black',12)
        g.rod((-.079,-.28,.78),(-.079,-.814,.78),.224,'steel',11)
        fan(g,-.079,-.819,.78,.218,True,'metal')
        for xx in [-.57,-.4]:
            g.rod((xx,-.254,2.48),(xx-.232,-.485,.14),.024,'iron')
    else:
        g.tube(0,0,0,.181,.53,'plinth',14)
        g.tube(0,0,.17,1.54,.346,'metal',14)
        g.tube(0,0,1.365,1.59,.431,'vent',14)
        for z in [1.419,1.525,1.628]:g.tube(0,0,z,z+.038,.48,'alloy',14)
        g.tube(0,0,1.645,1.92,.665,'pipe',18,.19)
def roofplant(g,x,y,z,scale=1,mode=0,a=0):
    if 'RoofHV%d'%mode not in g.scene.mesh:roof_proto(g.scene,mode)
    g.instance('RoofHV%d'%mode,x,y,z,a,scale,(x+y+z)%7.71)

def outlets(p,l,z,h,levels,edge,pitch):
    # 雨水管顺柱位，承口、弯头、地脚和接水篦子
    for k,x in enumerate([max(.34,edge*.39),l-max(.33,edge*.43)]):
        ht=z+h*levels
        p.tube(x,-.159,z+.23,ht+.05,.079,'pipe',9,cap=False)
        for f in np.arange(.21,h*levels-.18,2.81):
            p.tube(x,-.159,z+f,z+f+.063,.101,'grayframe',8,cap=False)
            p.block(x,-.068,z+f,.18,.157,.062,'iron')
        p.tube(x,-.159,z+1.42,z+1.502,.093,'alloy',8,cap=False)
        p.box(x-.129,-.281,ht-.245,x+.129,.045,ht+.141,'coping')
        if z<.21:
            duct(p,[(x,-.159,z+.368),(x,-.246,z+.283),(x,-.454,z+.198)],.083,'metal',9)
            p.block(x,-.45,.097,.41,.49,.089,'iron')
            for u in np.arange(-.135,.166,.066):
                p.flat(x+u,-.61,x+u+.019,-.29,.144,'jet')
def coping(g,w,d,H,trim,rng,long=True):
    # 不连续式压顶、挡水翻边及避雷带
    for i in range(4):
        ax=w if i%2==0 else d
        s=g.at(*[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)][i],90*i)
        z=H+trim+.064
        s.box(-.033,-.034,z-.019,ax+.033,.29,z+.055,'coping',(0,2,4))
        s.box(.25,.251,H+.086,ax-.256,.339,H+.224,'roofdark',(2,4))
        if long and ax>5:
            a=.137
            s.beam((a,a,z+.145),(ax-a,a,z+.145),.021,.019,'metal',False)
            for t in np.linspace(a,ax-a,round(ax/2.76)+1):
                s.block(t,a,z+.054,.025,.025,.093,'iron',faces=(0,1,2,3))
        if ax>8:
            for t in np.arange(3.33,ax-.55,4.75):
                s.flat(t,-.034,t+.024,.289,z+.058,'metal')
            for t in ([1.28,ax-1.27] if i%2==0 and ax>15 else []):
                s.box(t-.21,.352,H+.088,t+.21,.746,H+.105,'iron')
                for j in range(6):
                    s.flat(t-.167+j*.061,.407,t-.147+j*.061,.69,H+.108,'black')
def access_unit(s,xc,yc,z,bw,bd,bh,body,trim,rng,wide=0):
    g=s.at(xc,yc,rng.choice([0,180]),z=z)
    g.block(0,0,0,bw,bd,bh,body)
    g.block(0,0,bh,bw+.39,bd+.42,.193,trim,cap=rng.choice(['roofdark','asphaltlight','fiber','roof']))
    g.block(0,0,.088,bw+.11,bd+.115,.184,'plinth')
    side=rng.choice([-1,1])
    drawdoor=0 if bw<3.44 else side*(bw*.5-.87)
    g.block(drawdoor,-bd*.5-.02,.12,1.14,.12,2.05,'metal')
    g.panel(drawdoor-.464,drawdoor+.46,-bd*.5-.094,.167,2.087,'grayframe')
    g.block(drawdoor+.37,-bd*.5-.121,1.02,.116,.067,.045,'alloy')
    g.block(drawdoor,-bd*.5-.184,.08,1.21,.41,.177,'concrete')
    g.block(drawdoor,-bd*.5-.27,2.239,1.4,.61,.102,'coping')
    for i in (0,1):
        n=wide+1 if wide else rng.randint(0,2)
        panel=g.at(0,0,180*i)
        if bw<3.4:continue
        xi=(-side if i==0 else 1)
        w0=max(.9,(bw*.56)/max(1,n))
        for j in range(n):
            x=xi*(bw*.48-(j+.56)*w0)
            if not i and abs(x-drawdoor)<w0/2+.66:continue
            louvre(panel,x,-.5*bd-.008,.633 if wide else 1.34,.86*w0,1.49 if wide else .668,14 if wide else 7,'filter')
    q=g.at(bw/2,0,90)
    if bd>2.26:louvre(q,.16,-.007,1.21,min(1.68,bd-.77),.91,10,'grayframe')
    if bw>3.3 and rng.random()<.58:
        t=g.at(-bw/2,0,-90)
        for dx in [-.235,.235]:
            duct(t,[(dx,-.243,.348),(dx,-.243,bh+.75),(dx,-.135,bh+.89),(dx,.25,bh+.89),(dx,.44,bh+.71),(dx,.44,bh+.16)],.028,'metal')
            for zz in [.51,1.4,2.23]:t.block(dx,-.129,zz,.041,.271,.055,'iron')
        for zz in np.arange(.45,bh+.48,.298):t.rod((-.25,-.25,zz),(.25,-.25,zz),.019,'iron',5)
    if rng.random()<.62:
        g.block(0,.2,bh+.184,1.28,1.46,.18,'concrete',cap='coping')
        louvre(g,0,.2-.74,bh+.204,1.2,.103,2,'metal',False)
    for i in range(rng.randint(0,2)):
        x=rng.uniform(-.33,.33)*bw
        g.tube(x,bd*.3,bh+.194,bh+.449,.159,'iron',8)
        g.tube(x,bd*.3,bh+.401,bh+rng.uniform(.99,1.57),.077,'pipe',8)
def trunk(g,x0,x1,y,z,b=.48,h=.39,feet=True,shell='alloy'):
    # 以分段缝表达镀锌风管，线槽由混凝土墩支承
    if x1<x0:x0,x1=x1,x0
    if x1-x0<.11:return
    g.box(x0,y-b/2,z,x1,y+b/2,z+h,shell)
    for j,t in enumerate(np.linspace(x0+.04,x1-.04,max(2,round((x1-x0)/1.93)))):
        g.block(t,y,z-.025,.049,b+.071,h+.058,'metal',faces=(0,2,4,5))
        if feet and j%2==0:g.block(t,y,.077,.24,b+.28,max(.14,z-.05),'concrete')
def roofworks(s,w,d,H,bay,plant,rooftype,trim,label,roof):
    key=s.mesh.key
    rng=random.Random(stable((key,label,round(s.x,1),round(s.y,2))))
    u=rng.uniform
    if trim>.19:coping(s,w,d,H,trim,rng,H>11 and w+d>25)
    if not plant or w<11 or d<7:return
    lab=key in ('W05','W06','W07','W11','W12','W13','W14')
    first=key in ('W01','W02','W03') and label in ['东翼','西翼']
    big=plant>=3
    roofc=s.at(z=H)
    # 洞口周边保留服务区，避免穿入高出的楼梯间或屋面天窗
    reserved=[]
    def reserve(x,y,b,f):
        reserved.append((x-.5*b,y-.5*f,x+.5*b,y+.5*f))
    def clear(x,y,b,f):
        return abs(x)+b*.5<w*.5-.46 and abs(y)+f*.5<d*.5-.45 and not any(x+b*.5>a and x-b*.5<c and y+f*.5>b0 and y-f*.5<e for a,b0,c,e in reserved)
    if rooftype==1:reserve(0,-.16*d,.45*w,5.77)
    if rooftype==2:reserve(0,0,w*.48,.58*d)
    if key in ('W05','W06','W07'):
        for x in [-45.93+20.58,10.42+20.58]:reserve(x,0,7.22,13.73)
    if first:
        # 同组高低翼有低机房、楼梯间和天窗，不把所有顶层做成五开间
        i=int(key[-1])-1
        j=2*i+int(label=='东翼')
        unit=[(6.8,4.62,2.63),(8.65,5.02,2.68),(4.46,5.12,2.78),(7.5,4.41,2.52),(4.8,4.25,2.55),(8.27,5.12,2.59)][j]
        wx,wy=[(-7.61,2.92),(-4.06,-.65),(-11.52,-1.43),(-6.71,2.06),(-13.03,3.31),(2.42,-2.4)][j]
        if clear(wx,wy,unit[0],unit[1]):
            access_unit(roofc,wx,wy,.048,*unit,bay.body if j in (2,4)else 'ivory',bay.trim,rng,[1,3,0,2,1,2][j])
            reserve(wx,wy,unit[0]+1.55,unit[1]+1.86)
    elif not (lab and w>71):
        n=1+int(w>51 and rng.random()<.72)
        for q in ([-.359,.339]if n==2 else [rng.choice([-.293,-.312,.31])]):
            bw=min(u(3.8,6.76),w*.227);bd=min(d*.46,u(3.66,6.67))
            wx=q*w;wy=u(.059,.207)*d*rng.choice([-1,1])
            if clear(wx,wy,bw+.33,bd+.38):
                access_unit(roofc,wx,wy,.032,bw,bd,u(2.49,2.93),bay.body,bay.trim,rng)
                reserve(wx,wy,bw+1.43,bd+1.43)
    # 伸缩缝、后砌缝、维修小径
    if w>23:
        q=u(7.1,10.4);t=u(-.25,.25)*q
        for x in np.arange(-w*.5+q+t,w*.5-1,q):
            roofc.box(x-.024,-d*.5+.36,.086,x+.024,d*.5-.36,.114,'slate',(0,1,3,4))
        if rng.random()<.72 or lab:
            y=rng.choice([-.32,.32])*d
            for x in np.arange(-w*.39,w*.393,.65):
                roofc.box(x-.31,y-.372,.087,x+.31,y+.373,.127,rng.choice(['paver','pavement','stoneGrey','paver']),(0,2,4))
    # 净距内成组，多数共享型号。不沿整栋铺相同节距。
    if plant>=2:
        ngrp=1+int(w>35)+int(w>55 or big)
        for ii in range(ngrp):
            mode=rng.choice([0,1,4,4,5]if big else [0,3,3,0,5,2]if not lab else [0,4,1,5])
            b=[2.97,2.35,1.39,1.67,2.06,2.96,2.55][mode]
            scale=u(.74,1.045); count=rng.randint(2,5) if lab else rng.randint(1,4)
            gap=scale*b+u(.41,1.14)
            desired=u(-.35,.35)*d
            for attempt in range(10):
                x0=u(-.42,.42)*w
                y=desired if attempt==0 else u(-.359,.359)*d
                if clear(x0,y,scale*b+.11,scale*2.26):break
            else:continue
            sign=rng.choice([-1,1]);xs=[]
            for j in range(count):
                x=x0+sign*gap*j
                if not clear(x,y,scale*b+.11,scale*2.26):break
                roofplant(roofc,x,y,.093,scale,mode,180 if y>0 else 0)
                xs.append(x);reserve(x,y,b*scale+.31,scale*2.36)
            if not xs:continue
            ys=y-(1 if y>0 else -1)*1.59*scale
            if len(xs)==1:
                xx=xs[0]+(1 if xs[0]<0 else -1)*2.32
                if abs(xx)>w*.5-.58:xx=0
            else:xx=xs[-1]
            trunk(roofc,xs[0],xx,ys,.247,.48 if big else .259,.43 if big else .206,True,'alloy' if big else 'grayframe')
            for j,x in enumerate(xs):
                off=.352*scale
                if big:
                    roofc.box(x-.174,y,.361,x+.185,ys,.685,'pipe')
                else:
                    duct(roofc,[(x+off,y,.248),(x+off,ys,.311)],.047,'iron')
            reserve((xs[0]+xx)*.5,ys,abs(xx-xs[0])+.22,.65)
    if big:
        for _ in range(rng.randint(2,4)):
            scale=u(.63,.9)
            for trial in range(16):
                x=u(-.418,.418)*w;y=u(-.374,.371)*d
                if not clear(x,y,2.63*scale,2.86*scale):continue
                mode=rng.choice([4,6,0,1])
                roofplant(roofc,x,y,.09,scale,mode)
                reserve(x,y,2.88*scale,2.9*scale)
                break
    # 立管出口分簇，楼层和用途影响数量
    for _ in range(rng.randint(1,3)if w>23 else 1):
        x=rng.uniform(-.38,.38)*w; y=rng.choice([-1,1])*(d*.5-1.09)
        if not clear(x,y,.95,.683):continue
        for j in range(rng.randint(1,3)):
            v=y+.19*j;h=u(.46,.98)
            roofc.tube(x,v,.087,.227,.164,'plinth',7)
            roofc.tube(x,v,.227,h,.069,'pipe',7)
            roofc.tube(x,v,h,h+.067,.087,'metal',7)
            x+=.195
    if H>14 and w>27 and rng.random()<.51:
        x=rng.choice([-1,1])*(w*.5-1.76);y=(d*.5-1.13)
        if clear(x,y,.66,.68):
            roofc.block(x,y,.087,.6,.57,.29,'concrete')
            roofc.tube(x,y,.33,u(2.36,4.2),.047,'alloy',6)
            for dx in [-.83,.83]:roofc.rod((x,y,1.97),(x+dx,y-.49,.096),.011,'iron',4)


def aperture(s,x1,x2,bot,top,bt,tint,seed,teaching_end=False):
    """开窗、薄压条、实梃、窗扇与上悬扇。在玻璃外侧加连接条。"""
    d=bt.depth;n=max(1,bt.mull);w=x2-x1;ww=w/n;h=top-bot
    if h<.22 or ww<.095:
        s.panel(x1,x2,d,bot,top,tint);return
    group=s.mesh.key
    focus=bt.quality>=2 or group[:1] in 'WJL' or group in ('N02','R02','N01','T06','T04','S04')
    horizontal=(w>.86 and n>=2 and h>1.12)
    split=top-min(.58,.29*h)if horizontal else top
    jamb=bt.frame;dark='steel' if jamb not in ('steel','metal')else 'ink'
    rng=random.Random(seed)
    def vbar(x,z0,z1,b,y,m):
        s.box(x-.5*b,y,z0,x+.5*b,d+.009,z1,m,(0,1,3))
    def tbar(xa,xb,z,b,y,m):
        s.box(xa,y,z-b*.5,xb,d+.011,z+b*.5,m,(0,4,5))
    # 内外两层框。横梃、遮雨滴边均能在斜视近景投影。
    if focus:
        s.box(x1-.031,-.067,bot-.062,x2+.031,d+.021,bot+.016,bt.trim if bt.lips else 'coping',(0,4,5))
        s.panel(x1-.014,x2+.014,-.058,bot-.077,bot-.057,'metal')
        tbar(x1,x2,top-.031,.08,d-.097,jamb)
        tbar(x1,x2,bot+.049,.072,d-.089,jamb)
        for i in range(n+1):
            left=x1+i*ww
            vbar(left,bot,top,.089 if i==0 or i==n else .078,d-.137 if i not in(0,n) else d-.113,jamb)
            # 橡胶压条
            if i<n:s.panel(left+.038,left+.056,d-.026,bot+.07,top-.06,dark)
            if i>0:s.panel(left-.056,left-.038,d-.029,bot+.07,top-.06,dark)
        if horizontal:
            tbar(x1,x2,split,.077,d-.107,jamb)
            s.panel(x1,x2,d-.063,split-.058,split-.038,dark)
        if bt.tall:tbar(x1,x2,bot+min(.49,.24*h),.063,min(.05,d*.33),jamb)
    else:
        tbar(x1,x2,bot+.012,.065,d-.064,jamb)
        for i in range(n+1):vbar(x1+i*ww,bot,top,.076,d-.087,jamb)
        if horizontal:tbar(x1,x2,split,.069,d-.077,jamb)
        if bt.tall:tbar(x1,x2,bot+.426,.073,d-.123,jamb)
    curtain=rng.random()
    pair=rng.choice([0,n-1])
    tilt=focus and h>1.36 and .36<ww<1.54 and rng.random()<(.139 if group.startswith('W')else .088)
    transom=horizontal and focus and ww>=.54 and rng.random()<.106
    if teaching_end:
        # 西翼端面窄窗。门边高开扇较多，推开角度逐扇变化。不开启安全限位以外的大折角。
        tilt=focus and .43<ww<.863 and rng.random()<.296
        transom=not tilt and horizontal and rng.random()<.147
    tintlist=['glass','petrol','blue','aqua','gshade','greenGlass']
    vent=focus and group in ('W06','W07','W10','W11') and n>=3 and rng.random()<.131
    for i in range(n):
        a=x1+i*ww;b=a+ww
        shade=tint
        if tint not in ('lit','warmglass'):
            if rng.random()<.181:shade=rng.choice(tintlist)
            if curtain<.16 or (curtain<.299 and i==pair):shade='blind'
            if curtain>.919 and i==pair:shade='reflecting'
        v=vent and i==n-1
        low=bot+min(.694,h*.32) if v else bot
        if v:
            louvre(s,(a+b)*.5,d-.019,bot+.051,ww-.08,low-bot-.028,7,'grayframe',False)
            tbar(a,b,low,.066,d-.117,jamb)
        if (tilt or transom) and i==pair and not v:
            # 推开的窗扇有侧框、顶部合页和不透光的深色内沿
            topOpen=transom
            z0,z1=(split+.015,top-.009)if topOpen else (bot+.066 if not bt.tall else bot+.515,split-.015)
            ytop=d-.058;outer=ytop-(rng.uniform(.14,.288) if topOpen else rng.uniform(.371,.664))
            if teaching_end and not topOpen:
                outer=ytop-rng.uniform(.274,.638)
                s.box(a+.072,d+.018,z0+.019,b-.067,d+.057,z1-.026,'ink')
            else:s.panel(a,b,d+.013,bot,top,'night')
            if z0>bot+.186:s.panel(a,b,d-.003,bot,z0,'gshade' if topOpen else shade)
            if top-z1>.1:s.panel(a,b,d-.005,z1,top,shade)
            s.quad((a+.039,outer,z0),(b-.039,outer,z0),(b-.039,ytop,z1),(a+.039,ytop,z1),'aqua' if topOpen else 'glass')
            for xx in [a+.053,b-.053]:
                s.beam((xx,outer,z0),(xx,ytop,z1),.045,.045,jamb,False)
                if not topOpen:s.rod((xx,d-.026,z0+.04),(xx,.51*(d+outer),.5*(z0+z1)),.013,'alloy',4)
            s.box(a+.021,outer-.039,z0-.024,b-.022,outer+.031,z0+.028,jamb)
            if teaching_end:
                for xh in (a+.099,b-.103):
                    s.block(xh,ytop-.015,z1-.073,.082,.071,.095,'iron')
                s.block(.5*(a+b),outer+.019,z0+.026,.094,.074,.044,'steel')
        else:
            s.panel(a,b,d,low,top,shade)
        if (i==0 or i==n-1) and focus and horizontal:
            s.panel(a+.051,b-.051,d-.018,split+.036,split+.055,dark)
            if ww>.496 and h>1.72 and i==pair:
                xh=a+.087 if i!=0 else b-.086
                s.box(xh-.016,d-.102,bot+.86,xh+.016,d-.025,bot+1.017,'iron',(0,1,3,4))
