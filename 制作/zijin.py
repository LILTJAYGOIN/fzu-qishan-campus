"""N01 门厅。P 矢量157115、157142—175 与 160239，Z2、Z3 对正入口。
建筑局部 Y 朝北，外立面有约半度偏差。照片只支持显示屏位置，显示文案为展示片设置。
"""
from modules import *
from entrances import bed,notice,indoor_lamp
BR='terra'
C=-111.85
def glassrail(g,p,q,h=.99,pitch=1.214):
    x0,y0,z0=p;x1,y1,z1=q
    l=dist(p,q);n=max(1,round(l/pitch))
    def loc(t,v=0):return (x0+(x1-x0)*t,y0+(y1-y0)*t,z0+(z1-z0)*t+v)
    for i in range(n+1):
        g.rod(loc(i/n),loc(i/n,h),.023,'alloy',8)
        for j in [.222,h-.258]:g.rod(loc(i/n,j-.033),loc(i/n,j+.034),.039,'steel',8)
        if i:
            a=(i-1)/n+.028/l;b=i/n-.028/l
            g.quad(loc(a,.091),loc(b,.091),loc(b,h-.072),loc(a,h-.072),'balustrade')
            g.beam(loc(a,h-.072),loc(b,h-.072),.014,.013,'topframe')
    g.rod(loc(0,h),loc(1,h),.036,'chrome',9)
# P 定位两跑轴线。台阶石板、嵌条和扶手收口参照 Z2、Z3，厚度及平台转角为近似。
RUNS=((-52.415,0,16,-.026,3.127),(-43.968,16,14,-.119,3.085))
BASE=.084
LAND=4.407
RISE=(LAND-BASE)/30
GO=.398
FLANK=-108.709
def grip(g,start,end,side,first=True,finish=True):
    # 端柱为扁矩管。玻璃夹和下端基座分别收口，水平段和斜段共柱。
    a,b,c,h=start;u,v,w,H=end
    flat=dist((a,b),(u,v))
    parts=max(1,round(flat/1.269))
    def pt(t):return lerp(start,end,t)
    for j in range(parts+1):
        x,y,z,top=pt(j/parts)
        if j==0 and not first:continue
        if j==parts and not finish:continue
        t=g.at(x,y)
        t.block(0.,0.,z-.014,.154,.14,.033,'slate')
        t.block(0.,0.,z+.004,.137,.13,.04,'chrome')
        t.block(0.,0.,z+.042,.067,.047,top-z-.046,'alloy')
        t.block(-.013*side,-.026,z+.068,.024,.008,top-z-.101,'steel')
        for zz in [z+.213,top-.194]:
            for d in [-1.,1.]:
                t.rod((0.,0.,zz),(.0,d*.076,zz),.014,'steel',7)
                t.rod((-.028,d*.068,zz),(.027,d*.068,zz),.027,'chrome',9)
    for j in range(parts):
        A=pt((j+.037*parts/flat)/parts);B=pt((j+1.-.037*parts/flat)/parts)
        P=(*A[:2],A[3]-.089);Q=(*B[:2],B[3]-.089)
        g.quad((*A[:2],A[2]+.112),(*B[:2],B[2]+.112),Q,P,'balustrade')
        g.beam(P,Q,.013,.011,'filter')
    g.rod((a,b,h),(u,v,H),.035,'chrome',12)
    g.rod((a,b,h+.013),(u,v,H+.013),.03,'bronze',12)
def endcap(g,x,y,z,d):
    # 不锈钢管向下卷回，半径约 8 cm。
    y+=d*.027
    prev=(x,y-.039*d,z)
    for j in range(8):
        a=j*pi/14
        q=(x,y+d*(.054+.086*sin(a)),z+.086*(cos(a)-1))
        g.rod(prev,q,.035,'chrome' if j>0 else 'bronze',10)
        prev=q
    g.tube(x,prev[1],prev[2]-.041,prev[2],.035,'alloy',10)
def stair(g):
    rng=random.Random(732)
    for i,(y,k,n,delta,half) in enumerate(RUNS):
        p=BASE+k*RISE
        s=g.at(C+delta)
        width=min(3.018,half-.102)
        for j in range(n):
            dy=y+GO*j;dz=p+(j+1)*RISE
            # 石材从踏面伸出，下面留一道阴缝。靠近镜头时能看到立板、薄倒角和灰缝。
            s.box(-width,dy,p-.091,width,dy+GO+.001,dz-.044,'stoneGrey',(0,1,3,4))
            s.box(-width,dy-.012,dz-.057,width,dy+.02,dz-.039,'slate')
            cuts=[-width]+[t for t in np.arange(-width+(.415 if j%3==1 else .818),width-.16,.818)]+[width]
            for m,(x0,x1) in enumerate(zip(cuts,cuts[1:])):
                x0+=.002;x1-=.002
                # 前两级雨水浸入较深；换板和接缝的颜色只作小幅调整。
                mat0=('concrete' if rng.random()>.138 else 'pavement')if j>1+i else rng.choice(['pavement','curb','pavement'])
                tip=dy-.024+rng.uniform(-.002,.001)
                s.box(x0,tip,dz-.044,x1,dy+GO,dz-.004,mat0,(0,1,3))
                s.quad((x0,tip,dz-.004),(x1,tip,dz-.004),(x1,tip+.004,dz),(x0,tip+.004,dz),mat0)
                s.flat(x0,tip+.004,x1,dy+GO,dz,mat0)
                s.panel(x1,x1+.004,dy-.002,dz-RISE,dz-.042,'plinth')
            for q in [.039,.061,.083]:s.flat(-width,dy+q-.003,width,dy+q+.004,dz+.002,'slate')
        y1=y+n*GO;e=p+n*RISE
        if not i:
            s.box(-3.036,y1-.02,.014,3.036,RUNS[1][0]+.008,e,'stoneGrey',cap='concrete')
            for yp in [y1+.054,y1+1.043,y1+2.022]:
                s.flat(-3.02,yp,3.02,yp+.008,e+.002,'slate')
            for x in np.arange(-2.443,3.01,.816):
                s.flat(x,y1,x+.008,RUNS[1][0],e+.003,'slate')
        else:s.box(-width,y-.004,.025,width,y1,p-.041,'stoneGrey')
        for side in [-1.,1.]:
            x=side*half
            s.beam((x,y,p+.113),(x,y1,e+.113),.212,.215,BR)
            s.beam((x,y,p+.228),(x,y1,e+.228),.217,.037,'granite')
            s.quad((x+.106*side,y,.04),(x+.106*side,y1,.04),(x+.106*side,y1,e+.126),(x+.106*side,y,p+.126),BR)
            for off in np.arange(.057,y1-y,.0643):
                s.beam((x-.108,y+off,p+.248+off*RISE/GO),(x+.108,y+off,p+.248+off*RISE/GO),.003,.003,'dusk')
            lo=(x,y,p+.242,p+1.161);hi=(x,y1,e+.242,e+1.161)
            grip(s,lo,hi,side,not i,True)
            if not i:
                endcap(s,x,y,p+1.161,-1.)
                # 两跑横向差 93 mm，栏板和底座沿中间休息平台一并过渡。
                yy,_,_,offset,h2=RUNS[1];x2=side*h2+offset-delta
                s.beam((x,y1,(e+.254)*.5),(x2,yy,(e+.254)*.5),.212,e+.213,BR)
                s.beam((x,y1,e+.224),(x2,yy,e+.224),.217,.036,'granite')
                grip(s,hi,(x2,yy,e+.242,e+1.161),side,False,True)
            else:
                # 至上层门前的护栏改为水平。端柱直接落在平台上。
                grip(s,hi,(x,-36.211,e,e+1.161),side,False,True)
                endcap(s,x,-36.211,e+1.161,1.)
    s=g.at(C)
    s.box(-3.28,-38.397,.066,3.28,-34.166,LAND,'granite',cap='concrete')
    s.flat(-3.24,-36.833,3.24,-36.653,4.4078,'slate')
    for t in np.arange(-3.15,3.22,.078):s.flat(t,-36.816,t+.039,-36.676,4.4087,'alloy')
    # 东侧留出独立斜栏。踏步下封边贴到墙，顶部压条排水。
    x=C+RUNS[1][3]+RUNS[1][4]+.108
    low=BASE+16*RISE
    assert FLANK-x>.06 and FLANK-(x-.108+.035)>.13
    s=g.at(x)
    s.beam((.5*(FLANK-x),-43.966,low+.128),(.5*(FLANK-x),-38.396,LAND+.128),FLANK-x,.088,'plinth')
    for y in [-43.88,-42.19,-40.51,-39.04]:
        z=low+.153+(y+43.968)*RISE/GO
        if z>4.254:continue
        s.rod((-.011,y,z),(FLANK-x+.006,y,z),.023,'alloy',8)
        s.block(FLANK-x,y,z-.065,.016,.109,.124,'steel')
def lobby_furniture(s):
    # Z2 露台是宽椅背、细腿的椅子和圆桌。桌芯沿廊道退进，座位在通行面内转向。
    # 朝向为椅背所在方位。实际使用中的摆放有变化，坐标为场景估计。
    for i,(x,y,a,r,seats) in enumerate((
        (-10.342,1.023,22.,.488,[(19,.773),(177,.94),(253,.81)]),
        (-6.276,.177,-17.,.456,[(-12,.79),(89,1.084),(181,.741)]),
        (-3.684,.893,-18.,.442,[(30,.721),(212,.882)]),
        (-.753,.642,-15.,.494,[(-8,.805),(91,.742),(182,1.024),(262,.833)]),
        (2.153,1.172,18.,.439,[(74,.76),(148,.737),(251,1.152)])
    )):
        t=s.at(x,y,a,8.153)
        t.tube(0,0,.001,.031,.293,'jet',17,.239)
        t.tube(0,0,.03,.678,.054,'steel',8,.047)
        t.tube(0,0,.654,.695,.14,'metal',11,.212)
        t.tube(0,0,.69,.719,r-.021,'steel',19,r)
        t.tube(0,0,.718,.739,r,'coffee' if i%3 else 'dark',24,r-.007)
        if i==1:
            # 收起的本子和保温杯。
            t.block(-.129,.061,.74,.208,.292,.025,'slateblue')
            t.block(-.129,.061,.744,.203,.294,.017,'linen')
            t.tube(.152,.208,.738,.907,.043,'steel',9)
            t.tube(.152,.208,.906,.953,.043,'silver',9)
        for j,(az,d) in enumerate(seats):
            u=t.at(*polar(d,az),az+(-17.,4.,13.,-7.,2.,-9.,21.)[(i+3*j)%7])
            m='iron' if i==2 or (i+j)%4==1 else 'jet'
            # 弧形靠背，座架与椅足的真实落点
            for sign in [-1,1]:
                u.rod((-.224,.216*sign,.015),(-.159,.156*sign,.429),.019,m,7)
                u.rod((.227,.21*sign,.015),(.171,.158*sign,.438),.018,m,7)
                u.rod((-.154,.17*sign,.406),(.171,.158*sign,.406),.015,'metal',6)
                u.rod((.162,.157*sign,.38),(.237,.166*sign,.803),.017,'metal',6)
                for lx,ly in [(-.224,.216),(.227,.21)]:u.tube(lx,sign*ly,.0,.027,.026,'tread',7)
            u.block(0.,0.,.414,.409,.437,.04,m)
            u.block(-.007,0.,.451,.424,.46,.033,m)
            for jj in range(7):
                def corner(k,h):
                    t=(k-3.5)/3.5
                    return (.21+.16*(h-.607)-t*t*.08,t*.241,h-.025*t*t)
                u.quad(corner(jj,.593),corner(jj+1,.593),corner(jj+1,.891),corner(jj,.891),m)
                u.rod(corner(jj,.89),corner(jj+1,.89),.017,m,6)
def wall_plate(p,a,b):
    from nameplate import inscription
    p.block(0,0,0,1.204,.056,.886,'chrome')
    p.panel(-.587,.587,-.033,.012,.873,'linen')
    for area in triangles(inscription().simplify(.002)):
        for t in area:
            p.tri(*[(.111+x*.616,-.042,.676+y*.616)for x,y in t],'coffee')
    for r in [.087,.076]:
        for k in range(18):
            u=polar(r,20*k);v=polar(r,20*(k+1))
            p.rod((u[0]-.316,-.044,.674+u[1]),(v[0]-.316,-.044,.674+v[1]),.004,'coffee',4)
    p.write('福',-.316,-.044,.674,.114,'coffee','msyhbd')
    p.write(a,0,-.043,.425,.102,'ink','msyhbd',1.074)
    p.write(b,0,-.043,.289,.113,'ink','msyhbd',1.13)
def soffit(g):
    # 门厅入口屏幕和二层休息廊。入口相对楼梯后退，楼梯正轴保持视线通畅。
    s=g.at(C,-34.36)
    for l,h,n in [(-12.61,-2.276,8),(2.284,3.456,1)]:
        s.box(l,.096,4.204,h,4.14,7.991,'black')
        glazed(s,l,h,.012,4.417,7.175,n,1,'steel',.093,.062,('petrol','gshade','teal','smoked'),1,.0)
        for z in [5.56,6.497,6.983]:s.box(l,-.076,z-.024,h,-.015,z+.026,'alloy')
    for d in [-1.,1.]:
        s.block(d*2.324,-.093,4.401,.384,.458,2.763,'steel')
        s.block(d*2.063,2.019,4.404,.202,4.276,2.822,'pale')
        s.block(d*1.038,-.318,4.406,.116,.173,2.53,'metal')
        glazed(s,min(d*1.12,d*2.173),max(d*1.12,d*2.173),-.305,4.424,6.908,1,1,'steel',.117,.045,('smoked',),1,.0)
        # 一对内开门，实拍合影位置露出深色通道。保留正面小竖框和通高不锈钢把手
        w=s.at(d*1.048,-.269,72. if d<0 else 108.)
        w.panel(.033,1.031,.0,4.442,6.888,'balustrade')
        w.rod((.88,-.129,4.573),(.88,-.129,6.568),.027,'chrome',9)
        for z in [4.822,6.357]:
            w.rod((.88,-.128,z),(.88,.0,z),.014,'steel',8)
        for z in [4.641,5.694,6.652]:w.tube(.029,.0,z,z+.153,.048,'alloy',8)
        for u in [.0,1.021]:
            w.block(u,0,4.406,.058,.057,2.504,'steel')
        for z in [4.425,6.86]:w.block(.53,.0,z,1.062,.061,.081,'steel')
        x=1.232*d
        s.rod((x,-.577,4.579),(x,-.577,6.612),.032,'chrome',8)
        for z in [4.829,6.328]:s.beam((x,-.304,z),(x,-.577,z),.04,.04,'pipe')
    s.box(-2.527,-.357,6.86,2.511,.01,7.22,'steel')
    s.box(-2.192,-.184,4.311,2.173,4.483,4.407,'plaza',cap='stoneGrey')
    s.flat(-1.026,-.094,1.046,.974,4.4089,'coffee')
    s.box(-2.136,-.264,6.943,2.162,4.267,7.153,'pale')
    s.panel(-2.173,2.17,4.288,4.382,7.074,'charcoal')
    glazed(s,-1.694,1.694,4.021,4.457,6.79,4,1,'steel',.081,.061,('night','smoked'),1,0)
    for z in [5.329,5.438]:
        for a,b in [(-12.612,-2.469),(2.511,3.377)]:s.panel(a,b,-.116,z,z+.035,'cobalt')
    for y in [.184,1.811,3.602]:
        for x in [-1.22,.0,1.22]:s.block(x,y,6.889,.64,.135,.066,'light')
    # 门槛嵌入式防滑垫，外露 2 mm；门厅和平台的完成面同高。
    s.block(.0,-.578,4.393,1.994,.872,.016,'tread')
    s.box(-11.963,-1.192,7.114,3.479,4.003,8.153,BR,cap='step')
    s.box(-3.243,-1.345,7.083,3.246,-1.146,8.129,'dark')
    s.panel(-3.15,3.15,-1.362,7.122,8.096,'jet')
    for k in range(8):
        s.block(-2.788+k*.791,-1.378,7.129,.009,.01,.956,'steel')
    for z in [7.11,8.111]:s.block(.0,-1.373,z,6.351,.024,.032,'metal')
    # 单独可编辑的实际字形，位于屏幕最外侧
    r=s.related('N01ID','紫金楼 · 入口屏',kind='detail',src='Z2+Z3',check='入口显示文案按影片设置。非现场固定铭牌。')
    r.write('紫金楼',0,-1.389,7.608,.904,'vern','msyhbd',1.294)
    for i,(a,b) in enumerate([('全国科普教育基地','地矿博物馆'),('国家级工程实践教育中心','上杭教学基地')]):
        p=s.at(-3.21-i*1.284,-.264,z=6.196)
        wall_plate(p,a,b)
    s.box(-12.02,-1.238,8.101,3.477,-1.02,8.207,'metal')
    glassrail(s,(-12.001,-1.166,8.18),(3.43,-1.166,8.18),1.053,1.36)
    glazed(s,-12.535,3.425,3.409,8.143,11.811,13,2,'steel',.094,.071,('smoked','glass','gshade','aqua'),1)
    lobby_furniture(s)
    for y in [-5.19,-2.97,-.16,2.64]:
        s.block(-4.58,y,11.656,16.13,.245,.321,'silver')
        for x in [-10.26,-6.98,-3.137,-.71,2.331]:indoor_lamp(s,x,y,11.645)
    for x in [-12.235,-6.81,-2.47,3.357]:s.block(x,-1.38,11.65,.282,8.009,.331,'silver')

def terraces(g):
    # 东侧前沿与西楼的台阶接到不同标高，正立面下层为带百叶的窗洞。
    g.box(FLANK+.072,-43.644,-.04,-57.39,-37.84,4.152,BR)
    g.box(FLANK+.011,-44.011,-.052,-57.22,-37.816,.442,'plinth')
    g.box(FLANK,-44.078,3.89,-57.02,-37.78,4.321,BR,cap='stoneGrey')
    g.footprint(rect(FLANK,-44.03,-57.24,-38.13),'东段一层前沿',1,4.321)
    block=4.27
    for j in range(12):
        x=-106.494+j*block
        t=g.at(x,-44)
        t.box(-2.133,0,.452,2.133,.454,.926,BR,cap='plinth')
        t.box(-2.133,0,3.417,2.133,.433,3.89,BR)
        w=1.553 if j not in [4,7] else 1.183
        for side in [-1.,1.]:
            t.box(side*w,0,.443,side*2.133,.444,3.53,BR)
        if j in [3,4,9]:
            louvre(t,0,.241,1.031,w*1.966,2.279,17,'topframe')
        else:
            glazed(t,-w,w,.24,.918,3.42,3,1,'steel',.107,.061,('petrol','smoked','night','aqua'),2,.018)
            t.box(-w,.09,2.746,w,.262,2.836,'steel')
            if j in [0,1,6,10]:
                for i in range(11):
                    p=-1.463+.264*i
                    t.box(p,-.104,1.018,p+.039,.078,3.302,'slateblue')
                for z in [1.116,3.264]:t.box(-1.511,-.111,z,1.511,-.064,z+.056,'metal')
        t.box(-1.671,-.123,.874,1.671,.277,.953,'coping')
        if j in [1,5,10]:
            t.tube(2.123,-.103,.097,4.377,.071,'pipe',8)
            for z in [.417,2.019,3.637]:t.tube(2.123,-.103,z,z+.096,.081,'alloy',8)
    for x in [FLANK+.127,-57.244]:g.block(x,-41.049,.02,.237,5.906,4.217,BR)
    g.box(FLANK+.003,-44.018,4.317,-57.162,-43.769,4.538,'granite',cap='step')
    g.box(-57.411,-43.852,4.316,-57.134,-38.103,4.541,'granite',cap='step')
    glassrail(g,(FLANK+.128,-43.894,4.532),(-57.25,-43.894,4.532),.984,1.514)
    glassrail(g,(-57.25,-43.894,4.532),(-57.25,-38.064,4.532),.984,1.473)
    for j in range(8):
        x=-106.51+6.18*j
        g.flat(x,-43.772,x+.119,-38.007,4.324,'slate')
        g.flat(x+.042,-43.772,x+.091,-38.007,4.326,'tile')
        if j in [0,3,4,6,7]:
            bed(g,x+1.675,-42.829,4.322,3.544,.779,.47,j==4)
    g.flat(FLANK+.023,-43.472,-57.312,-43.319,4.327,'slate')
def gardens(g):
    from botany import foliage
    # 台阶左右校友照中的两株常绿树、低篱与裸土。
    s=g.at(C)
    rng=random.Random(17)
    for side in [-1,1]:
        a=3.38*side
        b=side*(16.09 if side<0 else 12.041)
        y=-39.64 if side<0 else -44.161
        t0=min(a,b);t1=max(a,b)
        s.box(t0-.148,-53.36,.006,t1+.143,y,.247,'curb',cap='topsoil')
        s.flat(t0,-53.174,t1,y-.143,.269,'lawn2')
        for k in range(2 if side<0 else 1):
            yn=-51.233+4.28*k
            bed(s,(a+b)*.5,yn,.232,abs(a-b)-.264,1.089,.432,(side,k)==(-1,1))
        bed(s,a+.57*side,-48.177,.252,.91,7.427,.426,True)
        pts=[(5.642,-49.103,'camphor4',.73),(11.68,-46.522,'casia1',.804),(9.329,-41.78,'camphor2',.635)] if side<0 else [(5.397,-48.7,'mango3',.574),(9.524,-47.612,'casia3',.73)]
        for d,v,k,size in pts:
            x=d*side
            from publicrealm import mulch
            mulch(s.at(x,v),.791,'mulch',.269,stable((x,v)))
            if k in s.scene.mesh:
                for kk in [k,k+'_end']:
                    if kk in s.scene.mesh:s.instance(kk,x,v,.271,x*7,(.88*size,.907*size,1.136*size),x+47.)
        for i in range(36):
            x=rng.uniform(t0,t1);v=rng.uniform(-53.,y-.162)
            foliage(s,(x,v,.272),rng.uniform(.064,.182),rng.uniform(0,6.28),rng,['weed','low','camphor','laurel2'],5)
        if 'Bush' in s.scene.mesh:
            for j in range(14):
                s.instance(rng.choice(['Bush','Bush','Garden']),rng.uniform(t0+.436,t1-.49),rng.uniform(-46.73,y-.796),.271,rng.uniform(0,360),rng.uniform(.283,.742),j+side*.1)
    s.flat(-18.745,-58.96,58.54,-39.47,.079,'pavement')
    for x in np.arange(-18.631,58.6,4.05):s.flat(x,-58.94,x+.193,-39.87,.082,'granite')
    for y in [-55.042,-54.591]:
        s.flat(-18.623,y,58.704,y+.177,.083,'stoneGrey')
    for x in [-2.83,2.819]:
        s.tube(x,-54.06,.083,.634,.144,'plinth',8,.107)
        s.tube(x,-54.06,.49,.562,.116,'lines',10)
def make(g,orang,darker):
    # 西楼南翼挑空：保留门廊正中两层净高，首层和四、五层均跨过入口。
    b=vary(darker,body=BR,trim='granite',floorband=.055,hood=.029,ac=.005,style=0,pitch=3.623,sill=.723,ratio=.797)
    t=g.at(-130.78,-38.69)
    w=45.784;d=9.352
    t.footprint(rect(0,0,w,d),'西楼南翼及跨层挑空',5,20.4)
    t.box(0,0,-.18,w,d,.53,'plinth')
    t.box(.34,.51,.456,w-.38,d-.39,4.212,BR,cap='plaza')
    # 南侧上层让出一进室内。屋面和两端进深不变。
    t.box(.354,2.841,12.093,w-.461,d-.415,20.411,BR,cap='roof')
    for x1,x2 in [(.354,.857),(w-.826,w-.461)]:t.box(x1,.446,12.099,x2,2.843,20.409,BR)
    t.box(.354,.429,20.024,w-.461,2.842,20.411,BR,cap='roof')
    t.box(.354,.429,16.09,w-.461,2.842,16.328,BR)
    t.box(.354,.429,12.037,w-.461,2.842,12.268,BR)
    t.box(.0,-.122,11.939,w,d+.067,12.264,BR)
    t.box(.0,-.171,11.936,w,9.177,12.046,'silver')
    window_row(t,w,4.261,.001,vary(b,ratio=.79,frame='alloy',mull=3),13)
    # 内庭一侧
    rear=t.at(w,d,180.)
    for j in range(5):
        window_row(rear,w,4.077,4.077*j,vary(orang,ratio=.77,ac=.14),12,seed=j)
    from northlight import firstbay,southern
    # 双层内缩带、竖向陶砖、分格百叶
    for x,l in [(0,6.383),(22.475,23.309)]:
        side=t.at(x)
        side.box(.37,.395,4.042,l-.364,d-.236,12.13,BR)
        for j in range(2):
            start=7.178 if x>1. else .0
            if start:firstbay(side,j)
            window_row(side.at(start),l-start,3.862,4.232+3.862*j,vary(b,pitch=3.682,ratio=.647,mull=2,ac=.0,edge=.775 if start else 1.13,frame='alloy'),seed=j)
        for xx in [0.,l]:side.box(xx-.018,0,4.12,xx+.018,d-.111,12.015,BR)
        for sign in [-1,1]:
            dd=side.at(.0 if sign<0 else l,d*.5,-90 if sign<0 else 90)
            dd.panel(-d*.5,d*.5,.001,4.102,12.031,BR)
    for j in range(2):
        z=12.262+j*4.072
        window_row(t,w,4.076,z,vary(b,ratio=.776,depth=.262,mull=3,frame='topframe',head=.637),12,use=southern,seed=j)
    for j in range(13):
        x=.991+j*(w-1.982)/12
        t.box(x-.224,-.283,12.096,x+.224,.049,20.391,BR)
        for i in range(2):
            z=12.92+i*4.071
            t.box(x-.056,-.419,z,x+.056,-.247,z+2.942,'grayframe')
            for b0 in np.arange(z+.02,z+2.934,.154):
                t.panel(x-.039,x+.039,-.424,b0,b0+.053,'dark')
    for v in [-1.,1.]:
        edge=t.at(0,d,-90.) if v<0 else t.at(w,0,90.)
        for j in range(5):window_row(edge,d,4.08,4.08*j,vary(orang,body=BR,ratio=.579,ac=.079,edge=.83),2,seed=j)
    t.box(-.123,-.164,20.282,w+.136,d+.145,20.47,BR,cap='rooflight')
    parapet(t,0,0,w,d,20.417,BR,.619,.236)
    for x in [.579,w-1.017]:
        t.tube(x,-.119,.067,20.503,.072,'pipe',8)
    for x in [-108.33,-124.31]:
        g.box(x-.105,-39.293,.217,x+.174,-31.227,4.423,BR,cap='step')
    g.box(-124.326,-39.08,.023,-115.078,-34.004,4.369,BR,cap='plaza')
    # 西露台与门外休息平台有 38 mm 高差。利用栏杆端部和玻璃之间的净宽做石材缓坡。
    g.quad((-115.97,-36.033,4.369),(-115.13,-36.033,4.407),(-115.13,-34.715,4.407),(-115.97,-34.715,4.369),'concrete')
    for y in (-36.033,-34.715):
        g.tri((-115.97,y,4.369),(-115.13,y,4.369),(-115.13,y,4.407),'stoneGrey')
    louvre(g,-119.53,-39.094,.7,3.12,2.421,16,'iron')
    glassrail(g,(-124.209,-39.015,4.367),(-115.287,-39.015,4.367),1.039)
    for x in [-122.69,-117.61]:
        g.block(x,-39.139,.124,1.618,.101,3.552,'topframe')
        glazed(g,x-.751,x+.748,-39.211,.48,3.531,2,2,'metal',.067,.05,('blue','smoked','teal'))
    stair(g)
    soffit(g)
    terraces(g)
    gardens(g)
def east(g,orang,darker):
    # 校图、卫星底图及 P 的 160239 共同确认东段也有天井。按总图折线围合。
    b=vary(orang,body='dusk',trim='terra',ratio=.78,mull=4,pitch=3.632,ac=.075,floorband=.071,hood=.153,style=0)
    blockhouse(g,-67.075,-31.943,30.987,12.576,5,20.369,b,ends=vary(darker,ac=.052,pitch=3.74),label='东楼南翼',plant=0)
    blockhouse(g,-67.096,-5.112,30.992,17.777,5,20.36,vary(b,ratio=.649),ends=darker,label='东楼北翼',door=2,plant=1)
    blockhouse(g,-61.692,-19.812,20.066,11.973,5,20.353,b,ends=vary(b,ratio=.524,ac=.11),label='东楼东段',plant=1,blank=(0,2))
    g.flat(-82.578,-25.719,-71.631,-13.577,.109,'tile')
    g.box(-80.77,-23.112,.089,-74.06,-15.467,.532,'plinth',cap='lawn')
    if 'Bush' in g.scene.mesh:
        for i in range(5):g.instance('Bush',-79.793+.891*i,-21.14+1.21*i,.537,70*i,1.082,4.49+i)
    corridor(g,(-84.982,-31.699),(-82.564,-31.699),5.576,4.136,16.38,True,3,'latte','roof',0)
    corridor(g,(-85.01,-9.408),(-82.46,-9.408),6.632,4.102,16.306,False,3,'stone','rooflight',0)
    corridor(g,(-84.95,-19.682),(-81.662,-19.682),11.94,4.011,20.363,False,4,'terra','roof',0)


# 总图 P74567—74577 直径约 6 米的树冠，图示为行列关系。树干沿铺装边界退到步行净带北侧。
# 开口对准南阶。树种按校内香樟、秋枫形冠和入口照估算，须实地确认。
CURBTREES=[
 (74574,-131.74,-59.79,'camphor3',.874),(74575,-125.72,-59.70,'camphor0',.778),
 (74576,-119.72,-59.69,'casia2',.674),(74577,-101.69,-59.58,'camphor1',.837),
 (74567,-95.67,-59.22,'camphor5',.795),(74568,-89.67,-59.21,'camphor4',.882),
 (74569,-83.65,-59.12,'mango0',.659),(74570,-77.64,-59.11,'camphor2',.68),
 (74571,-71.64,-59.10,'camphor3',.859),(74572,-65.70,-58.99,'camphor6',.804),
 (74573,-59.70,-58.98,'casia0',.841)]
def stair_planting(sc):
    """局部草面、篱脚和树池。前排左、右各一本近球状常绿树，按入口返校照配植。"""
    from publicrealm import mulch
    rng=random.Random(187415)
    u=rng.uniform;ch=rng.choice
    f=base(490,358).at(C)
    g=sc.new('ZUnder','06 紫金、机械与北门','紫金楼南阶 · 树下蕨类与低篱',f,kind='environment',
             src='Z2+zn8101',check='两侧低篱及分叉乔木参考合照。林下品种、范围和落叶分布为估计。')
    for side in (-1,1):
        end=16.08 if side<0 else 12.04
        rear=-39.94 if side<0 else -44.424
        roots=[(5.642,-49.103),(11.68,-46.522),(9.329,-41.78)] if side<0 else [(5.397,-48.7),(9.524,-47.612)]
        lines=[(3.534,-51.233,end-3.635,1.082,False),
               (3.553,-48.181,.819,7.191,True)]
        if side<0:lines.append((3.536,-46.953,end-3.651,1.066,True))
        blocked=[]
        for x0,y,w,h,red in lines:
            row=rect(x0,y-h*.5,x0+w,y+h*.5)
            nursery=row.difference(sh.union_all(blocked))
            blocked.append(row.buffer(.086))
            for i,x in enumerate(np.arange(x0+.118,x0+w-.011,.241)):
                for j,b in enumerate(np.arange(y-h*.5+.123,y+h*.5-.026,.256)):
                    a=x+u(-.049,.055);v=b+u(-.054,.042)
                    if not sh.contains_xy(nursery,a,v):continue
                    mix=sin(.872*a+.523*v)+sin(a*2.047-v*.181)
                    variant=rng.randrange(4) if red else (6 if mix>.688 else ch([4,4,5,5,7,8,9]))
                    scale=.773+.046*mix+u(-.04,.071)
                    g.instance('Parterre'+str(variant),side*a,v,.459,u(0,360),(.926,.971,scale),u(0,36.))
        # 草皮中间留矮草面，叶丛由树周的水分与光照决定，不将花园全部塞满。
        zone=rect(3.61,-53.042,end-.167,rear).difference(sh.union_all(blocked))
        excluded=sh.union_all([Point(*p).buffer(.218) for p in roots])
        zone=zone.difference(excluded)
        sh.prepare(zone)
        for x,y in roots:
            for j in range(11):
                t=u(.0,tau)
                r=u(.43,1.33)
                a=x+r*cos(t);b=y+r*sin(t)
                if not sh.contains_xy(zone,a,b):continue
                shade=ch(['Chip0','Chip1','Mondo1','Mondo4','Shed1'])
                g.instance(shade,a*side,b,.284,u(0.,360.),u(.458,.981),u(0.,16.))
        counts=round(zone.area*2.49)
        for i in range(counts):
            a=u(3.64,end-.174);b=u(-53.017,rear)
            if not sh.contains_xy(zone,a,b):continue
            coverage=sin(2.71*b+.527*a)+sin(a*2.002-1.518*b)+.697*sin(.986*a+4.998*b)
            near=min(hypot(x-a,y-b)for x,y in roots)
            if coverage<-.751 and near>1.05:continue
            if near<1.334 or (coverage>1.231 and i%7==0):
                # 极低土包、潮土和细碎落叶。
                r=u(.19,.517)
                mulch(g.at(side*a,b),r,ch(['soil','topsoil','mulch']),.222,374376+i)
                g.instance(ch(['Chip2','Chip4','Shed2','Shed0']),side*a,b,.275,u(0,360),u(.42,.833),u(0,13.))
            count=rng.randrange(3,10) if coverage>1.191 else rng.randrange(1,4)
            clump=ch(['Mondo1','Mondo2','Mondo4','Mondo1','Patch2']) if near<1.516 else ch(['Mondo0','GrassB','Patch2','Patch2','Patch1'])
            for j in range(count):
                q=a+u(-.511,.527);w=b+u(-.331,.432)
                if not sh.contains_xy(zone,q,w):continue
                r=u(.37,.871)
                h=r*(u(.674,1.15) if near<1.04 else u(.146,.452))
                g.instance(clump,side*q,w,.271,u(0,360.),(r,r*u(.636,1.11),h),u(0,47.))

def streetgarden(sc,plant):
    stair_planting(sc)
    from publicrealm import mulch
    f=base(490,358)
    g=sc.new('ZFore','06 紫金、机械与北门','紫金楼南广场 · 树穴、花境与非机动车',f,kind='environment',
             src='P+Z2+Z3+B1',check='参考总图 P74567—74577 行列、门前树和低篱。退至铺装边缘。品种、树龄、车位、停放和排水口为估计。')
    rng=random.Random(371413);u=rng.uniform;ch=rng.choice
    def inst(k,x,y,h,r):
        g.instance(k,x,y,h,u(0.,360.),r,u(0.,1.))
    sites=[]
    for i,(pid,x,mark,k,size) in enumerate(CURBTREES):
        x+=u(-.063,.097)
        y=-56.43+.0037*(x+120.)+u(-.091,.089)
        sites.append([pid,round(x,3),mark,round(y,3),k,size])
        s=g.at(x,y)
        if i==0:s.box(-1.26,-1.183,-.135,1.32,1.174,.081,'pavement')
        # 花岗岩短边树池。留一道排水口，泥面低于路缘上口。
        t=1.021 if i in (0,3,4,7)else .934
        s.box(-t,-.762,-.055,t,.762,.118,'plinth',cap='topsoil')
        for d in [-1,1]:
            s.block(d*(t+.047),.0,.079,.104,1.717,.11,'curb',cap='concrete')
            for j in range(2):
                s.block((j-.5)*t,d*.807,.078,t-.006,.104,.109,'curb',cap='concrete')
        s.block(.514,-.861,.087,.16,.006,.054,'steel')
        mulch(s,.814,'mulch',.118,pid)
        s.instance(k,u(-.068,.086),u(-.038,.082),.136,u(0,360),(size,u(.84,1.005)*size,u(.903,1.052)*size),u(0,1))
        p=sc.mesh[k].inst[-1]
        plant.append((*p[:3],size,k))
        for j in range(rng.randrange(9,24)):
            a=2.4*j+u(-.3,.28);dist=u(.41,.718)
            inst(ch(['Mondo1','Mondo0','Mondo2','Patch1','Patch2','GrassB']),x+cos(a)*dist,y+.83*sin(a)*dist,.121,u(.39,.91))
        if i%4==0:inst('Ixora0',x-.64,y+.24,.121,.395)
        inst(ch(['Chip1','Chip2','Chip4']),x,y,.131,.743)
        for j in range(2+i%3):
            inst(ch(['Shed1','Chip0','Shed0','Chip2']),x+u(-1.55,1.48),y+u(.94,1.414),.086,u(.417,.94))
    sc.info['N01front']=dict(alignment='P74567-74577',rows=sites)
    # 上下两级连贯的园林。贴地枝条打破过于整齐的色块，外缘留出铺装。
    for side in (-1.,1.):
        left,right=((-16.06,-3.399) if side<0 else (3.402,12.011))
        x0,x1=C+left,C+right
        y0,y1=-53.173,(-39.789 if side<0 else -44.341)
        for j in range(103 if side<0 else 74):
            x=u(x0,x1);y=u(y0,y1)
            if j%3==0:x=ch([x0,x1])+u(-.056,.078)
            elif j%3==1:y=ch([y0,y1])+u(-.064,.123)
            else:y=-51.812+u(-.41,.083)
            r=u(.312,.789)
            for h in range(1+rng.randrange(3)):
                inst(ch(['Mondo0','Mondo1','Patch2','GrassB','Mondo4','Shed2','Chip2']),x+u(-.233,.226),y+u(-.13,.127),.278,r*u(.783,1.169))
        for j in range(23):
            x=ch([x0+.41,x1-.451]) if j%3 else u(x0+.65,x1-.64)
            y=u(y0+.56,y1-.68) if j%3 else u(-52.331,-51.647)
            k=ch(['Scrub1','Scrub0','Bush','Ixora1','Boug2','Scrub0'])
            inst(k,x,y,.27,u(.293,.625))
        for j in range(13):
            inst(ch(['Chip1','Shed1','Shed2']),u(x0,x1),-53.51-u(.0,.422),.085,u(.386,.788))
    # 东段侧墙下的明沟和雨箅。空场内只停放几辆非机动车。
    g.box(-98.684,-44.926,.076,-59.279,-44.773,.089,'slate')
    for j in range(6):
        ax=-98.632+j*6.39
        g.flat(ax,-44.908,ax+5.738,-44.781,.091,'paver')
        g.flat(ax+5.747,-44.918,ax+6.357,-44.768,.094,'dark')
        for j in range(18):
            x=ax+5.764+j*.033
            g.flat(x,-44.921,x+.015,-44.765,.096,'metal')
    for x,y,i,a in [(-96.247,-46.581,6,87.),(-95.174,-46.428,2,102.),(-93.867,-46.744,7,94.),
                    (-90.515,-46.538,0,-93.),(-89.477,-46.588,3,89.),(-78.326,-46.372,4,76.),(-76.93,-46.427,1,112.)]:
        g.instance('Bike'+str(i),x,y,.081,a,u(.942,1.054),u(0.,1.))
    g.instance('Litterbin',-98.641,-45.681,.085,0.,.951,u(0.,1.))
    return plant

