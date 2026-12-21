"""北门。P38511、40825–40850 与 S6 福州大学北门图签。
沿用旧北门局部轴，校内朝 -Y。外墙、闸机、门楣、上盖形式与装饰无实测。
"""
from modules import *

def entry(sc,zone):
    g=sc.building('N13',zone,'北门 · 两端门房及跨路门廊',
        base(490,358).at(-149.534,37.811,.48),'P+B1+M+S6+NG1',
        'P38511、40825–40850 定平面。S6 两端标混2。檐高约 7.8 m，跨路虚线取门廊投影',
        '门房两层有图据。上盖剖面、门禁、门头、窗列和立面外饰为推测。当前改造情况待核。','D')
    # 西端内梯和二层门房取总图的折线。东端门房有朝校外的缺口。
    west=Polygon([(-12.12,-.22),(-8.08,-.30),(-8.08,-4.98),(-14.69,-4.93),(-14.74,3.13),(-12.09,3.13)])
    east=Polygon([(4.46,-3.01),(4.42,2.13),(7.36,2.21),(7.36,3.1),(8.51,3.1),(8.55,-2.92)])
    walk=Polygon([(-12.09,3.13),(7.36,3.10),(7.36,2.21),(4.42,2.13),(4.46,-3.01),(-8.08,-2.97),(-8.08,-.30),(-12.12,-.22)])
    whole=sh.union_all([west,east,walk],grid_size=.01)
    g.footprint(west,'西端折角及梯间',2,8.051)
    g.footprint(east,'东端门房',2,8.051)
    g.footprint(walk,'跨路上盖',0,8.051,ground=False)
    for shape in (east,west):
        g.prism(shape.buffer(.142,join_style='mitre'),-.145,.248,'step','plaza')
        g.prism(shape,.234,7.49,'lib',cap='roof')
        g.prism(shape.buffer(.047,join_style='mitre'),.238,.775,'slate')
        g.prism(shape.buffer(.061,join_style='mitre'),3.835,4.118,'ivory')
    def windows(f,a,b,doors=False,n=3):
        for j,(z,h) in enumerate([(1.089,3.413),(4.832,7.122)]):
            if not j and doors:
                left=a+1.536
                glazed(f,a,left-.044,-.046,.269,3.115,2,1,'steel',.086,.066,('glass','aqua','smoked'),2,.0)
                f.box(a,-.097,3.091,left,.006,3.422,'alloy')
                for x in [left-.725,left-.898]:
                    f.block(x,-.162,.91,.027,.039,.74,'chrome')
            else:left=a
            glazed(f,left,b,-.051,z,h,n,1,'grayframe',.071,.057,('gshade','aqua','petrol','blue'),2,.0)
            f.box(left-.029,-.095,z-.054,b+.028,.006,z+.017,'slate')
            f.box(left-.019,-.115,h-.472,b+.019,.006,h-.421,'alloy')
            f.box(a-.072,-.317,h+.087,b+.072,.021,h+.18,'ivory',cap='eave')
            if j==0:f.box(a-.073,-.174,.733,b+.077,-.002,.784,'plinth')
    windows(g.at(.0,-4.987),-14.248,-8.451,True,4)
    windows(g.at(.0,-3.021),4.878,8.182,False,3)
    windows(g.at(.0,2.235,180),-7.091,-4.721,False,2)
    windows(g.at(-8.063,.0,90),-4.668,-.789,True,2)
    windows(g.at(4.397,.0,-90),-1.823,2.682,True,3)
    windows(g.at(8.586,.0,90),-2.631,2.771,False,4)
    windows(g.at(-14.752,.0,-90),-2.702,3.972,False,4)
    # 总图门侧约 0.54 m 支点。挡车岛两侧保持通车，西侧另留人行。
    for y in [-2.659,.691,1.787,2.879]:
        g.block(-4.819,y,.019,.517,.54,5.772,'plinth')
        g.block(-4.819,y,.617,.562,.591,5.272,'lib')
        g.block(-4.819,y,5.18,.64,.684,.489,'ash')
        g.footprint(rect(-5.093,y-.288,-4.553,y+.288),'门廊支点',1,5.822)
    g.box(-12.229,-2.999,5.712,7.444,3.083,6.103,'ivory',cap='concrete')
    for x in [-11.75,-8.319,-4.782,-.148,4.443,7.182]:
        g.block(x,.031,5.35,.316,6.07,.366,'cloud')
    for y in [-2.89,2.98]:
        g.block(-2.382,y,5.176,19.703,.344,.654,'pale')
        g.block(-2.382,y,5.783,19.712,.444,.192,'cloud')
        g.block(-2.382,y,5.975,19.712,.432,.084,'eave')
        g.block(-1.704,y,6.454,17.984,.131,.636,'lib')
        for x in np.arange(-11.67,7.191,1.468):g.block(x,y,5.968,.126,.198,1.612,'whiteframe')
    # 总图和地形图未指明中部开敞或封闭。保留条形通风口和天花近光。
    for side in (-1,1):
        t=g.at(-2.287,side*3.083,180 if side>0 else 0)
        glazed(t,-8.86,8.86,-.128,6.069,6.794,19,1,'steel',.064,.047,('night','gshade','smoked'),1,.0)
        t.box(-9.82,-.162,6.793,9.824,.181,7.578,'lib')
        for x in np.linspace(-9.81,9.79,14):t.block(x,-.168,6.882,.017,.016,.69,'plinth')
    g.prism(whole.buffer(.396,join_style='mitre'),7.483,7.72,'ivory','roof')
    lip=whole.buffer(.31,join_style='mitre').difference(whole.buffer(.151,join_style='mitre'))
    g.prism(lip,7.698,8.012,'pale','eave')
    for x in [-10.6,-6.58,-2.71,1.977]:
        for y in (-1.371,1.37):
            g.block(x,y,5.62,1.034,.214,.102,'grayframe')
            g.block(x,y,5.598,.958,.19,.028,'light')
    # 仅校外一面保留原有校名。屋面排水沿两侧门房下行。
    g.at(-.097,3.257,180).write('福州大学',0.,-.019,7.182,.662,'gold','simkai',1.29)
    for x,y in [(-14.558,-5.109),(-8.274,-5.094),(8.342,-3.109),(8.662,2.998)]:
        g.rod((x,y,.352),(x,y,7.611),.059,'sash',9)
        for z in [.624,2.751,4.983,7.166]:
            g.tube(x,y,z,z+.071,.066,'metal',8)
    g.box(-12.58,-2.208,7.722,-11.15,-.962,7.918,'slate',cap='vent')
    for x in np.arange(-12.537,-11.149,.174):g.block(x,-1.581,7.896,.136,1.173,.035,'eave')
    for x in (-7.0,-1.21,3.183):
        g.block(x,-.074,7.712,.029,6.217,.018,'roofdark')
    # 闸机放在行车道外沿与分车岛，抬杆保持净空。
    g.block(-.117,.108,-.08,.714,10.083,.26,'curb',cap='pavement')
    for sign in [-1.,1.]:
        t=g.at(-.117,.14,0 if sign==1 else 180)
        t.block(.0,-3.71,.178,.394,.582,1.168,'traffic',cap='alloy')
        t.block(.0,-3.688,1.127,.431,.697,.361,'steel',cap='metal')
        t.block(-.248,-3.72,1.243,.134,.124,3.517,'paint')
        for i in range(5):t.block(-.25,-3.72,1.468+i*.616,.141,.13,.217,'red')
        t.block(.0,-1.378,.163,.176,.158,1.012,'alloy')
        t.block(.0,-1.373,1.159,.296,.328,.379,'metal',cap='steel')
        t.block(.0,-1.549,1.253,.238,.046,.197,'black')
    for x in [-7.672,-6.348,-5.329]:
        g.block(x,-1.986,.142,.206,1.313,.998,'alloy',cap='steel')
        g.block(x,-2.311,1.114,.161,.277,.051,'grayframe',cap='night')
    return g

def forecourt(sc,zone,site):
    """门外过渡区。S6 可核实两侧铺砖，门槛、警示带、伸缩缝为推定。"""
    f=base(490,358).at(-149.534,37.811,.48)
    g=sc.new('RdN',zone,'北门铺砖、入口踏步与分道提示',f,kind='environment',src='P+S6+NG1',
       check='S6 岗亭两侧标注铺砖。过渡段长度、闸门、条石和止步线为设置。')
    # 安保用房前的双跑小台阶，西侧窗台外留一条通往人行口的连续踏面。
    q=[(-14.94,-4.539),(-14.91,-6.828),(-13.818,-7.927),(-7.437,-7.896),(-7.244,-6.477),(-7.348,2.873),(-12.183,2.853),(-12.193,-.289)]
    g.prism(Polygon(q),-.194,.071,'plinth','paver')
    g.box(-14.531,-5.815,-.221,-11.859,-4.988,.155,'step',cap='pavement')
    g.box(-14.523,-5.458,.15,-11.856,-5.02,.247,'step',cap='pavement')
    for x in (-14.48,-13.706,-12.855,-11.941):
        g.flat(x,-5.809,x+.014,-5.449,.158,'slate')
        g.flat(x,-5.446,x+.014,-5.03,.251,'slate')
    for x in [-13.528,-11.493,-9.511]:
        g.flat(x,-7.86,x+.015,-5.52,.074,'concrete')
    for y in [-7.785,-7.762,-5.931]:
        g.flat(-13.859,y,-7.43,y+.013,.075,'sash')
    for x,y,depth in [(-7.93,-4.682,1.692),(-7.927,-3.641,1.037)]:
        g.box(x-.189,y,-.09,x+.103,y+depth,.152,'step')
    # 东端门房正前，盲道点砖在台阶外收口。西端通向闸机，保持行人通过。
    g.box(4.51,-5.289,-.18,8.703,-2.901,.082,'curb',cap='paver')
    g.box(4.606,-3.586,.082,8.439,-2.921,.154,'step',cap='concrete')
    g.flat(4.699,-3.584,8.35,-3.536,.159,'iron')
    for x in [4.937,5.739,6.54,7.342,8.146]:g.flat(x,-5.21,x+.013,-3.61,.086,'step')
    for x in [5.02,5.648,6.276,6.904]:
        g.flat(x,-5.853,x+.609,-5.438,.072,'buffgrey')
        for i in range(8):
            for j in range(5):
                g.tube(x+.047+.073*i,-5.806+.075*j,.072,.081,.013,'sandstone',6)
    # 入口沿路牙的警示柱和反光贴。全部保留在车道外。
    for y in (-6.004,-4.333):
        g.tube(4.841,y,.068,.188,.153,'steel',10)
        g.tube(4.841,y,.18,.893,.089,'alloy',12,.086,True)
        for z in (.573,.713):g.tube(4.841,y,z,z+.064,.091,'traffic',12)
    # 双向停止线在杆前。前方窨井与路面减速块间留距离。
    for sign in (1,-1):
        r=g.at(0,.1,0 if sign==1 else 180)
        r.flat(.64,-6.104,4.114,-5.868,-.037,'lines')
        for x in (.776,1.531,2.291,3.051,3.811):
            r.box(x-.319,-7.728,-.067,x+.319,-7.396,-.012,'iron' if x in (1.531,3.051) else 'traffic')
        r.flat(.811,-7.284,3.989,-7.238,-.04,'road2')
    return f.poly(rect(-9.492,-13.69,9.532,13.49))

