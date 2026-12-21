"""行人、自行车、电动车和小型车辆。方向沿局部 +X。"""
from streets import *
from math import copysign
def ellipse(g,x,y,z,a,b,c,m,n=8,l=5):
    # x/y 半径和高度各自独立
    T=None
    for h in np.linspace(-1.48,1.49,l+1):
        U=[(x+a*cos(h)*cos(t),y+b*cos(h)*sin(t),z+c*sin(h)) for t in np.linspace(0,tau,n,endpoint=False)]
        if T:
            for i in range(n):g.quad(T[i-1],T[i],U[i],U[i-1],m)
        T=U
def wheel(g,x,y,z,r,w,spokes=0):
    g.rod((x,y-w,z),(x,y+w,z),r,'jet',12)
    for d in [-1.,1.]:
        h=y+d*w
        for i in range(12):
            points=[]
            for a in [i,i+1]:
                c=cos(pi*a/6);s=sin(pi*a/6)
                points+=[(x+r*c,h,z+r*s),(x+.78*r*c,h,z+.78*r*s)]
            g.quad(points[0],points[1],points[3],points[2],'jet')
            g.tri(points[1],points[3],(x,h+.01*d,z),'alloy' if i%3 else 'topframe')
def vehicle(g,m,mode):
    # 车体由横向截面放样，车窗、保险杠与轮毂保留进深
    P=[(-2.28,.77,.71),(-2.12,.88,.92),(-1.82,.889,1.02),(-1.31,.866,1.04),(-.64,.855,1.03),(.32,.85,1.05),(1.28,.89,.98),(2.03,.864,.91),(2.24,.79,.78)]
    Z=1.48 if mode==0 else 1.71
    A=None
    for x,w,z in P:
        y=.24+.11*max(0.,(abs(x)-1.84)*2.)
        pts=[(x,w*.9,y),(x,w,.48),(x,w,z-.12),(x,w*.878,z),(x,0,z+.052),(x,-w*.878,z),(x,-w,z-.12),(x,-w,.48),(x,-w*.9,y)]
        if A:
            for i in range(len(A)):g.quad(A[i-1],A[i],pts[i],pts[i-1],m if i else 'jet')
        if x in (-2.28,2.24):
            for i in range(len(pts)):g.tri(pts[i-1],pts[i],(x,0,.66),m)
        A=pts
    for d in (-1.,1.):
        y=.824*d
        x0=(-1.86 if mode==0 else -2.03)
        xr=(-.98 if mode==0 else -1.68)
        g.quad((x0,y,1.01),(1.26,y,.958),(.34,y*.79,Z-.09),(xr,y*.8,Z-.05),'night')
        g.beam((x0,y,1.02),(xr,y*.81,Z-.031),.086,.162,m)
        g.beam((1.26,y,.952),(.34,y*.788,Z-.08),.079,.107,m)
        g.beam((-.37,y,.984),(-.39,y*.757,Z-.06),.094,.094,'black')
        for x in [-1.4,1.43]:wheel(g,x,.775*d,.338,.342,.145)
        for x in [-.21,-1.11]:g.block(x,d*.86,.801,.182,.04,.056,'chrome')
        g.block(.744,d*.9,1.043,.19,.24,.129,m)
        g.block(2.208,d*.556,.663,.12,.437,.154,'light')
        g.block(-2.237,d*.569,.603,.162,.381,.22,'red')
    g.quad((xr,-.676,Z-.057),(xr,.676,Z-.057),(.35,.652,Z-.09),(.35,-.652,Z-.09),m)
    g.quad((.348,-.66,Z-.083),(.348,.66,Z-.083),(1.31,.794,.985),(1.31,-.794,.985),'smoked')
    g.quad((xr,-.677,Z-.064),(xr,.677,Z-.064),(x0,.83,1.03),(x0,-.83,1.03),'smoked')
    if mode:g.flat(xr+.24,-.478,.167,.478,Z-.057,'aqua')
    for d in [-1.,1.]:
        g.block(2.239*d,.0,.363,.132,1.583,.21,'car3')
        g.block(2.316*d,0,.436,.026,.45,.16,'deepblue')
    g.block(2.257,0,.573,.041,.803,.19,'jet')
def cycle(g,m,battery=True):
    # 薄圈车轮与少量辐条
    r=.246 if battery else .323
    for x in [-.557,.57]:
        for i in range(11):
            def p(k):return (x+r*cos(k*tau/11),0,r+.016+r*sin(k*tau/11))
            g.beam(p(i),p(i+1),.084 if battery else .052,.062 if battery else .034,'jet',False)
            if battery or i%3==0:g.beam((x,0,r),p(i),.027,.023,'topframe',False)
        g.beam((x,-.067,r),(x,.067,r),.089,.084,'iron',False)
    segments=[((-.56,0,r),(-.21,0,.71),'steel'),((-.56,0,r),(-.008,0,.22),m),
      ((-.21,0,.71),(-.07,0,.22),m),((-.07,0,.22),(.39,0,.667),m),((.57,0,r),(.331,0,1.07),'steel'),((.342,-.31,1.039),(.342,.31,1.039),'jet')]
    for a,b,n in segments:g.beam(a,b,.061,.052,n)
    g.block(-.231,0,.704,.292,.19,.083,'jet')
    if battery:
        g.block(-.36,0,.22,.628,.357,.422,m)
        g.block(-.36,0,.64,.648,.367,.113,'black')
        g.beam((.264,0,.166),(.399,0,.894),.382,.16,m)
        g.block(.389,0,.908,.224,.35,.177,m)
        g.block(.512,0,.941,.026,.16,.064,'light')
        g.block(.021,0,.17,.59,.38,.076,'jet')
        for d in [-1,1]:
            g.rod((.34,d*.26,1.),(.31,d*.39,1.23),.015,'iron',4)
            g.block(.31,d*.39,1.21,.057,.124,.073,'jet')
    else:
        g.beam((-.21,0,.67),(.39,0,.69),.047,.057,m)
        g.block(.544,0,.7,.28,.348,.245,'steel',cap='charcoal')
        g.block(.55,0,.938,.231,.32,.02,'jet')
def student(g,i,ride=0,still=False):
    # 与渲染端骨架相同，步行以髋点为轴。腿和手臂在生成基础相位后按顶点位置驱动。
    rng=random.Random(i*459)
    tops=['shirt','bag','pinkshirt','cloth','shirt','denim','top','navyblue','red','honey']
    pants=['cloth','jet','denim','grayframe','navy','charcoal']
    m=tops[i%len(tops)];dark=pants[(i*7+2)%len(pants)]
    x=-.214 if ride else 0
    h=.831 if ride else .927
    f=.14 if ride else .035
    g.rod((x,0,h-.049),(x+f,0,h+.41),.157,m,7,.217)
    g.rod((x+f,0,h+.41),(x+f+.011,0,h+.53),.218,m,7,.114)
    g.rod((x+f,0,h+.43),(x+f+.016,0,h+.658),.074,'skin',6)
    ellipse(g,x+f+.024,0,h+.686,.112,.106,.152,'skin',7,4)
    ellipse(g,x+f-.012,0,h+.745,.126,.117,.12,'hair',7,4)
    if i%4==2:ellipse(g,x+f-.083,.0,h+.624,.081,.122,.152,'hair',6,3)
    if i%3==1:
        g.tube(x+f,.0,h+.725,h+.833,.126,'bag' if ride==0 else 'yellow',8,.072)
        g.block(x+f+.138,0,h+.738,.138,.177,.018,'jet')
    if i%3:
        g.block(x-.14+f*.4,.0,h+.054,.21,.316,.378,'bag' if i%2==0 else 'jet')
        g.block(x-.261+f*.4,0,h+.091,.057,.261,.222,'cloth')
        for d in [-1,1]:g.beam((x+f+.116,.131*d,h+.31),(x-.121,.131*d,h+.49),.044,.051,'ink')
    for sig in [-1.,1.]:
        y=sig*.088
        j=rng.uniform(-.053,.067)
        hip=(x,y,h)
        if ride:
            knee=(x+.393,y*1.38,h-.171+.103*sig)
            heel=(x+.16,y*1.42,.276+.119*sig)
            wrist=(.316,sig*.216,1.069)
            elbow=(x+.161,sig*.235,h+.094)
        else:
            u=j if still else .012*sig
            knee=(x+u+.038,y,h*.53)
            heel=(x+u*1.93,y,.087)
            if i%3==2 and sig<0:
                elbow=(x+.124,sig*.235,h+.139);wrist=(x+.24,-.174,h+.321)
                g.block(x+.26,-.178,h+.304,.039,.078,.128,'jet')
            else:
                elbow=(x+.019,sig*.239,h+.137)
                wrist=(x+.112,sig*.226,h-.122)
        root=(x+f,sig*.173,h+.409)
        g.rod(hip,knee,.1,dark,5,.083)
        g.rod(knee,heel,.085,dark if i%4!=3 else 'skin',5,.053)
        g.block(heel[0]+.048,heel[1],heel[2]-.082,.224,.118,.101,'white' if i%3 else 'ink')
        g.rod(root,elbow,.074,m,5,.056)
        g.rod(elbow,wrist,.055,'skin',5,.042)
        g.block(wrist[0],wrist[1],wrist[2]-.045,.082,.067,.09,'skin')
def templates(sc):
    from automotive import vehicles
    vehicles(sc,LIFE)
    from cadence import put
    put(sc,LIFE)
    
def lots(sc,st):
    g=sc.new('Mob1',LIFE,'校内停车区、非机动车棚和停放车辆',kind='environment',src='P+M+B1+S42+ds01+ds02+JJ1',check='地点据院落或停车标记；覆盖层为组合摆放，不表示实际停车容量。')
    rng=random.Random(81029)
    # 老排退让或缩短，不受上一排空位数影响。未登记的新排用自身位置产生独立序列。
    with np.load(DATA/'停车排_AV8.npz')as src:
        rowstates=dict(zip(src['keys'],src['a']))
    sh.prepare(st.built);sh.prepare(st.road)
    P=union([base(690,598,16.38).poly(rect(-55.81,-24.82,46.972,12.72)),base(690,598,16.38).poly(rect(-68.3,11.96,-34.61,32.849)),base(490,358).poly(rect(-17.615,-58.92,11.147,-12.11)),base(490,358).poly(rect(-131.4,-60.2,-51.3,-38.05)),st.built.buffer(1.31),st.road.buffer(.57),st.lakes.buffer(2.),st.track.buffer(2.3),
       st.library.buffer(.08),*st.greens,*st.custom[:6],*[Point(x,y).buffer(.92,quad_segs=3) for x,y in st.lamps]])
    sh.prepare(P)
    from placement import barrier
    free=barrier(sc)
    slots=[];tot=[0,0];cnt=[0,0];canopies=0
    law_gate=base(508,476).at(-83.54,-28.36).poly(rect(-31.001,-5.64,-18.65,4.249))
    from midcourt import gaps
    from entryways import bikegap
    law_gate=law_gate.union(gaps()).union(bikegap())
    def row(f,x,y,N,a=0,bike=False,canopy=False):
        nonlocal canopies
        t=g.at(f.x,f.y,f.a).at(x,y,a)
        w,d=(.998,2.28)if bike else (2.66,5.24)
        key=f'{t.x:.3f}/{t.y:.3f}/{t.a:.3f}/{N}/{int(bike)}'
        state=rowstates.get(key)
        if state is not None:rng.setstate((3,tuple(map(int,state)),None))
        else:rng.seed(stable(key))
        start=None
        for j in range(N+1):
            p=t.at((j-(N-1)/2)*w,0)
            ok=False
            if j<N:
                q=p.poly(rect(-w*.499,-d*.51,w*.499,d*.51))
                ok=not P.intersects(q) and free(q) and all(not u.intersects(q) for u in st.pad)
            if ok and bike and law_gate.intersects(q):
                # 给法学院、中楼、土木和经管入口留通道。保留后面其它区域既有的随机选择及车位朝向。
                if rng.random()<.75:
                    rng.choice([0,1,1,2,2,2,3,3,4,5,6,7])
                    for _ in range(6):rng.random()
                ok=False
            if ok:
                if start is None:start=j
                p.flat(-w*.5,-d*.5,w*.5,d*.5,.032,'concrete' if bike else 'road2')
                p.flat(-w*.5,-d*.5,-w*.5+.079 if not bike else -w*.5+.049,d*.5,.043,'paint')
                p.flat(-w*.5,d*.5-.102,w*.5,d*.5,.043,'paint')
                if not bike:
                    for side in [-1,1]:p.block(.77*side,1.898,.032,.63,.157,.115,'jet')
                    for side in [-1,1]:p.block(.77*side,1.886,.092,.254,.169,.062,'traffic')
                tot[int(bike)]+=1
                if rng.random()<(0.75 if bike else .62):
                    if bike:
                        bx='Bike'+str(rng.choice([0,1,1,2,2,2,3,3,4,5,6,7]))
                        p.instance(bx,rng.uniform(-.067,.071),rng.uniform(-.113,.122),.029,(-90 if rng.random()<.8 else 90)+rng.uniform(-8.7,8.7),rng.uniform(.926,1.067),rng.random())
                    else:
                        c='Car'+str(rng.choice([0,0,0,1,1,2,2,3,4,5,6]))
                        p.instance(c,rng.uniform(-.09,.091),rng.uniform(-.133,.11),.028,(-90 if rng.random()<.76 else 90)+rng.uniform(-1.81,1.81),rng.uniform(.95,1.03),rng.random())
                    cnt[int(bike)]+=1
            if start is not None and not ok:
                x1=(start-N*.5)*w;x2=(j-N*.5)*w
                st.pad.append(t.poly(rect(x1,-d*.5,x2,d*.5)))
                t.flat(x2-.074,-d*.5,x2,d*.5,.044,'lines')
                q=t.poly(rect(x1,-d*.5-.75,x2,d*.5+.61))
                st.custom.append(q);st.park.append(q)
                if not bike and j-start>4:
                    h=t.at(x2-.318,d*.5)
                    h.tube(0,0,0,2.15,.042,'alloy',6)
                    h.block(0,0,1.79,.61,.077,.673,'deepblue')
                    h.write('P',0,-.056,2.133,.575,'white')
                if canopy and j-start>=7:
                    canopies+=1
                    for m in sorted(set([*range(0,j-start,4),j-start])):
                        u=x1+m*w
                        t.block(u,1.048,.021,.123,.115,2.71,'steel')
                        t.block(u,1.048,.025,.246,.29,.16,'plinth')
                        t.beam((u,1.048,1.966),(u,.011,2.579),.068,.068,'alloy')
                        t.beam((u,1.048,2.456),(u,-1.047,2.441),.064,.078,'grayframe')
                        t.beam((u,-1.25,2.44),(u,1.264,2.726),.091,.102,'topframe')
                    for sig in [-1,1]:
                        t.beam((x1,sig*1.25,2.611+sig*.12),(x2,sig*1.25,2.611+sig*.12),.114,.131,'alloy')
                    for u in np.arange(x1,x2-.2,.726):
                        v=min(x2,u+.711)
                        t.quad((u,-1.271,2.55),(v,-1.271,2.55),(v,1.275,2.817),(u,1.275,2.817),'cobalt' if canopies%3 else 'skyroof')
                start=None
    # 环安材料南庭，化学实验楼北，土木实验馆和机械实践中心院落
    f=base(150.,750.,16.53)
    for x,y,n,a in [(5.,-158.,20,180),(48.,-133.,18,90),(-31.,-20.3,19,0),(-26.,111.,25,180),(27.,111.,15,180),(90.9,23.,19,90),(112.,70.,15,90),(92.,133.,17,90)]:
        row(f,x,y,n,a)
    for x,y,n,a,c in [(-46.,-157.,23,0,0),(37.,-157.,20,0,1),(-23.,-116.,31,0,0),(13.,-71.,34,0,0),(4.,-36.,26,0,0),
        (50.,-18.,41,0,0),(88.,-5.,19,90,0),(-28.,54.,23,0,0),(102.,82.,46,90,1),(17.,145.,22,0,0)]:
        row(f,x,y,n,a,True,c)
    f=base(265,565)
    for x,y,n,a in [(-126.,-46.,18,90),(-83.,-89.,23,0),(18.,-43.,21,0),(17.,40.,16,180),(156.,167.,18,0),(198.,118.,10,0)]:row(f,x,y,n,a)
    for x,y,n,a in [(112.,168.,28,0),(-11.,-42.,19,0),(-83.,-81.,34,0),(11.,32.,23,0),(68.,-14.,29,90)]:row(f,x,y,n,a,True,True)
    f=base(490,358)
    for x,y,n,a in [(-146.,-21.,23,90),(-39.,-21.,14,90),(82.,-23.,19,90),(80.,66.,26,90),(119.,66.,27,90),(163.,113.,24,0),(101.,139.,23,0),(-108.,-51.,16,0),(207.,-41.,17,0)]:row(f,x,y,n,a)
    for x,y,n,a in [(-139.,-16.,31,90),(-42.,57.,45,90),(-14.,-50.,29,0),(40.,-56.,51,0),(119.,-13.,51,90),(41.,14.,39,0),(-112.,-49.,18,0)]:row(f,x,y,n,a,True,x>0)
    f=base(508,476)
    for x,y,n,a in [(-128.,11.,18,90),(-69.,-75.,18,0),(-12.,-12.,11,0),(-29.,87.,14,0),(84.,89.,14,0),(52.,-92.,19,90),(-105.,25.,18,90)]:row(f,x,y,n,a)
    for x,y,n,a in [(-92.,49.,62,0),(-29.,-30.,44,0),(-110.,-32.,31,90),(64.,90.,38,0),(61.,14.,43,0),(-7.,-82.,29,0)]:row(f,x,y,n,a,True,True)
    f=base(645.,414.)
    for x,y,n,a in [(60.,116.,21,90),(60.,28.,29,90),(60.,-77.,31,90),(60.,-163.,27,90),(-109.,-167.,14,90),(-83.,-95.,13,90),(-85.,-137.,16,90),
        (-61.,-255.,17,90),(-34.,-285.,17,90),(-9.,-327.,14,0),(80.,-271.,20,90),(117.,-412.,18,90)]:
        row(f,x,y,n,a)
    for x,y,n,a in [(-77.,47.,18,90),(-70.,134.472,26,90),(-70.,84.44,19,90),(-56.,140.,42,0),(-61.,-35.,44,90),(-56.,-100.,46,90),(-86.,-120.,33,0),(-122.,-182.,48,90),
        (-76.,-273.,34,90),(-30.,-337.,40,0),(-48.,-266.,29,90),(71.,-281.,45,90)]:
        row(f,x,y,n,a,True,True)
    # 公共教学楼弧内外自行车带
    for u,v,a,n in [(230.,800.,92.,46),(229.,778.,92.,28),(236.,752.,73.,25),(256.,676.,50.,30),(245.,694.,57.,28),(285.,643.,37.,28),
        (318.,631.,15.,27),(360.,631.,19.,30),(390.,665.,11.,34),(431.,663.,0.,40),(403.,591.,6.,42),(325.,729.,41.,23),
        (293.,806.,95.,39),(300.,789.,91.,52),(302.,754.,74.,32),(290.,848.,18.,42),(254.,855.,16.,51),(251.,872.,15.,22),
        (287.,961.,20.,28),(251.,969.,88.,25),(193.,925.,24.,28),(231.,956.,92.,44),(199.,1068.,5.,23)]:
        row(base(u,v,a),0,0,n,0,True,31<n<50)
    for u,v,a,n in [(216.,829.,93.,16),(296.,636.,30.,12),(368.,605.,16.,17),(423.,595.,2.,19),(428.,671.,9.,12),
        (699.,881.,92.,14),(646.,851.,15.,18),(652.,895.,15.,21),(611.,876.,93.,9),(256.,992.,94.,11),(651.,925.,9.,16),(571.,199.,18.,17),(592.,222.,17.,13)]:
        row(base(u,v,a),0,0,n,0)
    from teaching_passage import parked
    parked(sc)
    st.parking=union(st.park)
    # 停车带和道路相接的硬地
    surf=clipped(st.parking.buffer(1.01,quad_segs=3),st.road.union(st.lakes))
    g.prism(surf,-.18,.021,'plinth','concrete')
    sc.info['parking']={'位数':tot,'车辆':cnt,'棚':canopies}
    sc.note('停车',sc.info['parking'])

def animate(sc,st):
    from motion import Paths
    rng=random.Random(18904);routes={};moving=[]
    def add(k,line,z,loop=False):
        if line.geom_type=='MultiLineString':line=max(line.geoms,key=lambda a:a.length)
        pts=[[round(x,3),round(y,3),round(z,3)]for x,y in sh.segmentize(line,3.).coords]
        routes[k]=[pts,loop]
        return line.length
    def pack(k,line,z,t,nWalk,nRide,loop=False):
        L=add(k,line,z,loop)
        if nWalk:
            def choose(j,r):
                low=.86 if r=='Walk' else 2.6
                return low+rng.uniform(.03,.38 if r=='Walk' else 1.26)
        else:
            def choose(j,r):return rng.uniform(3.1,4.26)
        count=nWalk+nRide
        for j in range(count):
            cat='Walk' if j<nWalk else 'Ride'
            spd=choose(j,cat)
            d=(j+.57+rng.uniform(-.17,.26))/count
            off=L*d-spd*t
            dy=rng.uniform(-.24,.21)
            if cat=='Walk':dy+=.25*(j%2)
            role=rng.randrange(6)
            if k.startswith('文源路'):
                # 避免把两侧排成一列或让正反方向的同款服装紧挨
                dx,cast={'文源路步行1':([4.8,10.86,-8.826,7.94,1.26,-7.1],[1,5,2,4,0,2]),
                    '文源路步行-1':([-2.3,-6.87,4.86,-7.2,9.1,-4.88],[4,1,0,5,4,2]),
                    '文源路骑行1':([11.74,-9.47,-4.67],[4,3,0]),
                    '文源路骑行-1':([15.26,7.55,5.7],[3,5,2])}[k]
                role=cast[j];off+=dx[j]
            moving.append((cat+str(role),[k,spd,off,dy],rng.uniform(.925,1.077),rng.uniform(.05,4.4)))
    s=graph()
    # 大半径连续路线：主街西段向弧道转入，再沿北弧行进。
    west=LineString(list(s['west'].L.coords)+list(s['east'].L.coords)[1:])
    for sig in (-1,1):
        l=west if sig==1 else west.reverse()
        pack('弧道骑行'+str(sig),l.offset_curve(-4.64),ROAD+.017,56.,0,13)
        pack('弧道人行'+str(sig),l.offset_curve(-7.28),WALK+.021,60.,24,0)
    for sig in [-1,1]:
        l=s['wen'].L if sig==1 else s['wen'].L.reverse()
        a=substring(l,10.9,l.length-10.)
        pack('文源路步行'+str(sig),a.offset_curve(-15.016),WALK+.009,6.,6,0)
        pack('文源路骑行'+str(sig),a.offset_curve(-10.26),ROAD+.019,6.,0,3)
        # 嘉锡大道南北侧
        l=LineString([JAX.p(x,-12.787*sig) for x in ([50.,275.] if sig==1 else [275.,50.])])
        pack('嘉锡步行'+str(sig),l,.12,106.,7,0)
    for i,(k,t,n) in enumerate([('qJ',49,4),('north',60,5),('north2',57,2),('core3',64,3),('armW',76,2),('wfront',16,3),('inner',53,6),('tail',135,3),('nmx',68,2)]):
        r=s[k];l=r.L if i%2==0 else r.L.reverse()
        if k=='tail':l=substring(r.L,8.,255.)
        a=substring(l,26.3 if k=='qJ'else 7.,l.length-8.)
        pack(k+'人行',a.offset_curve(-.5*r.width-.87),WALK+.023,t,n,0)
        if k in ('north','core3','qJ','armW'):pack(k+'骑行',a.offset_curve(-.5*r.width+1.17),ROAD+.015,t,0,2)
    # 跑道分道
    tr=base(180,1000,7.).at(5.44,-.36,.224)
    def lane(r):return LineString([tr.p(x,y)for x,y in arc(0.,42.195,r,0,180,52)+arc(0.,-42.195,r,180,360,52)+[(r,42.195)]])
    for i,k in enumerate([38.27,39.49,43.16]):
        pack('田径道'+str(i),lane(k),.106,0.,2,0,True)
    # 文源路与入口、架空回廊、跨桥上的静态小组
    pts=[]
    for k,m in sc.mesh.items():
        if m.meta.get('kind')!='building' or not m.plot or k.startswith(('S0','N13')):continue
        p=union(m.plot)
        for _ in range(2):
            q=p.buffer(1.83).boundary.interpolate(rng.random(),normalized=True)
            if st.apron.contains(q) and st.parking.distance(q)>.4 and st.built.distance(q)>1.26:
                pts.append((q.x,q.y,.024,rng.uniform(0,360)));break
    for i in [0,1,3,7,10,16,18,25,36,40,45,51,54]:
        a,w,_=st.paths[i]
        for x,y,r in sample(a,48.,12.,8.):
            p=Point(x,y)
            if st.apron.contains(p) and st.built.distance(p)>2.3 and st.parking.distance(p)>1.44:pts.append((x,y,.023,r))
    for i in range(22):
        x=rng.uniform(50.,281.);u=JAX.p(x,rng.choice([-1,1])*rng.uniform(13.57,13.851))
        pts.append((*u,.119,JAX.a+rng.choice([0.,180.])))
    # 卧龙桥位于嘉锡大道与日晷之间。按端梯位置、弧形中跨建立连续步行轨迹
    from wolong import X0,SPAN,deck,SOUTH,NORTH,stepping
    from camera_ref import CUTS
    for k,center,left,people in [('卧龙桥北',NORTH,False,[(1.057,24.64,-1.21,2,.591),(1.025,24.224,-.131,0,.818)]),
                                ('卧龙桥南',SOUTH,True,[(1.041,28.273,-1.35,1,.217)])]:
        path=[[round(u,5),round(v,5),.136] for u,v in [JAX.p(10.986,center),JAX.p(17.77,center)]]
        for t in np.linspace(0,1,241):
            z=deck(t)*.53+stepping(t)*.47
            path.append([*JAX.p(X0+t*SPAN,center),z+.004])
        path.extend([[*JAX.p(48.712,center),.137],[*JAX.p(51.77,center),.139]])
        if left:path=path[::-1]
        routes[k]=[path,False]
        along=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
        coords=np.array([JAX.local(pt[0],pt[1])[0] for pt in path])
        for spd,location,dy,idx,phase in people:
            s0=float(np.interp(location,coords[::-1],along[::-1]) if left else np.interp(location,coords,along))
            off=s0-spd*CUTS["8a"].t0
            moving.append(('Walk'+str(idx),[k,spd,off,dy],1.022 if idx==0 else .997 if idx==1 else .979,phase))
    # 日晷前有连续的横向步道。沿它走向北桥，与桥上东西向通行错开。
    for k,points,speed,spot,idx,seed in [
        ('院内步行·日晷',[(14.42,-17.925),(14.112,-9.771),(13.665,-2.131),(13.919,5.67),(13.837,9.34),(14.107,17.153)],1.274,10.17,6,.413),
        ('院内步行·外廊',[(-15.28,16.564),(-11.124,13.964),(-8.636,11.964),(-7.151,11.328),(-5.672,11.129),(-4.452,11.238),(-3.176,11.681),
                    (-1.108,12.984),(.761,14.157),(2.408,14.631),(4.798,14.292),(8.614,13.542),(12.639,11.44)],1.117,8.937,3,.671)]:
        routes[k]=[[list(JAX.p(x,y,.127 if k.endswith("日晷")else .12641))for x,y in points],False]
        moving.append(('Walk'+str(idx),[k,speed,spot-CUTS['8a'].t0*speed,.0],.992,seed))
    # 东阶前平台进出各一人。位置按台阶投影和前场净宽约束，坡道保留横向净宽。
    dock=base(435,790,16.08)
    for k,points,speed,spot,idx,seed in [
        ('院内步行·进馆',[(70.039,5.801,.117),(68.631,5.492,.114),(64.197,4.075,.113),(60.012,3.318,.105),(53.751,3.343,.105)],1.139,2.117,5,.789),
        ('院内步行·出馆',[(53.749,7.673,.106),(58.694,7.562,.107),(63.117,8.446,.108),(66.358,8.27,.117),(70.768,7.069,.104)],1.239,.838,2,.235),
        ('院内步行·过厅',[(13.12,4.257,4.57),(18.21,4.916,4.57),(24.41,5.032,4.57),(30.294,4.581,4.57),(36.66,4.16,4.56)],1.126,4.149,1,.066)]:
        routes[k]=[[list(dock.p(*p)) for p in points],False]
        moving.append(('Walk'+str(idx),[k,speed,spot-CUTS['8a'].t0*speed,.0],1.037,seed))
    # 紫金楼正门学生从门厅走向西露台。前广场同学向东横过。
    from concourse import landing,jinjiang
    from turnwalk import CYCLES,SCALE,ORIGINAL_SEED
    zj=base(490,358)
    for k,pts0,speed,spot,idx,seed in [
        ('院内步行·紫金出厅',landing(),1.114,1.711,7,ORIGINAL_SEED/CYCLES),
        ('院内步行·紫金前坪',[(-106.733,-54.403,.085),(-102.952,-54.188,.083),(-99.041,-54.107,.083),(-96.676,-52.503,.081),
                      (-91.66,-50.502,.081),(-84.037,-49.717,.083),(-74.659,-50.417,.083)],1.227,3.17,1,.529)]:
        routes[k]=[[list(zj.p(*q))for q in pts0],False]
        moving.append(('Walk'+str(idx),[k,speed,spot-CUTS['5b'].t0*speed,.0],SCALE,seed))
    west=base(690,598,16.38)
    for k,pts0,speed,spot,idx,seed,sz in jinjiang():
        routes[k]=[[list(west.p(x,y,.133))for x,y in pts0],False]
        moving.append(('Walk'+str(idx),[k,speed,spot-CUTS['6d'].t0*speed,.0],sz,seed))
    if '6g'in CUTS:
        gate=base(508,476).at(65.1,-50.3,45.26)
        for k,pts0,speed,spot,idx,seed in [
            ('院内步行·经管向廊',[(-12.884,-21.384),(-8.463,-19.387),(-4.832,-16.837),(-1.046,-13.147),(.383,-12.17)],1.185,6.834,2,.198),
            ('院内步行·经管离院',[(4.341,-12.133),(6.94,-13.777),(11.281,-15.114),(15.377,-16.537),(18.911,-19.633)],1.296,4.781,4,.624)]:
            routes[k]=[[list(gate.p(x,y,.13))for x,y in pts0],False]
            moving.append(('Walk'+str(idx),[k,speed,spot-CUTS['6g'].t0*speed,.0],.983,seed))
    for idx,x,y,a,variation in [(0,10.932,3.041,-2,.941),(7,11.981,3.321,210,.776),(1,4.681,-13.937,129,.781)]:
        # 将对话表演的参考相位挂在日晷镜头首帧。前段剪辑变动时节拍保持不变。
        period=sc.mesh['Student'+str(idx)].meta['stride']
        ref={0:.98209589,7:.58420753,1:.16750307}[idx]
        sc.instance('Student'+str(idx),*JAX.p(x,y,.137),JAX.a+a,1.+.061*(variation-.5),(ref-CUTS['8b'].t0/period)%1.)
    for x,y,z,a in pts:
        xx,yy=JAX.local(x,y)
        if 286.<xx<392 and abs(yy)<21.:z=.112
        k='Student'+str(rng.randrange(9))
        sc.instance(k,x,y,z,a,rng.uniform(.9,1.06),rng.random())
        if rng.random()<.39 and z<.2:
            f=Frame(x,y,a)
            sc.instance('Student'+str(rng.randrange(9)),*f.p(.27,.82),z,a+rng.choice([0,0,-83]),rng.uniform(.88,1.07),rng.random())
    from teaching_passage import walkway_cast,arrivals
    walkway_cast(routes,moving,CUTS['3a'].t0)
    arrivals(routes,moving,CUTS['3a'].t0)
    sc.info['motion']=routes
    curves=Paths(routes)
    for k,anim,scale,seed in moving:
        if anim[0]=='卧龙桥南' and k=='Walk1':
            from greeting import CYCLES
            k='Walk9';seed/=CYCLES
        if anim[0].startswith('文源路步行') and k=='Walk3':k='Walk4'
        x,y,z,a=curves.pose(anim,0.)
        sc.instance(k,x,y,z,degrees(a),scale,seed,anim)
    sc.note('街景行人和骑行',len(moving),'条轨迹')

