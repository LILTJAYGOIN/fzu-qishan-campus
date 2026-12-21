"""路网及道路构件。平面单位 m，车道基准 -0.05，缘石 +0.07。"""
from baseplan import *
from modules import glazed
from shapely.ops import substring
ST='11 路网与街具'
PL='12 园林与水岸'
BD='13 外围补景'
FAR='14 山地和天际线'
LIFE='15 校园生活'
ROAD=-.058
WALK=.059
WZ=-1.25
def clipped(a,b):return sh.difference(a,b,grid_size=.007)
def outline(r,w):return r.difference(r.buffer(-w))
def simple(p,t=.039):return p.simplify(t).buffer(0)
def strut(g,a,b,r,m):g.rod(a,b,r,m,6)
def furniture(sc):
    # -Y 指向灯臂，X 沿路
    g=sc.new('Lantern',ST,'弯臂路灯',template=True)
    g.tube(0,0,.005,.28,.24,'charcoal',7,.19)
    g.tube(0,0,.25,6.14,.109,'topframe',8,.066)
    g.tube(0,0,.4,.58,.113,'whiteframe',7)
    for j in range(4):
        a0=j*pi/8;a1=a0+pi/8
        g.rod((0,-1.31+1.31*cos(a0),6.14+1.31*sin(a0)),(0,-1.31+1.31*cos(a1),6.14+1.31*sin(a1)),.067,'topframe')
    g.rod((0,-1.31,7.45),(0,-1.83,7.45),.057,'topframe')
    g.block(0,-2.02,7.33,.33,.87,.18,'steel')
    g.block(0,-2.02,7.294,.31,.78,.05,'light')
    g=sc.new('Walklight',ST,'步行道庭园灯',template=True)
    g.tube(0,0,-.081,.096,.215,'topframe',12,.194)
    g.tube(0,0,0,3.763,.086,'steel',12,.059)
    g.tube(0,0,.094,.552,.168,'black',10,.093)
    for z,r,R in [(.17,.174,.176),(.526,.126,.095),(2.883,.073,.08),(3.512,.061,.096),(3.568,.102,.119),(3.633,.121,.149),(3.681,.159,.176)]:
        g.tube(0,0,z,z+.061,r,'charcoal' if z>.18 else 'steel',12,R)
    g.tube(0,0,3.723,4.271,.151,'halogen',8,.264)
    for j in range(8):
        a=j*pi*.25
        p=cos(a);q=sin(a)
        g.rod((.157*p,.157*q,3.691),(.274*p,.274*q,4.259),.014,'iron',5)
    g.tube(0,0,3.739,3.793,.165,'charcoal',8,.182)
    g.tube(0,0,4.194,4.213,.266,'steel',8,.272)
    g.tube(0,0,4.237,4.279,.281,'charcoal',8,.309)
    g.tube(0,0,4.269,4.307,.347,'iron',8,.332)
    g.tube(0,0,4.302,4.459,.332,'charcoal',8,.063)
    g.tube(0,0,4.452,4.526,.048,'steel',8,.023)
    g.block(0,-.087,.184,.137,.018,.243,'metal')
    for x in [-.114,.114]:
        for y in [-.114,.114]:
            g.tube(x,y,.071,.119,.018,'silvergrey',6)
    g=sc.new('Bollard',ST,'花岗岩止车石',template=True)
    g.tube(0,0,0,.6,.17,'ash',9,.146)
    g.tube(0,0,.6,.74,.144,'curb',9,.05)
    g.tube(0,0,.43,.465,.166,'traffic',9)
    g=sc.new('Litterbin',ST,'分类垃圾桶',template=True)
    for x,m in [(-.269,'deepblue'),(.269,'green')]:
        g.box(x-.245,-.22,0,x+.245,.22,.8,m,cap='dark')
        g.flat(x-.16,-.16,x+.16,.16,.812,'jet')
        g.panel(x-.096,x+.096,-.225,.4,.56,'linen')
    g.block(0,0,.8,.075,.41,.25,'dark')
    g.block(0,0,1.01,1.14,.62,.066,'topframe')
    from automotive import furniture as roadside
    roadside(sc,ST)
    g=sc.new('Manhole',ST,'窨井盖',template=True)
    g.tube(0,0,-.005,.004,.43,'iron',16)
    g.tube(0,0,.003,.009,.386,'steel',16)
    for y in (-.11,.0,.11):g.flat(-.247,y,.247,y+.038,.012,'topframe')
    g=sc.new('Crossing',ST,'人行横道标牌',template=True)
    g.tube(0,0,0,3.6,.058,'alloy',6)
    g.block(0,0,2.61,.923,.09,.924,'deepblue')
    g.tri((-.38,-.052,2.71),(.38,-.052,2.71),(0,-.052,3.442),'white')
    g.panel(-.23,.239,-.062,2.77,2.796,'steel')
    for x in [-1,1]:
        g.beam((0,-.064,2.98),(.121*x,-.064,2.8),.039,.051,'black')
        g.beam((-.024,-.064,3.1),(.115*x,-.064,2.99),.039,.043,'black')
    g.beam((0,-.064,2.93),(-.041,-.064,3.15),.052,.074,'black')
    g.block(-.056,-.067,3.126,.086,.078,.087,'black')
    g=sc.new('Ribbon',ST,'路灯竖旗',template=True,style=7)
    g.rod((0,0,5.89),(0,1.03,5.89),.026,'alloy')
    g.rod((0,0,3.73),(0,1.03,3.73),.026,'alloy')
    for i in range(7):
        def pt(i,j):return (.119*sin(i*.83+j*.16),.16+.111*i,3.75+j*.301)
        for j in range(7):g.quad(pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1),'vermilion' if j else 'scarlet')
    for z in [.0,.335,.67,1.01]:g.block(-.036,.453,4.16+z,.09,.146,.158,'chalk')
def pave(sc,st):
    furniture(sc)
    S=graph()
    raw={k:s.L.buffer(s.width*.5,join_style='round',quad_segs=5)for k,s in S.items()}
    shdr={k:s.L.buffer(s.width*.5+s.foot,join_style='round',quad_segs=5)for k,s in S.items()}
    full=union(list(raw.values()))
    st.street=full=simple(full.buffer(1.8,quad_segs=4).buffer(-1.8,quad_segs=4),.032)
    st.road=outer=simple(union(list(shdr.values())).buffer(1.4,quad_segs=3).buffer(-1.4,quad_segs=3))
    st.raw=raw;st.shdr=shdr
    islands=[];st.medians={};st.passages=[]
    for k,s in S.items():
        if s.corridor<.001:continue
        clips=union([q.buffer(1.73,quad_segs=4)for name,q in raw.items() if k!=name and q.distance(s.L)<s.corridor+6.2])
        axes=s.L.difference(clips)
        island=union([substring(l,s.corridor*.7,l.length-s.corridor*.7).buffer(.5*s.corridor,quad_segs=8)for l in lineparts(axes)if l.length>s.corridor*1.95])
        # 文源路的横道穿过绿带，落地式安全岛。留与斑马线同轴的步行口和侧缘圆角。
        if k in ('wen','wenE'):
            for t in {'wen':[161.],'wenE':[19.,102.]}[k]:
                x,y,a=next(sample(s.L,20000,t));q=Frame(x,y,a)
                r=s.corridor*.5
                if not island.intersects(q.poly(rect(-2.21,-r,2.21,r))):continue
                island=clipped(island,q.poly(rect(-2.397,-r-1.,2.397,r+1.)))
                st.passages.append((x,y,a,r,s.width*.5,s.foot))
            island=island.buffer(-.337,quad_segs=3).buffer(.337,quad_segs=3)
        islands.append(island);st.medians[k]=island
    median=union(islands)
    st.carriage=asphalt=clipped(full,median)
    st.walks=walks=clipped(outer,full)
    streetmap={k:[s.label,round(s.L.length,1),s.width,s.foot,s.corridor,s.level] for k,s in S.items()}
    sc.info['roads']=streetmap
    g=sc.new('Rd01',ST,'机动车道、自行车道与路缘',kind='environment',src='P+B1+M+ds05',check='主干道取图面双边，院落辅路与排水详部按使用关系估算。车道线和分色待核。')
    cut=S['ice'].L.buffer(4.64,cap_style='flat')
    from arcfront import patch
    vr,vw=patch(asphalt,walks)
    st.redrawn=(vr,vw)
    g.prism(clipped(vr,cut),-.32,ROAD,'retaining','road')
    # 横道出口切出缓坡。坡段按实际路缘高差独立铺装，不让路缘穿过。
    ramps=[]
    for x,y,a,r,half,fw in st.passages:
        for d in [-1,1]:
            q=Frame(x,y,a).at(0,d*half,0 if d>0 else 180)
            ramps.append(q.poly(rect(-2.617,-.152,2.617,1.982)))
    slot=union(ramps)
    walkcut=cut.union(slot)
    g.prism(clipped(vw,walkcut),-.25,WALK,'plinth','paver')
    curb=vw.intersection(vr.buffer(.215,quad_segs=4))
    g.polygon(clipped(curb,walkcut),WALK+.013,'curb')
    # 行道树带与红色步道
    g=sc.new('Rd02',ST,'植栽中央带与步道分色',kind='environment',src='P+M+ds05')
    g.prism(median,-.2,.16,'curb','hedges')
    g.polygon(outline(median,.34),.18,'pale')
    g.prism(median.buffer(-.45),.16,.32,'lawn2','grassdark')
    Lred=union([raw[k]for k,s in S.items()if s.cycle and s.level<2])
    red=walks.intersection(Lred.buffer(2.46)).difference(full.buffer(.36,quad_segs=4))
    # 北门的红色慢行面在进闸前收口。S6 两侧都标铺砖，东门房前不能穿墙画红线。
    from northgate import forecourt
    throat=forecourt(sc,ST,st)
    red=clipped(red,slot.union(throat))
    g.polygon(red,WALK+.008,'trail')
    g.polygon(outline(red,.088),WALK+.016,'paint')
    g=sc.new('Rd03',ST,'交通标线与横道',kind='environment',src='P+ds01+ds05',nocast=True)
    edg=outline(asphalt,.335).difference(outline(asphalt,.20))
    mk=union([shdr[k]for k,s in S.items()if s.marked])
    g.polygon(edg.intersection(mk),ROAD+.011,'paint')
    st.cross=[];st.lamps=[];st.lanes={}
    # 直向推进段及弧道转角。斑马线从分隔带出口两头设置
    zs={'wen':[36.,161.],'wenE':[19.,102.],'west':[13.,184.,311.,477.,636.],'east':[51.,174.,311.,392.],
       'qJ':[63.,116.,283.],'north':[19.,141.,224.,298.],'north2':[25.],'hill':[20.],'tail':[26.],
       'core3':[108.],'armE':[32.],'armW':[75.],'cityW':[751.,1340.],'underJ':[73.]}
    for k,s in S.items():
        u=s.width*.5
        if not (s.marked or k in zs):continue
        n=1 if s.corridor<.01 else 2
        inter=union([q.buffer(.9,quad_segs=3)for name,q in raw.items() if name!=k and s.L.distance(q)<u+2.1 and S[name].width>4.3])
        painted=inter
        if k in zs:
            spans=[]
            for t in zs[k]:
                if t>s.L.length-5:continue
                x,y,a=next(sample(s.L,20000,t))
                if Point(x,y).distance(inter)<2.15:continue
                j=g.at(x,y,a)
                spans.append(j.poly(rect(-3,-u,4,u)))
                st.cross.append([x,y,a,u])
                for sig in [-1,1]:
                    for yc in np.arange(.39 if n==1 else s.corridor*.5+.58,u-.21,.82):
                        j.flat(-1.71,yc*sig-.207,1.64,yc*sig+.207,ROAD+.016,'lines')
                    inn=(.25 if n==1 else s.corridor*.5+.32)
                    j.flat(-3*sig,-inn*sig,-2.72*sig,-sig*(u-.37),ROAD+.014,'lines')
                    j.instance('Crossing',-2.81*sig,-(u+.71)*sig,WALK,-90 if sig>0 else 90,.86)
            if spans:painted=painted.union(union(spans))
        if not s.marked:continue
        sh.prepare(painted)
        if n==1:
            if s.level==0 and k in ('west','east','qJ'):
                mid=s.L.buffer(.086,cap_style='flat').difference(painted)
                g.polygon(mid,ROAD+.012,'traffic')
                if u>5:
                    for d in (-1,1):
                        b=s.L.offset_curve((u-1.41)*d).buffer(.069,cap_style='flat')
                        g.polygon(clipped(b,inter),ROAD+.014,'paint')
            else:
                for x,y,a in sample(s.L,5.67,1.34,1.3):
                    if not painted.contains(Point(x,y)):g.at(x,y,a).flat(-1.44,-.075,1.44,.075,ROAD+.014,'traffic')
        elif s.width>18:
            for sig in [-1,1]:
                for x,y,a in sample(s.L,7.8,2.3,1.7):
                    j=g.at(x,y,a);yc=sig*(s.corridor*.25+.5*u)
                    if not painted.contains(Point(j.p(0,yc))):j.flat(-1.63,yc-.081,1.63,yc+.081,ROAD+.014,'lines')
    # 漏水篦子、窨井、灯杆。以交叉口和建筑净距过滤。
    g=sc.new('Rd04',ST,'路灯节点、树池和排水',kind='environment',src='ds01+L4+F1',check='灯型和位置按道路宽度分组。')
    rng=random.Random(371)
    hold=st.built.buffer(.62).union(st.lakes.buffer(.18))
    sh.prepare(hold);sh.prepare(full);sh.prepare(walks);sh.prepare(outer)
    for k,s in S.items():
        u=s.width*.5
        h=s.level
        if h==2 and s.L.length<54.:continue
        if k in ('w3','toGate','toGateS'):continue  # 嘉锡楼前坪按实景布置，不能沿车道中线放灯
        for d in [-1,1]:
            if h==2 and d==1:continue
            pitch=[28.6,32.,31.,39.][h]
            for x,y,a in sample(s.L,pitch,7.34+(2 if d<0 else 0),4.2):
                t=g.at(x,y,a)
                p=t.p(0,d*(u+min(.8,s.foot*.53)))
                if full.contains(Point(p))or hold.contains(Point(p)):continue
                if any(dist(p,v)<4.9 for v in st.lamps):continue
                st.lamps.append(p)
                high=h!=2
                z=1.27 if h==3 else (1.04 if h==0 else .9)
                g.instance('Lantern' if high else 'Walklight',*p,WALK,a+(180 if d<0 else 0),z if high else 1.)
                if h==0 and rng.random()<.39:
                    g.instance('Ribbon',*p,WALK,a+(180 if d<0 else 0),z,rng.random())
                t.instance('Grate',.12,(u-.54)*d,ROAD)
                if rng.random()<.26 and h<2:t.instance('Manhole',.77,(u-2.14)*d,ROAD)
                if h<2 and rng.random()<.25:
                    q=t.p(1.87,d*(u+s.foot-.39))
                    if walks.contains(Point(q)) and not hold.contains(Point(q)):t.instance('Litterbin',1.87,d*(u+s.foot-.39),WALK,0 if d>0 else 180)
    # 中央花带外缘连续浅色块
    for name,p in st.medians.items():
        if S[name].level==3:continue
        for pp in polygons(p):
            for j,(x,y,a) in enumerate(sample(pp.exterior,1.133,.18,.662)):
                if name in ('wen','wenE'):
                    t=g.at(x,y,a)
                    dy=.132 if pp.contains(Point(t.p(0,.132))) else -.132
                    if not pp.covers(t.poly(rect(-.511,dy-.126,.511,dy+.126))):continue
                    mat=['curb','pavement','pavement','stoneGrey','concrete','pavement','curb'][(j+int(abs(x*2.431)))%7]
                    t.box(-.552,dy-.139,.147,.552,dy+.139,.197+.004*(j%3),mat)
                else:g.at(x,y,a).flat(-.58,-.104,.58,.1,.19,'porcelain')
    # 主干路方向箭头，箭杆和两片箭羽
    for k,ss in [('wen',[53.,119.]),('wenE',[35.]),('west',[34.,148.,231.,339.,451.]),('east',[93.,211.,290.]),('qJ',[39.,140.])]:
        s=S[k];w=s.width
        offset=s.corridor*.25+w*.25
        for d in [-1,1]:
            for pos in ss:
                x,y,a=next(sample(s.L,20000,pos+d*6))
                t=g.at(x,y,a if d>0 else a+180).at(0,-offset*(.76 if w>20 else 1))
                t.polygon([(-2.11,-.14),(.84,-.14),(.81,-.66),(2.65,0),(.81,.66),(.84,.14),(-2.11,.14)],ROAD+.018,'lines')
    from publicrealm import furnishings
    furnishings(sc,st)
    sc.note('道路',len(S),'条',len(st.lamps),'处灯位')

