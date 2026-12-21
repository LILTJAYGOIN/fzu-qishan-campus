"""图书馆二层平台、十字钢柱、帆拱和内侧立面。
柱位依照 P 22 处符号拟合。采光顶角点由斜拍、天底及柱列共同约束。
膜片截面、采光井、室内可见陈设和灯具按照片推定。
"""
from geo import *
from modules import glazed
GRID=(-2.220615,.704457,-44.364347)
G=Frame(*GRID)
DELTA=(2.536,-2.138)
# 表内顺序分别为 P 图元、柱列、柱行。保留图纸内三个空位。
POSTS=[(46687,-2,1),(46689,-2,2),(46690,0,2),(77170,-2,-1),(77171,-2,0),
       (77173,-1,1),(77174,-1,-1),(77177,0,1),(77178,0,0),(77179,1,1),
       (77180,1,2),(77181,2,2),(77186,-2,-2),(77302,1,-2),(77303,0,-1),
       (77304,2,-2),(77305,2,1),(77310,2,0),(77311,1,0),(77312,2,-1),
       (77355,0,-2),(77356,1,-1)]

def top(y):
    return 25.04-(y-DELTA[1])*.013
def column(a,x,y,base,cap,large):
    t=a.at(x,y)
    radius=.314 if large else .267
    t.block(0,0,base-.062,.862,.864,.162,'granite',cap='slate')
    t.block(0,0,base+.096,.663,.666,.098,'iron',cap='metal')
    t.tube(0,0,base+.161,cap,.158,'steel',12)
    # 每侧两翼缘和腹板。深色下段嵌灯具，顶部由钢耳板连接连续主梁。
    for i in range(4):
        s=t.at(0,0,i*90)
        s.box(-.041,-radius,base+.18,.041,-.094,cap,'metal')
        for h1,h2,m in [(base+.162,base+4.229,'ink'),(base+4.229,cap-.338,'sash'),(cap-.338,cap+.017,'metal')]:
            if h2<=h1:continue
            s.box(-.114,-radius-.021,h1,.115,-radius+.022,h2,m)
            s.box(-.123,-radius+.007,h1,-.095,-radius+.091,h2,'steel')
        s.block(0,-radius-.029,base+2.121,.197,.107,.68,'metal')
        s.block(0,-radius-.095,base+2.16,.158,.061,.57,'whiteframe')
        s.panel(-.061,.061,-radius-.129,base+2.186,base+2.696,'warmbulb')
        for dx in (-.182,.182):s.tube(dx,-.213,base+.184,base+.232,.026,'silver',7)
    t.block(0.,0.,cap-.195,.718,.716,.217,'iron',cap='metal')

def sail(a,x0,y0,x1,y1,phase):
    """垂直帆拱张在弦杆下。边索有拉弧，缝中留光。"""
    dx=x1-x0;dy=y1-y0;L=hypot(dx,dy)
    if L<2.4:return
    low=2.34 if L>5. else 1.27
    def node(u,v):
        x=x0+u*dx;y=y0+u*dy
        # 两翼收至吊耳，中段上拱。张力使膜片向来光面偏转。
        arch=(max(0.,4*u*(1-u)))**.548
        off=(.262*v+.152*sin(v*pi))*arch*phase
        z=top(y)-1.861-v*(.219+low*(1.-arch))
        return (x-off*dy/L,y+off*dx/L,z)
    left=None
    for i in range(15):
        now=[node((1-cos(pi*i/14))*.5,v)for v in (0,.32,.697,1.)]
        if left:
            for j in range(3):a.quad(left[j],now[j],now[j+1],left[j+1],'linen' if j!=2 else 'ivory')
            a.rod(left[-1],now[-1],.029,'grayframe',5)
        left=now
    for u in (0.,1.):a.rod(node(u,0),node(u,1),.039,'steel',6)
def structure(g):
    from libraryroof import A,B
    t=g.related('L03Steel','中庭 · 十字钢柱与吊挂单元',kind='detail',src='P+LS03+LS06+linHall01')
    a=t.at(*GRID)
    b=g.related('L03Sails','中庭 · 帆拱遮阳与边索',kind='detail',src='linHall01+建筑设计分析').at(*GRID)
    levels=[]
    for key,i,j in POSTS:
        x=i*7.5;y=j*7.5
        u,v=G.p(x,y)
        # 穿楼板的立柱轴线始终不变。平台下端延入底层内墙或独立基础。
        h=4.552
        a.block(x,y,-.164,.526,.528,h+.179,'granite')
        column(a,x,y,h,top(y)-1.742,key in (77302,77312,77304))
        levels.append([key,i,j,round(u,5),round(v,5),round(top(y)-1.742,4)])
    XX,YY=DELTA
    xs=[j*7.5 for j in range(-2,3)]
    ys=xs.copy()
    # 梁端靠外墙，柱跨内使用交错腹杆。中间挑空，不留任何横穿入口的架空罩板。
    for i,x in enumerate(xs):
        for z,mat,width in [(-1.719,'metal',.29),(-.343,'sash',.242)]:
            a.beam((x,YY-B,top(YY-B)+z),(x,YY+B,top(YY+B)+z),width,.223,mat)
        for y0,y1 in zip([YY-B]+ys,ys+[YY+B]):
            n=max(1,round((y1-y0)/2.5))
            for j in range(n):
                y=y0+(y1-y0)*j/n
                v=y+(y1-y0)*.5/n
                end=y+(y1-y0)/n
                a.beam((x,y,top(y)-1.72),(x,v,top(v)-.344),.116,.123,'metal')
                a.beam((x,v,top(v)-.344),(x,end,top(end)-1.72),.116,.123,'metal')
            if -15.1<y0<15 and y1<=15:sail(b,x,y0,x,y1,(-1)**i)
        for y in ys:a.block(x,y,top(y)-1.88,.242,.245,1.644,'steel')
    for i,y in enumerate(ys):
        for z,w,mat in [(-.36,.259,'alloy'),(-1.69,.229,'sash')]:
            a.block(XX,y,top(y)+z-.117,2*A,w,.234,mat)
        for x0,x1 in zip(xs,xs[1:]):
            sail(b,x0,y,x1,y,(-1)**i)
            for n in range(3):
                x=x0+2.5*n
                a.beam((x,y,top(y)-1.695),(x+1.247,y,top(y)-.346),.081,.082,'alloy')
                a.beam((x+1.247,y,top(y)-.346),(x+2.5,y,top(y)-1.695),.081,.082,'alloy')
    t.scene.info['L03Columns']=dict(grid=GRID,spacing=7.5,source=levels)


def curtain(s,length,h,level=4,base=4.55):
    # 从共享平台观察到的钢化玻璃、层间背板、打开的门和幕墙夹持件。
    n=max(5,round(length/1.516))
    dx=length/n
    s.box(.0,.089,base-.133,length,.262,h,'night')
    for j in range(level):
        bottom=base+4.52*j
        if bottom>=h-.6:break
        top=min(h,bottom+4.52)
        glazed(s,.0,length,-.047,bottom+.156,top-.481,n,2,'steel',.104,.055,('glass','smoked','navy','teal','lightGlass','petrol'),1,.039)
        s.box(0.,-.173,top-.48,length,.196,top+.05,'steel',cap='metal')
        s.box(0.,-.188,top-.213,length,.16,top-.169,'iron')
        for i in range(n+1):
            x=i*dx
            s.block(x,-.138,bottom,.084,.25,top-bottom,'metal')
            if i%2==0:
                s.block(x,-.232,top-.29,.169,.112,.169,'alloy')
            if j==0 and i in (2,n-3):
                s.block(x+.12,-.254,bottom+1.026,.047,.111,.753,'silver')
    for h0 in (.11,.219,.399):
        s.block(.5*length,-.12,base+h0-.076,length,.238,.077,'metal')

def innerwalls(g):
    t=g.related('L03Court','二层共享平台 · 西北阅览室与内院幕墙',kind='detail',src='P+LS06+linHall01')
    # 北墙内侧。玻璃与主墙之间保留向内侧开的短窗和机电阳台，屋顶西缘见条窗。
    p=(-4.839,63.71);q=(-3.,18.4)
    s=t.at(*p,direction(p,q))
    import libraryreturns
    libraryreturns.north(s)
    libraryreturns.gallery(t)
    for i in range(3,6):
        x=7.27+6.268*i
        # 上层自三层草坪一侧可见。首层与北入口阶梯之间留空。
        for j in (1,2,3):
            z=.42+j*4.52
            s.box(x-.054,-.249,z+.25,x+6.314,.184,z+4.512,'lib')
            s.box(x+.275,-.357,z+.678,x+6.014,-.201,z+3.936,'granite')
            glazed(s,x+.51,x+5.772,-.371,z+.871,z+3.783,4,2,'metal',.134,.076,('teal','night','petrol','glass'),2,.045)
            s.block(x,-.337,z,.521,.784,4.602,'lib')
            s.block(x+3.15,-.379,z+.78,5.831,.455,.124,'plinth',cap='paver')
        s.block(x+3.05,-.617,13.882,6.338,1.464,.273,'granite',cap='plaza')
        handrail(s,[(x,-1.247,14.009),(x+6.27,-1.247,14.009)],.983,1.479,'metal')
        s.block(x+3.11,-.517,18.322,6.324,1.196,.347,'lib',cap='roof')
        for j in range(8):
            h=14.18+j*.484
            s.block(x,-.763,h,.513,.101,.014,'libshadow')
    for x in (12.731,14.177,15.571,16.847,20.71,29.834,33.161,38.242):
        s.block(x,.492,18.492,.836,.813,.212,'granite')
        s.block(x,.492,18.698,.743,.756,.839,'silvergrey',cap='sash')
        for i in range(6):s.block(x,.084,18.777+.109*i,.624,.095,.053,'vent')
    # 平面图北阶梯之后的二层天井，平台通向东侧阅览区。
    t.prism([(-12.71,9.),(10.17,9.01),(10.16,13.8),(-3.,23.45),(-12.75,22.708)],
            -.129,4.557,'lib',cap='tile')
    # 两侧藏书空间。中间位置按图纸保留通路。
    t.prism([(1.305,9.011),(22.122,8.921),(22.122,9.854),(9.243,9.475),(1.305,15.572)],
             4.521,18.115,'granite',cap='roof')
    t.prism([(-19.214,9.153),(-10.604,9.154),(-10.602,19.472),(-12.844,22.831),(-19.172,16.026)],
             4.548,13.934,'lib',cap='rooflight')
    for z in (4.552,9.059,13.616):
        t.box(-19.284,9.104,z-.133,-10.531,15.982,z+.19,'slab',cap='rooflight')
        t.box(-10.724,9.061,z-.146,-10.39,19.478,z+.281,'lib')
    curtain(t.at(-10.419,9.108,90),10.205,13.921,2)
    curtain(t.at(1.214,15.626,-90),6.651,18.107,3)
    curtain(t.at(1.216,8.801),21.008,18.113,3)
    curtain(t.at(-19.29,8.964),8.746,13.941,2)
    curtain(t.at(-2.966,18.46,-36.704),15.588,18.416,3)
    # 玻璃线脚向下连接平台，露出几处可读的采光井。
    for x in [3.561,7.113,10.836,14.626,21.112]:
        t.block(x,7.888,4.51,.719,.721,.388,'slate')
        t.block(x,7.888,4.883,.608,.598,1.098,'lightGlass',cap='glass')
        t.block(x,7.888,5.918,.689,.686,.088,'steel')
        for dx in (-.298,.298):t.block(x+dx,7.588,4.863,.039,.074,1.075,'metal')
    # 南馆梯台的竖向面保留暖色石材。旋梯在阅览室内部，从外面只表现包住它的墙面。
    for left,right,depth,h in [(-28.822,25.694,4.32,8.91),(-23.99,21.156,4.293,13.421),(-16.933,13.759,4.262,17.959)]:
        s=t.at(right,-depth,180)
        width=right-left
        glazed(s,.14,width-.122,-.097,h-3.551,h-.548,max(5,round(width/1.415)),2,'metal',.131,.08,
               ('navy','glass','petrol','teal','smoked'),1,.036)
        s.block(width/2,-.167,h-.552,width,.417,.644,'granite',cap='coping')
        for x in np.linspace(.26,width-.29,round(width/5.18)+1):
            s.block(x,-.19,h-4.496,.424,.419,4.487,'lib')
    # 平台的方砖在玻璃脚边收至石材长条，侧面若干灯带。
    for x in np.arange(-37.82,33.25,1.026):
        t.flat(x,-3.957,x+.013,8.769,4.558,'paver')
    for y in np.arange(-3.92,8.76,1.035):
        t.flat(-38.481,y,33.19,y+.011,4.557,'paver')
    for y in (-3.426,7.916):
        t.block(-2.4,y,4.55,68.736,.46,.012,'stoneGrey')
    for i in (-1,1):
        t.block(32.389,i*4.198+3.28,4.58,.697,.697,.412,'slate',cap='granite')
def gables(g):
    from fuwan import roofcorners
    # 天底照片中露出的三角形端墙小平台。金属压顶和石材封边分开。
    for a,b,c,h in [
            ((-71.478,-5.29),(-62.71,-13.906),(-54.291,-4.262),27.072),
            ((-16.486,-60.448),(-6.205,-69.689),(-9.136,-50.937),27.069),
            ((2.673,-68.713),(12.748,-58.316),(2.826,-50.861),27.059),
            ((66.223,-2.742),(48.759,-3.04),(57.57,-11.42),27.085),
            ((53.57,11.548),(43.174,21.142),(34.214,11.239),22.51),
            *roofcorners()]:
        p=Polygon([a,b,c])
        t=p.buffer(-.381,join_style='mitre')
        g.prism(p,21.176 if h>25 else h-4.281 if h>15 else 8.929,h-.734,'lib',cap='roofdark')
        g.prism(p.difference(t),h-.735,h-.019,'lib',cap='metal')
        for k,l in [(a,b),(b,c),(c,a)]:
            g.beam((*k,h-.049),(*l,h-.049),.432,.139,'coping')
            g.beam((*k,h-.218),(*l,h-.218),.392,.071,'metal')
        for i in range(6):
            u,v=t.centroid.coords[0]
            g.block(u-.415+.16*i,v,h-.739,.051,.82,.033,'steel')

