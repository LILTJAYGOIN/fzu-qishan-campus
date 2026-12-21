"""晋江楼。塔楼立面的四个方向按东大院外景照片分别处理。
9 m 柱跨、总图塔基外包、竣工总高为约束。窗心和楼带高度见 tower_survey。
"""
from modules import *
from terraces import jbay,planters,guard,upperhall,podbase,deck
from building_detail import louvre,duct,roofplant
from collegefront import raised
W,D=36.72,36.24
X=W/2;Y=D/2
# 窗心从低至高。每项为四个立面上白墙的起止跨和缺窗区，从南立面逆时针。
EIGHT=(0,8)
BLIND_R=(0,8,(6,7))
BLIND_L=(0,8,(0,1))
rows=[
  (22.94,37.72,3,[EIGHT,BLIND_R,EIGHT,BLIND_L]),
  (39.86,63.23,5,[EIGHT,EIGHT,(0,8,(0,)),EIGHT]),
  (65.42,84.43,4,[EIGHT,BLIND_R,EIGHT,BLIND_L])]
def bay_pattern(i0,j):
    # JA02、12、14 正面照片。三道白色楼带均自底层左窄右宽开始，向上、向旁边隔跨互换。
    return 2+(1+i0+j)%2
def rowlimits(band,seq,face,default):
    # 14 西立面。遮住楼梯间的实墙隔层有窗，西北角上层庭院进深与东南角不同。
    if band==1:
        if seq==0 and face==0:return (5,8)
        if seq==0 and face==3:return (0,4)
        if seq==4 and face==0:return (0,3)
        if seq==4 and face==1:return (4,8)
        if seq in (1,3) and face==3:return BLIND_L
    if band==2:
        if seq==0 and face==3:return (2,8)
        if seq==0 and face==2:return (0,3)
        if seq==3 and face==2:return (0,0)
        if seq==3 and face==1:return (0,4)
    return default
def screen(s,x0,x1,z0,z1,pane=.013):
    # 立面与檐底的小分格。断开过长的直缝。
    for x in np.arange(x0+1.125,x1-.05,1.125):
        s.panel(x-pane*.5,x+pane*.5,-.007,z0,z1,'silver')
def skyroom(s,l,offset,low,high,sy,floorz,b,left=True):
    # 凹进的空中厅。露出板底、钢立梃和格栅。挡水台与临空玻璃栏板。
    d=2.278
    a,u=(d,offset) if left else(offset,l-d)
    lim=(.0,offset) if left else(offset,l)
    if u-a<.12:return
    f0,f1=lim
    s.box(f0,.01,high-.078,f1,d+.5,high+.085,'new')
    s.box(f0,.02,low-.085,f1,d+.42,low+.014,'new',cap='slate')
    s.box(offset-.08,.0,low,offset+.08,d+.217,high,'new')
    glazed(s,a-.06,u+.06,d,low,high,round((u-a)/1.173),1,'black',.168,.063,('night','smoked','navy','night','teal'),1,.0)
    for x in np.arange(a+.677,u-.15,1.134):
        s.box(x-.042,d-.43,low,x+.042,d-.12,high,'steel')
    if floorz:
        for h in [.143,1.103]:s.block((f0+f1)*.5,.31,low+h,f1-f0,.052,.055,'alloy')
        for x in np.linspace(f0+.11,f1-.11,max(3,round((f1-f0)/1.45))):
            s.block(x,.31,low,.044,.039,1.135,'steel')
        s.panel(f0+.055,f1-.055,.322,low+.144,low+1.098,'balustrade')
    for x in np.arange(a+.465,u-.4,3.02):
        s.tube(x,.965,high-.122,high-.07,.083,'silvergrey',8)
def tower(g):
    g.footprint(rect(-X,-Y,X,Y),'主楼',21,98.3)
    # 最低两层西门厅在裙楼一侧建造，西面外墙不再直接贯通地面
    g.box(-X+3.51,-Y+3.51,9.42,X-3.51,Y-3.51,84.411,'steel',cap='roof')
    for k,(p,l) in enumerate(sides(g,W,D)):
        if k!=3:
            glazed(p,.32,l-.31,.51,.125,10.928,26,3,'black',.246,.103,('smoked','night','petrol','night'),1,.005)
            for x in np.linspace(.36,l-.36,5):p.block(x,.41,-.12,.68,1.01,11.24,'charcoal')
        glazed(p,2.237,l-2.237,2.28,10.82,22.86,26,3,'dark',.127,.067,('navy','teal','night','smoked'),1,.002)
        for x in np.linspace(2.23,l-2.23,6):p.block(x,2.19,10.86,.324,.484,12.04,'steel')
        for h in [15.861,20.857]:p.block(l*.5,2.211,h-.228,l-4.27,.229,.359,'topframe')
        if k in (0,2):
            for x in [.36,9.36,18.36,27.36,36.36]:
                p.block(x,1.62,10.91,.739,.825,11.999,'ivory')
    for level,(lo,hi,n,default) in enumerate(rows):
        rng=random.Random(100+level)
        a=(lo+hi)/2-(n-1)*2.128
        h=4.256
        g.box(-X+3.04,-Y+3.04,lo,X-3.04,Y-3.04,hi,'steel',cap='rooflight')
        for k,(s,l) in enumerate(sides(g,W,D)):
            if level<2:
                # 跨过上下两道退台的玻璃与连续细横栏杆
                ztop=rows[level+1][0]
                s.box(.007,0,hi-.123,l-.009,2.83,hi,'new',cap='slate')
                s.box(.005,0,ztop,l-.006,2.676,ztop+.113,'new')
                glazed(s,2.243,l-2.243,2.281,hi-.02,ztop+.02,27,1,'dark',.154,.055,('night','teal','navy','smoked','night'),1,.0)
                for q in np.arange(2.45,l-2.13,2.34):
                    s.block(q,2.062,hi,.099,.233,ztop-hi,'steel')
                guard(s,(.09,.33),(l-.093,.33),hi+.012)
            for j in range(n):
                limits=rowlimits(level,j,k,default[k]);i0,i1=limits[:2]
                blank=limits[2] if len(limits)>2 else ()
                za=lo if j==0 else a+(j-.5)*h
                zb=hi if j==n-1 else a+(j+.5)*h
                x0=l*i0/8;x1=l*i1/8
                if i0==i1:continue
                if (i0,i1)!=EIGHT:
                    if not (level==2 and k==1 and j==3):
                        edge=x0 if i0>0 else x1
                        skyroom(s,l,edge,za,zb,k,j>0,level,i0>0)
                    else:
                        s.box(x1-.072,.0,za-.07,x1+.075,2.41,zb,'new')
                center=a+j*h
                off=center-.5*h
                if off-za>.001:
                    s.box(x0,.0,za,x1,2.73,off+.056,'new')
                    screen(s,x0,x1,za,off)
                if zb-off-h>.001:
                    s.box(x0,0,off+h-.051,x1,(.448 if level==2 and k==3 else 2.72),zb,'new')
                    screen(s,x0,x1,off+h,zb)
                # 墙厚、洞口、交替窄开扇均从局部坐标生成。每层分格顺序独立。
                jbay(s.at(x0,0),x1-x0,off,h,(i1-i0)*2,omit=tuple(i-i0 for i in blank),facade=bay_pattern(i0,j))
                for i in range(4*i0+1,4*i1):
                    x=i*l/32
                    if i%4==0:s.panel(x-.008,x+.008,-.006,za,zb,'silver')
                    else:
                        for u,v in [(za,off+h*.263),(off+h*.748,zb)]:s.panel(x-.005,x+.005,-.005,u,v,'cloud')
                # 白色盒体底部排水翻边
                if not j or (level==1 and j==1) or (level==2 and j==1):
                    s.box(x0,0,za,x1,3.23,za+.116,'new')
                    s.box(x0,.082,za-.018,x1,.117,za+.026,'silver')
    lantern(g)

def lantern(g):
    # 上端白檐南高北低。东侧三角窗在北端，西侧在南端，北侧通长玻璃。
    def peak(y):return 98.182-(y+Y+.11)*11.506/(D+.31)
    def edge(y):return peak(y)-1.576
    g.box(-X,-Y,84.37,X,-Y+18.105,88.64,'new')
    g.box(-X,-Y+17.98,84.392,-X+3.52,Y-1.398,85.043,'new')
    g.box(-X+.39,-Y+.38,84.416,X-.33,Y-1.16,84.57,'porcelain')
    def side(left):
        x=-X if left else X
        d=+1 if left else -1
        for j in range(24):
            y0=-Y+j*D/24;y1=-Y+(j+1)*D/24
            h0=edge(y0);h1=edge(y1)
            opening=j<11 if left else j>=12
            z=88.621 if left else 79.18 if j>=12 else 84.382
            if left and not opening:z=84.366
            if j==11 and left:z=84.39
            if opening:
                v=x+(.194 if not left else 1.428)*d
                # 深蓝幕墙，表面铝合金竖梃和侧板
                g.quad((v,y0,z),(v,y1,z),(v,y1,h1+.4),(v,y0,h0+.4),'navy' if j%3 else 'smoked')
                g.box(v-.083,y0-.044,z,v+.092,y0+.044,h0+.18,'black')
                g.box(x,y0-.041,z,v,y0+.041,h0+.062,'steel')
                if not left:
                    g.box(x+.028,y0-.082,z,x+.16,y0+.072,h0+.051,'steel')
                    if j==12:g.box(x-1.74,y0-.077,z,x,y0+.07,h0,'new')
                elif j==10:g.box(x,y1-.074,z,v,y1+.05,h1+.077,'new')
            else:
                g.quad((x,y0,z),(x,y1,z),(x,y1,h1+.185),(x,y0,h0+.185),'new')
                if j%3==0:g.box(x-.01,y1-.01,z,x+.01,y1+.01,h1,'silver')
            q=x-.086*d
            g.quad((q,y0,h0),(q,y1,h1),(q,y1,peak(y1)+.06),(q,y0,peak(y0)+.06),'new')
            g.quad((q,y0,h0),(q,y1,h1),(q+d*1.63,y1,h1),(q+d*1.63,y0,h0),'porcelain')
        if left:g.box(-X,-Y,88.57,-X+2.65,-Y+17.72,88.673,'new',cap='silvergrey')
    side(False);side(True)
    # 南面外挑檐口和红色透空门架
    p=g.at(-X,-Y);top=edge(-Y)
    p.box(0,-.29,top,W,2.315,98.281,'new')
    p.box(0,-.047,88.541,W,3.385,88.681,'new',cap='metal')
    glazed(p,1.23,W-.69,2.845,88.633,top+.021,26,1,'black',.15,.094,('navy','smoked','night','smoked'),1,.0)
    for i in range(33):
        if 11<=i<=21:continue
        p.block(.41+i*1.123,.835,88.66,.118,1.005,top-88.64,'steel')
    p.box(W-.416,-.004,88.66,W,2.98,top+.113,'new')
    # 电梯机房沿坡面穿出。顶端压盖及设备平置于主檐之下
    g.box(-5.64,-Y+2.23,88.638,6.18,5.69,97.943,'scarlet',cap='roofdark')
    for x in [-5.54,6.08]:g.block(x,-4.97,97.712,.207,21.4,.488,'scarlet')
    for y in [-15.84,5.631]:g.block(.264,y,97.61,11.76,.169,.59,'scarlet')
    # 红色机房和坡屋面交线有一圈上翻收边。安装缝和泛水深度按同类板房估计。
    for x,d in [(-5.643,-1.),(6.183,1.)]:
        a=-15.888;b=5.692
        for y in np.linspace(a,b,17)[1:-1]:
            if peak(y)>97.85:continue
            g.box(x-.011,y-.008,peak(y)-.02,x+.011,y+.009,97.85,'red')
        g.beam((x,a,peak(a)+.103),(x,b,peak(b)+.103),.068,.231,'garnet')
        g.beam((x+.04*d,a,peak(a)+.168),(x+.04*d,b,peak(b)+.168),.038,.049,'seal')
        g.box(x-.039,a,97.867,x+.039,b,97.921,'garnet')
    g.box(-5.678,5.658,peak(5.68)-.034,6.199,5.749,peak(5.68)+.173,'garnet')
    for x in np.linspace(-5.64,6.18,11)[1:-1]:
        g.box(x-.009,5.661,peak(5.68)+.154,x+.009,5.699,97.875,'red')
    for z in [92.791,95.38,97.887]:
        g.box(-5.657,5.687,z,6.193,5.71,z+.023,'red'if z<97. else 'garnet')
    # JA01 机房上面的小设备与顶盖。迎风侧加防护短栏和线管。
    g.box(-3.09,-11.6,97.934,3.075,-1.34,98.079,'charcoal',cap='metal')
    for i in range(13):g.box(-3.11,-11.33+.798*i,98.07,3.09,-11.258+.798*i,98.192,'alloy')
    for i in range(3):
        a,b=-3.986+3.582*i,1.755
        g.block(a,b,97.916,2.32,2.441,.252,'rooflight')
        for j in range(7):g.block(a,b-1.02+.344*j,98.165,2.27,.182,.056,'grayframe')
    g.box(-5.681,-Y+1.76,88.637,6.201,-Y+2.37,96.238,'vermilion')
    p=g.at(-4.5,-Y+1.53)
    p.box(-.09,.035,88.616,5.03,.266,94.256,'garnet')
    glazed(p,0,4.97,.017,88.72,94.204,4,1,'dark',.098,.091,('navy','night'),1,0)
    # 北面通长条窗。低端檐口与侧边竖格转折
    q=g.at(X,Y,180)
    zb=79.182
    q.box(0,.0,zb-.27,W,1.75,zb+.048,'new')
    q.box(0,-.16,edge(Y),W,1.942,peak(Y)+.024,'new')
    glazed(q,.07,W-.27,.389,zb,edge(Y)+.1,27,1,'steel',.241,.079,('navy','smoked','teal','night'),1,.0)
    for i in range(33):q.block(.38+i*1.125,.011,zb,.109,.57,edge(Y)-zb,'black')
    q.box(W-.594,-.121,zb-1.63,W+.029,1.624,edge(Y)+.28,'new')
    # 斜坡上的铝镁锰板、包边及下缘排水槽。天窗开口按红体轮廓让位
    for a,b in [(-X-.139,-5.64),(-5.64,6.18),(6.18,X+.139)]:
        for u,v in ([(-Y-.286,-Y+2.23),(5.69,Y+.18)] if a==-5.64 else [(-Y-.286,Y+.18)]):
            g.quad((a,u,peak(u)),(b,u,peak(u)),(b,v,peak(v)),(a,v,peak(v)),'rooflight')
            for x in np.linspace(a+.079,b-.079,round((b-a)/.741)):
                g.beam((x,u,peak(u)+.03),(x,v,peak(v)+.03),.033,.052,'coping',False)
    for x in [-X,X]:g.beam((x,-Y,peak(-Y)),(x,Y,peak(Y)),.18,.137,'new')
    g.box(-X,Y-.48,peak(Y)-.07,X,Y+.02,peak(Y)+.023,'coping',cap='metal')


def lamp_grid(s,a,b,c,d,rows,cols,z,halo=.109):
    for i,x in enumerate(np.linspace(a,b,cols)):
        for j,y in enumerate(np.linspace(c,d,rows)):
            s.tube(x,y,z-.074,z+.01,halo*1.32,'metal',10)
            s.tube(x,y,z-.087,z-.074,halo,'light' if (i+j*3)%13 else 'silver',10)
def bandframe(q,x1,x2,z,roof,w=.78):
    for a in [x1,x2-w]:q.box(a,.0,z,a+w,.657,roof,'charcoal')
    q.box(x1+w,.013,roof-w,x2-w,.643,roof,'charcoal')
    for h in np.arange(z+1.33,roof,.977):
        for a in (x1,x2-w):q.panel(a,a+w,-.008,h,h+.024,'steel')
    q.box(x2-w-.294,.287,z,x2-w,1.64,roof-w,'scarlet')
    q.box(x1+w,.297,roof-w-.302,x2-w,.954,roof-w,'vermilion')
    q.box(x1+w,.637,roof-w-.37,x2-w,2.65,roof-w+.02,'garnet')
def westdoor(b):
    # 照片 J14、J22。主入口在西侧，灰色大门框内嵌红色侧板。中跨白墙在窗带前。
    s=b.at(-11.483,13.762,-90)
    L=36.15;delw=9.74
    s.footprint(rect(0,0,L,delw),'西立面白色回廊、入口棚',2,21.31,False)
    s.box(.0,.51,11.032,L,delw,20.92,'steel',cap='tile')
    for j in range(2):
        jbay(s,L,11.08+4.87*j,4.87,16,(0,1),facade=2+j)
    s.box(0,0,20.796,L,delw,21.143,'new',cap='pavement')
    s.box(0,.02,21.14,L,delw,21.207,'lawn2',cap='lawn')
    s.box(0,0,11.018,L,delw,11.19,'new')
    s.box(.0,0,21.135,L,.259,21.39,'new')
    guard(s,(.15,.149),(L-.21,.149),21.398)
    s.flat(.0,delw-2.1,L,delw-.53,21.217,'tile')
    # 北端的实墙与竖向通廊
    s.box(-.132,.01,11.043,9.122,1.06,22.962,'new')
    s.box(0,1.03,20.88,9.12,8.41,22.944,'new',cap='rooflight')
    s.block(9.04,4.671,21.01,.17,7.45,1.91,'new')
    for h in [10.982,15.936,20.822]:
        s.box(0,-.031,h,L,.143,h+.079,'porcelain')
    # 门厅双层高，前景门梃约十七根，外门偏南
    s.box(.03,2.54,.094,L,3.17,10.99,'night')
    s.box(-.398,.34,.095,2.89,4.22,11.02,'ivory')
    s.box(L-1.24,.19,.091,L,3.77,10.98,'charcoal')
    p=s.at(-.62,-1.76)
    bandframe(p,0,L+1.39,.075,13.18,2.17)
    p.box(1.94,1.041,9.884,L-.781,4.113,10.981,'dark')
    lamp_grid(p,3.54,L-1.85,1.42,3.21,2,14,9.872,.078)
    glazed(s,2.824,L-1.03,2.52,.163,9.98,22,2,'steel',.169,.088,('smoked','navy','teal','petrol','glass','night'),1,.013)
    for x in np.linspace(3,L-1.27,12):
        s.block(x,2.149,.112,.148,.681,9.918,'black')
    # 隔墙红色内框与玻璃门
    p=s.at(22.434,.996)
    p.box(-3.328,-.241,.11,3.328,1.742,4.157,'whiteframe',cap='metal')
    p.panel(-3.085,3.081,-.257,.211,3.79,'dark')
    p.panel(-3.05,3.059,-.279,3.461,3.77,'garnet')
    glazed(p,-3.071,3.071,-.293,.2,3.453,5,1,'alloy',.077,.064,('night','smoked','teal'),1,0)
    for u in [-1.29,-1.143,.0,.162,1.183,1.342]:
        p.rod((u,-.49,.871),(u,-.49,2.023),.032,'chrome',7)
        for z in [1.,1.91]:p.rod((u,-.49,z),(u,-.34,z),.024,'alloy',6)
    s.block(15.66,1.866,.139,.473,.467,9.912,'porcelain')
    s.block(30.3,1.863,.139,.474,.47,9.912,'porcelain')
    # 外坪。不切入西侧转弯道路。
    sp=Polygon([(-37.43,12.67),(-11.15,12.65),(-11.14,-22.86),(-28.61,-22.84),(-37.43,-10.52)])
    b.prism(sp,-.152,.132,'curb','pavement')
    s.box(.231,-3.33,.065,L,3.03,.166,'granite',cap='tile')
    for x in np.arange(.63,35.97,2.31):
        s.flat(x,-3.32,x+.024,3.,.171,'slate')
    for k in range(6):
        for j in range(5):
            a=2.+6.31*k
            c=-6.3-4.39*j
            if c< -16.45 and k>=4:continue
            s.flat(a,c,a+2.05,c+1.085,.137,'stoneGrey' if (k*7+j)%3 else 'paver')
    s.flat(.0,-3.47,36.09,-3.292,.143,'metal')
    for x in np.arange(.31,35.92,.096):s.flat(x,-3.46,x+.057,-3.302,.15,'iron')
def broadstairs(b):
    # J19。1 层至 2 层大阶梯，饰板依竖缝划分，
    # 沿口开间取 P 上的 18.7 m，踏步数和步宽比例由照片估算。
    p=b.at(-53.42,31.63,-90)
    w=18.71;depth=25.52
    p.footprint(rect(0,0,w,depth),'西北阶梯和报告厅前廊',2,11.03)
    p.box(0,0,8.95,w,depth,11.05,'charcoal',cap='rooflight')
    p.box(.638,.036,8.86,w-.665,depth,8.971,'garnet')
    p.box(.746,.019,8.847,w-.751,depth,8.954,'vermilion',faces=(0,5))
    for x in (0,w-.712):p.box(x,0,.015,x+.712,depth,9.001,'charcoal')
    for x in (.704,w-.852):p.box(x,.058,.03,x+.158,depth,8.996,'scarlet')
    for x in np.linspace(.032,w-.032,21):p.panel(x-.009,x+.011,-.006,8.973,11.03,'metal')
    for y in np.arange(.911,22.81,1.193):
        p.box(.756,y,8.825,w-.764,y+.021,8.853,'garnet')
        for x in (.859,w-.86):p.box(x-.013,y,.125,x+.013,y+.026,8.857,'garnet')
    for x in np.linspace(.834,w-.871,16):p.box(x-.009,.03,8.825,x+.009,23.831,8.85,'garnet')
    for z in np.arange(1.51,8.91,1.47):
        for x in (.86,w-.86):p.box(x-.012,.064,z,x+.015,23.56,z+.031,'garnet')
    for x in [-1.21,w+1.364]:
        planters(p,int(141+x),x-.916,.231,x+.889,14.669,.074,.198,True,.95)
    lamp_grid(p,2.31,w-2.35,2.18,20.17,9,7,8.813,.12)
    p.box(-.092,-4.018,-.142,w+.21,depth+.35,.12,'curb',cap='pavement')
    z=.126
    def step(y,z,n,l):
        for i in range(n):
            v=y+i*l;t=z+i*.152
            p.box(1.097,v,.089,w-1.082,v+l,t+.152,'curb',(0,1,3,4),cap='step')
            p.box(1.094,v-.013,t+.127,w-1.083,v+.03,t+.152,'pavement',(0,4))
            for k in np.arange(2.01+(i%2)*.563,w-1.13,1.22):p.flat(k,v+.029,k+.013,v+l,t+.157,'slate')
        return y+n*l,z+n*.152
    y,z=step(.512,z,12,.4)
    p.box(1.102,y,.088,w-1.08,y+1.782,z,'curb',cap='tile')
    y,z=step(y+1.78,z,11,.4)
    p.box(1.101,y,.088,w-1.08,y+1.73,z,'curb',cap='tile')
    y,z=step(y+1.729,z,11,.4)
    p.box(.81,y,4.671,w-.824,depth+9.9,z,'charcoal',cap='plaza')
    p.box(9.417,9.22,.115,10.087,9.932,8.87,'ivory')
    for i,(x,y,k) in enumerate([(6.92,2.71,5),(11.89,3.602,7),(9.07,7.522,12),(7.041,13.352,23)]):
        p.box(x-1.341,y-.665,.12,x+1.321,y+.642,.126+k*.152,'porcelain')
        planters(p,412+i,x-1.341,y-.662,x+1.321,y+.637,.119+k*.152,1.03,False,1.29,'porcelain')
        if 'Garden' in p.scene.mesh:p.instance('Bush',x,y,.119+k*.152+1.03,127+i*27,(1.1,.846,1.336),i)
    parapet(p,0,0,w,depth,11.051,'charcoal',.317,.186)
    p.box(.042,depth-2.59,5.24,1.13,depth+8.91,10.57,'charcoal')
    p.box(1.817,depth+8.91,5.297,w-2.112,depth+9.172,8.79,'vermilion')
    glazed(p,4.14,w-4.267,depth+8.88,5.31,8.707,7,1,'steel',.142,.073,('night','navy','smoked'),1,0)
    for j,x in enumerate([2.36,6.13,10.67,14.15]):
        p.block(x,depth+3.72,5.29,.551,.55,4.467,'ivory')


def northexhibit(b):
    # 北侧消防通道与连桥。16、17 号外景的错层灰盒和连续横窗。
    b.box(-32.04,13.31,9.433,64.95,35.998,11.14,'charcoal',cap='pavement')
    b.box(-31.94,13.21,5.046,-12.156,31.366,5.368,'charcoal',cap='plaza')
    b.box(-32.12,13.17,5.341,-28.67,14.318,9.483,'garnet')
    b.box(-32.12,29.457,5.291,-28.67,30.23,9.483,'garnet')
    b.box(-32.12,14.318,8.793,-28.67,29.457,9.483,'charcoal')
    lamp_grid(b,-34.77,-21.65,14.77,29.24,5,6,8.751,.098)
    b.box(-36.12,13.23,.096,-14.127,14.113,5.292,'charcoal')
    b.box(-27.94,13.03,.09,-12.131,13.984,5.934,'charcoal')
    b.box(-33.274,12.903,9.072,-12.661,13.936,11.296,'charcoal')
    b.box(-39.833,12.949,.087,-29.318,13.271,10.287,'charcoal')
    b.box(-47.02,12.762,3.31,-43.981,13.431,8.537,'vermilion')
    b.box(-46.761,12.722,3.82,-44.332,12.771,8.278,'night')
    for x in [-47.021,-44.231]:b.box(x,12.542,3.44,x+.267,12.838,8.419,'garnet')
    q=b.at(-36.16,12.946)
    glazed(q,7.038,23.13,-.102,5.916,9.042,15,1,'black',.108,.087,('smoked','navy','night','teal'),1,.0)
    q.box(6.993,-.657,5.014,23.231,.16,5.621,'steel',cap='concrete')
    q.box(7.074,-.478,9.04,23.22,.19,9.181,'charcoal')
    guard(q,(7.076,-.531),(23.024,-.531),5.617)
    for x in np.arange(.28,23.18,1.2):
        q.panel(x,x+.018,-.047,9.18,10.813,'dark')
        if x<7.:q.panel(x,x+.013,-.049,.193,9.19,'dark')
    q.box(5.902,-.043,5.027,7.047,.683,9.456,'charcoal')
    q.box(22.966,-.043,.119,24.334,1.019,10.951,'charcoal')
    guard(b,(-32.02,31.7),(-14.78,31.7),5.31)
    b.box(-35.8,31.351,.096,-23.22,36.12,9.68,'charcoal',cap='roof')
    b.box(-4.63,28.23,.045,42.84,36.116,6.171,'new',cap='plinth')
    b.box(42.818,24.926,.01,54.613,36.148,6.373,'new')
    for x in [-13.91,-7.38,6.75,16.452,25.36,34.41]:
        b.block(x,15.22,.073,.794,.861,9.44,'charcoal')
    b.box(-22.21,27.983,4.429,7.2,31.61,5.49,'charcoal',cap='tile')
    b.box(-21.82,29.561,5.429,7.193,31.59,5.921,'charcoal')
    b.box(-23.35,30.65,6.92,-5.51,33.27,9.649,'charcoal')
    b.box(-22.94,28.91,.051,-19.62,31.08,5.098,'ivory')
    s=b.at(64.9,36.185,180)
    s.box(8.61,.216,6.258,69.663,5.34,9.488,'night')
    s.box(8.68,0,9.452,69.63,4.,11.125,'new')
    s.box(10.37,.0,5.927,69.58,3.9,6.625,'new')
    glazed(s,10.477,69.537,.195,6.546,9.536,51,1,'black',.241,.083,('night','navy','petrol','teal'),2,.0)
    louvre(s,66.29,-.136,2.637,2.74,2.593,24,'alloy')
    s.box(10.26,-.131,.072,12.574,1.567,9.465,'ivory')
    for x in np.arange(16.6,60.68,9.05):
        s.block(x,-.041,.061,.162,.113,5.92,'cloud')
    for x in [26.9,35.288,54.718]:s.box(x-1.16,-.139,.055,x+1.153,.016,2.527,'cloud')
    # 两层高的北庭有通往南庭的玻璃廊。大部分墙体退到通道东侧
    b.box(-9.521,13.364,.1,43.06,21.224,9.675,'steel',cap='roof')
    q=b.at(-9.49,13.325)
    glazed(q,.31,52.374,-.083,.177,9.411,38,2,'black',.292,.097,('navy','night','teal','smoked','night'),1,.004)
    for x in [-9.18,.16,8.96,17.97,27.12,36.033,42.55]:
        b.block(x,13.041,.105,.632,.71,9.592,'charcoal')
    b.box(-9.443,13.011,4.627,43.02,13.5,5.643,'charcoal')
    b.box(-28.79,20.02,-.101,51.,37.08,.097,'curb',cap='concrete')
    b.flat(-22.411,20.993,-4.719,27.92,.118,'lawn')
    for x in [-20.993,-7.41]:
        b.block(x,29.,.112,.363,.367,4.31,'ivory')
    # NE 端足下玻璃包角
    q=b.at(64.84,36.256,180)
    for s,l in [(q,11.16),(b.at(64.897,28.864,90),7.38)]:
        s.box(.0,.0,9.376,l,.532,11.163,'new')
        glazed(s,.0,l,.073,11.112,19.147,max(5,round(l/.963)),2,'steel',.144,.087,('night','navy','teal','smoked','petrol'),1,.012)
        s.box(-.065,-.04,19.154,l+.023,.516,20.971,'new')
        s.box(0,-.129,10.973,l,.416,11.247,'coping')
def highcourt(b,name,k,s,w):
    # 北室外廊，东、北两边折入两层玻璃。留出角悬窗和北侧水平开口
    if name=='北' and k==0:
        # 西门一翼。白带窗跨过阶梯上方，不沿用院墙两排短窗
        l=27.267
        p=s.at(0,-5.799)
        p.box(0,0,11.034,l,6.414,13.693,'new')
        p.box(0,.754,13.672,l,6.217,20.903,'steel',cap='tile')
        p.box(0,.0,17.484,l,1.39,20.967,'new',cap='coping')
        p.box(.0,.0,13.524,4.583,2.,17.491,'new')
        p.box(22.13,.0,13.661,l,2.,17.51,'new')
        p.box(.0,.0,11.023,.397,6.819,20.937,'new')
        p.box(l-.282,.0,10.989,l,6.678,20.938,'new')
        p.box(.0,.0,20.722,l,6.314,21.188,'new',cap='rooflight')
        p.box(0,.0,21.154,l,.281,21.349,'new')
        p.box(.02,.011,13.611,l,.274,13.743,'porcelain')
        glazed(p,4.583,22.131,.151,13.693,17.493,13,1,'dark',.144,.098,('navy','teal','smoked','glass','night','blue'),2,.009)
        for x in [5.11,20.087,21.625]:
            p.quad((x-.417,-.375,14.76),(x+.419,-.375,14.76),(x+.419,-.036,16.054),(x-.417,-.036,16.054),'smoked')
            p.block(x,-.392,14.761,.913,.063,.078,'black')
        guard(p,(.11,.159),(l-.12,.159),21.349)
        screen(p,0,l,17.549,20.952)
        q=s.at(l,0)
        q.box(0,.0,11.121,w-l,.586,20.875,'new')
        for z in [12.5,17.12]:
            for a,c in [(2.79,15.06),(17.394,47.4),(49.01,54.75)]:
                glazed(q,a,c,-.026,z,z+2.493,round((c-a)/1.3),1,'steel',.117,.087,('smoked','navy','teal','blue'),2,.013)
        return True
    if name=='东' and k in (1,2):
        u=w-(7.656 if k==1 else .0)
        off=0 if k==1 else 11.246
        for i in range(2):
            z=11.158+i*4.833
            if k==1:
                # 19.52 m 以北，有四樘单竖窗
                m=u-14.12
                jbay(s,m,z,4.833,16,facade=2+i)
                jbay(s.at(m,0),u-m,z,4.833,6,facade=4)
            elif u-off>.01:jbay(s.at(off,0),u-off,z,4.833,4,facade=2+i)
        return True
    if name=='北' and k==2:
        x0=54.8;x1=73.02
        for j in range(2):
            z=11.156+j*4.832
            jbay(s,x0,z,4.832,24,facade=2+j)
            if w-x1>1.:
                s.box(x1,0,z,w,.682,z+4.833,'new')
            if j==1:
                s.box(x0,0,z,x1,4.46,z+4.833,'new')
            else:
                s.box(x0,0,z,x1,5.822,z+1.054,'new')
                s.box(x0,0,z+4.22,x1,5.827,z+4.833,'new')
                s.box(x0,5.822,z,x1,6.183,z+4.764,'charcoal')
                for x in (x0,x1):s.block(x,2.98,z,.147,6.126,4.727,'new')
                guard(s,(x0+.16,.18),(x1-.19,.18),z+1.08)
                s.box(x0+3.35,-1.022,z+1.04,x0+7.554,2.,z+2.465,'steel',cap='concrete')
                for x in np.arange(x0+4.327,x0+7.457,1.04):s.panel(x,x+.026,-1.026,z+1.042,z+2.467,'dark')
        return True
    return False
def lookout(b):
    # 东南侧美术馆的单坡屋面和出挑过道
    for i in range(17):
        y0=-58.517+i*1.041;y1=y0+1.041
        h=24.72-i*.211
        z=h-.211
        b.quad((41.673,y0,h),(64.811,y0,h),(64.811,y1,z),(41.673,y1,z),'rooflight')
        for x in [41.661,64.831]:
            b.quad((x,y0,20.674),(x,y1,20.674),(x,y1,z+.29),(x,y0,h+.29),'new')
        b.box(41.72,y0,h-.051,64.742,y0+.04,h+.024,'silver')
    b.box(41.62,-58.586,20.834,64.858,-58.221,25.031,'new')
    screen(b.at(41.653,-58.586),.021,23.06,20.85,25.015)
    b.box(64.62,-47.722,15.62,64.91,-40.706,21.036,'new')
    b.box(47.063,-41.11,14.835,64.847,-40.612,20.993,'new')
    b.box(41.676,-47.661,20.763,64.786,-40.77,20.843,'roof',cap='rooflight')
    b.box(50.276,-40.766,15.103,64.4,-22.94,15.387,'plinth',cap='pavement')
    b.box(49.91,-40.773,18.74,50.516,-22.962,19.63,'charcoal')
    # 开敞露台门头、纵向线性灯、通风柜和无障碍扶手
    for i in range(7):
        y=-39.222+i*2.433
        b.box(50.413,y,18.603,50.951,y+.113,18.772,'iron')
        b.tube(50.936,y,18.531,18.618,.091,'warmbulb',8)
    q=b.at(49.917,-40.109,90)
    for j,x in enumerate([3.469,12.114]):
        glazed(q,x,x+2.423,-.542,15.402,18.39,2,1,'steel',.143,.081,('navy','smoked'),1,.0)
        q.box(x-.124,-1.157,18.279,x+2.529,-.509,18.426,'metal')
    planters(b,208,51.123,-39.949,52.866,-32.046,15.381,.49,False)
    # 屋面避雷带。端部高度依据 JA12，尚无可用剖面图
    for x in [42.71,54.15,63.47]:b.tube(x,-58.233,24.93,26.764,.04,'alloy',6)
    b.beam((42.74,-58.233,25.249),(63.47,-58.233,25.249),.024,.024,'steel')


def portalscape(b):
    # 门廊外侧的斜向引道，左侧灌木带、右侧学院裙房的地被。JA14、JA22、hz01。
    green=b.related('Jpatio','晋江楼双庭与西门前坪',src='JA+J3',kind='environment',check='按庭院实景做分带。灌丛、铺装接缝和树位按透视估计。')
    f=green
    paving=Polygon([(-42.4,11.27),(-29.66,10.25),(-11.12,8.25),(-11.19,-21.74),(-41.9,-23.4),(-52.12,-19.46),(-54.68,-14.74)])
    f.prism(paving,-.101,.094,'curb','pavement')
    f.box(-38.41,6.26,-.16,-13.13,13.,.151,'plinth',cap='pavement')
    f.box(-67.03,14.126,-.184,-53.29,30.61,.1,'curb',cap='pavement')
    for x in np.arange(-66.67,-54.66,1.64):
        f.flat(x,14.321,x+.019,30.535,.105,'slate')
    f.flat(-61.736,14.29,-61.289,30.411,.106,'stoneGrey')
    for x in [-46.18,-43.68,-41.17,-38.67]:
        for y in np.arange(-18.13,2.55,3.163):
            if y>.0 and x<-45:continue
            f.flat(x,y,x+.018,y+3.07,.101,'plinth')
    rng=random.Random(10037);u=rng.uniform
    def grove(p,z,trees):
        p=p.buffer(.21,quad_segs=5)
        f.prism(p,-.085,z+.057,'plinth',cap='curb')
        f.prism(p.buffer(-.119),z+.042,z+.082,'soil',cap='lawn2')
        x0,y0,x1,y1=p.bounds
        for x,y,m,r in trees:
            if m not in f.scene.mesh:continue
            f.instance(m,x,y,z+.073,rng.random()*360,(r,r*.934,r*1.18),rng.random()*15)
            for i in range(3):
                a=1.54+i*2.094
                f.rod((x+.137*cos(a),y+.137*sin(a),z+1.391),(x+.643*cos(a),y+.643*sin(a),z+.058),.033,'wood',6)
            f.tube(x,y,z+1.321,z+1.401,.147,'ink',9,cap=False)
        for i in range(int((x1-x0)*(y1-y0)*1.21)):
            x=u(x0,x1);y=u(y0,y1)
            if p.boundary.distance(Point(x,y))<.364 or not p.contains(Point(x,y)):continue
            typ='Garden' if cos(x*.77+y*.313)>.643 else 'Bush'
            if typ in f.scene.mesh:
                r=u(.383,.791)
                f.instance(typ,x,y,z+.083,u(-180,180),(r,r*u(.791,1.286),u(.28,.943)),u(.0,27.31))
    grove(Polygon([(-53.11,11.53),(-44.82,7.23),(-29.18,8.168),(-18.743,9.321),(-18.746,12.516),(-52.381,12.281)]),.17,
           [(-49.45,10.97,'camphor0',.668),(-43.12,10.172,'casia2',.51),(-36.751,10.671,'broad0',.49),(-27.31,11.31,'camphor2',.436),(-21.71,11.252,'casia3',.351)])
    grove(rect(-16.067,-42.744,-11.953,-27.66),.159,
           [(-14.34,-39.788,'camphor3',.77),(-14.21,-32.801,'yellow0',.533)])
    grove(rect(-63.33,32.07,-49.837,34.63),.123,[(-56.87,33.49,'mango2',.631),(-61.342,33.146,'camphor0',.413)])
    grove(rect(-65.21,11.417,-54.72,13.116),.099,[(-63.72,12.25,'casia1',.634)])
    # JA16 低层矩形庭院。步行铺地分带，入墙格栅，乔木与局部砾石
    for x in [8.22,14.12,20.36,26.811,33.61,41.27]:
        f.flat(x,-39.268,x+.361,-36.141,.145,'steel')
        f.flat(x,-25.633,x+.34,-22.433,.146,'paver')
    grove(rect(14.35,-35.41,23.34,-27.27),.156,[(16.68,-31.97,'camphor2',.672),(20.76,-28.89,'broad1',.513)])
    grove(rect(28.461,-35.97,33.181,-28.781),.155,[(31.124,-33.84,'yellow3',.64)])
    grove(rect(30.34,-3.968,38.755,3.747),.153,[(31.634,-2.161,'broad0',.712),(37.15,2.146,'mango2',.738)])
    f.box(26.,-11.58,.118,27.94,11.94,.23,'curb',cap='wetedge')
    for i in range(66):
        f.tube(u(26.1,27.81),u(-11.41,11.83),.198,u(.268,.33),u(.064,.19),rng.choice(['pebble','slate','gneiss']),6,.037)
    for y in np.arange(-8.18,11.,3.46):f.flat(39.491,y,42.14,y+.333,.168,'slate')


# 设计院平面中的南部下沉庭院。口部约 20×6 m，净深按 JA18 估计，向西有加宽梯段。
WELL=rect(22.33,-65.13,44.786,-58.516)
def pit(b):
    cut=b.poly(WELL)
    b.scene.info['courtwell']=sh.to_wkt(cut,rounding_precision=4)
    p=b.at(22.33,-65.13)
    w=22.456;d=6.614
    p.box(0,0,-4.834,w,d,-4.362,'concrete',cap='paver')
    # 平面下沉部分、通向下层的侧门与排水
    for i,(s,l)in enumerate(sides(p.at(w*.5,d*.5),w,d)):
        s.box(0,-.167,-4.58,l,.061,.08,'charcoal' if i!=2 else 'new')
        if l>15:
            for x in np.arange(.22,l-.795,4.721):s.box(x,.021,-4.37,x+.61,.369,.016,'charcoal')
            glazed(s,.961,l-1.046,.074,-4.12,-.51,17,1,'steel',.148,.069,('smoked','navy','teal'),1,.01)
            s.flat(.234,.284,l-.333,.623,-4.346,'metal')
        # 上部露台玻璃栏板
        s.box(.0,-.241,10.768,l,.0,11.164,'charcoal',cap='alloy')
        guard(s,(.05,-.109),(l-.1,-.109),11.147)
        s.panel(.05,l-.05,-.124,11.28,11.97,'balustrade')
    f=p.at(8.323,3.28,90)
    f.stairs(0,0,5.01,24,.185,.344,-4.36,'step',True)
    for y in [.259,5.916]:
        p.block(8.34,y,-4.33,.226,.394,15.21,'topframe')
    p.box(16.01,1.411,-4.381,21.2,4.948,-4.144,'curb',cap='lawn2')
    for k in range(9):
        if 'Bush' in p.scene.mesh:p.instance('Bush',16.663+k*.484,2.41+sin(k*2.4)*.723,-4.112,k*75,.831,k)
    # 西侧走向北园的二层回廊与栏杆
    p.box(9.472,5.604,4.492,w-.169,6.419,5.063,'charcoal',cap='plaza')
    for x in np.linspace(9.892,w-.314,10):p.block(x,5.587,5.018,.045,.044,1.03,'steel')
    p.block(16.,5.587,6.022,12.62,.076,.093,'iron')

