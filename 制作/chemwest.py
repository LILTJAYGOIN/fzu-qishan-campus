"""化学学院庭院的白色转角。P39611、39612、39615、39617、39631 和 39716。
在 W11 的局部坐标下从院内向西看。红线及座标锚点保持不变。
"""
from modules import *
def tile(t,w,h):
    for z in np.arange(.641,h-.06,.316):
        t.panel(.028,w-.028,-.007,z-.004,z+.005,'slab')
    for x in np.arange(.098,w-.029,.538):
        t.panel(x,x+.007,-.009,.461,h-.068,'slab')
    t.box(.0,-.052,.027,w,.022,.584,'plinth',cap='curb')
    t.box(-.041,-.147,h-.154,w+.041,.117,h+.041,'ivory',cap='alloy')
def slot(t,x,z,w,h,rows=1):
    # 不锈钢包边的小窗。窗台和顶面的雨水线分开。
    t.block(x,-.039,z-.076,w+.163,.134,h+.153,'slab')
    t.panel(x-w/2,x+w/2,-.118,z,z+h,'night')
    glazed(t,x-w/2,x+w/2,-.133,z+.018,z+h-.02,2,rows,'steel',.055,.035,('petrol','glass','smoked'),1,.0)
    t.block(x,-.142,z-.059,w+.204,.221,.062,'coping',cap='metal')
    t.block(x,-.071,z+h+.072,w+.174,.143,.053,'whiteframe')
def facing(s,x,y,w,h,style):
    t=s.at(x,y,90)
    # 保留背面构造厚度。朝院面为浅色砖墙，不沿用实验楼通长黄砖窗列。
    t.box(-.013,-.037,.036,w+.01,.074,h-.133,'ivory')
    tile(t.at(.0,-.043),w,h)
    if style=='front':
        # 外机一台见返校照。四组高窗位置结合层距推定。
        for q in [1.36,5.42,9.451,13.433]:
            slot(t,2.481,q,1.021,.763)
            slot(t,4.703,q+.066,1.156,.679)
            if q<10:slot(t,6.817,q+.085,1.074,.636)
        t.block(w-1.526,-.122,.426,2.309,.281,h-.819,'slate')
        glazed(t,w-2.551,w-.501,-.297,.62,h-.693,2,9,'steel',.063,.047,('glass','blue','petrol'),1,.0)
        for x0 in [w-2.689,w-.377]:t.block(x0,-.123,.35,.204,.652,h-.281,'ivory',cap='metal')
        # 外支座位置由机组安装函数复用。
        for i in range(2):
            px=.286+i*.221
            t.tube(px,-.177,.376,h-.269,.048,'pipe',9)
            for z in np.arange(.634,h-.318,2.036):
                t.tube(px,-.177,z,z+.078,.068,'grayframe',9)
                t.block(px,-.108,z+.008,.041,.196,.061,'alloy')
        t.block(3.537,-.188,3.88,.104,.196,2.721,'slab')
    elif style=='tower':
        for q in (3.148,7.168,11.194,15.197):
            for z in (.0,.568):
                slot(t,w*.482,q+z,2.586,.271)
        for x0 in (w*.5-.351,w*.5+.351):
            for z in (18.06,18.803):slot(t,x0,z,.384,.444)
        t.block(w-.249,-.136,1.,.119,.257,18.927,'pale')
    elif style=='lab':
        for j in range(4):
            glazed(t,.29,w-.531,-.147,4.012*j+1.168,4.012*j+3.416,7,2,'metal',.083,.054,('smoked','glass','aqua','gshade'),2,.0)
            t.block(w*.5,-.177,4.012*j+1.06,w-.12,.44,.107,'granite')
def build(g,bay):
    s=g.at(54.848,60.894,90.)
    white=vary(bay,body='ivory',trim='cloud',frame='alloy',ratio=.613,pitch=3.046,ac=.0,screen=False)
    lab=vary(bay,body='honey',trim='pale',ratio=.819,pitch=3.329,ac=.112,screen=False)
    plain=vary(white,ratio=.0,ac=.0,hood=.0,quality=1,lips=False)
    sections=[
       (-27.937,-18.249,-13.229,-7.369,4,16.05,'东段 · 四层浅砖墙',white,(1,2),0),
       (-30.919,-12.716,-27.923,-7.342,2,8.368,'东段 · 短廊',white,(1,2,3),0),
       (-30.966,-7.391,-23.618,11.889,2,8.365,'报告厅 · 低跨过渡',white,(1,2,3),0),
       (-23.651,-7.361,-17.515,-2.838,4,16.045,'梯间后段',white,(0,2,3),0),
       (-23.699,-2.896,-13.297,11.929,5,20.068,'中段 · 五层实验室',lab,(0,2,3),1),
       (-31.289,11.872,-13.349,22.021,4,16.027,'西段 · 四层通廊',lab,(0,1,3),1)]
    for x0,y0,x1,y1,f,h,name,b,void,m in sections:
        blockhouse(s,(x0+x1)*.5,(y0+y1)*.5,x1-x0,y1-y0,f,h,b,label=name,plant=m,blank=void,ends=b,drains=False,skirt=True,trim=.679,fronts={k:plain for k in void})
    facing(s,-13.214,-18.196,10.765,16.73,'front')
    facing(s,-13.309,11.981,9.966,16.676,'lab')
    # 5F 折面进入院落 2.1 m，在 4F 与 5F 之间形成约四米深的凹槽。
    outline=Polygon([(-17.527,-3.153),(-13.712,-3.178),(-13.791,-3.531),(-11.146,-3.611),(-11.231,1.416),(-13.332,1.426),(-13.284,.271),(-17.527,.267)])
    s.footprint(outline,'院内梯间与蓝玻竖带',5,20.921)
    s.prism(outline,-.094,20.848,'ivory',cap='rooflight')
    s.prism(outline.buffer(.074,join_style='mitre'),20.83,20.984,'pale',cap='paver')
    facing(s,-11.139,-3.612,5.027,20.925,'tower')
    # 由院口可见的映天竖窗和向内拐的侧墙。起点按 P39611。
    v=s.at(-13.734,-3.61)
    v.box(-.047,-.054,.171,2.659,.212,20.903,'ivory')
    v.box(.054,-.134,.358,2.049,.128,20.048,'grayframe')
    glazed(v,.148,1.954,-.159,.528,19.872,2,12,'metal',.058,.048,('aqua','blue','glass','navy'),1,.0)
    for j in range(5):v.block(1.032,-.19,.479+j*4.036,1.946,.121,.143,'alloy')
    v.block(2.337,-.168,.466,.519,.436,19.991,'pale',cap='coping')
    # 楼梯休息平台边缘与有顶走廊，保留镂空缝和地面绿篱的位置。
    for j in range(5):
        h=.181+j*4.012
        s.box(-17.491,-7.44,h-.162,-14.071,-3.201,h+.155,'granite',cap='tile')
        if j<4:
            handrail(s,[(-14.144,-7.34,h+.15),(-14.144,-3.233,h+.15)],1.176,1.09,'metal')
            s.block(-16.452,-5.255,h+.181,1.619,2.919,3.716,'pale')
    s.box(-17.571,-7.291,19.521,-13.772,-3.111,19.866,'ivory',cap='roofdark')
    for point in [(-14.533,-6.91),(-14.485,-3.751)]:
        s.block(*point,.12,.273,.298,19.583,'slab')
    # 玻璃连廊西端落在实墙。地面以下无附加实体。
    s.box(-13.417,4.068,7.283,-11.677,13.874,8.437,'slate')
    s.box(-13.371,10.836,8.356,-11.772,16.863,16.153,'ivory',cap='roofdark')
    s.box(-12.781,8.413,.121,-11.723,12.116,8.182,'granite')
    # 记录 P 中能逐点回查的端点。
    g.scene.info['W10stair']=dict(frame=[150.,750.,16.53,54.848,60.894,90.],plans=[39611,39612,39615,39617,39631,39716],
                         height_source='两端图签4F，中央5F，层间约4.01，标高估算',sections=[list(row[:7])for row in sections])

