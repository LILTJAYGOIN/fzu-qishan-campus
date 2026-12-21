"""从教学楼门口走到路缘。以局部门向坐标拼接台阶、廊面与院道。
总图给出屋盖、边线和伸出长度。室内标高、灯具和栏杆按照片比例估算。
"""
from modules import *
def bikegap():
    from teaching_passage import approaches
    x=base(265,565).at(-66.96,-73.705).poly(rect(-4.46,-10.56,4.46,-2.69))
    return union([x]+[f.poly(rect(-2.581,-d,2.581,.0))for k,f,d in approaches()])
def pass_zones():
    f=base(490,358)
    L=base(508,476).at(-73.68,16.44)
    return [
      ('H04',L.poly(union([rect(-1.29,-25.67,6.99,-12.46),rect(-28.22,-17.25,.38,-14.28),rect(-12.7,-24.37,.12,-22.16)]))),
      ('N02',f.at(-102.51,29.87,24.95).poly(rect(-4.69,-13.45,4.236,13.71))),
      ('N06',f.poly(rect(-5.35,21.79,5.38,29.18))),
      ('N08',f.poly(union([rect(38.44,21.96,46.11,34.46),rect(47.42,23.06,53.97,32.87)])))]
def landing(s,h,y0,y1,width,m='pavement',left=0.):
    # 从左边树池到右边盲道边，设一道可拆洗的盖板沟。铺装略向道路找坡。
    z=h+.002;dx=width*.5;a=left-dx;b=left+dx
    s.box(a,y0,-.211,b,y1,h-.004,'retaining')
    s.flat(a,y0,b,y1,h-.002,'slate')
    n=max(3,round(width/1.065));w=(b-a)/n
    r=ceil((y1-y0)/.816)
    for j in range(r):
        c=y0+(y1-y0)*j/r;d=y0+(y1-y0)*(j+1)/r
        for i in range(n):
            x=a+i*w
            s.flat(x+.004,c+.005,x+w-.004,d-.005,z,m if i not in (0,n-1) else 'slate')
    for y in [y0+.197]:
        s.flat(a+.22,y-.124,b-.22,y+.124,z+.005,'steel')
        for x in np.arange(a+.242,b-.25,.068):
            s.flat(x,y-.109,x+.026,y+.109,z+.01,'grayframe')
        for x in np.arange(a+.224,b-.222,.949):
            s.flat(x,y-.117,x+.027,y+.117,z+.014,'sash')
def practice_gate(g):
    # P38485 宽约 11.32 米的入口偏西。P38483 是第二个浅凸窗，不把整排首层用实心墙封住。
    q=g.at(42.44,34.232)
    q.box(-5.443,-.72,.014,5.443,.771,.914,'plinth',cap='pavement')
    portals(q,9.96,.911,3.324,'生命科学研究所',True,'pale',2.617)
    q.stairs(0,-2.803,10.582,6,.131,.353,.122)
    s=g.at(60.102,34.58)
    s.box(-4.233,-1.651,.064,4.232,.407,3.91,'beige',cap='eave')
    glazed(s,-4.072,4.065,-1.695,.837,3.461,6,1,'metal',.091,.088,('teal','glass','petrol','smoked'),2,0.)
    for i in (-1,1):
        u=s.at(4.233*i,-.81,i*90.)
        glazed(u,-.706,.711,-.038,.837,3.461,2,1,'metal',.084,.077,('teal','glass'),1,0.)
        s.block(4.221*i,-1.611,.174,.176,.251,3.661,'ivory')
    s.box(-4.367,-1.808,3.839,4.358,.169,4.054,'ivory',cap='coping')
    for z in (.767,3.498):
        s.box(-4.213,-1.808,z,4.211,-1.581,z+.136,'pale')
def glazed_gate(g):
    # 泉港楼 Q1、Q2。架空通廊朝院落，门在入廊的右侧。系名为片中常态屏示意。
    # 保留西头圆角高墙的竖题。此处使用门厅灯箱，不沿用启用仪式横幅。
    q=g.at(4.974,-.368,-90)
    from vestibule import interior
    interior(q.at(0,0,z=.146),8.122,3.022,5.726,'N02')
    q.box(-4.347,-.132,2.342,4.119,.279,3.29,'cascade')
    q.box(-4.347,-.126,.107,-4.072,.218,2.584,'cascade')
    q.box(4.041,-.126,.107,4.235,.218,2.584,'cascade')
    for h in (1.11,2.217):
        for x in (-2.22,2.22):q.block(x,-.458,h,.825,.024,.012,'metal')
    for i in [-1,1]:
        x=i*2.235
        q.block(x,-.181,.159,.832,.594,2.288,'charcoal')
        q.block(x,-.136,2.424,.461,.508,.831,'cascade')
        q.block(x,-.275,.161,.845,.398,.124,'ink')
        q.block(x,-.457,2.382,.787,.094,.088,'steel')
        x=i*3.412
        glazed(q,x-.69,x+.69,-.189,.329,2.667,2,1,'steel',.096,.072,('balustrade',),1,0.)
        q.block(x,-.164,.118,1.498,.317,.211,'cascade')
        q.block(x,-.256,2.671,1.602,.146,.217,'ash')
    glazed(q,-1.856,1.856,-.208,.177,2.334,4,1,'sash',.062,.036,('balustrade',),1,0.)
    q.block(0,-.446,2.277,5.347,.662,.229,'charcoal')
    q.block(0,-.776,2.289,5.37,.017,.178,'steel')
    q.block(0,-.214,2.502,4.117,.194,.697,'black')
    q.block(0,-.32,2.564,3.984,.03,.579,'ink')
    for x in [-1.33,0.,1.33]:q.tube(x,-.641,2.248,2.289,.078,'halogen',12)
    q.write('泉港楼',0,-.362,2.841,.412,'sign')
    g.mesh.meta.setdefault('door_letters',[]).append(dict(label='泉港楼',base=list(q.p(0,0,2.321)),a=q.a,w=5.9,d=.767,letter_y=-.362,height=.412,indoor=True))
    for i in (-1,1):
        q.block(i*.067,-.288,.962,.041,.041,.486,'chrome')
        for z in (.99,1.42):q.block(i*.067,-.255,z,.038,.11,.026,'chrome')
        q.block(i*.931,-.219,1.077,1.773,.012,.043,'silvergrey')
    q.flat(-1.88,-1.337,1.88,-.217,.182,'plinth')
    q.flat(-1.81,-1.292,1.81,-.351,.187,'steel')
    # 铝格栅、吊筒灯、门厅玻璃和错缝地面。
    g.box(-4.904,-6.744,3.215,4.948,6.742,3.307,'whiteframe')
    for x in np.linspace(-4.831,4.885,68):
        g.block(x,0,3.094,.036,13.443,.1,'sash')
    for x in (-2.66,2.375):
        for y in (-4.293,.033,4.347):
            g.tube(x,y,2.98,3.266,.024,'steel',8)
            g.tube(x,y,2.907,3.041,.059,'metal',9)
            g.tube(x,y,2.786,2.914,.165,'grayframe',13,top=.071)
            g.tube(x,y,2.755,2.788,.148,'light',13)
    w=g.at(-4.97,0,90)
    w.box(-6.674,-.047,.133,6.624,.322,3.232,'plinth')
    glazed(w,-6.638,6.613,-.081,.173,3.137,10,2,'steel',.089,.067,('petrol','teal','navy','blue','glass'),1,0.)
    for y in [-4.326,-1.831,1.368,4.279]:
        w.block(y,-.179,.173,.095,.187,3.012,'steel')
    for i in (-1,1):
        for x in (-5.17,5.17):
            g.block(x,i*5.648,.077,.631,.778,3.23,'granite')
            g.block(x,i*5.648,.104,.669,.816,.241,'charcoal')
    for x in (4.982,):
        for a,b in [(-6.773,-4.563),(3.984,6.807)]:
            g.box(x-.19,a,.121,x+.692,b,3.241,'granite')
            g.box(x-.211,a,.134,x+.708,b,.453,'cascade')
    g.box(-5.73,-6.797,.007,5.691,7.27,.156,'slate')
    # 瓷砖厚度含找平层，灰缝表面比砖面低 3 毫米。缝内不应直接露出原底板。
    g.box(-4.941,-6.762,.155,4.932,7.225,.174,'stoneGrey')
    for j,y in enumerate(np.arange(-6.762,7.22,.896)):
        for i,x in enumerate(np.arange(-4.941,4.86,.898)):
            g.flat(x,y,min(x+.891,4.932),min(y+.888,7.225),.177,'tile')
    landing(g,.139,-12.894,-6.779,7.824,'paver',-.334)
    g.box(-4.164,-11.97,.081,3.492,-11.563,.146,'pale')
    g.box(-4.164,-13.291,-.119,3.492,-12.798,.091,'curb')


def labyard(g):
    # 按 Q2 对楼重组外廊和双跑楼梯。踏步以北楼的楼面为终点，避免在架空层内起步。
    delta=(23.97-.142)/6
    front=11.626
    top=.142+delta*5+.263
    g.box(-18.67,7.152,-.173,8.48,14.254,.132,'paver',cap='pavement')
    for x in [-18.341,-14.79,-11.175,-7.711,-.504,3.791,7.984]:
        g.block(x,front+.198,.115,.371,.439,top-.131,'apricot')
        g.block(x,front+.198,.136,.425,.467,.381,'plinth')
    for j in range(6):
        z=.142+j*delta
        g.box(-18.562,front,z-.315,8.214,14.382,z,'apricot',cap='pavement')
        if j:
            for a,b in [(-18.419,-7.835),(-5.936,8.087)]:
                handrail(g,[(a,front+.19,z),(b,front+.19,z)],1.105,1.76,'alloy',False)
                for x in np.arange(a+.095,b,.174):
                    g.block(x,front+.19,z,.027,.042,1.077,'grayframe')
                g.block((a+b)*.5,front+.19,z+.126,b-a,.058,.061,'sash')
        g.block(7.996,12.038,z+.374,.082,.292,.514,'steel')
        for x in [-18.341,-14.79,-11.175,-7.711,-.504,3.791,7.984]:
            g.block(x,front-.043,z+.673,.384,.061,.396,'stone')
        if j:
            g.box(-18.516,front-.064,z-.277,8.15,front+.044,z-.143,'porcelain')
            g.box(-18.516,front-.076,z-.299,8.15,front+.044,z-.271,'stoneGrey')
    for x in (-7.529,-1.207):
        g.block(x,8.091,.022,.357,.369,top-.274,'granite')
    for j in range(5):
        z=.142+j*delta
        # 右侧为半层平台，左侧接走廊。
        g.box(-7.711,7.856,z-.243,-5.862,11.874,z,'apricot',cap='pavement')
        g.box(-2.031,7.856,z+delta*.5-.255,-.429,11.853,z+delta*.5,'apricot',cap='pavement')
        for y,start,sg,u in [(8.888,-5.862,1,z),(10.711,-2.031,-1,z+delta*.5)]:
            q=g.at(start,y,-90*sg)
            l=3.831;h=delta*.5
            for a in (-.872,.872):
                q.beam((a,0,u-.097),(a,l,u+h-.097),.147,.258,'apricot')
            for k in range(12):
                q.box(-.856,k*l/12,u+(k+1)*h/12-.186,.856,(k+1)*l/12,u+(k+1)*h/12,'ivory',cap='pavement')
            a=-.839*sg
            handrail(q,[(a,0,u+.075),(a,l,u+h+.075)],1.011,.264,'grayframe',False)
        for x in (-7.54,-.569):
            v=z if x< -5 else z+delta*.5
            handrail(g,[(x,7.982,v),(x,11.64,v)],1.074,.288,'steel',False)
            x0,x1=(-7.698,-5.862) if x< -5 else (-2.031,-.503)
            handrail(g,[(x0,8.041,v),(x1,8.041,v)],1.05,.247,'metal',False)
    g.box(-7.71,7.839,top-.374,-5.862,11.984,top-.216,'apricot',cap='pavement')
    handrail(g,[(-7.536,11.71,top-.213),(-7.536,7.983,top-.213),(-5.97,7.983,top-.213)],1.057,.221,'metal',False)
    g.box(-18.533,11.486,23.28,8.203,14.268,23.615,'apricot',cap='coping')
    for x in [-18.341,-14.79,-11.175,-7.711,-.504,3.791,7.984]:
        g.block(x,front+.198,top-.171,.313,.399,23.44-top+.23,'apricot')
    from qg_garden import dressing
    dressing(g,g.at(4.974,-.368,-90))
    # 侧边通到走廊，未在出入口中线安置高灌木。
    g.box(4.34,7.067,-.063,7.971,7.552,.134,'slate')
def lawcourt(g):
    from courtmarks import OUTLINE
    oval=Polygon(OUTLINE)
    g.footprint(oval,'模拟法庭',1,6.58)
    g.prism(oval,.002,6.472,'stone',cap='rooflight')
    g.prism(oval.buffer(.058,quad_segs=3),-.081,.527,'plinth',cap='pale')
    g.prism(oval.buffer(.476,quad_segs=3),6.03,6.541,'porcelain','rooflight',bottom=True)
    rim=oval.buffer(.289,quad_segs=3)
    g.prism(rim.difference(oval.buffer(-.131,quad_segs=3)),6.514,7.035,'ivory','coping')
    g.prism(oval.buffer(.31,quad_segs=3).difference(oval.buffer(-.15,quad_segs=3)),7.026,7.095,'slate','eave')
    # 扇形保温层分缝和环沟在平投影内生成，凹角不按椭圆推算。
    inset=oval.buffer(-.583,quad_segs=3)
    g.prism(inset,6.498,6.592,'eave','roof')
    g.prism(inset.buffer(-.51).difference(inset.buffer(-.582)),6.594,6.603,'pavement')
    arc=sh.orient_polygons(oval).exterior
    for i in range(38):
        p=arc.interpolate(i/38,normalized=True);u=arc.interpolate((i-.41)/38,normalized=True);v=arc.interpolate((i+.41)/38,normalized=True)
        x,y=p.x,p.y
        if y< -10.87 and -3.93<x<10.05 or y>9.58 and -10.9<x<.52:continue
        t=g.at(x,y,direction(u.coords[0],v.coords[0]))
        t.block(0,-.074,.347,.469,.361,5.717,'beige')
        if (i+1)%38 in range(13,18):continue
        t.block(-.02,-.287,.529,.162,.071,5.406,'stone')
        u,v=arc.interpolate((i+.098)/38,normalized=True),arc.interpolate((i+.912)/38,normalized=True)
        if v.y< -11.19 and -3.5<v.x<10.4:continue
        a,b=u.coords[0],v.coords[0]
        w=dist(a,b);s=g.at(*a,direction(a,b))
        if w>1.395:
            s.box(.02,-.13,1.493,w-.02,.203,4.957,'charcoal')
            glazed(s,.088,w-.084,-.161,1.606,4.787,2,1,'grayframe',.092,.073,('aqua','blue','glass','smoked'),1,.017)
            s.box(.041,-.268,3.924,w-.022,-.071,3.993,'alloy')
            s.box(-.026,-.252,1.408,w+.049,.106,1.608,'ivory')
            s.box(-.067,-.376,4.976,w+.078,.19,5.178,'pale',cap='slate')
        if i%4==0:
            g.beam((x*.205,y*.205,6.601),(x*.861,y*.861,6.601),.044,.023,'stoneGrey')
    for i in range(4):
        x,y=polar(11.44,6+i*90)
        g.block(x,y,6.58,.411,.455,.397,'plinth')
        g.tube(x,y,6.938,7.319,.143,'grayframe',11)
        g.tube(x,y,7.306,7.437,.24,'sash',12,top=.127)
    # P43325、43326、52193 北端凸出的小楼梯和门斗。
    t=g.at(-3.322,13.173,176.8)
    t.box(-1.987,-.276,.102,1.99,2.286,4.111,'beige',cap='roof')
    glazed(t,-1.337,1.271,-.303,1.416,3.713,3,1,'alloy',.11,.101,('blue','teal'),1,0.)
    t.box(-2.142,-.527,3.91,2.12,2.293,4.178,'ivory',cap='slate')
    t=g.at(-10.126,10.612,-69.)
    t.stairs(0,0,1.539,10,.137,.513)
    t.box(-.859,5.06,-.01,.867,5.911,1.364,'plinth',cap='pavement')
    # 南侧的两条虚线 P42481–42497 顺着法学院长轴，落在门厅与北翼之间。
    p=g.at(2.717,-13.801)
    p.box(-3.709,-.196,.026,3.688,1.206,3.643,'beige')
    p.box(-3.714,-.901,-.096,3.732,1.033,.461,'plinth',cap='tile')
    portals(p,5.621,.461,2.565,'模拟法庭',False,'beige')
    g.mesh.meta.setdefault('door_letters',[]).append(dict(label='模拟法庭',base=list(p.p(0,0,3.026)),a=p.a,w=5.621,d=.61,letter_y=-.643,height=.74,indoor=True))
    p.stairs(0,-2.073,6.834,3,.146,.411,.024)
    p.box(-3.578,-11.771,-.118,3.794,-1.939,.028,'plinth',cap='pavement')
    p.box(-3.742,-11.872,4.082,3.999,.731,4.327,'ivory',cap='roof')
    for i,x in enumerate((-3.369,3.516)):
        p.block(x,-5.59,3.911,.361,12.102,.318,'pale')
        p.block(x,-5.59,4.295,.249,12.325,.194,'beige',cap='coping')
        for j,y in enumerate((-2.396,-6.782,-10.978)):
            xx=x+(i-.5)*(.073*j)
            p.block(xx,y,.013,.392,.481,4.176,'beige')
            p.block(xx,y,.024,.451,.527,.29,'granite')
            p.block(xx,y,3.737,.523,.647,.198,'ivory')
        p.tube(x-.212,-10.805,.181,4.368,.068,'metal',8)
    for j,y in enumerate(np.arange(-10.997,-.337,2.141)):
        p.block(.075,y,3.987,7.298,.182,.212,'ivory')
        if j%2==1:
            for x in (-1.682,1.704):p.tube(x,y,3.931,4.002,.146,'light',12)
    s=g.at(2.864,-25.17,180)
    s.box(-3.256,-.204,.019,3.269,.652,3.862,'latte')
    portals(s,4.562,.087,2.967,'',False,'pale')
    s.box(-3.463,-.797,-.071,3.479,.369,.082,'slate')
    # 西侧通路和靠墙拐角。维持 P159337 中的三株树之间的地被。
    g.box(-27.536,-17.03,-.154,-.562,-14.459,.021,'retaining',cap='paver')
    g.box(-12.658,-24.221,-.12,-.22,-22.395,.019,'slate',cap='pavement')
    for y in (-14.53,-16.984):
        g.block(-14.053,y,.013,26.889,.116,.046,'curb')
    for x in np.arange(-26.11,-1.12,2.627):
        g.flat(x,-16.94,x+.029,-14.628,.024,'stoneGrey')

