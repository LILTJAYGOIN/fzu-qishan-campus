"""晋江楼。带状中庭幕墙、外挑报告厅与花园。细部依 hg04 和 hz01 比例推定。"""
from modules import *
from building_detail import louvre
def jbay(s,w,z,h,n,omit=(),wide=False,facade=0,plate=False):
    if n<1:return
    # hz01 顶亮、窄边扇、两边错位。榫缝、收边位置与窗洞相锁。
    seed=stable((s.mesh.key,round(s.x,2),round(s.y,2),round(z,2)))
    rng=random.Random(seed)
    pg=max(1,round(n/2))
    pitch=(w-.34)/pg
    sill=.258*h; head=.761*h
    if facade:sill=.265*h;head=.742*h
    if plate:
        # HZ04 两层窗的上、下口。以墙体底面和女儿墙顶端反推。
        sill,head=(12.802-z,14.842-z) if z<13. else (16.819-z,19.04-z)
    s.box(0,0,z,w,.54,z+sill,'new',(0,1,3,4))
    s.box(0,0,z+head,w,.54,z+h,'new',(0,1,3,5))
    pos=0
    for i in range(pg):
        x=.17+pitch*(i+.5)
        flip=-1 if (i+facade)%2 else 1
        if i in omit:continue
        aw=min(1.47,pitch*.326)
        br=min(.513,pitch*.112)
        gap=min(.469,.102*pitch)
        l=x-(aw+br+gap)*.5
        if facade==4:aw=br=.61;gap=pitch*.354;l=x-(aw+br+gap)*.5
        b0=aw if flip>0 else br
        b1=br if flip>0 else aw
        # 同一开间的大小两扇共用房间和遮阳帘。以楼层、开间散列，保持其他窗扇与上版相同。
        rr=random.Random(seed+36181*i+17)
        room=rr.random()
        lined=z>21.62 and room<.32
        mat=rr.choice(['silvergrey','linen','winter','ash','top','ivory','grayframe'])
        drop=rr.uniform(.12,.963)
        for ww,off in [(b0,0),(b1,b0+gap)]:
            xa=l+off;xb=xa+ww
            s.box(pos,0,z+sill,xa,.61,z+head,'new',(0,1,3))
            ft=z+sill;tt=z+head
            t=tt-(tt-ft)*.327
            depth=.173 if not facade else .228
            tone=rng.choice(('smoked','blue','aqua','navy','glass','gshade','glass','petrol','blind','smoked','blue','teal','reflecting','lightGlass' if z<21 else 'night'))
            if rng.random()<.016:tone='warmglass'
            # 顶亮、固定扇、外推扇分别落框，推开后不再有一块玻璃封在原位。
            transom=rng.choice(['reflecting','glass','aqua','petrol','blue','teal']) if rng.random()<.61 else tone
            if lined:
                # 塔楼核心筒进深约 3 m。加回浅色侧壁和窗下阳角，避免隔着窗看到相邻立面。
                s.panel(xa,xb,1.111,ft,tt,rr.choice(['iron','slate','dark','steel']))
                for edge in (xa,xb):
                    s.box(edge-.022,.582,ft,edge+.022,1.139,tt,'silvergrey',(0,1,3))
                for level in (ft-.019,tt):s.flat(xa,.466,xb,1.121,level,'ash')
                if room>.195:
                    # 整体卷帘，成对但收放量有小幅偏差。
                    y=.561
                    low=tt-(tt-ft)*min(.978,drop+rr.uniform(-.079,.036))
                    s.block(.5*(xa+xb),y,tt-.061,ww-.023,.081,.064,'alloy')
                    s.panel(xa+.019,xb-.019,y,low,tt-.024,mat)
                    s.block(.5*(xa+xb),y,low,ww-.029,.031,.02,'grayframe')
                    s.tube(xb-.056,y+.019,low-.017,tt-.041,.006,'silvergrey',4)
                else:
                    # 垂直帘叶用连续折面，减少 8 m 外和像素同宽的细缝。
                    width=ww*(.327+drop*.62)
                    side=1 if flip>0 else -1
                    start=xa+.019 if side==1 else xb-.019
                    n=max(2,round(width/.077))
                    for k in range(n):
                        x=start+width*k*side/n
                        x1=x+width*side/n
                        s.quad((x,.568,ft+.11),(x1,.603,ft+.098),(x1,.604,tt-.043),(x,.562,tt-.043),mat)
                tone=transom='balustrade'
            s.panel(xa,xb,depth-.008,t,tt,transom)
            s.box(xa-.012,-.018,tt-.018,xb+.012,.096,tt+.018,'silver',(0,5))
            s.box(xa-.033,-.071,ft-.075,xb+.046,depth,ft-.017,'silver',(0,1,3,5))
            s.box(xa-.027,-.025,ft-.122,xb+.036,-.009,ft-.078,'cloud',(0,))
            for f in [xa,xb]:
                s.box(f-.026,depth-.078,ft,f+.026,depth+.021,tt,'steel',(0,1,3))
            for p in [ft+.024,t,tt-.029]:
                s.box(xa,depth-.082,p-.028,xb,depth+.019,p+.028,'dark',(0,4,5))
            if ww==aw:
                q=xa+(.66 if flip>0 else .34)*ww
                s.box(q-.027,depth-.066,ft,q+.027,depth+.009,t,'steel',(0,1,3))
                a,b=(q,xb)if flip>0 else(xa,q)
                left,right=(xa,q)if flip>0 else(q,xb)
                s.panel(left,right,depth,ft,t,tone)
                if rng.random()<(.133 if z>21 else .204):
                    o=rng.uniform(-.364,-.04)
                    # 室内窗台和遮光帘后退到墙后，保留开启器的真实空隙。
                    s.panel(a-.04,b+.04,.493,ft-.018,t+.011,'charcoal')
                    s.box(a,.011,ft,b,.512,ft+.05,'concrete')
                    for e,d in [(a,1.),(b,-1.)]:
                        s.box(e-d*.021,.074,ft,e+d*.009,.508,t,'metal')
                        # 支撑杆外端与扇框上距底边 339 mm 处相交
                        c=o+(.097-o)*.339/(t-ft-.122)
                        s.beam((e,.16,ft+.24),(e,c,ft+.413),.019,.024,'alloy',False)
                    s.quad((a,o,ft+.074),(b,o,ft+.074),(b,.097,t-.048),(a,.097,t-.048),rng.choice(['navy','smoked','teal','blue']))
                    for e in (a,b):s.beam((e,o,ft+.074),(e,.097,t-.048),.039,.041,'metal',False)
                    s.block((a+b)/2,o,ft+.057,b-a,.053,.055,'steel')
                    s.block((a+b)/2,.084,t-.062,b-a,.046,.057,'topframe')
                else:
                    s.panel(a,b,depth-.024,ft,t,tone)
                    s.panel(a+.013,b-.013,depth-.088,ft+.061,ft+.087,'metal')
            else:s.panel(xa,xb,depth-.021,ft,t,tone)
            for e in [xa-.006,xb-.012]:
                s.box(e,-.006,ft-.009,e+.018,depth-.056,tt,'alloy',(0,1,3))
            s.block((xa+xb)*.5,-.069,ft-.079,xb-xa+.093,.027,.035,'slate')
            s.box(xa-.02,-.013,ft-.05,xb+.02,depth,ft+.015,'porcelain',(0,4))
            pos=xb
    s.box(pos,0,z+sill,w,.61,z+head,'new',(0,1,3))
    s.panel(.0,w,-.002,z+.008,z+.025,'cloud')
def waist(s,l,h,H,depth,corner=True):
    # 阴角玻璃后退，板面可读出楼板底面、柱距与检修防护栏
    s.box(0,.0,h-.103,l,depth+.22,h+.043,'porcelain',cap='slate')
    s.box(0,.023,H-.14,l,depth+.56,H+.054,'porcelain')
    s.box(.01,.173,H-.211,l,depth+.06,H-.135,'steel')
    glazed(s,depth-.12,l-depth+.12,depth,h+.04,H-.128,round((l-2*depth)/1.375),1,'steel',.138,.079,('night','navy','teal','petrol','smoked','gshade'),1,.002)
    for x in np.linspace(depth+.217,l-depth-.217,8):
        s.block(x,depth-.378,h+.04,.167,.247,H-h-.115,'steel')
    for dz in [.23,1.04]:
        s.box(.147,.185,h+dz,l-.12,.24,h+dz+.053,'metal')
    for x in np.arange(.28,l-.05,1.45):s.block(x,.209,h,.044,.046,1.084,'metal')
def planters(b,seed,x0,y0,x1,y1,z,h=.435,tall=True,density=.812,mat='plinth'):
    rng=random.Random(seed)
    u=rng.uniform
    w=x1-x0;d=y1-y0
    b.box(x0,y0,z,x1,y1,z+h,mat,cap='mulch')
    b.box(x0-.027,y0-.027,z+h-.085,x1+.027,y1+.027,z+h+.026,'coping',cap='mulch')
    if 'Bush' not in b.scene.mesh:return
    along=w>d
    l=max(w,d)
    def pt(t,s):return (x0+t,y0+d*.5+s)if along else (x0+w*.5+s,y0+t)
    for j in range(max(1,int(l/.752*density))):
        q=max(.33,min(.771,min(w,d)*.53))
        a,v=pt(.38+(l-.76)*rng.random(),u(-.18,.18))
        b.instance('Bush' if rng.random()<.803 else 'Garden',a,v,z+h+.027,u(0,360),(q*u(.86,1.24),q*u(.86,1.24),u(.44,.877)),u(0,22))
    if tall:
        n=max(1,int(l/4.21))
        for i in range(n):
            a,v=pt(l*(i+.5)/n+u(-.26,.26),u(-.153,.153))
            f=rng.choice(['casia3','broad2','mango4','camphor3','yellow0'])
            sz=u(.26,.378)
            ang=u(0,360);t=u(0,3)
            for k in [f,f+'_end']:
                if k in b.scene.mesh:b.instance(k,a,v,z+h+.027,ang,(sz,sz*.96,sz*1.03),t)
def guard(s,a,b,z,glass=False):
    h=.939;w=dist(a,b);g=s.at(*a,direction(a,b),z)
    n=ceil(w/1.874)
    for i in range(n+1):
        x=i*w/n
        g.box(x-.027,-.033,0,x+.027,.033,h,'metal')
    for zz in [.155,.42,.68,.93]:
        g.box(0,-.029,zz,w,.029,zz+.046,'steel' if zz<.9 else 'silvergrey',(0,2,4,5))
def deck(b,k,x1,y1,x2,y2):
    z=20.927; h=21.094
    w=x2-x1;d=y2-y1; rng=random.Random(2001+ord(k))
    if k=='南':
        b.box(x1+.28,y1+.32,z,x2-.27,y2-.31,z+.044,'terrace')
        b.flat(x1+.45,y1+7.16,x2-.32,y1+9.31,z+.069,'tile')
        # hg04 两侧的种植槽、平台铺地、露台乔木
        for i,(x0,yy,xm,ym,tree) in enumerate([
            (x1+.58,y1+.69,x1+11.85,y1+2.39,True),(x1+12.22,y1+.67,x1+33.02,y1+2.13,True),
            (x1+34,y1+.66,x2-1.34,y1+2.03,False),(x1+.66,y1+2.2,x1+2.19,y2-.7,True),
            (x1+1.99,y2-2.2,x1+12.57,y2-.53,False),(x1+13.81,y2-2.19,x1+30.27,y2-.63,True),
            (x1+34.33,y2-2.2,x2-4.36,y2-.68,True),(6.16,-53.7,9.63,-50.91,True),
            (14.,-45.6,17.74,-42.86,True),(24.94,-54.8,29.86,-52.23,True)]):
            planters(b,50+i,x0,yy,xm,ym,z+.044,.498 if tree else .33,tree,.963,'plinth')
        for i in range(7):
            x=x1+5.2+6.*i;y=y1+(4.72 if i%2 else 13.03)
            if i in (2,4):continue
            for u in [-.88,.88]:b.block(x+u,y,z+.041,.132,.429,.389,'iron')
            for u in [-.191,-.067,.067,.191]:b.block(x,y+u,z+.426,2.022,.107,.083,'deck')
        for xx in [-11.96,39.51]:
            b.block(xx+1.26,-42.66,z+.05,2.88,3.41,1.31,'new',cap='rooflight')
            louvre(b,xx+1.26,-44.39,z+.283,1.93,.779,8,'metal')
    elif k=='西':
        b.box(x1+.31,y1+.31,z,x2-.31,y2-.31,z+.044,'tile')
        planters(b,109,x1+.66,y1+.54,x1+2.13,y2-1,z+.044,.44,True)
        planters(b,128,x2-2.47,y1+2.02,x2-.66,y2-1,z+.047,.41,False)
    else:
        b.box(x1+.31,y1+.31,z,x2-.31,y2-.31,h,'pavement')
        b.box(x1+1.45,y1+1.44,h,x2-1.23,y2-1.39,h+.077,'lawn2',cap='lawn')
        # 折线养护步道与分隔缝。平台中段留出设备周边硬地
        if k=='北':
            b.flat(x1+.83,y1+5.23,x2-7.34,y1+6.99,h+.091,'tile')
            for x in [-26.12,5.74,31.08]:b.flat(x,y1+5.85,x+1.36,y2-.61,h+.096,'tile')
            # 参考 JA01，机组集中在塔楼背后。此处留绿化取代早期试放的五台样机。
        else:
            b.flat(x1+.86,y1+.72,x1+2.5,y2-.34,h+.09,'tile')
            b.flat(x1+1.21,y1+.92,x2-1.04,y1+2.43,h+.093,'tile')
            xx=x1+7.32
            for yy,xa,xb in [(y1+6.11,x1+1.16,xx+1.57),(y1+17.4,xx,x2-3.26),(y1+29.36,x1+3.31,x2-3.37)]:b.flat(xa,yy,xb,yy+1.41,h+.116,'tile')
            b.flat(xx,y1+6.12,xx+1.63,y1+18.67,h+.119,'tile')
            b.flat(x2-4.78,y1+17.42,x2-3.31,y1+30.71,h+.123,'tile')
            b.flat(x1+3.39,y1+29.46,x1+4.72,y2-1.26,h+.119,'tile')
            b.tube(x2-2.64,y2-3.1,h+.02,h+.465,.32,'concrete')
            b.tube(x2-2.64,y2-3.1,h+.421,h+5.61,.046,'alloy',8,.026)
    for a,c in [((x1+.165,y1+.166),(x2-.165,y1+.166)),((x1+.165,y2-.166),(x2-.165,y2-.166)),((x1+.165,y1+.166),(x1+.165,y2-.166)),((x2-.165,y1+.166),(x2-.165,y2-.166))]:
        guard(b,a,c,21.159)


def podbase(b):
    """基座退入首层，连续阴角缝、侧门及朝东的红色悬挑体。"""
    # 南北相交的架空段
    from jinjiang import pit,WELL
    b.prism(rect(15.83,-73.1,70.32,-57.43).difference(WELL),3.294,10.98,'charcoal',cap='terrace',bottom=True)
    b.prism(rect(23.42,-70.96,65.2,-56.11).difference(WELL),.045,3.34,'steel',cap='metal',bottom=True)
    pit(b)
    b.box(56.86,-68.31,-.01,65.28,-56.77,3.33,'charcoal')
    b.box(65.19,-72.44,.09,65.84,-66.48,3.383,'scarlet')
    b.box(65.14,-66.56,.09,68.47,-65.86,3.393,'vermilion')
    b.box(63.37,-73.03,.09,70.281,-72.41,3.38,'vermilion')
    b.box(63.91,-73.81,-.08,71.8,-55.47,.107,'curb',cap='pavement')
    b.block(68.54,-61.78,.022,.72,.911,3.424,'charcoal')
    b.box(16.29,-73.2,.0,17.46,-64.03,3.42,'vermilion')
    b.box(17.4,-65.2,.0,23.68,-63.78,3.43,'vermilion')
    b.box(22.11,-70.86,.0,25.31,-65.12,3.38,'charcoal')
    b.box(66.07,-57.8,3.293,70.17,28,10.98,'charcoal',cap='terrace')
    b.box(65.6,-57.8,.043,67.75,28,3.43,'metal')
    for j,(q,w,spans) in enumerate([
        (b.at(70.325,-73.,90),15.36,[(10.89,12.56)]),
        (b.at(70.181,-57.73,90),85.71,[(.06,8.38),(15.46,22.62),(30.84,43.16),(51.87,59.74),(64.63,77.33)]),
        (b.at(15.88,-73.121),54.36,[(3.61,16.13),(17.96,29.21),(31.14,43.02),(49.09,50.17)])]):
        for z in np.arange(3.33,10.98,1.27):q.panel(0,w,-.004,z,z+.025,'steel')
        for x in np.arange(.32,w,1.46):q.panel(x,x+.018,-.006,3.31,10.94,'dark')
        q.box(.03,-.121,10.81,w-.03,.13,11.02,'dark',cap='alloy')
        for u,v in spans:
            for lo,hi in ([(4.41,6.21),(7.26,9.48)]if j==2 and u<44 else [(5.04,8.65)]):
                q.box(u-.127,-.022,lo-.11,v+.097,.07,hi+.138,'dark')
                glazed(q,u,v,-.041,lo,hi,max(1,round((v-u)/.978)),1,'black',.136,.086,('night','gshade','blue','smoked','navy'),1,.012)
                q.box(u-.11,-.212,lo-.11,v+.128,.054,lo+.066,'topframe')
                for xx in (u-.06,v+.064):q.block(xx,-.067,lo-.078,.121,.272,hi-lo+.15,'dark')
        guard(q,(.36,.273),(w-.11,.273),11.03)
    # 东侧玻璃面退到报告厅后面
    for a,w in [(b.at(67.79,-56.01,90),81.94),(b.at(24.,-71.01),32.01)]:
        glazed(a,0,w,-.049,.145,3.33,max(3,round(w/1.37)),1,'steel',.182,.063,('navy','night','smoked','petrol','glass'),1,.015)
        for i in np.linspace(.16,w-.13,int(w/6.24)+1):a.block(i,-.473,-.04,.457,.481,3.38,'charcoal')
        a.block(w*.5,-.194,.066,w,.517,.157,'plinth')
    b.box(69.98,-7.32,3.36,72.48,13.15,9.317,'vermilion')
    p=b.at(72.516,-2.284,90)
    for x in np.arange(-4.672,15.023,1.244):p.panel(x,x+.027,.028,3.384,9.297,'red')
    for h in [4.86,6.347,7.882]:p.panel(-5.016,15.426,.031,h,h+.018,'red')
    b.box(70.981,-7.445,3.37,72.412,-7.273,9.29,'scarlet')
    p.box(-.15,-.03,4.93,3.37,.15,8.41,'garnet')
    glazed(p,0,3.19,-.045,5.06,8.33,3,1,'black',.086,.101,('night','smoked'),1,0)
    p.panel(-5.036,15.398,-.005,9.217,9.246,'garnet')
    b.box(70.31,-69.76,4.84,70.41,-68.91,8.23,'scarlet')
    # L 形二层退台的宽花槽、休息座
    for i,x in enumerate([19.67,28.23,37.56,47.11,56.42,64.75]):
        planters(b,310+i,x-2.89,-72.04,x+2.771,-70.47,10.99,.47,i%3==1,.99,'plinth')
        if i%2==0 and i>2:planters(b,72+i,x-2.44,-63.42,x+3.88,-61.88,10.99,.473,True,.96,'plinth')
    for i,y in enumerate([-61.42,-50.47,-38.64,-23.83,-15.17,-6.92,3.44,15.28,23.53]):
        planters(b,117+i,68.12,y-3.23,69.59,y+3.69,10.99,.394,i%3==0,1.16,'plinth')
    for x in [21.39,32.59,49.72,61.07]:
        for d in [-.81,.81]:b.block(x+d,-68.93,10.98,.12,.355,.422,'iron')
        for d in [-.14,.0,.14]:b.block(x,-68.93+d,11.401,2.19,.135,.057,'deck')
    for x in np.arange(17,69,4.12):b.flat(x,-72.51,x+.046,-65.417 if 22.24<x<44.89 else -58.76,10.987,'iron')
    b.box(16.19,-73.31,-.017,17.54,-63.22,4.94,'vermilion')
    b.box(17.54,-65.33,.0,22.26,-64.74,4.73,'scarlet')
    # 入口上方的玻璃窄带和雨棚金属接缝
    for x in np.arange(-10.68,16.8,2.46):
        b.box(x,-58.92,10.375,x+.035,-40.94,10.449,'alloy')
    for y in np.arange(-57.37,-42.02,2.52):
        b.box(-12.74,y,10.372,17.4,y+.036,10.445,'alloy')
    for x in np.arange(-10.48,11.47,4.93):
        for y in [-54.62,-45.37]:b.tube(x,y,10.318,10.384,.149,'light',12)
def roofslats(g,X,Y):
    # 立边咬合的斜屋面，局部山墙框和檐下铝材
    for x in np.arange(-X+.52,X-.27,.824):
        if -5.74<x<5.77:g.beam((x,3.83,92.235),(x,Y+.15,88.238),.039,.078,'coping',False)
        else:g.beam((x,-Y-.031,98.24),(x,Y+.15,88.238),.039,.078,'coping',False)
    for x in (-X+.31,X-.31):
        g.beam((x,-Y-.1,98.21),(x,Y+.26,88.23),.148,.155,'new')
    for x in np.arange(-X+.9,X-.53,.82):
        if -6.1<x<6.89:continue
        g.box(x-.048,-Y+.545,85.24,x+.048,-Y+1.29,96.61,'steel')
    for xx in (-6.04,6.75):
        g.box(xx-.1,-Y+.88,85.23,xx+.1,-Y+1.714,96.46,'red')
    for a in [-3.89,-1.51,.26]:
        g.block(a,-Y+1.26,85.31,.103,.163,8.457,'dark')
    for h in [88.28,91.41,93.57]:
        g.block(-1.85,-Y+1.238,h,4.22,.153,.12,'dark')


def upperhall(b):
    # 两院隔墙上端在航拍可见浅色步道和窄草带。东侧连通报告厅的回廊，朝南面开宽横窗
    s=b.at(23.31,-21.724)
    w=22.912;d=9.313
    s.footprint(rect(0,0,w,d),'两院之间的过厅上段',2,21.06,False)
    s.box(.0,.522,10.966,w,d-.536,20.92,'steel',cap='rooflight')
    s.box(.0,.0,10.872,w,d,11.378,'new')
    for q in (s,s.at(w,d,180)):
        for h in [11.38,16.089]:
            q.box(0,.0,h,w,.558,h+1.136,'new')
            q.box(0,.0,h+3.363,w,.558,h+4.712,'new')
            q.box(0,.0,h+1.127,1.418,.558,h+3.38,'new')
            q.box(4.193,.0,h+1.127,5.734,.558,h+3.38,'new')
            q.box(w-.946,.0,h+1.127,w,.558,h+3.38,'new')
            for x1,x2 in [(1.416,4.193),(5.732,w-.928)]:
                glazed(q,x1,x2,.166,h+1.124,h+3.36,round(x2-x1),1,'dark',.116,.068,('night','blue','navy','smoked','gshade'),1,.01)
                q.box(x1,-.057,h+.993,x2,.14,h+1.114,'coping')
    s.box(0,.01,20.77,w,d,21.067,'new',cap='tile')
    s.box(.28,.36,21.07,w-.32,d-.563,21.17,'lawn2',cap='lawn')
    s.flat(0,d-2.34,w+1.86,d-.86,21.194,'tile')
    for y in [.13,d-.162]:
        s.box(0,y-.143,20.83,w,y+.138,21.44,'new')
        guard(s,(.13,y),(w-.13,y),21.421)
    for j in range(2):
        q=b.at(43.971,-45.93+j*18.786)
        q.box(-1.526,-1.,15.31,.167,.211,18.168,'metal')
        louvre(q,-.751,-1.051,15.68,1.165,1.87,16,'steel')
    # 补内角厚墙墩、其后的暗红饰面及首层雨落管
    b.box(64.12,-73.07,.11,70.32,-70.24,3.446,'charcoal')
    b.box(68.7,-72.44,.094,70.32,-58.431,3.48,'charcoal')
    b.box(59.06,-72.12,.093,64.22,-65.89,3.33,'charcoal')
    b.box(62.26,-73.,.093,64.37,-67.11,3.36,'vermilion')
    b.box(57.03,-73.022,.098,62.26,-72.936,3.348,'garnet')
    for side in [b.at(70.337,-73.,90),b.at(46.37,-73.141)]:
        for z in [1.06,2.34,3.597]:side.panel(.03,14.37,-.009,z,z+.026,'steel')
        for x in [.18,1.78,3.38,4.98]:side.panel(x,x+.02,-.026,.121,3.46,'metal')
    # 暗色首层补外挑剪力墙和楼梯
    b.box(68.32,-58.41,.108,70.31,-31.82,3.37,'ivory',cap='plinth')
    b.box(70.02,-31.92,.11,70.188,-16.22,3.3,'steel')
    for u in [20.15,32.81,48.419]:
        b.tube(u,-72.84,.126,3.318,.094,'steel',7)
    for i in range(11):
        b.box(40.01+i*.21,-73.57,.114,40.18+i*.21,-68.14,3.31,'steel'if i%2 else 'metal')

