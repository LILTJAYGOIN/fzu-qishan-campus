"""西侧各院与公共教学区。局部坐标见 measure.py 生成的 g_west、g_class、g_civil。"""
from modules import *
WEST='03 文源路与第一学科群'
CLASS='04 公共教学区'
CIVIL='05 土木、建筑与益清湖'
def west(sc):
    f=base(150,750,16.53)
    # 主要开间与窗洞。实验翼开间较窄，东端楼梯外露，前后三栋各有错层。
    sand=Bay('latte','ivory','silver',('aqua','glass','smoked','greenGlass','gshade','blind'),3.36,.815,.91,.52,.36,3,.18,.19,.21,.84,True,2,.008,True)
    band=vary(sand,body='linen',trim='cloud',glass=('blue','petrol','teal','aqua'),pitch=3.67,ratio=.94,mull=4,ac=.078,screen=True)
    pale=vary(sand,body='ivory',trim='whiteframe',ac=.11)
    from firstgroup import across_group,labs
    from jiaxi import east_hall,portal_frame
    from firstgarden import quadrangles
    across_group(sc,WEST,f,sand,band,pale)
    labs(sc,WEST,f,sand)
    quadrangles(sc,WEST,f)
    east_hall(sc,WEST,f,sand)
    ash=vary(band,body='stone',trim='ivory',ratio=.73,pitch=3.59,screen=False,ac=.13)
    g=sc.building('W10',WEST,'化学学院 · 东中楼',f,'P+M+O+S42','P39611—39617、39631，中央5层凸窗、两端4层和较低的背翼。层高估计','窗墙、空调外机和通院门厅。局部楼梯开口估算','B')
    import chemwest
    chemwest.build(g,sand)
    g=sc.building('W11',WEST,'杨鸿耀楼 · 化学学院东北实验楼',f,'P+M+O+S42+CH1+CH2+SW+SW1','5层。图签 H2 21.60 m。端墙按 SW01 和 SWNEW07 定比。机房超出部分依照片估计',
                  '跨廊、P 图 40415 至 40433 台阶、南面外机。东墙竖字下半据命名补足。北面楼梯间据 SWNEW05、06。下层窗洞、排风设备位置与背面开间为估计','B')
    lab=vary(sand,body='honey',ratio=.889,pitch=3.68,ac=.67,trim='pale',hood=.079,frame='alloy')
    # P42_641、jxgE01 中向庭院的面是通铺黄砖。水平大带在楼层之间中断，白梃只在窗洞内。
    court=vary(lab,hood=.0,floorband=.0,tall=False,depth=.169,frame='silvergrey',lips=False)
    rows=[vary(court,mull=i) for i in (4,4,4,4,3)]
    from yanglou import build as yanglou
    yanglou(g,lab,ash,rows)
    s=g.at(54.848,60.894,90)
    # P 39634—39636。地上一层与台阶顶相接，门廊后退，廊下不能再叠一组雨棚。
    blockhouse(g,38.66,61.41,11.62,12.3,1,3.72,vary(ash,ratio=.531),label='内厅底层',door=-1,plant=0,cap=False)
    blockhouse(g,35.017,61.41,4.334,12.3,1,8.41,vary(ash,ratio=.54),label='内厅二层',z=3.648,door=-1,plant=0,ground=False)
    g.box(37.123,55.219,7.348,44.57,67.711,8.337,'stoneGrey',cap='roof')
    s.flat(-11.856,-26.424,11.406,21.952,.1628,'paver')
    from entrances import chemistry
    chemistry(s)
    s.box(-11.2,7.645,.14,11.2,21.992,3.902,'plinth',cap='step')
    from chemistry import finish
    finish(s)
    from fittings import labsupply
    labsupply(s)
    g.footprint(rect(38.118,49.119,58.712,72.22),'入口柱廊',2,8.42)
    g=sc.new('W15',WEST,'第一学科群侧翼与室外通道',f,kind='environment',src='P+M+B1')
    for y in [-5.52,36.18,80.72]:
        corridor(g,(18.54,y),(33.89,y),5.24,3.94,15.98,True,3,'honey','roof',1)
    from westcourt import labcourt
    labcourt(g,sand)
    blockhouse(g,-56.18,14.55,11.13,19.09,2,8.34,vary(sand,body='beige',ratio=.51),label='西端低跨',door=1,plant=0)
    blockhouse(g,-63.142,74.133,3.038,15.913,1,4.63,vary(sand,ratio=.76),label='西侧器材室',door=3,plant=0)
    pergola(g,(30.03,-12.98),(30.03,88.84),3.74,3.11,6.8)
    portal_frame(g)
    g=sc.building('W12',WEST,'化学化工实验教学中心 · 南楼',f,'P+M+S42+SW','P 5层。实景玻璃端部和连体关系','遮阳网格与白框外挑。与新楼相接部分按方案补齐','B')
    blockhouse(g,-30.16,132.36,61.74,23.91,5,21.32,vary(band,body='buff',trim='honey',pitch=4.1,screen=False),ends=band,door=0,plant=3)
    g=sc.building('W13',WEST,'化学化工实验教学中心 · 北楼',f,'P+M+S42+SW','P 5层，局部4层。玻璃宽度由照片比例推算','白色边框和透蓝玻璃格。背立面按同组窗列估算','B')
    blockhouse(g,5.27,168.25,57.31,15.18,5,21.43,vary(sand,body='buff',ac=.022),ends=band,plant=2)
    g.box(-20.45,158.97,4.38,22.43,160.94,18.5,'cloud')
    glazed(g,-20,22,158.88,5.,17.87,30,6,'metal',.16,.11,('greenGlass','teal','aqua'),2,.009)
    for x in [-19.44,-5.65,8.22,21.78]:g.block(x,159.65,0,.69,.73,4.47,'ivory')
    corridor(g,(-12.8,144.17),(-12.8,161.42),9.27,4.18,17.33,True,3,'cloud','roof',2)
    shaowu(sc,f)

def shaowu(sc,f):
    # 方案第 63 页主网横向 6600 mm；第 73、74 页的 8.4、36、59.4、65.4 m
    g=sc.building('W14',WEST,'邵武楼 · 综合实验楼',f.at(19.44,119.64),'S63+S73+SW+SW1','方案地上15层。主网6.6 m，屋面59.4 m，顶层构架65.4 m。非竣工实测','实拍 SWNEW05 至 07 修订窗洞、转角黑带、三层跨桥、东向百叶和橙色遮阳肋。南侧轴数、细部尺寸、背立面及设备规格暂估','B')
    cl=Bay('porcelain','cloud','steel',('smoked','petrol','gshade','blue','navy'),2.2,.76,1.01,.91,.24,2,0,0,0,.8,False,1,.007)
    fins=vary(cl,pitch=2.06,mull=1,ratio=.476,screen=True)
    def stack(x0,y0,x1,y1,n,tag,lo=8.4,skip=()):
        w=x1-x0;d=y1-y0;H=8.7+(n-2)*3.9
        s=g.at((x0+x1)*.5,(y0+y1)*.5)
        s.footprint(rect(-w*.5,-d*.5,w*.5,d*.5),tag,n,H+6)
        s.box(-w/2+.42,-d/2+.42,lo-.51,w/2-.42,d/2-.42,H,'charcoal',cap='roof')
        s.box(-w/2,-d/2,lo-.54,w/2,d/2,lo+.05,'silver')
        for k,(p,l) in enumerate(sides(s,w,d)):
            if k in skip:continue
            from shaowu_face import skin
            if skin(p,l,k,tag,H):continue
            bays=round(l/2.2)
            for i in range(n-2):
                z=lo+3.9*i
                if n==15 and i==7:
                    glazed(p,0,l,.34,z,z+1.75,bays,1,'black',.135,.085,('navy','night','smoked'),1,.001)
                    p.box(0,0,z+1.76,l,.48,z+3.91,'porcelain')
                else:window_row(p,l,3.9,z,fins if k%2 or i>=n-4 else cl,n=bays)
            p.box(0,0,H-.37,l,.38,H+6.,'porcelain')
            if k==0 or k==1:
                for x in np.linspace(1.,l-1.,bays):
                    p.box(x-.133,-.16,H+.19,x+.133,.04,H+5.81,'steel')
                    p.box(x+.27,-.21,H-4.,x+.47,.085,H+6.,'whiteframe')
            if n==15:
                for side in (0,l-1.23):
                    p.box(side,-.09,lo-.24,side+1.23,.07,H+5.98,'porcelain')
        for x in np.arange(-w/2+3.42,w*.5-1.95,6.6):
            s.tube(x,0,H,H+5.03,1.87,'metal',12,1.48)
        if n==15:
            s.box(-w*.5,-d*.5,H+5.74,w*.5,d*.5,H+6.0,'rooflight')
            for x in np.linspace(-w*.5+1.,w*.5-1.,bays):
                s.box(x-.57,-d*.26,H+6.,x+.57,d*.26,H+6.055,'vent')
    stack(0,0,55.1,17.3,15,'南翼')
    stack(10.74,33.62,55.1,50.24,15,'北翼')
    stack(10.74,17.28,33.34,33.63,15,'核心',skip=(0,2))
    stack(-13.9,0,0,17.3,7,'退台副楼',skip=(1,))
    for x0,x1,y0,y1 in [(-13.9,55.1,0,17.36),(10.74,55.1,33.58,50.24),(10.74,38.5,17.,33.6)]:
        g.box(x0+1.32,y0+1.36,0,x1-2.22,y1-.84,8.55,'slate')
        glazed(g,x0+1.34,x1-2.21,y0+1.3,.25,7.88,round((x1-x0)/1.41),3,'steel',.18,.09,('smoked','night','petrol'),1,.014)
        for x in np.arange(x0+.64,x1+.44,6.6):
            g.block(x,y0+.73,.0,.68,1.1,8.44,'cloud')
            g.block(x,y1-.74,.0,.68,1.1,8.46,'cloud')
        if y0>2:g.box(x0,-1.16+y0,3.35,x1,y0+1.27,3.6,'peach')
    g.box(45,12.93,7.25,56.37,47.4,18.02,'porcelain')
    s=g.at(56.41,13.49,90)
    from shaowu_face import screen,high_link,campus_entry
    screen(s)
    campus_entry(g)
    for x in [1.12,10,21,31]:s.block(x,2.54,.03,.74,1.13,7.35,'cloud')
    portals(s.at(15.3,5.3),12.75,.28,5.89,'',True,'metal')
    g.box(53,17.2,37.,55.15,33.66,45.17,'night')
    glazed(g.at(55.29,17.22,90),0,16.36,0,36.86,45.67,11,3,'metal',.25,.12,('smoked','night','petrol'),1,0)
    corridor(g,(46.17,17.24),(46.17,33.68),7.56,44.95,65.04,True,5,'ivory','rooflight')
    high_link(g)
    g.box(55.01,-.17,37.44,55.31,7.8,65.37,'porcelain')
    g.at(55.37,4.86,90).write('邵武楼',0,-.13,57.76,2.44,'ink','simkai',1.28,True)
    corridor(g,(-20,10.61),(.4,10.61),5.82,5.22,20.31,True,4,'cloud','rooflight',2)
    corridor(g,(13,45),(7,45),5.18,6.1,14.2,True,2,'ivory','rooflight')
    g.flat(-15.7,-7.,62.,54.,.102,'plaza')

def teaching(sc):
    ochre=Bay('buff','ivory','grayframe',('smoked','petrol','blue','glass','blind','gshade'),3.7,.678,1.02,.74,.37,3,.207,0,.012,.91,False,2,.007,True)
    short=vary(ochre,pitch=2.64,ac=0,mull=2,ratio=.53,edge=2.91,hood=.095,style=1)
    from teaching_wings import build,local
    for code,name in [('T01','西三'),('T02','西二'),('T03','西一'),('T05','东一')]:
        g=sc.building(code,CLASS,'公共教学楼 · '+name,local(code),'P+M+O+S42+T1+T2+T3+midA05','总图 5 层。P77342、77329、77354、47739、159064。端面凸墙及窗数按 T1',
              '首层进深门廊、沿翼白线、楼梯间、顶层小窗。窗帘、连通方式及屋面雨盖与检修设施推定。','B')
        build(g,code,name,ochre)
        if code=='T02':
            blockhouse(g,-6.8,-29.86,34.21,8.66,1,5.31,vary(ochre,ratio=.62),13.59,label='后勤斜附房',door=0,plant=0,roof='rooflight')
            blockhouse(g,0,-21.64,14.36,13.54,1,4.597,vary(ochre,ratio=.64),label='后勤附房前部',plant=0,roof='rooflight',cap=False)
            from teaching_annex import tower
            tower(g)
            t=g.at(-15.95,-23.46)
            skin_roof(t,-8.12,-4.99,7.84,7.77,3.54,4.46,'lightGlass','alloy',16,5)
            for y in [-4.61,7.16]:
                for x in [-7.98,-.1,7.48]:t.block(x,y,0,.24,.24,3.89+y*.073,'ivory')
        if code=='T03':
            blockhouse(g,-16.18,-29.02,14.49,14.58,1,4.958,vary(ochre,ac=0.),14.1,label='辅助用房',plant=0,roof='rooflight',cap=False)
            from teaching_annex import framehouse
            framehouse(g)
    g=sc.new('T09',CLASS,'西区架空楼廊与入口雨棚',kind='environment',src='P+T1+T2+M')
    from teaching_passage import overpass,paving
    overpass(g)
    paving(g)
    import midcourt
    midcourt.build(sc,CLASS,ochre)
    public_arc(sc,ochre)


def public_arc(sc,ochre):
    # 作图折线沿总图 47159、47186、47574、47613。每条内外墙都有窗洞。
    out=vary(ochre,body='buff',ratio=.679,edge=.49,pitch=3.46,mull=3,trim='buffgrey',floorband=.143,hood=.155,style=2)
    inner=vary(out,body='honey',trim='pale',ratio=.812,style=0,ac=.084)
    def stripwall(g,chainA,chainB,N,H,label,z=0):
        shell=Polygon(chainA+chainB[::-1]).buffer(0)
        g.footprint(shell,label,N,H,z==0)
        g.prism(shell.buffer(-.46,join_style=2),z,H,out.body,'roofdark',bottom=True)
        g.prism(shell.buffer(.18,join_style=2),H-.05,H+.168,'honey','roofdark',bottom=True)
        g.prism(shell.buffer(.052,join_style=2).difference(shell.buffer(-.22,join_style=2)),H+.11,H+.85,'buff','eave')
        if z:g.prism(shell,z-.36,z+.03,'pale','stone',bottom=True)
        else:g.prism(shell.buffer(.03),-.18,.46,'plinth')
        for side,chain in enumerate([chainA,[chainA[-1],chainB[-1]],chainB[::-1],[chainB[0],chainA[0]]]):
            for i,(a,b) in enumerate(zip(chain,chain[1:])):
                t=g.at(*a,direction(a,b));l=dist(a,b)
                B=out if side==0 else inner
                if side%2:B=vary(out,ratio=.32,pitch=4.,mull=2)
                facade(t,l,N,H,B,z,drains=l>15)
                t.block(.12,-.1,z,.36,.58,H-z+.22,'honey')
                if side in (0,2) and l>12:
                    t.box(l*.52-.86,-.16,z,l*.52+.86,.21,H+.61,'honey')
                    for j in range(N):
                        for k in [0,1]:
                            fz=z+(H-z)/N*j+.91+.81*k
                            t.panel(l*.52-.55,l*.52+.55,-.18,fz,fz+.51,'gshade')
    for code,name,A,B,C,D,bars,annexes in [
        ('T06','东二',
        [(-110.2,148.3),(-97.6,156.4),(-83.2,164.3),(-63.4,172.2)],
        [(-115.2,155.9),(-102.4,164.4),(-86.3,173),(-66.1,181)],
        [(-161.45,167.45),(-148.2,167.7),(-133.6,179.4),(-119.9,187.8),(-103.7,197.2),(-87.5,204),(-75.6,209.1)],
        [(-155.1,176.2),(-144.,185.3),(-132.6,190.7),(-118.4,202.2),(-102.3,210.31),(-87.1,216.1),(-75.08,218.2)],
        [(-118.76,174.43,34.25),(-79.76,192.53,21.)],
        [(-131.32,217.93,30,15.51,20.22,1),(-88.62,237.26,19,14.72,20.33,2)]),
        ('T07','东三',
        [(-39.3,178.2),(-25.,180.21),(-6.,180.8),(13.5,179.54),(17.75,182.45)],
        [(-40.87,186.68),(-26.14,189.3),(-10.,190.1),(13.58,188.74),(18.53,191.4)],
        [(-75.6,209.1),(-46.1,216.5),(-31.61,218.6),(-20.5,219.4),(.5,219.6),(22.35,217.77)],
        [(-75.08,218.2),(-48.1,227.45),(-29.8,229.96),(-23.31,230.41),(.61,230.7),(19.3,229.1)],
        [(-35.43,202.45,8.4),(4.01,203.34,-3.58)],
        [(-49.39,245.52,10.86,14.69,20.32,2),(-1.3,250.45,-1.9,16.79,20.23,2)])]:
        g=sc.building(code,CLASS,'公共教学楼 · '+name,Frame(),'P+M+T2+S42','两道弧墙及短翼均为5层。内弦和外弦据P折线',
                      '楼梯分节、连廊和窗带。教室分界与朝院立面估算','B')
        # 东一接头在外弧南部形成梯形转角
        if code=='T06':
            C[0]=(-150.6,163.7)
        stripwall(g,A,B,5,20.63,'内弧')
        stripwall(g,C,D,5,20.89,'外弧')
        for bx,by,aa in bars:
            s=blockhouse(g,bx,by,9.48,31.41,5,20.61,vary(out,ratio=.39),aa,label='院落竖翼',
                         ends=vary(inner,body='beige',style=1,ratio=.68,screen=True),plant=0,blank=(0,2))
            s.block(0,6.38,20.68,5.07,8.37,2.53,'stone',cap='roof')
            for dy in [-6.84,-.51,12.4]:roofplant(s,.74,dy,20.76,.7,2)
            s.box(-5.72,-3.66,.1,-3.85,3.66,21.47,'honey')
            for j in range(5):
                for dy in [-2.07,0,2.07]:
                    pt=s.at(-5.74,dy,-90)
                    pt.panel(-.57,.57,0,j*4.11+1.04,j*4.11+3.22,'petrol')
                    ledge(pt,-.76,.72,0,j*4.11+3.39,.14,.13,'stone')
        for b,e in [(A[0],A[1]),(C[-3],C[-2]),(C[1],C[2])]:
            xx,yy=lerp(b,e,.5)
            s=g.at(xx,yy,direction(b,e))
            s.block(0,5.04,21.07,5.41,3.,1.52,'honey',cap='roof')
            for j in range(3):roofplant(s,-4.12+3.7*j,3.18,21.12,.63,0)
        if code=='T07':
            # 东二和东三间的玻璃顶在轴线内侧留出宽口
            p=g.at(-56.87,195.46,14.32)
            skin_roof(p,-14.24,-17.21,14.24,17.61,17.22,21.84,'skyroof','whiteframe',19,21)
            p.footprint(rect(-14.24,-17.21,14.24,17.61),'中庭天棚',1,21.84,False)
            # 东端外挑的疏散平台和梯间
            s=g.at(12.75,203.78,-4.8)
            for k in range(4):
                s.block(0,0,4.1*k+.24,7.31,22.67,.46,'honey',cap='tile')
                handrail(s,[(3.44,-11.1,k*4.1+.72),(3.44,11.23,k*4.1+.72)],1.17)
                s.stairs(-1.42,-7.66,2.71,12,.171,.325,k*4.1+.7)
                s.at(0,.1,180).stairs(-1.42,3.86,2.71,12,.171,.325,k*4.1+2.75)
                s.block(0,-2.36,k*4.1+2.45,5.71,3.17,.31,'step')
            for y in [-10.51,-4.,4.,10.51]:s.block(3.13,y,.13,.49,.48,16.97,'cloud')
            s.block(.0,.0,16.59,7.61,22.91,.56,'honey',cap='rooflight')
            s.footprint(rect(-3.67,-11.32,3.67,11.32),'东端疏散平台',4,17.15)
            for x in [-13.53,13.53]:
                for y in [-16.,-.01,16.36]:p.block(x,y,8.67,.41,.41,10.96+y*.11,'ivory')
        for n,(x,y,a,w,d,N) in enumerate(annexes):
            b=sc.building(code+('a' if not n else 'b'),CLASS,name+'北侧附属教室 '+str(n+1),Frame(x,y,a),'P+M+T2','图面1或2层。高窗按实景比例',
                          '独立轮廓和雨廊已建。用途待核','C')
            h=5.18 if N==1 else 8.49
            s=blockhouse(b,0,0,w,d,N,h,vary(ochre,ratio=.54,sill=1.45,head=.77,pitch=3.22),ends=vary(ochre,ratio=.45,pitch=3.21),door=0,plant=0,roof='roofdark',trim=.56)
            s.box(-w*.51,-d*.5,h-.17,w*.51,d*.5,h+.13,'buff',cap='roofdark')
            for j in range(3):s.block(-w*.46+w*j*.46,-d*.49,.13,.54,1.76,h+.3,'stone')
            pergola(s,(0,-d/2+.25),(0,-d/2-11.43),2.83,3.92,4.75)
    g=sc.new('T08',CLASS,'东区圆梯、过街与庭院',kind='environment',src='P+M+T2')
    corridor(g,(-67.39,176.19),(-39.48,183.69),4.62,4.05,12.56,False,2,'honey','roof',3)
    for a,b in [((-66.61,178),(-74.8,211.54)),((-40.13,184.64),(-46.71,216.52)),((-145.99,152.5),(-109.15,180.57)),((-111.45,157.29),(-136.22,139.1))]:
        pergola(g,a,b,3.03,3.6)
    g.tube(-50.2,199.3,.0,12.4,1.08,'concrete')
    for j in range(69):
        a,b=175+j*9,175+(j+1)*9
        h=j*.182
        g.prism(arc(-50.2,199.3,3.83,a,b,2)+arc(-50.2,199.3,.92,b,a,2),h,h+.19,'slab',cap='step',bottom=True)
        p=arc(-50.2,199.3,3.74,a,b,1)
        handrail(g,[(*p[0],h+.19),(*p[1],h+.37)],1.02,1.)
    corridor(g,(-53.2,199.5),(-71.68,194.63),3.26,8.28,12.8,False,1,'ivory','roof',2)
    g.footprint(Point(-50.2,199.3).buffer(3.8),'螺旋梯',3,12.8)
    # 东三外两组自然采光的钢架。图纸后期高层规划不作为建成状态。
    for i,(u,v,w,d) in enumerate([(483,641,24.,56.),(507,637,18.,54.)]):
        g=sc.building('T1'+str(i),CLASS,'东三外侧钢架 '+str(i+1),base(u,v,-4.6),'M+B1','卫星及校图中低层桁架。高约 6 m','结构归属、跨度与局部覆盖物为暂估','C')
        g.footprint(rect(-w/2,-d/2,w/2,d/2),'钢构',1,6.14)
        g.flat(-w*.5,-d*.5,w*.5,d*.5,.091,'stoneGrey')
        for y in np.linspace(-d/2,d/2,10):
            for x in [-w*.5,w*.5]:
                g.block(x,y,.09,.22,.29,5.31,'steel')
                g.beam((x,y,3.45),(x*.72,y,5.47),.18,.18,'alloy')
            for z in [5.12,6.14]:g.beam((-w*.5,y,z),(w*.5,y,z),.14,.145,'steel')
            for j in range(15):
                g.rod((-w*.5+j*w/15,y,5.12+1.02*(j%2)),(-w*.5+(j+1)*w/15,y,6.14-1.02*(j%2)),.083,'alloy')
        for x in np.linspace(-w*.5,w*.5,10):g.beam((x,-d*.5,6.15),(x,d*.5,6.15),.11,.15,'metal')

