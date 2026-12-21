"""西二附塔与西一旁的轻型围架。平面按 P，立面、桥口及细构据 midA05、midA02 估读。"""
from modules import *
from teaching_wings import RISE
from teaching_passage import rail,teachingdoor
# 原图线经翼楼局部坐标逆变换。四角依次对应从背部左上拍到的四点。
P77263=((-0.214,-24.865),(-.211,-14.783),(4.277,-14.85),(4.405,-23.581))
P47302=((-21.429,-37.885),(-24.905,-23.736),(-10.857,-20.194),(-7.297,-34.325))
H_TOWER=21.445
H_FRAME=8.274
def aux_wall(g,p,z,d):
    for j,(a,b) in enumerate(zip(p,p[1:]+p[:1])):
        t=g.at(*a,direction(a,b))
        t.box(-.016,-.108,z-.089,dist(a,b)+.018,.13,z+d,'stoneGrey',cap='stone')
        t.box(-.044,-.154,z+d-.046,dist(a,b)+.084,.162,z+d+.044,'stoneGrey',cap='pale')
def tower(g):
    # 顶部细窗朝向五楼，旁边可见与教学楼相接的横廊。只建照片外观可证的短廊。
    H=H_TOWER;z=RISE+.102
    pts=P77263
    g.footprint(Polygon(pts),'西二侧塔',5,H,ground=False)
    skin=Polygon(pts)
    g.prism(skin.buffer(-.237,join_style='mitre'),z-.192,H-.258,'plinth',cap='roof')
    for j,(a,b)in enumerate(zip(pts,pts[1:]+pts[:1])):
        w=dist(a,b)
        t=g.at(*a,direction(a,b))
        if j in (1,3):
            t.box(-.061,-.188,z-.099,w+.059,.081,H-.134,'buff')
            if j==1:
                for level in [1,2,3,4]:
                    teachingdoor(t.at(w/2,0,180),RISE*level+.098,level,True)
            else:
                glazed(t.at(0.,0.,180),-w+.532,-.613,-.107,z+.432,H-.494,4,10,'alloy',.075,.062,('petrol','teal','smoked','reflecting'),1,.0)
        else:
            p=t.at(w,0,180.)
            p.box(.0,-.023,z-.073,w,.419,H-.134,'steel')
            glazed(p,.073,w-.062,-.078,z+.009,H-.289,6,10,'grayframe',.11,.076,
                   ('teal','petrol','reflecting','glass','greenGlass'),1,.0)
            # 东立面实墙遮去竖向窗带的北段，楼顶保留通长亮子。
            x0=1.855 if j==2 else .138
            x1=w-.133 if j==2 else w-2.591
            p.box(x0,-.283,z-.037,x1,.018,H-2.216,'buff' if j==2 else 'honey')
            p.box(x0-.102,-.331,H-2.216,x1+.045,.09,H-2.127,'pale')
            for x in [x0+.064,x1-.073]:
                p.block(x,-.29,z,.182,.131,H-z-2.231,'sand')
            for i in range(1,4):
                y=RISE*(i+1)+.042
                p.block(w/2,-.173,y-.218,w,.083,.237,'metal')
            p.block(.51,-.199,H-1.815,.783,.133,.843,'alloy')
            louvre(p,.51,-.284,H-1.679,.592,.384,5,'filter')
        g.block(*a,z-.084,.179,.193,H-z,'alloy')
    g.prism(skin.buffer(.163,join_style='mitre'),H-.29,H,'stoneGrey',cap='rooflight',bottom=True)
    aux_wall(g,pts,H,.182)
    for x,y,r in [(1.628,-20.82,.935),(2.718,-22.373,.422),(.655,-16.927,.355)]:
        g.tube(x,y,H-.009,H+.061,r,'slate',21)
        g.tube(x,y,H+.043,H+.147,r*.87,'alloy',20,r*.692)
    for xi in [.218,3.99]:
        for y in np.arange(-23.51,-15.736,1.618):g.block(xi,y,H-.034,.164,.241,.086,'grayframe')
    a=g.at(1.969,-14.927)
    for side in [-1,1]:
        a.block(side*1.623,2.991,.014,.298,.354,RISE*4+.118,'ivory')
    for floor in range(1,5):
        h=floor*RISE+.098
        a.box(-1.83,-.047,h-.345,1.832,6.289,h,'pale',cap='paver')
        for side in (-1,1):
            t=a.at(side*1.672,.0,90)
            rail(t,.092,5.919,0.,h,1.109,1.523,lite=True)
            t.block(3.,-.112*side,h-.289,6.04,.239,.382,'ivory')
        # 面向附塔的翼楼门。
        teachingdoor(a.at(.0,6.031),h,floor)
    g.mesh.meta['annex']=dict(线=77263,顶高=H,观察='五层附塔及空中联系。玻璃、设备、门洞和具体用途未实测')
def framehouse(g):
    H=H_FRAME;z=4.988
    pts=P47302
    g.footprint(Polygon(pts),'西一附房屋面围架',2,H,ground=False)
    g.prism(Polygon(pts).buffer(.083,join_style='mitre'),4.84,z,'plinth',cap='rooflight')
    aux_wall(g,pts,z,.263)
    for i,(a,b) in enumerate(zip(pts,pts[1:]+pts[:1])):
        t=g.at(*a,direction(a,b))
        L=dist(a,b)
        t.box(-.12,-.146,H-.193,L+.123,.146,H,'metal',cap='coping')
        for k in range(7):
            x=L*k/7
            t.block(x,0,z-.013,.157,.161,H-z-.041,'alloy')
            t.block(x,0,z-.046,.325,.317,.48,'slate')
            t.block(x,.01,H-.292,.263,.271,.259,'grayframe')
            r=x+L/7
            t.block(.5*(x+r),.0,z+1.623,.154,.152,H-z-1.667,'grayframe')
            if k%4==2 or (k==0 and i==2):
                t.beam((x,.064,z+.433),(r,.064,H-.169),.063,.078,'steel')
            if i==2 and k in (1,2):
                glazed(t,x+.119,r-.107,.025,z+.327,z+1.526,2,1,'grayframe',.029,.038,('teal','glass'),1,.0)
        t.box(.021,-.066,z+1.55,L-.021,.091,z+1.742,'grayframe')
        # 立面开敞，透过框架可以看到屋面格线和另一侧。
        for k in range(4):
            t.block(3.814*k+.936,.024,z+.262,.824,.234,.121,'alloy')
    for n in range(1,8):
        u=lerp(pts[0],pts[3],n/8)
        v=lerp(pts[1],pts[2],n/8)
        g.beam((*u,z+.011),(*v,z+.011),.039,.036,'slate')
    g.mesh.meta['annex']=dict(线=47302,顶高=H,观察='屋顶透空格架。材料、构造与用途待核')

