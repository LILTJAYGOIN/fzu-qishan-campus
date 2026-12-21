"""博学厅。以西北立面第一根柱的外缘为原点，沿正立面向西南，朝楼内为正 Y。
P 定平面。LS06、fuWanA01、C01、D01 定可见构造。高度与构件截面均为推估。
"""
from geo import *
from libraryroof import WEST
L=base(435,790,16.08)
local=Frame(-56.54,21.412,44.99).at(45.625,-3.144,180.686)
front=L.at(local.x,local.y,local.a)
C=(0.,7.473,14.977,22.515,29.946,37.486,44.996)
H=13.764
def outline():
    return [local.p(x,y) for x,y in [(56.25,1.57),(30.26,27.59),(14.61,27.55),(-11.34,1.6)]]
def roofcorners():
    return [(*[local.p(*q)for q in tri],H-.075) for tri in [
        [(56.244,1.573),(50.616,7.19),(45.316,1.632)],
        [(-11.331,1.598),(-.249,1.648),(-5.757,7.189)]]]
def facade(g,p):
    from landmarks import granite
    from collegefront import raised
    g.prism(p,-.178,WEST,'lib',cap='rooflight')
    u=g.at(local.x,local.y,local.a)
    t=u.related("L02Boxue","博学厅 · 七柱六间和遮阳窗",kind="detail",src="P46702、46703、47440、47443…47448 + 福万A01、D01")
    # 两个实墙端头留深凹的竖窗。上部由三角短墙与钢廊收口。
    for i,(a,b,c) in enumerate([(-11.33,-.396,-1.978),(45.402,56.249,47.031)]):
        granite(t,a,b,.985,H-.245,1.316,-.091,'lib',c,[(.744,3.706),(4.738,8.759),(9.711,10.93)])
        t.box(a-.04,.908,H-.244,b+.04,1.673,H-.135,'lib',cap='coping')
        for x0,x1 in [(a,c-.552),(c+.552,b)]:
            t.box(x0,.936,3.74,x1,1.028,4.604,'metal',cap='steel')
            for x in np.arange(x0+.968,x1,.97):
                t.panel(x-.008,x+.008,.928,3.76,4.589,'iron')
    for j,x in enumerate(C):
        w=(.813,.793,.803,.857,.811,.799,.823)[j]
        y=(0.,.016,.026,.037,-.02,.001,.013)[j]
        t.box(x-w/2,y,-.169,x+w/2,1.921,H-.86,'lib')
        t.block(x,y+.847,.086,w+.018,1.742,.523,'plinth',cap='granite')
        for z in np.arange(.61,H-.8,.692):
            t.panel(x-w/2,x+w/2,y-.006,z,z+.012,'libshadow')
            for a in (x-w/2,x+w/2):t.box(a-.006,y,z,a+.006,1.783,z+.011,'libshadow')
        t.block(x,.934,H-1.001,w+.035,1.902,.147,'slab',cap='dark')
    raised(t,'博学厅',C[3],-.052,3.016,.528,'seal','simkai',1.063,True,.062,'garnet',.008)
    # 银色铝板、首层玻璃与藏在水平叶片后的上层带窗分别建模。
    rng=random.Random(53581024)
    for j,(a,b) in enumerate(zip(C,C[1:])):
        l=a+.377;r=b-.373
        entry=j in (2,3)
        y=1.342 if entry else .988
        t.box(l,.083,-.101,r,1.868,.125,'step',cap='paver')
        t.box(l,y+.109,.119,r,1.942,7.439,'navy')
        t.box(l,.498,3.728,r,1.815,4.605,'metal',cap='iron')
        for z in (3.73,4.493,4.606):t.box(l,.467,z-.026,r,.556,z+.017,'steel')
        for x in np.linspace(l,r,7)[1:-1]:t.panel(x-.009,x+.009,.492,3.73,4.582,'iron')
        z0=.141 if entry else .628
        if not entry:t.box(l,y-.127,.111,r,y+.19,z0,'plinth',cap='slab')
        # 每对门扇配独立长拉手和防撞带，边跨留窄亮窗。
        for k in range(8):
            x=l+(r-l)*k/8
            X=x+(r-l)/8
            t.panel(x,X,y,z0,2.598,rng.choice(['navy','night','smoked'] if entry else ['smoked','gshade','navy','smoked']))
            t.panel(x,X,y-.004,2.65,3.732,rng.choice(['navy','night','smoked']))
            t.panel(x,X,y+.013,4.601,7.493,rng.choice(['navy','gshade','night']))
            t.block(x,y-.034,z0,.073,.139,2.666-z0,'grayframe',cap='steel')
            if not entry or k%2==0:t.block(x,y-.066,2.611,.117,.172,1.111,'grayframe')
            if k%2==0:t.block(x,y-.023,4.509,.069,.152,3.016,'steel')
            if entry:
                q=X-.094 if k%2==0 else x+.094
                t.tube(q,y-.127,.834,1.617,.017,'silvergrey',8)
                for z in (.903,1.556):t.rod((q,y-.127,z),(q,y,z),.018,'steel')
                t.panel(x+.047,X-.047,y-.028,1.169,1.217,'ivory')
        for z in (z0,2.542,2.655,3.62):t.box(l,y-.135,z,r,y+.072,z+.082,'grayframe')
        for x in np.linspace(l+.038,r-.038,5):t.block(x,.455,4.594,.042,.13,2.935,'steel')
        for k in range(12):
            z=4.727+k*.2381
            # 斜板有独立前缘，阴影随日照变化。
            t.quad((l,.306,z),(r,.306,z),(r,.628,z+.118),(l,.628,z+.118),'metal')
            t.box(l,.278,z-.051,r,.331,z+.022,'steel',cap='grayframe')
        t.box(l,.516,7.436,r,1.857,WEST,'lib',cap='slab')
        for z in (7.47,8.178,WEST-.09):t.panel(l,r,.503,z,z+.017,'libshadow')
        for x in np.linspace(l,r,6)[1:-1]:t.panel(x-.009,x+.008,.502,7.452,WEST-.043,'libshadow')
        t.box(l,.472,WEST-.048,r,2.631,WEST+.229,'granite',cap='soil')
        t.box(l,.428,WEST+.192,r,.686,WEST+.339,'lib',cap='coping')
        handrail(t,[(l,.584,WEST+.325),(r,.584,WEST+.325)],.817,1.303,'iron')
    pergola(u)
    g.scene.info['boxue']={'posts':C,'frame':(front.x,front.y,front.a),'roof':H,'terrace':WEST,
        'reference':'六跨与七柱按 P 和福万A01 估计，近中央的博学厅红字与 D01 的格栅按照片建模。'}

def pergola(u):
    s=u.related("L02TopWalk","博学厅 · 露台横梁与透光廊",kind="detail",src="LS06 + 福万A01、C01、D01")
    for y in (-.098,6.217):
        s.box(-.626,y-.19,H-1.071,45.634,y+.254,H-.117,'steel',cap='grayframe')
        s.box(-.663,y-.232,H-.227,45.654,y+.276,H-.103,'metal')
        for i in range(42):
            x=-.619+i*1.101
            s.panel(x+.021,x+1.087,y-.204,H-.908,H-.247,'metal')
    for i,(x,X) in enumerate(zip(C,C[1:])):
        for j in range(13):
            u=x+(X-x)*j/13.
            s.box(u-.044,.106,H-.442,u+.044,6.205,H-.148,'steel',cap='alloy')
            for v in (.302,6.018):
                s.box(u-.067,v-.114,H-.158,u+.066,v+.115,H-.071,'metal')
            # 顶面光栅，薄玻璃分块，不在槽底增设遮挡板。
            if j%2==0:
                s.flat(u+.049,.182,u+(X-x)/13.-.049,5.987,H-.128,'skyroof')
    for i,x in enumerate(C):
        s.box(x-.211,.018,H-.897,x+.211,6.551,H-.018,'metal',cap='steel')
        s.box(x-.269,.028,H-.052,x+.269,6.543,H+.035,'grayframe')
        y=6.205
        s.block(x,y,WEST,.34,.322,H-WEST-.625,'steel')
        s.block(x,y,WEST+.019,.627,.631,.275,'slab',cap='metal')
    for y in (2.21,4.283):
        s.box(-.27,y-.044,H-.559,45.231,y+.044,H-.381,'steel')
    # 上方只在中央四跨布置翘起的挡雨板。
    for j in range(25):
        x=7.266+j*1.271
        s.beam((x,4.388,H+.071),(x,6.631,H+.686),.074,.101,'alloy')
        s.block(x,5.354,H-.53,.081,.09,.891,'metal')
        if j<24:
            s.quad((x,4.399,H+.111),(x+1.267,4.399,H+.111),(x+1.267,6.642,H+.726),(x,6.642,H+.726),'skyroof')

def terrace(sc):
    rng=random.Random(7438);u=rng.uniform
    for a,b in zip(C,C[1:]):
        for j in range(19):
            x=a+.647+j*(b-a-1.239)/18.+u(-.06,.072)
            p=front.p(x,u(.915,1.527),WEST+.224)
            k=rng.choice(['Scrub0','Scrub1','Bush','Bush','Boug4','Garden','Boug3'])
            sc.instance(k,*p,u(.0,359.),(u(.34,.657),u(.41,.669),u(.553,.929)),u(.03,.984))

