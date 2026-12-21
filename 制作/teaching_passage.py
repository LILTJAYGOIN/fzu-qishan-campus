"""公共教学楼室外楼梯、屋面与跨院连廊。T1 校照约束端墙窗数和上口栏杆。
P 虚线约束连廊端点。檐部排水、栏杆分格及机电检修细部为推定。
"""
from modules import *
from teaching_wings import CONFIG,RISE,Z,HEAD,local,plans,pipeway
def rail(s,x0,x1,y,z,h=1.083,step=1.521,material='steel',lite=False):
    if abs(x0-x1)<.17:return
    n=max(1,ceil(abs(x0-x1)/step))
    for x in np.linspace(x0,x1,n+1):
        s.block(x,y,z-.032,.044,.051,h+.035,material)
        s.block(x,y,z-.013,.093,.091,.069,'metal')
    for r in (.122,h-.209,h):
        s.beam((x0,y,z+r),(x1,y,z+r),.049,.049,material)
    count=max(1,round(abs(x1-x0)/(.541 if lite else .223)))
    for x in np.linspace(x0,x1,count+1)[1:-1]:
        s.block(x,y,z+.109,.021,.028,h-.305,material)
def flight(p,x0,x1,y,width,z,n):
    top=z+n*RISE/26
    m=p.at(x0,y,-90)
    L=x1-x0
    side=width/2
    for j in range(n):
        u=j*L/n;v=(j+1)*L/n;h=z+(j+1)*RISE/26
        m.box(-side,u,h-.199,side,v,h,'slate',cap='pavement')
        m.box(-side,u-.019,h-.033,side,u+.079,h+.007,'curb')
    for side in (-side,side):
        m.beam((side,0,z-.113),(side,L,top-.096),.238,.328,'ivory')
        for j in range(n+1):
            m.block(side,j*L/n,z+j*RISE/26-.019,.042,.044,1.081,'metal')
        for dh in (.263,.907,1.053):
            m.beam((side,0,z+dh),(side,L,top+dh),.055,.051,'steel')
    # 梯底斜板与踏面边梁连成一片。
    m.beam((0,0,z-.116),(0,L,top-.116),width-.068,.177,'pale')
def bays(k,level,x0,x1):
    if k=='T03':
        return [x0+.211,-12.487,-7.591,-1.112,4.186,10.078,x1-.237]
    n=max(2,round((x1-x0)/6.08))
    return list(np.linspace(x0+.26,x1-.26,n+1))
def court_platform(g,k,x0,x1,y0,y1,levels,opening=None,stairs=None):
    depth=y1-y0
    z0=.107
    band='ivory' if k in ('T01','T03')else 'stone'
    # 面向廊外的栏杆位置采用开口表。连通的两段不再隔着两道完整栏杆。
    g.footprint(rect(x0,y0,x1,y1),'进深外廊',levels,z0+levels*RISE,False)
    g.box(x0,y0-.16,-.16,x1,y1+.117,z0,'slate',cap='pavement')
    piers=bays(k,0,x0,x1)
    for i,x in enumerate(piers):
        if opening and opening[0]+.097<x<opening[1]-.117:continue
        g.block(x,y1-.266,-.126,.427,.419,RISE*levels+.31,band)
        g.block(x,y1-.266,.034,.471,.474,.479,'granite')
        g.block(x,y1-.266,.523,.462,.468,.072,'pale')
    for j in range(1,levels+1):
        z=z0+RISE*j
        A=rect(x0,y0-.29,x1,y1)
        if stairs and j<levels:
            A=A.difference(rect(stairs[0],y0+1.968,stairs[3],y1-.296))
        g.prism(A,z-.337,z,band,cap='paver' if j<levels else 'roof',bottom=True)
        g.box(x0,y1-.439,z-.682,x1,y1+.089,z-.089,band)
        g.box(x0,y1-.044,z-.127,x1,y1+.113,z+.074,'porcelain',cap='coping')
        g.box(x0,y1+.09,z-.282,x1,y1+.132,z-.249,'slate')
        for i,(a,b) in enumerate(zip(piers,piers[1:])):
            g.box(a-.166,y0-.137,z-.571,a+.244,y1,z-.203,band)
            if b-a>3.2 and not(stairs and a<stairs[2] and b>stairs[0]):
                g.block(.5*(a+b),y0+.934,z-.391,1.193,.184,.071,'alloy')
                g.block(.5*(a+b),y0+.934,z-.398,1.104,.132,.02,'light'if (i+j)%5==0 else 'winter')
        if j<levels:
            if k=='T02':
                # 西二外廊越出翼楼侧墙。悬挑端护栏按实际外伸长度回折。
                for x in (x0+.128,x1-.147):
                    side=g.at(x,y0+.051,90)
                    rail(side,.089,depth-.279,.0,z,1.116,1.365,'steel')
            if opening and j<=3:
                for a,b in [(x0+.105,opening[0]-.054),(opening[1]+.047,x1-.113)]:
                    rail(g,a,b,y1-.217,z,lite=True)
            else:rail(g,x0+.209,x1-.191,y1-.191,z,lite=True)
    if stairs:
        xA,xB,xC,xD=stairs
        y=.5*(y1+y0+1.628)
        for j in range(levels-1):
            z=.107+RISE*j
            d=depth-2.469
            flight(g,xA,xB,y,d,z,14)
            v=z+14*RISE/26
            g.box(xB-.013,y-.5*d-.079,v-.304,xC+.018,y+.5*d+.088,v,'ivory',cap='pavement')
            flight(g,xC,xD,y,d,v,12)
            for dy in (-.5*d,.5*d):
                rail(g,xB,xC,y+dy,v,1.054,1.335,'steel')
            for x in (xB+.16,xC-.16):
                g.block(x,y-.5*d,v-1.901,.177,.191,1.698,'pale')
            if j:rail(g,xA,xD,y0+1.819,z,lite=True)
        for x in (xB+.16,xC-.16):g.block(x,y-.5*d,.062,.193,.232,RISE*(levels-1)-.217,'ivory')
        rail(g,xA,xD,y0+1.816,.107+RISE*(levels-1),lite=True)
    g.box(x0,y1-.216,levels*RISE+.096,x1,y1+.068,levels*RISE+.435,band,cap='pale')
    if k=='T03':
        g.box(4.252,y1-.627,RISE*3+.014,9.681,y1+.087,RISE*4+.166,'buff')
        g.box(4.212,y1-.645,RISE*3+.018,9.791,y1+.261,RISE*3+.339,'pale')
        for i in range(3):
            t=g.at(5.166+1.853*i,y1+.099,180)
            glazed(t,-.628,.628,-.043,RISE*3+.939,RISE*4-.818,2,1,'sash',.091,.079,('gshade','glass','aqua','smoked'),1,.0)
    for x in (x0+.51,x1-.53):
        g.tube(x,y1-.679,.121,levels*RISE+.188,.083,'pipe',8)
def courtyard(g,k,bt):
    l,r,b,t,u,v=CONFIG[k][3:]
    if k=='T03':
        # P45348–45364，两段踏步和休息平台。
        court_platform(g,k,u[0]-.021,u[1]+.027,u[2]-.026,7.991,5,(.004,3.911),(-12.224,-7.786,-5.051,-1.519))
    if k=='T01':court_platform(g,k,u[0],u[1],u[2],9.027,5)
    if k=='T02':court_platform(g,k,-19.66,1.472,u[2],12.145,5)
    if k=='T05':
        court_platform(g.at(0.,0.,180),k,-v[1],-v[0],-v[2],8.177,4,(-3.257,.314))
    # 外廊上的教室入口位于墙内，不与踏步相碰。
    if k!='T05':
        for xx in {'T01':[-10.824,5.166,14.439],'T02':[-16.173,-5.958],'T03':[-13.716,12.477]}[k]:
            p=g.at(xx,u[2],180)
            for j in range(5):teachingdoor(p,.107+RISE*j,j)
    # 逐层分区门在连桥内侧。以门板和通高亮子组装。
    for sg in (-1,1):
        if sg>0 and k in ('T01','T02','T03'):mid,yy={ 'T01':(29.15,t),'T02':(26.85,t),'T03':(1.94,u[2])}[k]
        elif sg<0 and k in ('T02','T03','T05'):mid,yy={ 'T02':(26.83,b),'T03':(28.175,b),'T05':(1.627,v[2] if v else b)}[k]
        else:continue
        p=g.at(mid,yy,180 if sg>0 else 0)
        for j in range(5 if k!='T05'else 4):
            z=j*RISE+.093
            p.box(-1.603,-.486,z,1.603,.196,z+3.671,bt.body)
            glazed(p,-1.255,1.255,-.516,z+.023,z+2.851,4,1,'steel',.091,.053,('smoked','glass','petrol'),1,0.)
            p.box(-1.42,-.652,z+2.172,1.42,-.539,z+2.301,'sash')
            p.box(-1.364,-.682,z+2.864,1.364,-.496,z+2.978,'pale')
            p.block(-1.416,-.526,z+1.633,.251,.127,.187,'deepblue')
            for x in (-.121,.121):p.block(x,-.71,z+.891,.041,.048,.629,'sash')
        p.box(-1.829,-1.476,-.02,1.789,.093,.14,'plinth',cap='pavement')
    # 四座翼楼的外机进入走廊净宽会挡路。仅筛除相交的实例。
    blocked=union([LineString([a,b]).buffer(w/2+.27)for a,b,w,n in connectors()])
    for key,m in g.scene.mesh.items():
        if key.startswith('ExtAC')and m.inst:
            m.inst=[r for r in m.inst if not sh.contains_xy(blocked,float(r[0]),float(r[1]))]

def raincap(g,x0,x1,y,depth,z,weather):
    # 航拍中可见的长浅灰条。以轻钢雨盖推定，两侧折边略低于屋脊。
    c='rooflight' if weather==0 else 'coping' if weather==1 else 'ash'
    n=max(2,round((x1-x0)/.713))
    for i,x in enumerate(np.linspace(x0+.206,x1-.206,1+round((x1-x0)/3.61))):
        for sg in (-1,1):
            v=y+sg*depth*.389
            g.block(x,v,z-.1,.271,.317,.214,'pale')
            g.block(x,v,z+.101,.128,.134,.784,'grayframe')
            g.beam((x,v,z+.304),(x,y,z+.921),.071,.089,'sash')
        g.block(x,y,z+.801,.124,depth-.021,.143,'metal')
    for sg in (-1,1):
        v=y+sg*depth*.5
        g.block((x1+x0)*.5,v,z+.801,x1-x0,.084,.141,'grayframe')
        for i in range(n):
            a=x0+(x1-x0)*i/n;b=x0+(x1-x0)*(i+1)/n
            g.quad((a,y,z+1.153),(a,v,z+.931),(b,v,z+.931),(b,y,z+1.153),c if i%17 else 'silver')
            g.beam((a,y,z+1.163),(a,v,z+.941),.031,.046,'pale')
        g.block(.5*(x0+x1),v,z+.902,x1-x0,.098,.087,'sash')
    g.block((x1+x0)*.5,y,z+1.135,x1-x0+.016,.172,.071,'alloy')
def topcap(g,k,z,bt):
    """midA05 端楼梯间高墙、横向条板和背侧检修门。同一方位与五扇窄窗对齐。"""
    l,r,b,t=CONFIG[k][3:7]
    p=g.at(r,(b+t)*.5,90)
    top=Z+HEAD
    y=9.262 if k in ('T01','T03')else 8.834
    x=5.303
    for sg in (-1,1):
        p.block(sg*x,y/2-.772,z-.114,.307,y+1.836,top-z+.078,bt.body)
        p.block(sg*x,y/2-.812,top-.115,.358,y+1.827,.115,'stoneGrey',cap='coping')
        p.block(sg*(x-.164),.5*(y+.37),z+.331,.062,y-.2,top-z-.652,'slate')
        p.block(sg*(x-.227),.5*(y+.37),top-.729,.184,y-.109,.197,'pale')
        for u in np.arange(.693,y-.223,1.441):
            p.block(sg*x,u,top-.041,.369,.029,.048,'slate')
        for h in (top-.894,top-.276):
            p.block(sg*(x+.157),y*.5-.835,h,.081,y+1.851,.096,'ivory')
    p.box(-x-.128,y-.22,z-.18,x+.159,y+.17,top-.059,bt.body,cap='stoneGrey')
    p.box(-x-.281,y-.294,top-.104,x+.26,y+.214,top+.008,'pale',cap='coping')
    # 浅色透光面。中缝并不位于几何正中。
    mid=x*(-.078 if k=='T01'else .066)
    ns={'T01':7,'T02':6,'T03':8,'T05':7}[k]
    for j in range(ns):
        ya=.281+(y-.455)*j/ns;yb=ya+(y-.455)/ns
        for sg in (-1,1):
            ze=top-.794;zr=top-.42
            xe=sg*(x-.197)
            p.quad((xe,ya,ze),(xe,yb,ze),(mid,yb,zr),(mid,ya,zr),'rooflight' if j%4!=2 else 'silver')
            p.beam((xe,ya,ze+.021),(mid,ya,zr+.021),.094,.104,'whiteframe')
            for d in (.25,.5,.75):
                xx=xe+(mid-xe)*d;zz=ze+(zr-ze)*d
                p.block(xx,(ya+yb)/2,zz+.011,.041,yb-ya,.026,'coping')
    p.block(mid,.5*y,top-.457,.188,y-.041,.107,'ivory')
    p.block(.0,.372,top-.796,x*2-.23,.366,.162,'pale')
    d=p.at(2.167,y+.197,180)
    d.box(-.771,-.151,z, .762,.036,z+2.372,'stone')
    d.box(-.681,-.188,z+.072,.673,-.106,z+2.281,'steel')
    d.box(-.579,-.212,z+.146,.557,-.18,z+2.211,'grayframe')
    louvre(d,0.,-.234,z+.377,.863,.469,6,'metal')
    d.block(.41,-.259,z+1.129,.062,.081,.279,'chrome')
    for yy in [-.431,-.198]:d.box(-1.03,yy,z+2.504,1.043,yy+.352,z+2.621,'pale',cap='slate')
    d.box(-.824,-.559,z-.053,.821,.16,z+.131,'plinth',cap='stoneGrey')
    for xx in (-2.213,-1.84,-1.469,-1.094):
        s=p.at(xx,y+.211,180)
        louvre(s,0,-.006,z+1.352,.354,1.065,10,'filter')
    # 仅短边配小型外机，避开上人通道。
    for i in range(1 if k in ('T01','T03')else 2):
        s=p.at(x+.198,1.506+i*1.742,-90)
        for dy in (-.448,.448):s.block(dy,-.341,z+.144,.079,.703,.096,'iron')
        s.block(.0,-.382,z+.196,1.113,.496,.813,'coping')
        s.block(.0,-.375,z+.991,1.159,.537,.096,'alloy')
        louvre(s,-.186,-.648,z+.314,.629,.559,9,'filter')
        s.block(.402,-.659,z+.871,.173,.022,.059,'skyroof')
    # 实景屋面有一道纵向走向，与侧边长条天窗平行。
    y0=-2.203 if k in ('T01','T03')else -2.025 if k=='T02'else -1.612
    for u in np.arange(l+1.189,r-y-1.328,1.237):
        g.box(u,y0-.095,z-.034,u+1.224,y0+.092,z+.081,'pavement',cap='coping')
    g.mesh.meta['stair_head']={'height':round(top,4),'depth':y+1.928,'panels':ns,'source':'midA05，构造推测'}

def equipment(g,k,bt):
    from building_detail import trunk,access_unit
    rng=random.Random(stable((k,'天面')))
    l,r,b,t,u,v=CONFIG[k][3:];z=Z+.068
    # 按各楼可见屋面留有明显空区。一侧偏移的两组短管和吊顶检修盖不复制整排设备。
    xc,yc,length,yy,shade,hatch,top={
      'T01':(-19.31,-4.87,26.305,2.551,1,(27.12,3.441),0),
      'T02':(-29.37,4.57,21.764,6.394,2,(-27.484,-4.331),1),
      'T03':(-23.61,3.664,32.384,5.38,0,(21.57,-6.453),2),
      'T05':(21.381,4.947,23.412,5.796,1,(-28.487,5.312),3)}[k]
    topcap(g,k,z,bt)
    xc2,cy,width={'T01':(1.692,6.827,3.141),'T02':(-12.951,5.396,4.858),'T03':(1.02,5.486,4.15),'T05':(-3.263,4.989,2.164)}[k]
    raincap(g,xc2-length*.5,xc2+length*.5,cy,width,z,shade)
    if k=='T02':
        # 航片中浅色积水上有窄长的检修小架，沿三道短托座跨过洼地。
        for i in range(3):
            g.box(3.365,-.837+i*2.402,z-.079,4.092,-.51+i*2.402,z+.19,'plinth',cap='pale')
        for x in (3.396,3.964):
            g.box(x-.072,-.962,z+.161,x+.071,4.392,z+.304,'steel',cap='alloy')
        for y in np.arange(-.938,4.433,.298):
            g.box(3.296,y,z+.267,4.063,y+.072,z+.341,'alloy')
        g.box(3.306,2.791,z+.314,4.109,4.239,z+.554,'stoneGrey',cap='coping')
        for y in (.365,.671):
            g.rod((4.055,y,z+.182),(5.058,y,z+.182),.048,'pipe')
            g.rod((5.058,y,z+.182),(5.058,y,z-.098),.048,'pipe')
    # 天面盖板，接屋面楼梯。东一的低设备房留有单侧检修梯。
    if k=='T05':access_unit(g,xc+3.272,yc,z-.039,4.16,3.22,2.586,bt.body,'ivory',rng)
    else:
        g.block(xc,yc,z-.05,4.361,3.112,.584,'plinth',cap='roofdark')
        g.block(xc,yc,z+.519,4.597,3.324,.198,'ivory',cap='stoneGrey')
        for j in range(2):
            p=g.at(xc-1.319+2.13*j,yc,.56)
            louvre(p,0,-1.584,z+.099,1.43,.309,3,'filter')
        g.block(xc-.406,yc+.11,z+.716,1.43,1.888,.168,'slate',cap='alloy')
        for x in (xc-.97,xc-.051):g.block(x,yc+.11,z+.876,.06,2.057,.055,'grayframe')
    # 设备从屋面升起的接管、软接和通道。
    s=g.at(*hatch,0 if top%2==0 else 180)
    for i in range((2,1,2,3)[top]):
        x=(i-.312)*1.413;y=(-1)**i*.163
        roofplant(s,x,y,z-.033,.764 if k!='T05' else .851,1 if i==1 else 0,0)
        duct(s,[(x,y-.12,z+.394),(x,-.702,z+.365),(x,-1.177,z+.225)],.063,'metal',8)
    trunk(s,-.972,(.04,1.01,1.21,2.817)[top],-1.215,z+.133,.224,.218,True,'grayframe')
    for i in range((5,2,4,1)[top]):
        x=xc+(i-2.166)*.691;y=yc+(1 if yc<0 else -1)*2.148
        g.tube(x,y,z-.083,z+.247,.156,'slate',9)
        g.tube(x,y,z+.238,z+.689,.086,'pipe',9)
        g.tube(x,y,z+.658,z+.846,.207,'grayframe',12,.072)
    # 从屋面找坡低点沿边铺设金属检修板。
    for i in range(8+(top%2)*4):
        x=xc+(1 if xc<0 else -1)*(2.8+.569*i)
        if not plans(k).contains(Point(x,yc).buffer(.82)):continue
        g.block(x,yc,z-.029,.535,.823,.074,'pavement' if (i+top)%7 else 'slate')
    g.mesh.meta['roof_note']='侧光带与梯厅浅色横板据 midA05 推定。检修口、排水和设备位置未测。'
def connectors():
    from midcourt import F
    # P77243–77279, 46940–46953, 47303–47316, 47341–47370, 46838–46908, 47121–47169
    # 楼板延入墙面。最后两段隐在中楼两侧的梯厅内。
    return [(local('T01').p(29.164,8.514),local('T02').p(26.845,-8.562),3.711,3),
            (local('T02').p(26.856,8.762),local('T03').p(28.177,-9.575),3.729,3),
            (local('T03').p(1.917,7.835),F.p(13.896,-18.811),3.764,2),
            (F.p(13.751,22.911),local('T05').p(1.627,-7.864),3.632,2)]
def overpass(g):
    for no,(a,b,w,levels)in enumerate(connectors()):
        s=g.at(*a,direction(a,b));L=dist(a,b)
        width=w*.5
        s.footprint(rect(0,-width,L,width),'教学连廊',levels,RISE*(levels+1)+.261,ground=False)
        n=4 if no<2 else 5
        xs=np.linspace(0,L,n+1);xs0=xs[1:-1]
        over=RISE*(levels+1)+.099
        s.box(0,-width-.336,-.183,L,width+.33,.096,'slate',cap='plaza')
        for x in np.arange(.581,L-.283,1.605):s.flat(x,-width-.258,x+.018,width+.277,.103,'stoneGrey')
        for side in (-1,1):
            y=(width-.171)*side
            for i,x in enumerate(xs0):
                s.block(x,y,-.083,.428,.394,over+.238,'ivory')
                s.block(x,y,.077,.506,.465,.386,'granite')
                s.block(x,y,.409,.533,.492,.094,'pale')
                if (i+no+int(side>0))%3==0:
                    s.tube(x+.337,y,.225,over+.233,.069,'sash',9)
                    for z in np.arange(.452,over,1.81):s.block(x+.265,y,z,.294,.175,.074,'metal')
                    s.rod((x+.339,y,.229),(x+.476,y+.197*side,.136),.069,'pipe',7)
                    s.block(x+.423,y+.141*side,.103,.351,.37,.045,'iron')
            s.block(L/2,y,.074,L,.382,.106,'pale')
            for j in range(levels+1):
                z=RISE*(j+1)+.099
                # 护栏、挑唇和白梁均与板面相接。最上层也有通行护栏。
                if j==levels:
                    rail(s,.071,L-.071,y,z,1.067,1.57,'steel',False)
                else:
                    for idx,(left,right)in enumerate(zip(xs,xs[1:])):
                        rail(s,left+.128,right-.128,y,z,1.067,1.57,'steel',False)
                s.box(0,y-.219,z-(1.331 if j==levels else 1.069),L,y+.219,z-.132,'porcelain')
                for dz in (-.781,-.632):
                    s.block(L*.5,y+side*.192,z+dz,L,.067,.034,'stoneGrey')
                s.block(L*.5,y+side*.192,z-.258,L,.079,.483 if j==levels else .397,'whiteframe',cap='sash')
        for j in range(levels+1):
            z=RISE*(j+1)+.099
            s.box(0,-width+.271,z-.248,L,width-.271,z,'ivory',cap='slate' if j<levels else 'roofdark')
            # 暗色步道和真实横缝，斜视不会合成整块白墙。
            s.flat(0,-width+.488,L,width-.488,z+.012,'paver' if j<levels else 'roof')
            for x in np.arange(.422,L-.248,1.362):s.flat(x,-width+.408,x+.022,width-.408,z+.014,'slate')
            for x in xs0:s.block(x,0,z-.738,.39,w-.32,.558,'pale')
            if j<levels:
                for idx,(left,right)in enumerate(zip(xs,xs[1:])):
                    s.block((left+right)*.5,0,z-.318,1.381,.273,.087,'sash')
                    s.block((left+right)*.5,0,z-.331,1.261,.201,.017,'light'if idx==no%3 else 'silver')
        g.mesh.meta.setdefault('links',[]).append(dict(sites=[a,b],length=round(L,4),width=w,tiers=levels,top=over))
    # 西三北侧沿用一条通往附房的低廊，保留空中视线。
    A=local('T01').p(-2.087,8.989);B=local('T02').p(-6.881,-33.601)
    pergola(g,A,B,3.41,3.128,4.47)
def doors():
    for k,row in CONFIG.items():
        l,r,b,t,u,v=row[3:]
        f=local(k)
        outside={'T01':-1.389,'T02':.114,'T03':-2.793,'T05':.876}[k]
        yield k,[f.at(r,(b+t)*.5,90),f.at(l-(1.911 if k=='T05'else 0.),outside,-90)],{'T01':(15.94,22.297),'T02':(20.72,20.81),'T03':(21.46,21.121),'T05':(21.39,25.041)}[k]
def approaches():
    for k,frames,lengths in doors():
        for i,(f,d)in enumerate(zip(frames,lengths)):
            yield k+('内' if i==0 else '外'),f,d
def aisle(name,d):
    # 内侧大道现状树池间距不相同。西一和东一外侧的人行带向两侧让出树池。
    if name not in ('T03外','T05外'):return [(.0,-d),(.0,-4.061)]
    shift,narrow=(2.962,10.841)if name=='T03外'else(-1.381,6.477)
    return [(shift*(1-3*t*t+2*t**3),-d+narrow*t)for t in np.linspace(0,1,15)]+[(.0,-4.061)]
def paths():
    for name,f,d in approaches():
        v=aisle(name,d)
        w=1.86 if name not in ('T03外','T05外') else 1.582
        p=LineString(v).buffer(w,cap_style='flat',join_style='mitre')
        yield name,f,p,w,v
def clear():
    areas=[f.poly(p.buffer(.082,quad_segs=3).union(rect(-4.211,-4.147,4.211,.341)))for name,f,p,w,v in paths()]
    for a,b,w,_ in connectors():areas.append(LineString([a,b]).buffer(w/2+.356,cap_style='flat'))
    for k in CONFIG:
        f=local(k)
        areas.append(f.poly(plans(k).buffer(.194,quad_segs=2)))
    return union(areas)
def paving(g):
    for k,f,poly,w,pts in paths():
        s=g.at(f.x,f.y,f.a)
        s.prism(poly,-.156,.043,'slate',cap='paver')
        s.box(-4.116,-4.122,-.053,4.116,-1.547,.045,'pale',cap='pavement')
        line=LineString(pts)
        for sign in (-1,1):
            q=line.offset_curve((w-.072)*sign,join_style='mitre')
            s.prism(q.buffer(.069,cap_style='flat',join_style='mitre'),.026,.094,'curb')
        for y in np.arange(.621,line.length-.174,1.857):
            a=line.interpolate(y-.151);b=line.interpolate(y+.151)
            r=line.interpolate(y)
            t=s.at(r.x,r.y,direction(a.coords[0],b.coords[0]))
            t.flat(-.015,.133-w,.015,w-.133,.047,'slate')

def teachingdoor(p,z,level,public=False):
    # 走廊末端的双扇防火门连通室内过道。天然窗光从扇顶的亮子透出。
    from vestibule import cut
    w=1.741 if public else 1.319
    cut(p,(-w,-.484,z+.031,w,.512,z+3.086))
    p.box(-w,-.28,z,w,.429,z+.064,'plinth',cap='slate')
    p.box(-w,-.038,z+2.813,w,.526,z+(3.018 if public else 3.102),'ivory')
    if public:
        # 桥头退入墙内。侧缝由回墙封住。
        p.box(-w-.103,-.31,z,w+.095,.085,z+3.019,'beige')
        p.box(-w,-.463,z+.016,w,-.314,z+.077,'slate')
    for sg in (-1.,1.):
        p.block(sg*(w*.5+.553),-.088,z+.061,w-1.063,.764,2.951,'stone')
        p.block(sg*1.011,-.401,z+.043,.098,.164,2.703,'steel')
        p.block(sg*.492,-.372,z+.119,.976,.091,2.172,'grayframe'if public else 'metal')
        p.panel(min(sg*.085,sg*.909),max(sg*.085,sg*.909),-.426,z+.414,z+2.177,'gshade' if (sg+level)%3 else 'petrol')
        p.block(sg*.199,-.491,z+.897,.041,.074,.592,'chrome')
        for zz in (.928,1.392):p.block(sg*.199,-.455,z+zz,.039,.116,.03,'sash')
    p.block(0,-.396,z+2.292,2.109,.183,.098,'steel')
    glazed(p,-1.026,1.023,-.39,z+2.358,z+2.726,3,1,'metal',.074,.047,('smoked','teal','glass'),1,0.)
    p.block(0,-.397,z+2.824,2.299,.293,.218,'ivory')
    p.block(.0,-.556,z+2.833,.432,.051,.121,'green')
    p.block(-1.201,-.486,z+1.592,.237,.053,.141,'deepblue')
    p.block(-1.206,-.517,z+1.646,.158,.011,.016,'whiteframe')
    p.block(1.111,-.482,z+1.272,.092,.032,.143,'black')
    p.block(1.111,-.507,z+1.365,.064,.017,.013,'green')
def transitions(g):
    # 单层架空大厅两翼末端没有同高度的教学层。开口接二、三楼，顶段接侧翼退台。
    for sig,x,y,a in [(-1,13.876,-19.311,3.428),(1,13.746,23.414,176.489)]:
        q=g.at(x,y,a)
        for j in (1,2):teachingdoor(q,j*RISE+.099,j,True)
        # 中楼屋面标高独立。露台口通过八级实踏步接既有屋顶。
        from vestibule import cut
        from midcourt import STAGE
        top=RISE*3+.111
        base=STAGE-.394+.011
        n=8;step=.337;first=.331;end=first+n*step
        cut(q,(-1.418,-.311,12.538,1.424,.674,top+.445))
        q.box(-1.512,-.558,12.186,1.532,first+.019,top,'pale',cap='paver')
        for j in range(n):
            z=top-(top-base)*(j+1)/n
            q.box(-1.477,first+j*step,base-.049,1.526,first+(j+1)*step+.011,z,'pavement',cap='paver')
            q.box(-1.487,first+j*step-.026,z-.047,1.521,first+j*step+.018,z+.006,'curb')
        for i in [-1,1]:
            handrail(q,[(1.454*i,-.533,top+.014),(1.455*i,.244,top+.014),(1.455*i,end-.164,base+.011),(1.455*i,end+.324,base+.011)],1.057,.782,'steel')
            rr=q.at(1.478*i,end+.288,90.)
            rail(rr,.0,1.579,.0,base,1.076,lite=True)
def walkway_cast(routes,moving,t0):
    # 校园的小组分散在三个标高。位置按连廊实际净长，进入三组航拍时处于行走段。
    for j,level,walker,spot,speed,dy,turn,seed in [
        (0,1,1,10.74,1.119,.16,1,.228),(1,3,5,15.79,1.252,-.33,0,.611),
        (1,2,4,4.55,1.19,.362,1,.823),(2,2,6,8.21,1.213,-.516,1,.071),
        (2,2,2,10.26,1.212,.493,1,.783),(3,1,3,8.92,1.129,.164,0,.529)]:
        a,b,w,levels=connectors()[j]
        f=Frame(*a,direction(a,b));d=dist(a,b)
        n='院内步行·教廊'+str(j+1)+'层'+str(level)+'位'+str(walker)
        row=[[float(q)for q in f.p(x,dy,level*RISE+.112)]for x in (1.161,d-1.191)]
        routes[n]=[row[::-1] if turn else row,False]
        moving.append(('Walk'+str(walker),[n,speed,spot-t0*speed,.0],.972+seed*.071,seed))


def arrivals(routes,moving,when):
    from midcourt import F,Z as zM
    def walk(label,frame,coords,person,speed,station,at,scale,seed):
        k='院内步行·'+label
        v=[[float(t)for t in frame.p(*p)]for p in coords]
        routes[k]=[v,False]
        moving.append(('Walk'+str(person),[k,speed,station-speed*at,0.],scale,seed))
    h=zM+.008
    # 西阶上方一人归课，两人往东廊走，各走自己的标高。
    walk('中楼回廊',F,[(-26.849,4.138,h),(-18.435,4.076,h),(-8.963,3.313,h),(-1.15,2.75,h),(8.222,2.613,h),(25.831,2.679,h)],4,1.238,4.78,when,.966,.744)
    walk('中楼去东阶',F,[(-26.65,-3.171,h),(-21.761,-2.912,h),(-15.719,-2.331,h),(-8.83,-2.267,h),(.417,-2.743,h),(12.51,-3.228,h),(26.271,-3.669,h)],1,1.116,2.278,when,1.019,.488)
    walk('中楼进西口',F,[(11.784,.851,h),(3.378,1.071,h),(-9.594,1.256,h),(-22.429,.957,h),(-26.691,.124,h)],5,1.271,33.59,when+.18,.968,.894)
    # 西一桥口，转角沿着外楼梯内侧短廊。西二正门留出两车之间的步道。
    a,b,_,_=connectors()[2]
    f=Frame(*a,direction(a,b))
    walk('西一转角',f,[(1.131,.042,RISE+.112),(5.41,.236,RISE+.112),(13.23,.213,RISE+.112),(dist(a,b)-1.427,.169,RISE+.112)],4,1.146,3.338,29.1,1.012,.127)
    g=local('T02')
    walk('西二进楼',g,[(55.218,.23,.046),(51.393,.387,.046),(45.71,.824,.047),(41.914,1.313,.047),(41.014,1.244,.047)],3,1.122,9.417,29.1,.982,.614)
    # 泉港南楼穿廊。人从亮庭院一端来，沿入口另一侧通过，远离门扇。
    q=base(490,358).at(-102.51,29.87,24.95)
    walk('泉港过厅',q,[(-.13,6.459,.178),(-.561,4.476,.178),(-1.661,1.427,.178),(-2.597,-2.312,.178),(-2.835,-6.32,.178)],6,1.16,4.677,29.1,.982,.648)
def parked(sc):
    # 西二门两侧，保留划线车位，把三辆同型号的车错开方向、车把和停靠深度。
    f=local('T02')
    swap=[]
    for key,m in sc.mesh.items():
        if not key.startswith('Bike') or not m.inst:continue
        for i,v in enumerate(m.inst):
            x,y=f.local(*v[:2])
            if abs(x-44.461)>.435 or abs(y)>14.018:continue
            if abs(y+6.71)<.196:
                swap.append((key,i,'Bike6',(*f.p(x+.16,y-.037),v[2],f.a-11.1,*v[4:])))
            elif abs(y+5.71)<.196:
                m.inst[i]=(*f.p(x-.157,y-.013),v[2],f.a+5.795,*v[4:])
            elif abs(y+11.67)<.196 or abs(y-11.36)<.211:
                m.inst[i]=(*f.p(x+.147,y),v[2],f.a+176.368,*v[4:])
    for old,i,new,v in sorted(swap,reverse=True):
        sc.mesh[old].inst.pop(i)
        sc.mesh[new].inst.append(v)

