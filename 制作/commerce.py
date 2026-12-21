"""经济与管理学院。P42392–42442、42946–42984、43648–43655。
院网 H1 提供立面，H2 补雨棚和入口两侧漏窗。总图弧形附跨的用途、窗样为推定。
"""
from modules import *
def rounded(g):
    # P43650 的半圆弧接入文科二号楼东侧院落。直边轴向与立面相同。
    t=g.at(-15.273,11.907)
    r=3.598
    outer=Polygon([(-r,-6.923),(r,-6.923),*arc(0,0,r,.0,180.,26)])
    t.footprint(outer,'西侧圆端梯间',4,16.876)
    t.prism(outer,.04,16.834,'honey','roof')
    t.prism(outer.buffer(.164),.056,.523,'plinth','step')
    t.prism(outer.buffer(.116),16.79,16.951,'ivory','roof')
    t.prism(outer.buffer(.077).difference(outer.buffer(-.154)),16.946,17.554,'buff','coping')
    t.prism(outer.buffer(.103).difference(outer.buffer(-.179)),17.552,17.641,'stone','eave')
    for sign in (-1,1):
        w=t.at(r*sign,-2.905,sign*90)
        for j in range(4):
            z=1.334+4.051*j
            for x in [-1.128,.035,1.21]:
                glazed(w,x-.364,x+.364,-.019,z,z+1.864,1,2,'alloy',.064,.079,('smoked','teal','glass'))
                ledge(w,x-.402,x+.402,-.018,z,.173,.107,'ivory')
        w.tube(-sign*2.131,-.115,.16,16.936,.079,'pipe')
        for z in np.arange(.7,16.,2.172):w.block(-sign*2.131,-.09,z,.195,.206,.043,'metal')
    for j in range(26):
        a0=j*180/26
        a1=(j+1)*180/26
        p,q=arc(0,0,r,a0,a1,1)
        s=t.at(*p,direction(p,q));w=dist(p,q)
        for k in range(4):
            z=.773+4.02*k
            ledge(s,-.004,w+.004,-.008,z,.072,.073,'beige')
            if not 10<=j<=15:continue
            s.panel(0,w,-.029,z+.997,z+2.845,'blue'if k%2==0 else 'gshade')
            s.block(.0,-.075,z+.967,.056,.106,1.937,'grayframe')
            ledge(s,-.01,w+.01,-.048,z+1.052,.119,.087,'stone')
            ledge(s,-.002,w+.002,-.045,z+2.317,.06,.043,'alloy')
            ledge(s,-.008,w+.008,-.051,z+2.919,.124,.079,'beige')
    t.block(-1.123,-3.12,16.896,1.722,1.811,.267,'stone',cap='rooflight')
    for j in range(5):t.block(-1.748+.313*j,-3.12,17.15,.035,1.711,.052,'metal')
def screens(g):
    # 方孔为可透视的格墙，不在平面上画黑方格
    for a,b in [(-19.81,-12.414),(-11.458,-4.532),(6.381,13.232),(14.441,21.665)]:
        count=round((b-a)/.526)
        for y in (-6.811,):
            g.box(a,y,.111,b,y+.314,.803,'stoneGrey')
            for x in np.linspace(a,b,count+1):g.block(x,y,.766,.092,.261,3.129,'buffgrey')
            for z in np.linspace(.806,3.846,7):g.block((a+b)/2,y,z,b-a+.08,.271,.091,'buffgrey')
            g.box(a-.08,y-.139,3.91,b+.08,y+.164,4.766,'beige')
    # H2 深石围框、暗色屏及约十格玻璃雨棚
    t=g.at(.967,-6.362)
    t.block(0.,.48,.432,9.986,4.81,.053,'step')
    for d in [-1,1]:t.block(d*4.69,.651,.122,.765,5.529,5.272,'stoneGrey')
    glazed(t,-4.423,4.412,-1.598,.495,3.837,8,1,'grayframe',.095,.081,('smoked','gshade','teal','night'),2,.0)
    for x in [-1.235,-.989,-.136,.142,1.004,1.276]:t.block(x,-1.752,1.175,.064,.074,.979,'chrome')
    t.box(-4.421,-1.796,3.812,4.399,-.117,4.312,'silver')
    t.box(-4.368,-1.828,4.301,4.367,-.212,5.492,'jet')
    for z in np.arange(4.343,5.46,.081):t.block(0.,-1.837,z,8.682,.035,.01,'ink')
    for x in np.linspace(-8.629,8.654,17):
        t.block(x,-3.038,5.309,.133,4.962,.247,'steel')
        t.block(x,-5.49,5.353,.15,.148,.196,'alloy')
    for j in range(6):
        y=-5.484+.972*j
        t.block(.0,y,5.448,17.347,.064,.115,'metal')
        if j<5:t.flat(-8.622,y+.036,8.661,y+.91,5.529,'balustrade')
    t.stairs(0,-5.524,11.045,3,.129,.513,.09,'granite',False)
    for u in range(-3,4):
        t.flat(u*1.421-.006,-5.512,u*1.421+.006,-5.014,.222,'plinth')
def main(g,tan,cler,white):
    mid=vary(tan,ratio=.77,style=0,mull=3,quality=2,ac=.033)
    blockhouse(g,1.021,.911,42.95,8.81,3,15.29,mid,ends=cler,label='斜轴主厅',blank=(0,1,3),plant=1,drains=False)
    for side in [-1,1]:
        e=-24.973 if side<0 else 26.97
        blockhouse(g,e,.274,9.386,12.737,4,16.451,vary(cler,ratio=.41,body='honey'),label='折角侧跨',plant=0,ends=white,blank=(0,))
        s=g.at(e,-6.103)
        for x in ([-3.218,-1.449,.467,2.397] if side<0 else [-.485,1.055,2.614]):
            glazed(s,x-.317,x+.339,-.038,10.461,13.382,1,2,'alloy',.079,.084,('gshade','teal','smoked'))
        glazed(s,-4.121,4.048,-.026,7.853,10.163,7,2,'alloy',.116,.096,('greenGlass','skyroof','gshade','blind'),2)
        if side>0:
            glazed(s,-3.818,-1.944,-.046,11.011,13.353,2,2,'metal',.088,.073,('smoked','teal','greenGlass'))
        # H1 两端有通廊和侧入口。玻璃后退，边柱不与雨棚重叠。
        glazed(s,-4.163,4.151,-.058,.511,4.517,7,2,'metal',.096,.104,('smoked','petrol','greenGlass','glass'),2)
        for z in [.418,4.524]:s.block(.0,-.093,z,8.672,.246,.264,'ivory')
        for x in [-4.377,4.391]:s.block(x,-.096,.057,.356,.471,4.778,'ivory')
        for x in [-.125,.086]:s.block(x,-.197,1.117,.039,.116,.807,'chrome')
        s.box(-4.621,-2.964,5.276,4.638,.071,6.019,'ivory',cap='stone')
        handrail(s,[(-4.296,-2.793,6.014),(4.31,-2.793,6.014)],.89,1.138,'metal')
        s.block(side*2.556,-2.467,.092,.517,.473,5.263,'honey')
        s.tube(-side*3.791,-.077,.036,16.34,.063,'pipe')
    rounded(g)
    # H1 六道高白柱。总图所示中心距约 8.57 米，横向分五组遮阳。
    xs=[-20.471,-11.937,-3.351,5.269,13.892,22.366]
    for i,x in enumerate(xs):
        g.block(x,-9.066,.143,.77,1.378 if 0<i<5 else 1.849,19.322,'porcelain')
        for z in np.arange(1.447,19.3,1.365):
            g.block(x,-9.769 if i in [1,2,3,4] else -9.994,z,.771,.026,.018,'silvergrey')
        g.block(x,-6.388,18.716,.773,7.291,.792,'porcelain',cap='coping')
        g.block(x,-6.323,5.477,.792,5.955,.746,'ivory')
    for group,(a,b) in enumerate(zip(xs,xs[1:])):
        c=(a+b)*.5
        for z in [6.159,10.866]:
            glazed(g,a+.337,b-.334,-3.689,z+.359,z+3.58,6,3,'grayframe',.105,.081,('gshade','smoked','greenGlass','aqua','teal'),2,.024)
            g.block(c,-3.869,z+3.512,b-a-.007,.636,1.313,'honey')
            # 每组两扇活动百叶，四边为铝型材
            for d in [-1,1]:
                xc=c+1.637*d
                g.block(xc,-9.218,z+.099,3.278,.182,.127,'pale')
                for x in [xc-1.589,xc+1.589]:g.block(x,-9.217,z+.094,.108,.202,4.455,'ivory')
                for j in range(14):
                    h=z+.247+j*.321
                    g.block(xc,-9.224,h,3.125,.149,.069,'ivory',cap='porcelain')
                for x in [xc-.879,xc+.829]:g.block(x,-9.157,z+.145,.048,.067,4.411,'pale')
            hgroup=group+(5 if z>10 else 0)
            for j,dx in enumerate([-1.854,-.657,.517,1.783]):
                if not j in [(0,1,2),(0,1,3),(0,1,2,3),(1,2),(0,1,3),(0,1,2,3),(0,2,3),(0,1,2),(1,2),(0,2,3)][hgroup]:continue
                c0=(3*j+hgroup*7)%11
                v=g.at(c+dx+.052*sin(24*c0),-8.552+.071*cos(11.*c0),1.386*sin(7.*c0))
                hh=.688+.061*(c0%4)
                tint=('ac','ivory','pipe','ac','pale')[c0%5]
                v.block(0,0,z+.437,1.048,.439,hh,tint)
                v.block(0,.051,z+.382,1.114,.587,.111,'metal')
                v.tube(-.421,.073,z+.278,z+.574,.031,'pipe')
                from building_detail import fan,duct
                fan(v,-.093,-.232,z+.437+.51*hh,hh*.417,True,'silver' if c0%3 else 'alloy',int(c0%4!=1),15)
                v.block(.383,-.232,z+hh+.286,.128,.02,.048,'deepblue' if c0%2 else 'red')
                duct(v,[(.503,0,z+.64),(.565,.043,z+.578),(.591,.624,z+.526),(.587,1.356,z+.321)],.041,'pipe')
            g.block(c,-8.369,z+.204,6.422,1.371,.202,'cream',cap='coping')
            # 外机搁板在一层白色过梁后收头，连续细排水管接到每跨两侧。
            g.block(c,-9.044,z+.317,6.496,.057,.086,'metal')
            for x in [a+.546,b-.549]:
                g.tube(x,-8.929,z+.078,z+4.794,.054,'pipe',8)
                g.tube(x,-8.929,z+2.837,z+2.896,.073,'silver',8)
        for x in np.linspace(a+.791,b-.774,7):
            g.block(x,-5.907,18.971,.213,6.394,.27,'ivory')
        g.block(c,-9.172,15.622,6.549,.29,.201,'ivory')
        g.block(c,-9.107,15.73,6.486,.141,2.177,'latte')
        for j in range(10):g.block(c,-9.264,15.855+j*.22,6.433,.156,.086,'cream')
    g.box(-20.881,-9.986,18.586,22.79,-8.952,19.555,'porcelain',cap='coping')
    g.box(-29.73,-9.671,5.622,31.685,-3.368,6.193,'ivory',cap='eave')
    g.box(-20.337,-9.846,6.097,22.372,-9.293,6.364,'buffgrey',cap='ivory')
    g.box(-20.121,-9.978,5.784,22.121,-9.334,8.521,'stone',cap='coping')
    for x in np.arange(-20.026,22.,1.167):g.panel(x,x+.023,-9.994,5.829,8.479,'metal')
    for z in [6.729,7.659]:g.block(.992,-9.994,z,42.124,.038,.016,'metal')
    from jiaxi import letters
    t=g.related('H11ID','经管学院 · 门楣题字',kind='sign',src='H1+H2')
    letters(t,'经济与管理学院',-1.741,-10.143,7.124,1.734,'sign','garnet','simkai',1.684,False,.131)
    # 底部窄钢轨承字，背栓留在字画后方，不在字间直立撑杆。
    for x in np.linspace(-10.501,7.019,7):
        g.block(x,-10.061,6.794,.048,.123,.574,'metal')
    for x in [-11.876,-3.043,5.757,8.873]:
        g.rod((x,-10.054,8.583),(x-.138,-10.689,5.846),.022,'alloy',7)
        g.rod((x,-10.054,8.583),(x+.096,-10.681,5.863),.019,'metal',7)
        g.block(x,-10.049,8.42,.149,.109,.238,'steel')
    g.box(-12.146,-10.841,5.773,9.093,-9.916,5.866,'alloy',cap='coping')
    for x in np.arange(-10.317,7.44,1.178):
        g.block(x,-10.54,5.891,.284,.141,.126,'dark')
        g.panel(x-.104,x+.103,-10.617,5.925,5.992,'pale')
    g.flat(-33.456,-18.716,34.519,-3.179,.129,'plaza')
    screens(g)

