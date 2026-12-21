"""北门、边界院落，以及取景所需外围环境。"""
from streets import *
from modules import *
def admin(sc):
    g=sc.building('O01',BD,'北山行政楼 · 南座与会议厅',base(650,873,16.55),'P+B1+L4','南座平面取总图，五至六层，北翼高度据东面航拍估算','在绿线以外，围合庭院和西会议厅补景。西侧细部未核。','C')
    b=Bay('cloud','ivory','topframe',('blue','smoked','petrol'),pitch=3.56,ratio=.51,sill=.81,head=.6,mull=2,hood=.085,floorband=.08,ac=.01,depth=.36,edge=.91,quality=1)
    blockhouse(g,-50.85,-10.58,30.76,23.82,3,14.78,vary(b,pitch=4.7,ratio=.61),label='西会议厅',plant=1,door=0)
    blockhouse(g,-23.,-13.37,25.3,10.66,4,16.74,b,label='南座西跨',plant=0)
    blockhouse(g,3.11,-15.6,31.53,15.06,6,24.14,b,label='入口',door=0,plant=1)
    blockhouse(g,37.92,-19.3,39.88,15.71,5,20.36,vary(b,ratio=.44,pitch=3.05),label='南座东跨',plant=0)
    for x in [-6.,5.3]:
        g.block(x,-24.81,.11,1.,3.98,15.62,'ivory')
    g.box(-7.71,-27.36,15.34,7.44,-22.,16.13,'cloud')
    g.stairs(0,-30.,14.3,7,.154,.41)
    g=sc.building('O02',BD,'北山行政楼 · 北座、东西跨廊',g,'P+B1+L4','北座分为三段，局部退台，约五层','非拍摄主体。朝湖一侧格栅和机房根据航拍推算。','C')
    blockhouse(g,-16.89,17.32,42.55,15.7,5,20.71,b,label='北座西段',plant=0)
    blockhouse(g,11.55,17.16,15.5,16.17,5,21.21,b,label='北座中段',plant=1)
    blockhouse(g,26.8,3.8,15.81,32.24,6,24.32,vary(b,ratio=.66),label='东座',plant=0)
    blockhouse(g,42.,5.05,16.47,14.86,4,16.66,vary(b,ratio=.81),label='东翼',plant=0,ends=vary(b,ratio=.83))
    corridor(g,(-16.,-9.),(-16.,10.74),8.12,4.34,17.14,True,3,'cloud','roofdark',3,'glass')
    g.box(-23.,-10.87,-.11,24.37,11.2,.051,'paver',cap='plaza')
    for x in [-6,9.1]:
        g.box(x-4.21,-5.,.05,x+5.1,5.,.29,'curb',cap='lawn')
    for k in range(2):
        g.box(32.+k*13.5,-30.,0.,37.+k*13.5,-26.9,3.6,'cloud',cap='rooflight')

def gates(sc):
    zone='06 紫金、机械与北门'
    from northgate import entry
    entry(sc,zone)
    # 道路尽端小型设备用房，在既有院落保留独立标识
    g=sc.new('Gbc',ST,'校界围墙和院区矮栏',kind='environment',src='P+B1',check='断续低矮墙线与门岗衔接，按现状边界位置推算，局部被乔木遮挡。')
    for v in [[(125.13,898.41),(65.,638.),(355.,364.)],[(382.562,340.11),(568.,158.),(589.,148.),(610.,150.),(630.,171.),(778.,645.)],[(130.,926.),(151.,1102.),(182.,1254.)],[(786.,712.),(926.,1149.)]]:
        L=smooth(v,16.)
        for a,b in zip(L.coords,list(L.coords)[1:]):
            g.beam((*a,.093),(*b,.093),.338,.44,'plinth')
            for z in [.41,1.83]:g.beam((*a,z),(*b,z),.105,.091,'steel',False)
        for x,y,a in sample(L,3.92):
            g.at(x,y,a).block(0,0,.12,.32,.38,1.89,'slab')
            for j in range(1,10):
                g.at(x,y,a).block(.392*j,0,.36,.044,.045,1.47,'steel',faces=(0,2))
    g=sc.new('Gwx',ST,'文源路西端进出校口',kind='environment',src='M+B1+P',check='从校内侧向西。车辆分流和刷卡设施位置估算，未见站房施工图。')
    f=base(122.,914.,16.58)
    for y in [-1,1]:
        t=g.at(f.x,f.y,f.a).at(0,y*12.9,0)
        t.box(-3.12,-1.25,-.07,3.12,1.25,.17,'curb')
        t.box(-2.11,-1.12,.17,2.11,1.12,.961,'charcoal')
        t.box(-2.16,-1.142,.935,2.16,1.142,1.007,'alloy')
        t.box(-2.091,-1.09,1.,2.091,1.09,2.818,'greenGlass')
        t.box(-2.62,-1.45,2.816,2.62,1.45,3.34,'steel',cap='roof')
        t.box(-2.636,-1.457,2.852,2.636,1.457,2.895,'silver')
        t.box(-2.638,-1.461,3.286,2.638,1.461,3.36,'alloy')
        t.box(-2.521,-1.338,3.356,2.521,1.338,3.368,'roof')
        for x in (-2.31,-1.87,-.527,.322,1.317,2.061):
            t.block(x,0,3.367,.064,2.671,.034,'roofdark')
        for q,d in enumerate((4.22,2.24,4.22,2.24)):
            u=t.at(*[(0,-1.12),(2.11,0),(0,1.12),(-2.11,0)][q],90*q)
            cols=4 if q%2==0 else 2
            for i in range(cols+1):
                x=d*(i/cols-.5)
                u.block(x,0.,.99,.082,.132,1.848,'alloy')
                u.block(x,-.074,1.038,.038,.031,1.69,'metal')
                u.block(x,-.008,.21,.022,.036,.69,'steel')
            for z in [.249,.96,1.997,2.706,2.797]:
                u.block(0.,-.018,z,d,.066,.057,'alloy')
            for i in range(cols):
                x=d*((i+.5)/cols-.5)
                u.block(x,0.,2.116,d/cols-.079,.044,.531,'petrol')
                if (q+i+y)%4==0:
                    for k in range(8):u.block(x,-.056,1.653+k*.043,d/cols-.118,.03,.029,'sash')
                u.block(x,-.013,1.062,d/cols-.139,.042,.901,'teal' if (i+q)%3 else 'smoked')
                u.block(x-.094,-.041,1.066,.029,.022,.888,'alloy')
                u.block(x-.135,-.067,1.21,.058,.074,.141,'topframe')
            for x in [-d*.389,d*.409]:
                u.block(x,-.081,2.97,.219,.039,.113,'dark')
                u.block(x,-.112,3.007,.182,.031,.054,'winter')
        # 朝校内的门扇、止水条与合页，同原有台座。
        door=t.at(2.11,0,90)
        door.block(-.514,-.049,.19,.937,.186,1.921,'metal')
        door.block(-.514,-.152,.998,.831,.037,.936,'greenGlass')
        for a in (.242,.633):door.block(-.514,-.157,a,.839,.028,.334,'steel')
        for ht in (.437,1.813):door.block(-.952,-.151,ht,.047,.048,.114,'chrome')
        door.block(-.169,-.182,1.013,.132,.048,.049,'silver')
        door.block(.557,-.104,1.203,.24,.026,.321,'white')
        for j in range(6):door.block(.557,-.119,1.257+.036*j,.17,.008,.007,'grayframe')
        door.block(.557,-.118,1.476,.218,.009,.032,'deepblue')
        pipe=t.at(-2.186,y*.97)
        pipe.rod((0,0,.226),(0,0,2.869),.043,'grayframe',9)
        for k in [.39,1.221,2.311]:pipe.block(.026,0,k,.147,.11,.038,'steel')
        for j in range(4):
            b=t.at(2.34,-y*(1.66+.81*j),0 if y==1 else 180)
            b.block(0,0,-.047,.271,.313,.93,'steel')
            b.block(0,0,.019,.331,.347,.098,'dark')
            b.block(0,0,.699,.281,.321,.112,'traffic')
            b.block(0,0,.642,.279,.317,.022,'whiteframe')
            b.block(0,0,.859,.29,.324,.051,'alloy')
            b.block(.129,.0,.347,.028,.211,.256,'metal')
            for k in range(5):b.block(.146,0,.376+k*.043,.018,.137,.019,'dark')
            b.block(0,0,.925,.216,.245,.047,'topframe')
            b.block(.07,0,.974,.043,.197,.113,'ink')
            b.block(.094,0,1.036,.009,.083,.021,'frond')
            for x in (-.123,.123):
                for yy in (-.126,.126):b.rod((x,yy,.116),(x,yy,.153),.014,'chrome',6)

def districts(sc,st):
    from terrain import farz,hillring
    rng=random.Random(6565);u=rng.uniform
    st.cityblocks=[];st.citypave=[]
    g=sc.new('Out01',BD,'西侧生活区 · 阳台式宿舍、食堂与校外边界',kind='environment',src='M+B1+L4+hg05',check='绿线外，临学府路宿舍楼列和食堂按校图位置关系。更远部分按航拍补轮廓，非逐栋实测。')
    P=union([st.road.buffer(.61),SITE.buffer(.27),st.lakes,st.built.buffer(1.),hillring])
    sh.prepare(P)
    def dorm(f,w=45.,d=14.,n=6,model=1,tint=0):
        h=n*3.36+.79
        p=f.poly(rect(-w*.5,-d*.5,w*.5,d*.5))
        if p.intersects(P) or any(p.distance(q)<3.12 for q in st.cityblocks):return False
        s=g.at(f.x,f.y,f.a)
        st.cityblocks.append(p);st.citypave.append(p.buffer(2.13))
        s.box(-w*.5-1.94,-d*.5-2.12,-.21,w*.5+1.94,d*.5+2.12,.03,'paver')
        m=rng.choice(['dorm','dorm2','distant4','distant3','distant','distant']) if not tint else 'distant4'
        s.block(0.,0.,-.22,w,d,h+.19,m,cap='roof')
        s.block(0.,0.,h-.03,w+.66,d+.83,.41,'cloud',cap='rooflight')
        if model==1:
            b=rng.choice(['slab','buffgrey','porcelain','peach','libshadow'])
            nb=max(3,round((w-6.14)/3.77))
            for k in [0.,180.]:
                a=s.at(0,0,k)
                for i in range(n):
                    z=i*3.36+.29
                    a.box(-w*.5,-d*.5-1.62,z,w*.5,-d*.5+.02,z+.198,'ivory',faces=(0,1,3,4,5))
                    a.box(-w*.5,-d*.5-1.57,z+.17,w*.5,-d*.5-1.41,z+.93,b,faces=(0,1,3,4))
                    a.panel(-w*.5+1.,w*.5-1.,-d*.5-.018,z+.91,z+2.96,'gshade' if i%2 else 'glass')
                for i in range(nb+1):
                    x=-w*.5+2.+(w-4.)*i/nb
                    a.block(x,-d*.5-.75,.0,.32,1.69,h+.013,'cloud')
                a.block(-w*.39,-d*.5-.71,0.,4.38,1.61,h+.89,'dorm2')
                for j in range(n):a.panel(-w*.39-1.31,-w*.39+1.31,-d*.5-1.548,3.36*j+.96,3.36*j+2.57,'topframe')
                a.block(-w*.39,-d*.5-.37,h+.39,5.23,5.21,1.85,'cloud',cap='roof')
            if tint:
                for j in range(2):
                    s.block(0.,(d*.5-2.26)*(-1 if j else 1),h+.33,w*.83,4.23,.68,'cobalt')
        elif model==2:
            for a in [0.,180.]:
                t=s.at(0,0,a)
                for j in range(n):
                    t.block(0,-d*.5-.1,j*3.36+1.2,w*.93,.21,1.66,'aqua')
                for j in range(8):t.block((j-3.5)*w/8,-d*.5-.3,0.,.41,.941,h-.04,'ivory')
            s.tube(w*.22,0,h,h+1.83,5.47,'ivory',32,4.9)
        else:
            for a in [0.,180.]:
                t=s.at(0,0,a)
                for x in [-.36*w,.0,.36*w]:
                    t.block(x,-d*.5-.8,0,4.84,1.74,h+.67,'distant4')
                for j in range(n):
                    t.block(0,-d*.5-.35,j*3.36+.42,w-1,.59,.64,'cloud')
                t.block(w*.22,0,h+.2,7.31,7.38,2.62,'distant2')
            # 生活区高层两端的实墙、竖向楼梯窗与水箱
            for a in [90,-90]:
                t=s.at(0,0,a).at(0,-w/2)
                t.box(-d*.496,-.054,-.12,d*.497,.24,h+.43,'pale')
                t.block(d*.155,-.212,.02,.238*d,.461,h+.53,'ivory')
                t.block(-d*.297,-.231,.02,.136*d,.511,h+.435,'libshadow')
                for v in [-d*.441,-d*.148,d*.32,d*.435]:
                    t.block(v,-.173,.0,.164,.263,h+.44,'cloud')
                for v in range(n):
                    z=3.36*v
                    glazed(t,-d*.182,-d*.027,-.154,z+.943,z+2.55,2,1,'dark',.084,.069,('gshade','smoked','blind'),1,.027)
                    t.panel(d*.12,d*.189,-.452,z+1.36,z+2.48,'gshade')
                    t.box(d*.244,-.47,z+.311,d*.49,-.02,z+.68,'ivory')
                    t.block(-d*.391,-.257,z+.342,.839,.413,.66,'ac')
                t.block(0,1.49,h,6.725,3.411,1.21,'pale',cap='slate')
                t.tube(0,1.74,h+1.11,h+2.97,1.025,'coping',12)
        return True
    # 临街楼排。横向略偏北，随学府路转角收窄。每个位置通过校内外边界检查。
    for v0 in (788.,813.,839.,867.,893.):
        u0=21.+(v0-790)*.162
        for j in range(3):dorm(base(u0-j*53.1,v0+j*11.,11.3),46.+j*1.8,13.84,6)
    for v0 in (1018.,1046.,1074.,1107.,1136.,1163.):
        u0=50.+(v0-1018)*.158
        for j in range(3):dorm(base(u0-j*54.1,v0+j*9.,10.),47.,14.,6,1,j==2)
    dorm(base(37.,979.,13.),59.28,28.4,3,2)
    dorm(base(-16.,994.,13.),38.2,22.4,3,2)
    for j in range(4):dorm(base(-97.+4*j,796.+j*43.,16.31),43.21,17.26,17,3)
    for i in range(3):
        for j in range(11):dorm(base(-141.-59*i+j*4.,727.+j*37.2+i*14.6,17.41),52.,14.36,6,1,True)
    for i in range(3):
        for j in range(6):dorm(base(-22.21-56.38*i+j*4.6,597.11+j*29.+i*14.1,14.6),56.15,16.4,5,1)
    for i in range(7):
        dorm(base(-63.-48.5*i,526.+i*19.,20.),42.,21.,4+i%3,2)
    g=sc.new('Out02',BD,'外围球场、南侧教学区和山脚小楼',kind='environment',src='M+L4+hg05',check='范围外轮廓与体量按校图和远照片简化。')
    # 远处球场和体育馆，南方湖中建筑
    s=base(198.,1243.,10.)
    g.at(s.x,s.y,s.a).box(-63,-161,-.165,53,118,-.059,'paver')
    for j in range(4):
        t=g.at(s.x,s.y,s.a).at(-42.+j*21.4,89.)
        t.flat(-10.,-17.,10.,17.,-.041,'courts')
        t.flat(-7.5,-14.,7.5,14.,-.03,'track')
        t.flat(-7.5,-.091,7.5,.1,-.018,'lines')
        for sig in [-1,1]:t.block(0,sig*13.4,-.1,.187,.159,3.33,'white')
        st.citypave.append(t.poly(rect(-10.,-17.,10.,17.)))
    dorm(base(161.,1240.,9.61),79.,64.,5,2)
    dorm(base(238.2,1238.,9.61),53.2,29.,4,2)
    dorm(base(788.26,1110.71,27.11),42.,16.,13,3)
    dorm(base(857.41,1056.71,27.11),48.,18.,11,3)
    for j in range(5):dorm(base(686.+j*33.,1271.-j*20.,36.93),43.,22.,6,2)
    # 院墙外为花坛、人行道和供城市街廓定位的道路
    for p in ([(3.,565.),(68.,941.),(106.,1191.)],[(-72.,657.),(-41.,879.),(7.,1241.)],
             [(-167.,611.),(-96.,1288.)],[(-287.,739.),(11.,656.)],[(-221.,925.),(85.,850.)],[(-237.,1144.),(95.,1078.)]):
        l=lin(p)
        q=clipped(l.buffer(5.76,quad_segs=3),union(st.cityblocks).buffer(.16).union(st.road))
        g.prism(q,-.149,-.068,'paver','road2')
        st.citypave.append(q)
    gen_city(sc,st,g)
    sc.note('外围近景建筑及场地',len(st.cityblocks))

def gen_city(sc,st,g):
    from terrain import farz,hillring
    rng=random.Random(8743);u=rng.uniform
    cores=[];belt=[]
    clip=SITE.buffer(20.3).union(hillring).union(st.road.buffer(.4)).union(st.lakes.buffer(2.41)).union(union(st.cityblocks).buffer(1.)).union(st.built.buffer(1.27))
    sh.prepare(clip)
    # 近郊沿路、村落和高层组团。参数为画面外缘量级，不作为楼栋数量统计。
    ground=sc.new('Out03',FAR,'周边道路与近郊绿带',kind='environment',src='M+hg05+L4',check='仅补景，城市街区按不同方位的密度和轮廓推算。')
    for k,(arg,N,nx,ny,sx,sy,H,style) in enumerate([
        ((-390,684,43.),8,3,2,52.,55.,13.,1),((-182,712,43.),9,2,3,49.,53.,10.,1),
        ((-446,525,43.),13,2,2,52.,58.,12.,1),((-669,757,14.),12,3,2,55.,79.,9.,0),
        ((596,976,16.),13,3,2,57.,72.,8.,2),((665,690,16.),9,2,1,42.,71.,15.,1),
        ((712,465,16.),15,3,2,55.,62.,9.,1),((725,193,16.),14,3,2,68.,66.,14.,2),
        ((862,-125,16.),23,2,2,55.,73.,6.,1),((994,-466,16.),10,3,2,49.,77.,23.,2),
        ((-1170,713,33.),12,3,2,64.,73.,18.,2),((-1021,-243,19.),13,2,2,57.,76.,17.,2),
        ((-1137,-473,19.),10,3,2,62.,68.,21.,2),((-1182,194,19.),14,3,2,61.,71.,13.,2),
        ((-180.,1268.,20.),12,2,2,59.,63.,15.,2),((380.,1410.,18.),6,3,2,64.,84.,21.,2)]):
        x,y,a=arg;f=Frame(x,y,a)
        for j in range(nx):
            for v in range(ny):cores.append([f.at(sx*(j-(nx-1)/2),sy*(v-(ny-1)/2)),N,H,style])
    # 各组建筑避让近景。远侧居住区三类群体，高度与开间成组变化。
    for d in range(0,360,9):
        r=u(1090.,1760.)
        x,y=polar(r,d)
        if x<-340. and y<-100. and d%18==0:continue
        orient=rng.choice((13.,17.,23.,38.))+u(-4.,6.)
        f=Frame(x,y,orient)
        floors=rng.choice([4,5,6,7,8,15,18,21,23,25,29])
        nx=rng.choice([2,3,4,6]);ny=rng.choice([2,3])
        for i in range(nx):
            for j in range(ny):
                cores.append([f.at((i-nx*.5)*65.,(j-ny*.5)*72.),floors,u(11.,24.),2 if floors>12 else 1])
    for j in range(128):
        x,y=polar(u(1700.,3850.),u(0,360.))
        f=Frame(x,y,u(5.,43.))
        h=rng.choice([3,4,5,6,8,10,13,16,21,26,30])
        for i in range(rng.randrange(5,18)):
            cores.append([f.at((i%5)*65.,(i//5)*84.),h,u(11,24),3])
    c=np.array([(f.x,f.y)for f,_,_,_ in cores])
    z=farz(*c.T)
    bins=defaultdict(list)
    far_groups=[
        sc.new('City'+str(i),FAR,'周边片区与远处天际线 · '+q,kind='environment',src='DEM+L4+hg05+SW',check='城市轮廓补景，宅楼、厂房的层数与平面均非可核实模型。',nocast=i>=4)
        for i,q in enumerate(['东','北','西','南','远城'])]
    for j,(f,n,d,style)in enumerate(cores):
        x,y=f.x,f.y;r=hypot(x,y)
        if z[j]>28 or r<656.:continue
        w=u(24.,38.) if n>12 else u(28.,48.)
        if r<1100.:
            p=f.poly(rect(-.53*w,-.6*d,.53*w,.6*d))
            if p.intersects(clip):continue
        key=(int(x//48),int(y//48))
        if any(hypot(x-t[0],y-t[1])<.46*(t[2]+w)+4.4 for a in [-1,0,1]for b in [-1,0,1]for t in bins[(key[0]+a,key[1]+b)]):continue
        bins[key].append((x,y,w))
        if r<1050.:st.cityblocks.append(p)
        h=max(4.8,n*u(2.89,3.52)+1.27)
        ig=int(((degrees(atan2(y,x))+45)%360)//90)if r<1360 else 4
        b=far_groups[ig].at(x,y,f.a,float(z[j]))
        m=rng.choice(['distant','distant2','distant3','distant4','distant5','dorm2'])
        from skyline import tower
        tower(b,w,d,h,n,r,style,m,j)
        rng.choice(['roof','rooflight','plinth','slate'])
        if r<1360.:
            width=w+11.71
            t=ground.at(x,y,f.a)
            t.flat(-width*.5,-d*.5-6.,width*.5,d*.5+6.,-.038,'paver')
    sc.info['skyline']=sum(len(v)for v in bins.values())


    # 远处不留齐刷刷的方形屋脚。每个大街廓下低层沿街建筑、树带和侧路承接。
    apron=sc.new('Out04',FAR,'外围低层建筑、道路和院落',kind='environment',src='hg05+L4+SW',check='低层承接远城与林带。距中心约一公里以外按航拍密度补景。',nocast=False)
    aux=[]
    for j,(f,n,d,sty)in enumerate(cores):
        if hypot(f.x,f.y)<910. or z[j]>17.:continue
        w=u(38.,55.)
        for k in range(3 if j<525 else 2):
            t=f.at(u(-34.,34.),rng.choice([-1,1])*u(24.,42.),rng.choice([0.,.0,90.,.0]))
            a,b=t.x,t.y
            if hypot(a,b)<865:continue
            key=(int(a//48),int(b//48))
            if any(hypot(a-x,b-y)<.4*w+6. for i in [-1,0,1]for v in [-1,0,1]for x,y,w in bins[(key[0]+i,key[1]+v)]):continue
            if hypot(a,b)<1290. and clip.distance(Point(a,b))<20.:continue
            aux.append([t,rng.choice([3,4,4,5,6,7]),u(19.,37.),u(10.,14.)])
            bins[key].append((a,b,22.))
        if j%2==0:
            pad=apron.at(f.x,f.y,f.a,float(z[j]))
            pad.box(-29.,-37.91,-3.9,29.,36.,.37,'distant2',cap='gravel')
            pad.flat(-29.,-37.5,29.,-31.1,.412,'road2')
            pad.flat(22.91,-34.8,28.3,35.48,.426,'road2')
    coords=np.array([(t.x,t.y)for t,_,_,_ in aux])
    zz=farz(*coords.T)
    for i,(t,h,w,d)in enumerate(aux):
        g=apron.at(t.x,t.y,t.a,float(zz[i]))
        m=rng.choice(['distant','distant3','distant4','dorm','dorm2'])
        g.block(0.,0.,-5.21,w,d,h*3.41+5.21,m,cap=rng.choice(['roof','roofdark','paver','slate','plinth']))
        g.block(w*.241,0,h*3.41,6.21,d*.7,2.16,'pale',cap='roof')
    # 城外树线由固定的立体分枝串接，不用朝向镜头的贴片
    from skyline import canopy
    canopy(sc,FAR)
    points=[]
    for d in np.arange(894.,2670.,22.19):
        for a in np.arange(0,tau,24.38/d):
            x=d*cos(a)+u(-13.,13.);y=d*sin(a)+u(-13.,13.)
            if d>1760. and rng.random()<.52:continue
            if d<1250. and clip.distance(Point(x,y))<14.01:continue
            points.append((x,y))
    zz=farz(*np.array(points).T)
    for (x,y),h in zip(points,zz):
        if h>76.:continue
        sc.instance('Crown'+str(rng.randrange(9)),x,y,h-.71,u(1.,360.),(u(.85,1.68),u(.91,1.63),u(.48,1.04)),u(.0,1.))

