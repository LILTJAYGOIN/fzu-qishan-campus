"""第一学科群嘉锡楼、环安门架、材料科学楼院口。沿用 W 坐标。"""
from modules import *
from building_detail import rim
# JX1、JX2、JX3 三组实景。门廊与玻璃幕墙分别定位。没有周年庆临时搭建。
def letters(s,text,x,y,z,h,mat,edge,font='simkai',span=1.12,vertical=False,depth=.046):
    """带侧边的金属字。单个字形共享一套内外轮廓。"""
    for i,ch in enumerate(text):
        dx=(i-(len(text)-1)/2)*h*span
        left=x-h*.5+(0 if vertical else dx)
        low=z-h*.5-(dx if vertical else 0)
        boundary={}
        for tri in glyph(font,ch):
            v=[(left+u*h,y-depth,low+v*h)for u,v in tri]
            s.tri(*v,mat)
            for k,a in enumerate(v):
                b=v[k-1]
                if (a,b)in boundary:del boundary[(a,b)]
                else:boundary[b,a]=1
        for a,b in boundary:
            s.quad(a,(a[0],y,a[2]),(b[0],y,b[2]),b,edge)
def blue_number(s,num,x,y,z):
    s.block(x,y-.056,z-.425,.952,.097,.85,'alloy')
    s.block(x,y-.105,z-.392,.906,.031,.787,'cobalt')
    s.write(str(num),x,y-.139,z+.04,.72,'chalk','simhei',.586)
    s.write('福州大学',x,y-.142,z-.298,.086,'ivory','simhei',1.11)
def doorplates(s,x,entries,angle):
    p=s.at(x,.215,angle)
    for i,t in enumerate(entries):
        z=2.685-.778*i
        p.block(0,.05,z-.358,1.065,.095,.707,'ink')
        p.block(0,.004,z-.343,1.047,.084,.692,'alloy')
        for u in [-.475,.475]:
            for v in [-.296,.296]:p.block(u,-.048,z+v-.012,.024,.029,.024,'metal')
        p.write('福州大学',.033,-.058,z+.174,.14,'garnet','simkai',1.26)
        p.write(t,0,-.063,z-.069,min(.16,.897/len(t)),'jet','simhei',1.021)
        p.panel(-.34,.34,-.066,z-.212,z-.203,'iron')
def foyer(s):
    # 以 y=0 为上部门楣前缘，以室外地坪为标高。窗口后还有第二道内墙，屋面挖圆洞。
    tile='jxstone'
    for d in [-1,1]:
        p=s.at(3.69*d,0)
        p.block(0,3.83,.046,.73,7.66,16.72,tile)
        p.block(0,.28,.019,.749,.59,.18,'plinth')
    s.box(-4.04,.003,4.61,4.04,1.42,7.99,tile)
    s.box(-3.4,1.27,4.68,3.4,8.9,4.904,'ivory')
    s.box(-3.4,1.31,7.511,3.4,8.917,7.916,tile)
    title=s.related('JiaxiID','嘉锡楼金属题名',kind='sign',src='JX1+JX2')
    letters(title,'嘉锡楼',0,-.024,6.38,1.041,'brassLetters','bronze','simkai',1.22,False,.087)
    # 外廊牌匾。两侧梯形包柱，铭牌朝向过道中线。
    for d in [-1,1]:
        p=s.at(d*3.15,.713,17*d*-1)
        p.block(0,.495,.098,1.272,1.008,4.471,tile)
        doorplates(s,(3.15-.145)*d,['化学学院','生物科学与工程学院'] if d<0 else ['材料科学与工程学院','环境与安全工程学院'],-17*d)
    s.box(3.501,-.093,1.274,3.882,.006,3.243,'silver')
    s.write('福建省食品安全培训与科普基地',3.692,-.115,2.26,.125,'black','simhei',1.078,True)
    # 拉索式雨棚。2 端悬挑，玻璃依次分块。
    for i in range(5):
        x=-2.46+i*1.23
        s.box(x-.056,-2.428,3.722,x+.056,2.05,3.96,'sash')
        if i in [0,4]:
            s.rod((x,-1.93,3.941),(x,.153,4.685),.045,'chrome',8)
            s.block(x,-1.93,3.937,.163,.185,.123,'metal')
        if i==4:continue
        for j in range(4):
            y=-2.363+1.068*j
            s.flat(x+.031,y,x+1.19,y+1.035,3.925,'balustrade')
    for y in np.linspace(-2.407,1.883,5):s.box(-2.56,y-.053,3.687,2.56,y+.053,4.011 if y< -2 else 3.943,'sash')
    # 门扇留透明视线，反射透过处应能看见内厅的柱和灯条。
    s.box(-3.49,1.062,.05,3.49,9.38,.197,'step')
    s.flat(-2.687,.004,2.687,1.352,.197,'plaza')
    s.box(-3.38,1.763,4.403,3.38,9.312,4.713,'porcelain')
    s.box(-3.51,8.773,.136,3.51,9.431,8.12,'ivory')
    s.block(1.68,4.734,.227,1.034,.897,1.052,'wood',cap='stoneGrey')
    s.panel(1.286,1.937,4.231,.522,1.106,'silver')
    for a in np.linspace(-1.283,1.213,6):s.block(0,a+6.41,.213,1.211,.037,.024,'steel')
    s.box(-.267,4.61,.116,.286,5.18,4.567,'cloud')
    for d in (-1,1):
        p=s.at(1.625*d,8.725)
        glazed(p,-1.352,1.352,-.075,.19,3.,3,1,'sash',.081,.052,('blind','smoked','gshade'),1,0)
        p.panel(-.671,.678,-.144,3.243,3.426,'deepblue')
        for r in [3.03,5.58,8.06]:
            p.block(0,r-8.725,4.336,.463,1.02,.078,'light')
    glazed(s,-3.189,3.189,1.937,.218,2.543,6,1,'alloy',.098,.068,('balustrade',),1,0)
    glazed(s,-3.192,3.192,1.953,2.579,4.433,3,2,'alloy',.092,.063,('glass','petrol'),1,0.)
    s.write('31号楼一号门',0,1.801,2.945,.235,'silver','simhei',1.018)
    for x in (-2.122,0,2.122):
        for u in (-.122,.122):
            s.tube(x+u,1.724,.88,1.752,.021,'chrome',8)
            for z in [1.,1.633]:s.rod((x+u,1.723,z),(x+u,1.947,z),.017,'steel',7)
        s.panel(x-.866,x+.866,1.876,1.538,1.554,'silvergrey')
    from westcourt import foyerdetail
    foyerdetail(s)
    s.box(-3.36,2.285,4.827,3.36,9.46,7.776,'linen')
    glazed(s,-3.333,3.333,2.178,4.976,7.611,6,2,'grayframe',.067,.052,('gshade','glass','night','blind'),1,0.)
    # 退进天井内壁、顶窗、圆形采光井、两层吊顶。
    s.box(-3.49,7.476,7.709,3.49,10.261,16.367,'jxstone',cap='roof')
    for j in range(2):
        z=7.93+j*4.043
        glazed(s,-3.362,3.362,7.417,z+.227,z+3.44,6,2,'alloy',.112,.072,('glass','aqua','night','blind','smoked'),2,.035)
        s.block(0,5.727,z+.13,6.74,3.46,.21,'curb')
        handrail(s,[(-3.44,3.992,z+.267),(3.44,3.992,z+.267)],1.066,1.08,'alloy')
    o=Point(0,3.76).buffer(2.187,quad_segs=18)
    s.prism(rect(-3.57,.13,3.57,7.68)-o,15.572,16.343,'ivory',cap='rooflight',bottom=True)
    s.prism(o.buffer(.131)-o,16.28,16.696,'concrete',cap='coping')
    s.polygon(o.buffer(.057),16.686,'teal')
    for i in range(-3,4):
        a=.586*i;b=sqrt(2.226**2-a*a)
        s.block(a,3.76,16.688,.058,b*2,.072,'metal')
        s.block(0,3.76+a,16.69,b*2,.053,.08,'alloy')
    for x in [-2.398,2.398]:
        s.block(x,3.911,15.29,.24,7.667,.34,'cloud')
    for y in [.31,1.331,6.195]:
        s.block(0,y,15.269,6.819,.203,.381,'cloud')
    s.box(-4.043,.021,15.137,4.043,.51,16.765,tile)
    s.box(-4.02,.026,16.766,4.02,.503,16.811,'coping')
    s.footprint(rect(-4.05,0,4.05,9.54),'南入口与圆井',4,16.816)


def east_hall(sc,zone,f,sand):
    g=sc.building('W09',zone,'嘉锡楼 · 31号楼',f,'P+M+O+B1+JX1+JX2+JX3','P 39724至39746。南4层，北翼5层，西北2层。窗距与挑檐按实景推算','南门、挂匾、圆形采光井、东侧镂空框。北翼退台和中庭屋盖为推算。','B')
    face=vary(sand,body='jxstone',trim='jxstone',frame='alloy',ratio=.81,pitch=3.4,ac=.1,hood=.045,edge=.33,floorband=0.,depth=.227,lips=False)
    end=vary(face,ratio=.63,edge=1.02,ac=.27,pitch=3.31)
    foyer(g.at(58.357,-14.33))
    # JX2 南立面。西侧五开间竖向黄褐色遮阳片，蓝色玻璃通高窗。首层退台。
    s=blockhouse(g,43.593,-3.523,21.49,16.819,4,16.248,face,label='南西翼',ends=end,plant=2,blank=(1,),fronts={0:vary(face,glass=('blue','petrol','smoked','greenGlass','glass','aqua'),pitch=3.28,ac=.014,ratio=.908,frame='grayframe')},trim=.526)
    p=g.at(32.855,-12.941)
    for j in [0,1,2]:
        z=4.05*j
        p.box(0,.032,z+3.65,18.188,1.171,z+4.359,'jxstone')
        p.box(0,.017,z+4.355,18.188,1.061,z+4.413,'pale')
        if j<2:
            handrail(p,[(.29,.09,z+4.393),(17.91,.09,z+4.393)],.932,1.21,'steel')
    for i in range(6):
        p.block(.356+i*3.493,.608,.044,.626,1.263,16.666,'jxstone' if i in [0,5] else 'straw')
    p.box(-.06,-.188,15.12,18.039,1.54,16.715,'jxstone',cap='coping')
    p.box(18.07,.149,.1,21.26,1.211,16.804,'dark')
    glazed(p,18.211,21.152,.019,.219,16.698,2,8,'steel',.078,.052,('blue','navy','petrol','blue'),1,0.)
    for x in [18.087,21.225]:p.block(x,.244,.15,.212,1.04,16.65,'jxstone')
    g.footprint(rect(32.855,-12.94,54.328,-11.902),'立面外廊',4,16.71)
    # 东侧两间与最外一道悬空边框，第一开间窗后缩，空调排水管单独落地。
    blockhouse(g,67.032,-3.559,9.32,16.889,4,16.241,face,label='南东翼',ends=vary(end,ratio=.772,edge=.38),blank=(3,),plant=1,trim=.526,
               fronts={0:vary(face,ratio=.849,pitch=4.39,mull=4,glass=('blue','glass','blind','lightGlass'),ac=0.)})
    p=g.at(62.355,-12.96)
    for x,b,m in [(.176,.402,'jxstone'),(3.77,.671,'straw'),(10.416,.578,'khaki')]:
        p.block(x,.552,.033,b,1.232,16.713,m)
    for i in range(4):
        z=i*4.06
        p.box(-.035,.03,z+3.52,10.68,1.201,z+4.189,'jxstone',cap='pale')
        p.box(9.177,.027,z+3.51,10.689,5.453,z+4.013,'khaki')
        if i==2:condenser(p.at(0,1.027),8.168,z+4.233)
        if i in (0,1,3):p.box(10.181,5.202,z,10.61,5.535,z+4.061,'jxstone')
        p.block(7.28,.012,z+3.912,5.958,.136,.091,'khaki')
    p.box(.03,.06,15.32,10.72,1.156,16.77,'jxstone',cap='coping')
    p.tube(9.086,.865,.118,16.591,.051,'pipe',9)
    for i in range(11):p.block(9.086,.895,i*1.424+.15,.149,.297,.047,'metal')
    # 内侧连接、P 低跨和后翼以各自层数登记
    blockhouse(g,58.326,.036,8.118,9.741,4,16.32,face,blank=(0,1,2,3),label='入口后厅',plant=0,trim=.52)
    blockhouse(g,62.727,17.332,9.8,24.913,5,20.633,vary(face,pitch=4.36,body='ivory'),ends=vary(end,ratio=.741,pitch=3.45),label='后翼',plant=1,blank=(0,2))
    blockhouse(g,45.351,17.399,25.026,24.988,2,8.37,vary(face,ac=.09,ratio=.697),ends=vary(end,ac=.12),label='低层报告厅',plant=1,blank=(0,1,2))
    g.box(32.914,8.31,8.419,57.61,24.175,8.703,'concrete',cap='roofdark')
    skin_roof(g,35.28,10.112,55.76,21.2,8.714,9.433,'skyroof','metal',12,6)
    g.box(67.141,11.122,0,67.658,23.912,20.614,'jxstone')
    return g
def portal_frame(g):
    # JX4 门向东，顶架开敞，大梁下可通行。走廊上层通至两侧楼。
    t=g.at(32.946,-30.492,90)
    w=17.983
    for j,y in enumerate([.33,3.198,6.122]):
        for x in [-w/2+.381,w/2-.381]:
            t.block(x,y,.017,.571 if j else .707,.605,10.548 if j else 8.392,'porcelain')
            t.block(x,y,.012,.619 if j else .756,.649,.34,'concrete')
        t.block(0,y,8.332 if not j else 9.748,w,.679 if not j else .586,2.4 if not j else .942,'new',cap='coping')
        t.block(0,y,10.712,w+.073,.756,.062,'ivory',cap='coping')
        if j==0: t.block(0,y,8.31,w+.005,.693,.037,'silver')
    for x in [-w*.5+.377,w*.5-.377]:
        t.block(x,3.15,9.74,.497,6.347,1.024,'porcelain',cap='coping')
    p=t.related('WGateID','第一学科群 · 环安门架题名',kind='sign',src='JX4')
    letters(p,'环境与安全工程学院',0,-.064,9.554,1.249,'red','garnet','simhei',1.353,False,.08)
    for k in [-1,1]:
        u=t.at(13.34*k,0)
        u.box(-4.43,-.053,4.032,4.43,6.478,4.58,'porcelain',cap='rooflight')
        u.box(-4.424,-.057,4.552,4.43,.218,5.653,'porcelain',cap='coping')
        u.box(-4.424,6.073,4.53,4.43,6.46,5.48,'ivory',cap='coping')
        handrail(u,[(-4.369,.163,5.606),(4.32,.163,5.606)],.282,1.42,'steel')
        for x in [-1.213*k,3.495*k]:
            for y in [.419,5.904]:
                u.block(x,y,-.01,.491,.515,4.203,'ivory')
                u.block(x,y,.007,.542,.583,.229,'stoneGrey')
        for y in [2.28,4.29]:
            u.block(0,y,3.794,8.691,.216,.27,'cloud')
    for v in [-8.72,8.72]:
        t.block(v,3.203,5.01,.566,6.182,.51,'cloud')
    t.footprint(rect(-17.713,0,17.713,6.54),'白色门架与两侧雨廊',1,10.8,False)
def lab_end(g,y):
    # 材料楼通廊。环安门架北侧可见带 32 号牌和竖向金字的实墙。
    s=g.at(18.858,-3.934,90)
    s.box(-4.854,-.103,.06,-.775,.474,20.66,'khaki',cap='coping')
    s.box(-5.064,-.611,19.914,-.532,.504,20.77,'ivory',cap='coping')
    name=s.related('WMatID','材料科学楼东侧题名',kind='sign',src='JX4+CL2')
    letters(name,'材料科学楼',-2.974,-.112,12.335,1.106,'brassLetters','bronze','simkai',1.471,True,.083)
    blue_number(s,32,-4.339,-.119,12.996)
    # CL2 木平台、低处横向红字与铭牌，朝向按空白墙和照片边缘推定。
    u=g.at(9.085,-8.852)
    u.box(-5.591,-.653,.11,4.283,.164,3.925,'jxstone')
    u.box(-5.766,-.728,3.862,4.246,.152,4.06,'pale')
    u.write('材料科学与工程学院',.221,-.713,2.845,.421,'sign','simhei',1.029)
    u.write('SCHOOL OF MATERIALS SCIENCE AND ENGINEERING',.221,-.713,2.547,.144,'black','simhei',.635)
    for j in range(2):
        for h in range(3):
            x=-3.87+.716*j;z=1.489+.537*h
            u.block(x,-.715,z-.213,.648,.081,.445,'alloy')
            u.write('福州大学',x,-.768,z+.053,.083,'garnet')
            for v in [-.073,-.106]:u.panel(x-.174,x+.188,-.763,z+v,z+v+.011,'steel')
    u.box(-5.113,-4.665,.07,3.134,-.578,.213,'plinth')
    for j in range(61):
        x=-5.1+j*.134
        u.box(x,-4.621,.213,x+.127,-.578,.25,'wood'if j%7 else 'bark3')
    # 纪念石轮廓
    inscribed_stone(u,3.517,-1.151,'博学远志','明德至诚',1.7)
def inscribed_stone(g,x,y,t,other,height):
    s=g.at(x,y,-11)
    a=None
    for k,(z,d,dx,dy)in enumerate([(.0,.627,.0,0.),(.32,.64,.018,-.032),(.77,.608,-.075,-.03),(.937,.468,-.16,.035),(1.,.206,-.177,.074)]):
        b=[(u,v,z*height+.14)for u,v in circle(dx,dy,d,15)]
        if a:
            for i in range(len(b)):s.quad(a[i-1],a[i],b[i],b[i-1],'buffgrey')
        a=b
    s.polygon(Polygon([(u,v) for u,v,z in b]),height+.14,'buffgrey')
    if not other:s.write(t,-.025,-.666,height*.704,.552,'red','simkai')
    else:
        s.write(t,-.117,-.659,height*.581,.163,'garnet','simkai',1.07,True)
        s.write(other,.062,-.65,height*.664,.163,'garnet','simkai',1.07,True)

