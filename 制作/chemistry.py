"""化学学院入口。用调查照片作主视关系，桥后墙按结构遮挡推定。"""
from modules import *
from foyer import sealwall
from entrances import indoor_lamp
def finish(s):
    # 双端落于石材墙垛，左侧可再望到浅墙和门厅。
    s.box(-11.78,4.142,7.318,11.742,13.87,8.419,'slate',cap='roofdark')
    s.box(-11.74,4.067,7.223,11.742,13.652,7.342,'alloy')
    # 黑色条屏分成独立模组，未核实的活动通知不写入画面。
    for i in range(31):
        x=(i-15)*.743
        s.block(x,4.098,7.419,.729,.099,.811,'topframe' if i%6==2 else 'steel')
        for j in range(5):s.block(x,4.046,7.522+j*.139,.731,.016,.013,'iron')
    s.box(-11.757,4.11,8.303,11.727,13.848,8.437,'metal',cap='coping')
    for x in [-8.2,-4.1,0,4.1,8.2]:
        for y in [6.482,10.913]:
            s.block(x,y,7.191,.171,1.281,.054,'metal')
            s.block(x,y,7.172,.076,1.224,.021,'light')
    # 正面竖向细框约 33 格，约每五六格叠一列金属遮阳片
    y=10.91
    s.box(-11.909,y+.174,8.398,12.192,16.781,16.043,'metal',cap='roof')
    sealwall(s,-11.924,12.177,y,8.365,15.943,33,5,'blue',[(2,2),(8,1),(23,3)])
    s.box(-11.985,y-.179,15.958,12.238,16.997,16.15,'topframe')
    for j in range(6):
        x=-10.95+j*4.395
        for d in [-.5,.5]:s.block(x+d*.685,y-.098,8.387,.025,.156,7.637,'metal')
        for q in range(27):
            z=8.471+q*.278
            s.quad((x-.365,y-.245,z),(x+.365,y-.245,z),(x+.365,y-.044,z+.142),(x-.365,y-.044,z+.142),'topframe')
    for x in (-11.501,11.798):
        t=s.at(x,y+2.636,90 if x>0 else -90)
        glazed(t,-2.688,2.811,-.517,8.352,15.941,4,5,'metal',.11,.042,('gshade','teal'),1,.0)
    s.box(-11.865,16.772,8.364,12.1,16.81,16.062,'topframe')
    glazed(s.at(0,16.861,180),-11.909,11.814,-.011,8.514,15.924,17,5,'alloy',.071,.044,('teal','petrol','blue'),1,.0)
    s.footprint(rect(-11.811,10.866,12.01,16.86),'三四层跨廊',2,16.15,False)
    # 前沿金属字。保留上人走台与后撑，避免穿进玻璃。
    for x in [-1.093,.893,2.367,3.843,5.448]:
        s.block(x,4.467,8.42,.044,.085,1.16,'grayframe')
        s.beam((x,4.467,9.485),(x,5.138,8.446),.038,.036,'alloy')
    s.box(-1.18,4.157,8.39,5.528,4.502,8.501,'metal')
    r=s.related("ChemID","化学学院 · 檐口红字",kind='detail',src='P42_641')
    from jiaxi import letters
    letters(r,'化学学院',2.133,4.106,9.176,1.379,'seal','garnet','simkai',1.216,False,.089)
    # 冲压字外缘的折边，用真实外轮廓加厚细笔画，保留字腔。
    for i,ch in enumerate('化学学院'):
        polys=[Polygon(v)for v in glyph('simkai',ch) if Polygon(v).area>1.e-9]
        loop=sh.union_all(polys,grid_size=.00005)
        rim=loop.buffer(.0087,quad_segs=3).difference(loop.buffer(-.0007,quad_segs=2))
        for group in triangles(rim):
            for face in group:r.tri(*[(2.133+1.379*((i-1.5)*1.216+u-.5),4.018,9.176+1.379*(v-.5))for u,v in face],'seal')
    # 右侧灰色梯形花岗石墩的横竖分缝与墙根
    for d in [-1,1]:
        m=s.at(10.257*d,4.462)
        m.box(-1.667,.066,3.867,1.661,3.898,7.296,'stoneGrey')
        for j in range(3):
            for q in range(3):
                x=(j-1)*1.128;z=3.891+q*1.119
                m.box(x-.551,-.053,z,x+.546,.114,z+1.086,'pale' if (j+q)%2 else 'silver')
        m.box(-1.733,-.089,3.72,1.706,.156,4.111,'stoneGrey')
        m.block(-1.442*d,.14,.1,.326,1.206,3.803,'granite')
        m.box(-1.772,-.142,7.173,1.771,.211,7.297,'coping')
    for x in [-7.136,7.126]:
        s.block(x,9.917,3.887,1.337,2.347,3.518,'pale')
        s.block(x,14.597,3.887,1.694,1.633,3.522,'silver')
    # P42_641 正中为实墙。门在两旁，JXGE01 合影能看到亮起的玻璃门厅。
    s.box(-10.463,20.437,3.784,10.478,21.806,7.382,'ivory')
    from westcourt import chem_motto
    chem_motto(s)
    for d in [-1,1]:
        t=s.at(d*5.225,14.107)
        t.block(0,4.675,3.89,2.77,5.94,.064,'plaza')
        t.block(0,6.132,3.901,2.71,.326,3.177,'khaki')
        t.block(-.854*d,3.093,3.956,.139,.155,3.472,'ivory')
        t.block(0,3.397,6.971,2.519,6.947,.219,'porcelain')
        for y0 in [1.21,3.831,5.187]:
            t.block(0,y0,6.907,1.247,.288,.068,'light')
            t.panel(-1.107,1.078,y0,4.916,5.534,'balustrade')
        t.panel(-1.152,1.091,5.927,4.69,6.682,'light')
        for j in range(4):t.block(-.993+j*.64,5.899,4.71,.115,.116,1.972,'alloy')
        t.box(-1.341,-.201,6.912,1.37,.04,7.237,'steel')
        glazed(t,-1.323,1.31,-.046,3.956,6.914,3,3,'steel',.116,.089,('balustrade',),1,.0)
        for x in [-.279,-.51]:t.block(x,-.209,4.447,.042,.077,1.146,'alloy')
        t.panel(-1.306,1.296,-.113,5.334,5.389,'silver')
        # 门外踢脚与台阶边缘上方的引导灯
        t.box(-1.274,-.583,3.898,1.242,-.145,3.931,'steel')
        t.block(.271*d,.386,6.636,.523,.102,.207,'green')
        t.write('出口',.271*d,.32,6.728,.086,'ivory')
        # 便于从下方看出内凹和转进的通路
        t.box(1.255*d,1.96,3.879,1.356*d,6.423,7.154,'jxstone')
        for k in range(4):
            yy=.431+.729*k
            t.block(-1.364*d,yy,4.191,.068,.278,2.555,'alloy')
    s.box(-11.49,4.078,7.336,11.541,4.256,8.264,'dark')
    for z in np.arange(7.359,8.24,.056):s.panel(-11.274,11.285,4.054,z,z+.011,'metal')
    # 迎新、校庆为临时文字。日常显示屏保留暗面。

