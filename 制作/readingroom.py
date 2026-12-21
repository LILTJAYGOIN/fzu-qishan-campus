"""图书馆中庭与两翼。P 46595 至 46618、46701 为东大阶梯及平台。
层高沿用图书馆摄影定标，柱脚、前室与雨檐按 HG02、03 和 L3 估算。
"""
from modules import *
def eaststairs(g):
    # 东侧平台南面留出通向两翼之间的小路。侧壁为石材，深色压顶。
    s=g.at(53.349,5.596,90.753)
    def step(y0,y1,h0,h1,num):
        a=(y1-y0)/num;hf=(h1-h0)/num
        for i in range(num):
            z=h0+(i+1)*hf
            y=y0+i*a
            s.box(-4.436,y,-.048,4.436,y+a,z-.035,'step')
            s.panel(-4.435,4.435,y-.001,z-.049,z-.034,'slate')
            s.box(-4.441,y-.018,z-.035,4.441,y+a,z,'curb',cap='step')
            s.flat(-4.412,y+.033,4.416,y+.048,z+.0015,'plinth')
            for j in range(-3,4):
                x=1.131*j+(i%2)*.549
                s.flat(x-.004,y-.016,x+.004,y+a,z+.0025,'stoneGrey')
                s.panel(x-.005,x+.005,y-.002,z-hf,z-.035,'plinth')
        for sg in [-1.,1.]:
            x=sg*4.536
            for j in range(10):
                u=j/10;v=(j+1)/10
                a0=y0+(y1-y0)*u;a1=y0+(y1-y0)*v
                A=h0+hf+.573+(h1-h0)*u
                B=h0+hf+.573+(h1-h0)*v
                for xx in [x-.146,x+.146]:
                    s.quad((xx,a0,.053),(xx,a1,.053),(xx,a1,B),(xx,a0,A),'granite')
                    s.quad((xx+sg*.004,a0,.053),(xx+sg*.004,a0+.012,.053),(xx+sg*.004,a0+.012,A),(xx+sg*.004,a0,A),'libshadow')
                s.beam((x,a0,A),(x,a1,B),.32,.075,'plinth',False)
            for a in np.linspace(0,1,6):
                y=y0+(y1-y0)*a
                z=h0+hf+.584+(h1-h0)*a
                s.tube(x,y,z,z+.279,.024,'metal',9)
                s.tube(x,y,z,z+.062,.043,'silver',9)
            s.rod((x,y0,h0+hf+.839),(x,y1,h1+hf+.839),.039,'alloy',12)
            if sg>0:
                for zc in (.726,1.102):s.beam((x-.118,y0,h0+hf+zc),(x-.118,y1,h1+hf+zc),.095,.078,'alloy')
                for f in (0.,.25,.5,.75,1.):s.block(x-.119,y0+f*(y1-y0),h0+hf+.521+f*(h1-h0),.073,.084,.608,'grayframe')
            s.block(x,y0,.0,.354,.236,h0+.743,'granite',cap='slate')
    s.footprint(rect(-4.691,-.176,4.691,21.05),'东面两跑和中间平台',1,4.55,False)
    step(.0,5.492,.086,2.439,16)
    step(9.951,14.976,2.439,4.552,15)
    import stairgarden
    stairgarden.add(s)
    for y0,y1,h in [(5.484,9.959,2.439),(14.954,20.766,4.553)]:
        s.box(-4.52,y0,-.081,4.52,y1,h,'plinth',cap='step')
        for x in [-4.532,4.532]:
            s.box(x-.141,y0,-.068,x+.141,y1,h+.697,'granite',cap='plinth')
            handrail(s,[(x,y0,h+.698),(x,y1,h+.698)],.288,1.261,'alloy',False)
        for i in range(1,5):
            a=y0+(y1-y0)*i/5
            s.flat(-4.42,a,4.42,a+.013,h+.002,'slate')
        for j in range(-3,4):s.flat(j*1.141,y0,j*1.141+.012,y1,h+.002,'stoneGrey')
    s.block(-5.52,.221,.077,1.66,.437,.442,'slate',cap='paver')
    # 入口两侧设备和通行口按远景估算。暗底细框、少量导视，保留贯通视野。
    # 合影中横廊前的两侧栏板降低，柱身和铝框收进横廊底，保持两边敞开。
    for x in [-4.713,4.721]:
        for h in [4.774,6.655,8.649]:
            s.box(x-.132,19.237,h,x+.132,22.49,h+.108,'metal')
        for y in (19.25,20.77,22.34):s.block(x,y,4.55,.173,.138,4.34,'iron')
        for y in (19.31,21.973):
            s.block(x,y,4.504,.434,.286,4.394,'cloud')
            s.block(x,y,4.508,.468,.487,.404,'plinth')
        for y in (15.45,16.213,17.306,18.195):
            s.block(x,y,5.24,.057,.069,.428,'grayframe')
        s.box(x-.045,14.917,5.634,x+.057,19.26,5.696,'alloy')
    s.block(-5.065,17.691,4.542,1.044,3.04,1.034,'lib',cap='step')
    # 跨廊投影在 P 图 30.6 至 34.4 m 之间。L3 正面见暗色箱形边板及上层透空部分。
    u=20.913
    s.box(-9.372,u-1.912,8.88,5.801,u+1.951,9.467,'plinth',cap='pavement')
    for y in (u-1.879,u+1.812):
        s.block(-1.76,y,8.877,15.086,.204,1.617,'iron',cap='alloy')
        for i in range(12):
            x=-8.711+i*1.258
            s.block(x,y-.131,8.963,1.25,.081,1.397,'tile')
        for z in (8.88,10.445):s.block(-1.77,y-.143,z,15.109,.088,.071,'steel')
        handrail(s,[(-9.294,y,10.486),(5.704,y,10.486)],.182,1.207,'alloy',False)
    s.box(-7.417,u-1.89,8.35,4.678,u+1.78,8.92,'iron')
    for k in range(5):
        x=-7.21+k*2.776
        s.block(x,u-.11,8.313,.161,3.028,.057,'topframe')
        for y in (u-1.206,u+.925):
            s.block(x,y,8.264,.31,.471,.057,'black')
            s.block(x,y,8.247,.191,.319,.028,'warmbulb')
    # 灯箱、吊顶实物见 linHall01。
    for x in np.arange(-8.013,5.183,.137):
        s.block(x,u-.03,8.321,.056,3.716,.065,'metal')
    for x in [-7.842,4.949]:
        for y in [u-1.821,u+1.777]:s.block(x,y,8.194,.829,.653,.614,'metal')
    # P 的东侧横跨廊独立于中庭采光顶。保留廊下石柱，分叉钢柱收回净跨内。
    for x in [-8.036,-4.629,4.717]:
        s.block(x,u-1.,.006,.511,.711,8.924,'granite')
        for h in np.arange(.81,8.93,1.27):s.block(x,u-1.,h,.533,.721,.018,'libshadow')
        s.block(x,u-1.,8.454,.721,.864,.267,'lib',cap='granite')
        s.block(x,u-1.,8.703,.842,.917,.191,'metal')
    for x in [-7.277,-4.59,4.49]:
        for j in range(4):
            y=u+4.636*j
            s.block(x,y,4.55,.283,.293,4.613,'slab')
            s.block(x,y,8.576,.343,.325,.167,'metal')
    # 短廊挑檐沿边柱上方延至内门，不横跨露天部分。
    for x in [-7.277,-4.59,4.49]:
        s.block(x,u+7.273,8.813,.355,15.009,.377,'slab')
    s.box(-7.863,u+1.647,9.135,-4.102,u+15.019,9.518,'granite',cap='roof')
    s.box(3.691,u+1.822,9.135,5.627,u+15.019,9.518,'granite',cap='roof')
    for x in (-4.21,3.784):
        s.box(x-.136,u+1.722,9.293,x+.136,u+14.862,9.711,'lib',cap='coping')
        handrail(s,[(x,u+1.83,9.709),(x,u+14.851,9.709)],.912,1.538,'metal')
    for j in range(10):
        s.block(-1.483,u+1.378*j,4.555,12.291,.043,.012,'stoneGrey')
    # 南侧服务窗和短廊
    t=s.at(-6.686,17.583)
    t.block(.0,0,.068,3.961,1.729,4.487,'lib')
    glazed(t,-1.833,1.844,-.877,.8,3.19,4,2,'alloy',.133,.071,('teal','night','smoked','aqua'),1,.0)
    t.block(.0,-1.005,.716,3.788,.547,.123,'granite')
    t.block(.0,-1.02,3.701,4.201,.931,.152,'charcoal')
    for x in [-1.639,-.19,1.531]:t.tube(x,-1.28,.071,.812,.053,'steel',9)

def stackwindows(s,d,x,pitch,z,b,j,level):
    """双窗框架。L1 可见同跨的两套内窗、三段玻璃、上百叶和层间深色封板。"""
    y=-d+1.125
    mid=x+.5*pitch
    # 中间的石肋比主柱后退
    s.block(mid,-d+1.192,z-.087,.611,1.721,4.651,'slab')
    s.block(mid,-d+.347,z-.092,.583,.188,4.661,'lib')
    for lane in [-1,1]:
        s.block(mid+.284*lane,-d+.247,z-.02,.011,.032,4.551,'libshadow')
    for i in range(6):
        s.block(mid,-d+.242,z+.718+i*.753,.584,.029,.01,'libshadow')
    for side in (-1,1):
        xa,xb=(x+.426,mid-.289) if side<0 else (mid+.289,x+pitch-.426)
        w=xb-xa
        rng=random.Random(stable((s.x,s.y,b,side,j)))
        alter=rng.choice(['smoked','gshade','smoked','petrol','teal','night'])
        h0=z+.179
        h1=z+4.218
        # 靠立柱窄扇可外开，中心固定大扇后有局部帘、书架和楼板。用不同的玻璃透度。
        xx=xa+w*(.262 if side<0 else .738)
        s.panel(xa,xb,.019,h0,h1,'night')
        for i,(a,m) in enumerate([(xa,xx),(xx,xb)]):
            for u,v in zip([h0,z+1.026,z+3.116],[z+1.026,z+3.116,h1]):
                val=rng.random()
                tint=alter if val>.23 else rng.choice(['night','petrol','smoked','gshade'])
                if j>0 and rng.random()<.014:tint='lit'
                # 开窗角变化局限在上悬小扇
                if (m-a)<w*.461 and u>z+3. and rng.random()<.275:
                    extent=rng.uniform(.167,.347)
                    s.quad((a,y-extent,u),(m,y-extent,u),(m,y,v),(a,y,v),tint)
                    s.box(a,y-extent-.047,u-.025,m,y-extent+.03,u+.046,'grayframe')
                    for xc in (a,m):s.beam((xc,y-extent,u),(xc,y,v),.046,.057,'grayframe')
                else:
                    s.panel(a,m,y,u,v,tint)
            if rng.random() < (.291 if i==1 else .184) and j!=0:
                # 局部卷帘、下轨在窗后，不能用另一片玻璃盖住正面的反射。
                hem=z+rng.uniform(1.201,2.908)
                s.panel(a+.035,m-.035,y+.198,hem,z+3.063,'blind')
                s.box(a+.025,y+.177,hem-.016,m-.025,y+.217,hem+.022,'alloy')
        for a in (xa,xx,xb):
            s.block(a,y-.091,h0-.032,.092,.201,h1-h0+.099,'grayframe')
            s.block(a,y-.207,h0,.018,.054,h1-h0,'metal')
        for z0 in [h0,z+1.025,z+3.127,h1]:
            s.box(xa,y-.207,z0-.053,xb,y+.017,z0+.066,'grayframe')
        from stackskin import sash
        sash(s,xa,xb,xx,y,z,side<0,j,b)
        # 遮阳格栅在窗口上段，内侧有金属固定件。
        for blade in range(4):
            zh=z+3.271+blade*.22
            s.box(xa,y-.449,zh-.018,xb,y-.236,zh+.022,'iron',cap='grayframe')
            s.box(xa,y-.471,zh-.011,xb,y-.439,zh+.039,'grayframe')
        for a in [xa+.057,xb-.053]:
            s.block(a,y-.326,z+3.094,.044,.238,1.096,'metal')
            for h in [z+.27,z+2.719]:
                s.block(a,y-.276,h,.057,.221,.139,'iron')
        # 额枋、下层挑檐与滴水条
        foot='slateblue' if (level==5 and j>1) else 'lib'
        s.box(xa-.037,y-.592,z-.387,xb+.037,y+.163,z+.172,foot,cap='paver')
        s.box(xa,y-.613,z+.031,xb,y-.585,z+.099,'metal')
        if j>1:
            for l in range(1,4):s.box(xa+(w*l/4)-.008,y-.603,z-.389,xa+w*l/4+.009,y-.591,z+.136,'iron')
        if j==0:s.box(xa-.032,-d+.082,-.139,xb+.032,.156,.678,'plinth',cap='curb')
def plates(g,a,b,levels,bays,outer,stations=None):
    # 中间轴带、分层测缝和可见屋面天沟。玻璃后退在受光柱线后。
    w=dist(a,b)
    d=outer
    s=g.at(*a,direction(a,b))
    edge=max(6.,(w-7.516*bays)*.5)
    if stations is not None:edge=stations[0]
    pitch=(w-edge*2)/bays
    cuts=stations if stations is not None else [edge+i*pitch for i in range(bays+1)]
    for j in range(levels):
        if j==0 and levels==4 and stations is not None:continue
        z=.42+4.52*j
        for i in range(bays):stackwindows(s,d,cuts[i],cuts[i+1]-cuts[i] if stations is not None else pitch,z,i,j,levels)
        base='steel'if levels==5 and j>1 else 'lib'
        s.box(edge,-d+.764,z-.268,w-edge,.047,z+.128,base)
        if j==1:
            s.box(edge,-d+.278,z-.426,w-edge,-d+1.017,z+.21,'lib',cap='curb')
            for j0 in range(bays*7):
                x=edge+(j0+1)*pitch/7.
                s.panel(x-.009,x+.009,-d+.27,z-.419,z+.203,'libshadow')
    # 设备间按南馆和北馆的航拍分开落位，外缘构架通透。
    h=4.52*levels+.42
    for x in (edge+.27,w-edge-.27):
        s.tube(x,1.05,h+.473,h+3.878,.098,'metal',12)
def rim_details(g):
    """中庭东端入口的檐下、标识、车行止步线和排水。"""
    q=g.at(55.675,3.379)
    q.box(-12.08,-6.524,-.16,11.914,6.923,.102,'curb',cap='plaza')
    for y in (-6.423,6.831):
        q.box(-8.04,y-.087,.099,11.917,y+.087,.119,'stoneGrey')
    for ix in range(1,16):
        x=-3.18+ix*.99
        q.flat(x,-6.399,x+.012,6.864,.109,'paver')
    for iy in range(1,13):
        y=-6.433+iy*.997
        q.flat(-2.584,y,11.867,y+.012,.108,'paver')
    # 集水缝分块，入口外排车按 L3 保留人行缺口。
    for y in np.arange(-6.11,6.87,.634):
        q.block(11.669,y,.108,.204,.617,.011,'steel')
        for t in range(8):
            q.block(11.669,y-.262+.073*t,.122,.211,.027,.008,'metal')
    t=g.at(57.158,-2.821,90.)
    t.block(0.,0.,.11,1.056,.266,1.757,'granite')
    t.block(0.,-.157,.414,.904,.092,1.286,'navyblue')
    t.write('图书馆',.0,-.211,1.51,.214,'white','simhei',1.086)
    for j in range(4):
        t.block(0.,-.211,.794+j*.128,.616,.022,.018,'pale')
    for q in [g.at(62.78,-2.474),g.at(61.678,10.126)]:
        q.tube(0,0,.102,.857,.081,'steel',12)
        q.tube(.0,.0,.714,.765,.082,'alloy',12)
        q.tube(.0,.0,.846,.869,.087,'coping',12,.056)
    g.box(64.8,-2.838,.094,66.398,10.265,.115,'paver')
    for x in np.arange(64.798,66.401,.187):g.flat(x,-2.831,x+.016,10.265,.117,'slate')


# L3 是开学季的门前停车，鸟瞰 02 为清场后的地面。这里保留若干空位。
def garden(sc,st,plant):
    from libraryroof import planting
    planting(sc)
    from fuwan import terrace
    terrace(sc)
    from baseplan import JAX
    from streets import PL
    F=base(435,790,16.08)
    g=sc.new('LG01',PL,'图书馆东门 · 环路和林下停车',F,kind='environment',src='P 159095 159102 + L1 + L3 + bird_02',check='方格禁停区和停放密度参考两期实景。树位、车型与细节为估算。')
    t=g.at(*F.local(*JAX.p()),JAX.a-F.a)
    c=g.at(*F.local(st.book.x,st.book.y))
    rng=random.Random(584813);u=rng.uniform;ch=rng.choice
    # 仅接管东侧一段。保留树冠与四周既有树丛的自然搭接。
    def sector(a,b,r,R):
        points=arc(0,0,r,a,b,ceil((b-a)/1.02))+arc(0,0,R,b,a,ceil((b-a)/1.02))
        return Polygon(points)
    theme=c.poly(sector(-53.5,55.3,46.36,73.71))
    curb=t.poly(rect(-27.22,-21.01,-19.04,20.347))
    keepclear=union([theme,curb])
    sh.prepare(keepclear)
    for k,m in sc.mesh.items():
        if (m.meta.get('plant') or k.startswith(('Car','Bike','Student')) or k in ('Bench','Lantern','Walklight','Litterbin')) and not k.endswith('_end') and m.inst:
            P=np.asarray(m.inst)
            keep=~sh.contains_xy(keepclear,P[:,0],P[:,1])
            m.inst=[tuple(v) for v in P[keep].tolist()]
    plant=[q for q in plant if not sh.contains_xy(keepclear,*q[:2])]
    # 窄路两侧的车带。铺贴道与路面交接处加无障碍收口，贴合环路半径。
    band=sector(-27.8,31.21,67.913,72.046)
    c.prism(band,-.18,.076,'curb',cap='paver')
    c.prism(sector(-27.82,31.19,67.747,68.04).difference(rect(61.81,-2.156,70.,12.026)),-.166,.123,'plinth',cap='curb')
    for r0,w,mat in [(68.116,.148,'plinth'),(70.921,.08,'curb'),(71.8,.198,'slate')]:
        c.polygon(sector(-27.78,31.16,r0,r0+w),.082,mat)
    for a in np.arange(-27.7,31.09,.84):
        v=c.at(0,0,a)
        v.flat(68.11,-.006,71.94,.01,.081,'plinth')
    # 小方砖入口直到图纸上的两转角
    approach=Polygon([(65.41,-3.18),(69.2,-3.568),(70.33,-4.124),(71.06,-5.237),
                      (71.682,-5.14),(71.348,6.22),(70.586,11.298),(69.917,12.21),(68.869,10.923),
                      (67.564,10.287),(65.42,10.304)])
    g.prism(approach,-.145,.098,'plinth','pavement')
    for x in np.arange(67.75,71.98,.578):
        g.polygon(approach.intersection(rect(x,-5.27,x+.008,12.43)),.101,'paver')
    for y in np.arange(-4.85,12.36,.581):
        g.polygon(approach.intersection(rect(67.613,y,71.958,y+.008)),.102,'paver')
    # 三米多深的禁停框。近路边的盖板和雨箅。空出贯通楼梯的无车视线
    box=rect(67.839,-1.368,70.466,10.136)
    net=box.difference(box.buffer(-.099))
    for sign in [-1,1]:
        for y in np.arange(-14.,15.,3.38):
            net=net.union(box.intersection(LineString([(67.,y),(71.,y+sign*4.467)]).buffer(.041)))
    g.polygon(net,.113,'traffic')
    for s0,s1 in [(-26.6,-.94),(10.563,29.66)]:
        for e in np.arange(s0,s1,.855):
            v=c.at(0,0,e)
            v.flat(68.447,-.015,70.267,.015,.087,'pavement')
            if rng.random()>.814:continue
            x=u(69.22,69.51);a=(180. if rng.random()<.868 else 0)+u(-10.,6.)
            variant=ch([0,0,5,2,1,2,7,4,4,5,6,6,7])
            dy=.421+u(-.076,.063);scale=u(.896,1.057);seed=u(.0,1.)
            if -13.74<e<-12.15 or 18.1<e<20.62:continue
            if -23.55<e<-22.94 or -19.43<e<-17.78 or 15.41<e<17.08 or 23.05<e<24.96:continue
            variant=([4,1,0,2,7,2,6,5][round((e-s0)/.855)%8] if variant==0 else variant)
            if 25.6<e<27.8 or -7.91<e<-6.18:a+=183. if a>90. else -174.
            if -23.9<e<-23.54:a+=22.
            v.instance('Bike'+str(variant),x+.149*sin(4.19*e),dy,.081,a,scale,seed)
        c.polygon(sector(s0,s1,70.39,70.475),.093,'paint')
    for a in [-21.162,-9.232,-2.31,11.71,18.04,29.12]:
        v=c.at(0,0,a)
        v.block(71.606,0,.08,.313,.816,.012,'metal')
        for l in range(13):
            v.flat(71.489,l*.057-.364,71.722,l*.057-.337,.095,'jet')
        # 钢筋挡轮矮架
        for sy in [-.96,.96]:
            v.tube(68.387,sy,.076,.368,.024,'steel',7)
        v.rod((68.387,-.96,.368),(68.387,.96,.368),.024,'steel',7)
    for k in range(16):
        a=radians((k-4)*.684)
        p=lambda r,w: (r*cos(w),r*sin(w))
        q=a+radians(.686)
        c.quad((*p(71.739,a),.095),(*p(72.842,a),-.057),(*p(72.842,q),-.057),(*p(71.739,q),.095),'curb')
    # 广场外缘是连通两翼的停车和低坡，JAX 坐标的前后交接缝
    xy0=t.local(*c.p())
    def phi(y):
        return xy0[0]+sqrt(77.492**2-(y-xy0[1])**2)
    es=[]
    for y in np.arange(-20.89,20.151,.298):
        es.append((phi(y),y))
    es.append((phi(20.15),20.15))
    p=Polygon([*es,(-20.76,20.15),(-20.76,-20.89)])
    t.prism(p,-.18,.092,'curb','paver')
    for i,j in zip(es[:-1],es[1:]):
        (x,y),(X,Y)=i,j
        t.quad((x,y,.096),(X,Y,.096),(X+.151,Y,.096),(x+.151,y,.096),'curb')
    for y0,y1 in [(-19.97,-5.13),(6.053,19.657)]:
        t.flat(-20.511,y0,-20.444,y1,.144,'stoneGrey')
        t.flat(-18.624,y0,-18.544,y1,.146,'paver')
        for y in np.arange(y0,y1,1.083):
            if rng.random()<.337:continue
            yaw=random.Random(stable(('bike',y))).choice([180.,180.,180.,0.,180.])+u(-13.,14.)
            if (y-y0)<.1:yaw=218.
            variant=ch([0,1,4,2,2,4,5,6,7])
            x=u(-20.138,-19.545);yp=y+u(-.132,.117);size=u(.858,1.068);seed=u(0.,1.)
            if -13.572<yp<-11.31 or 13.294<yp<14.691:continue
            if -7.37<yp<-6.:yaw+=16.7
            if -10.1<yp<-8.49 or 15.91<yp<18.12:continue
            if -19.88<yp<-17.45:yaw=337.-17.4*sin(y*1.816)
            if 6.1<yp<8.45:variant=7;yaw=205.3
            t.instance('Bike'+str(variant),x,yp,.136,yaw,size,seed)
    for i in [-1.,1.]:
        g.instance('Walklight',66.799,5.31+i*7.254,.048,13,.903)
    # 树下裸土、树根边缘碎落叶、赭色小径、轮廓不等距的两列浓荫
    alley=sector(-27.15,30.81,65.999,67.856).difference(rect(62.616,-2.211,69.,12.078))
    c.prism(alley,-.184,.038,'curb','mulch')
    c.polygon(alley.buffer(-.241),.046,'soil')
    c.polygon(sector(-27.331,30.947,66.08,66.177).intersection(alley),.058,'plinth')
    ntrees=0
    blocker=st.built
    def tree(s,x,y,z,key,scale,proportion):
        nonlocal ntrees
        X,Y=s.p(x,y)
        if blocker.distance(Point(X,Y))<2.6:return
        ntrees+=1
        sz=(scale,scale*u(.91,1.14),scale*proportion)
        s.instance(key,x,y,z,u(-180,180),sz,u(.3,352))
        plant.append((X,Y,z,scale,key))
    for i,a in enumerate([-25.94,-19.58,-14.91,-9.821,-5.53,14.31,18.72,24.27,29.64]):
        v=c.at(0,0,a)
        k=['broadR3','broadR0','broadR2','mango5','broadR4','broadR8','broadR4','broadR5','broadR2'][i]
        tree(v,u(66.642,67.28),u(-.252,.389),.041,k,u(.713,1.012),u(.803,1.159))
        for j in range(4):
            v.instance('Chip'+str(rng.randrange(5)),u(66.52,67.59),u(-2.582,2.71),.054,u(-35.,35.),u(.44,.727),u(0.,1.))
    for angle,r,key,h,asp in [
            (-40.3,67.,'broadR5',1.116,1.091),(-33.529,66.,'broadR2',1.139,1.15),(-47.65,66.4,'broadR8',1.032,1.116),
            (-29.54,62.,'mango1',.766,1.097),(-20.,59.641,'broadR0',.961,1.161),(-11.48,62.17,'camphor5',.883,1.109),
            (17.,58.64,'camphor4',.819,1.02),(22.641,55.624,'broadR1',1.033,1.173),(28.742,59.63,'broadR2',1.099,1.17),
            (36.431,59.58,'broadR4',.809,.938),(30.972,52.126,'broadR3',1.161,1.04),(42.91,55.927,'mango2',.83,1.12),
            (49.221,55.624,'broadR8',1.08,1.15),(36.272,66.721,'broadR3',.82,.991),(44.859,66.08,'mango5',1.024,.978),(51.449,65.537,'broadR8',.871,1.06)]:
        tree(c.at(0,0,angle),r,0.,-.087,key,h,asp)
    for p0,p1 in [(-50.,-7.1),(12.74,53.5)]:
        for j in range(120):
            a=u(p0,p1);v=c.at(0,0,a)
            r=u(48.,65.42)
            X,Y=v.p(r,.0)
            if blocker.distance(Point(X,Y))<1.338 or sh.contains_xy(st.road,X,Y):continue
            k=ch(['Scrub1','Garden','Scrub0','Bush','Bush','Scrub1','Boug4'])
            v.instance(k,r,.0,-.104,u(.0,360),u(.357,1.094),u(.0,1.))
            for m in range(rng.randint(1,6)):
                v.instance(ch(['Patch1','Mondo2','Sedge1','Mondo2','Sedge2','Mondo1']),r+u(-.991,.88),u(-1.096,1.39),-.066,u(0,360),u(.53,1.44),u(0.,1.))
    for a,b in [(-26.122,-3.8),(11.96,30.28)]:
        for j in range(73):
            v=c.at(0,0,u(a,b))
            v.instance('Mondo'+str(rng.randrange(5)),u(66.392,67.516),0,.039,u(.0,360.),u(.473,.883),u(.0,1.))
            if j%2:v.instance('Shed'+str(rng.randrange(3)),u(68.49,71.15),.0,.084,u(.0,360),u(.258,.784),u(.0,1.))
    # 树冠间留缝，积叶和密生草在林下形成过渡
    for j in range(58):
        a=ch([u(-53.3,-26.67),u(27.24,53.)])
        v=c.at(0,0,a)
        r=u(59.86,71.718)
        if r<68.05 and abs(a)<31.24:continue
        if r>67.4 and abs(a)<31.98:continue
        x,y=v.p(r,0.)
        if blocker.distance(Point(x,y))<1.9 or sh.contains_xy(st.road,x,y):continue
        for b in range(6):
            v.instance(ch(['Patch0','Mondo2','Chip4','Patch1','Patch2','Sedge1','Mondo4']),r+u(-.562,.524),u(-1.383,1.374),-.063,u(.0,360),u(.63,1.257),u(0.,1.))
    sc.info['libraryGarden']={'trees':ntrees,'trace':'P 159095–102 + L3 + bird_02'}
    return plant


def east_bays(g):
    """南翼东端的四组斜向窗。平面三角来自 P 46694~97，落层、内框按 ENV01 估计。"""
    a=28.191;b=60.64
    def sy(x):return -4.084+(x-28.243)*.01541
    for i in range(1,30):
        x=a+(b-a)*i/30.
        g.block(x,sy(x)+.021,.673,.014,.06,22.422,'libshadow')
    for i in range(1,31):
        z=.417+.753*i
        g.beam((a,sy(a)+.006,z),(b,sy(b)+.006,z),.028,.013,'libshadow')
        if i%6==0:
            g.beam((a,sy(a)-.025,z),(b,sy(b)-.025,z),.136,.104,'libshadow')
            g.beam((a,sy(a)-.025,z+.046),(b,sy(b)-.025,z+.046),.178,.03,'plinth')
    # 近东端石材回折。侧缝从南斜翼转过来。
    end=Polygon([(60.58,-4.032),(66.983,-4.016),(67.756,-3.544),(66.58,-2.41),(61.818,-2.447),(60.593,-3.602)])
    g.prism(end,-.195,26.898,'lib','eave')
    g.prism(end.buffer(.086,join_style='mitre'),.036,.613,'plinth','granite')
    for n in range(1,35):
        z=.409+.753*n
        g.strip([(x,y,z) for x,y in list(end.buffer(.006,join_style='mitre').exterior.coords)],.016,.019,'libshadow')
    for x in np.arange(62.11,66.57,.979):g.block(x,-2.428,.679,.014,.049,26.212,'libshadow')
    # 对侧可见檐部检修压条
    g.beam((a,sy(a)-.073,23.191),(b,sy(b)-.073,23.191),.194,.43,'lib')
    g.beam((a,sy(a)-.093,23.42),(b,sy(b)-.093,23.42),.31,.086,'metal')
    for j in range(5):
        z=4.52*j+.439
        t=g.at(42.534,sy(42.534),180.882)
        glazed(t,-3.178,3.221,-.161,z+.956,z+3.699,5,2,'grayframe',.162,.084,('navy','gshade','teal','night'),2,.0)
        t.box(-3.353,-.611,z+.708,3.372,.231,z+.969,'granite',cap='plinth')
        t.block(0.,-.114,z+3.715,6.543,.57,.128,'libshadow')
        for x in [-3.312,3.312]:
            t.block(x,-.187,z+.753,.263,.484,3.143,'lib')
        for x in [48.331,51.33,54.331,57.356]:
            Y=sy(x)-.071
            triangle=Polygon([(x-.982,Y),(x+.968,Y+.028),(x+.005,Y+1.064)])
            g.prism(triangle.buffer(.081,join_style='mitre'),z+.338,z+.549,'lib','plinth')
            g.prism(triangle.buffer(.063,join_style='mitre'),z+3.721,z+3.901,'lib','topframe')
            g.prism(triangle.buffer(-.089,join_style='mitre'),z+.527,z+3.742,'libshadow')
            for v in [g.at(x+.945,Y+.013,132.9),g.at(x,Y+1.056,226.238)]:
                v.box(0.,-.083,z+.499,1.402,.107,z+.829,'slab',cap='plinth')
                v.box(0.,-.097,z+3.512,1.402,.114,z+3.723,'slab')
                for u in [.101,1.284]:
                    v.block(u,.008,z+.631,.217,.25,2.991,'lib')
                    for zz in [z+1.503,z+2.258,z+3.013]:v.block(u,-.119,zz,.217,.026,.017,'libshadow')
                glazed(v,.224,1.172,-.014,z+.824,z+3.535,1,2,'steel',.071,.049,('night','smoked','navy'),1,0.)
                v.block(.691,-.104,z+.802,1.033,.207,.055,'steel')
                # 只在少数窗格出现拉帘和推扇。凹处是灰铝暗框，滴水沿挑檐前缘中断。
                seed=random.Random(stable((x,j,v.a)))
                occlusion=seed.random()
                if occlusion<.34:
                    bottom=seed.uniform(z+1.683,z+3.195)
                    width=seed.uniform(.52,.84)
                    v.panel(.275,.275+width,-.039,bottom,z+3.483,'blind')
                    v.box(.27,-.079,bottom,.282+width,-.032,bottom+.031,'alloy')
                elif occlusion<.517:
                    op=seed.uniform(.104,.216)
                    v.quad((.272,-op,z+2.269),(1.099,-op,z+2.269),(1.099,-.067,z+3.502),(.272,-.067,z+3.502),'petrol')
                    for xedge in [.269,1.101]:v.beam((xedge,-op,z+2.265),(xedge,-.067,z+3.491),.056,.044,'steel')
                    v.block(.686,-op,z+2.227,.863,.049,.061,'steel')
                v.block(.694,-.114,z+.438,1.451,.123,.071,'plinth')
    for x in (37.514,59.182):
        g.tube(x,sy(x)+.194,.166,23.32,.07,'topframe',12)
        for z in np.arange(.68,23.28,1.713):
            g.tube(x,sy(x)+.194,z,z+.092,.089,'silvergrey',12)
            g.block(x,sy(x)+.065,z,.073,.263,.085,'steel')
        g.block(x,sy(x)+.122,.192,.251,.221,.457,'steel')

