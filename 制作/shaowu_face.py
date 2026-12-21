"""邵武楼 · 已建东南两面。SWNEW07 计南向约二十条窗轴，东向取成对窄窗。
构造标高接 S73。窗扇比例见 SWNEW05、06。条缝、型材、开启角和检修平台按外观估计。
非竣工尺寸。保持塔基、核心筒和连桥定位。
"""
from modules import *
def slot(t,a,b,h,k,side,seed,paired=True):
    # 白板回折，窗框在阴影内。三联平开窗和上亮，少量窄扇外开。
    r=random.Random(seed)
    depth=.316 if paired else .223
    width=b-a
    mat=('night','smoked','navy','petrol','gshade','night','teal','smoked')[r.randrange(8)]
    tint=r.choice(['night','navy','smoked'])if k==0 else mat
    z=h+1.018;e=h+2.918
    t.box(a-.011,.036,z-.114,b+.011,depth+.046,z+.016,'silver',cap='alloy')
    t.box(a-.026,-.038,z-.093,b+.032,.075,z-.037,'whiteframe',cap='cloud')
    t.box(a,-.016,e-.017,b,depth+.031,e+.064,'silver')
    for x in [a+.034,b-.034]:t.block(x,depth-.063,z,.069,.146,e-z,'steel')
    t.panel(a+.047,b-.047,depth,z+.041,e-.049,mat)
    for z0 in (z+.041,e-.048,z+1.247):
        t.box(a,depth-.125,z0-.027,b,depth+.026,z0+.031,'topframe',cap='alloy')
    x1=a+.30*width;x2=b-.217*width
    for x in (x1,x2):t.block(x,depth-.061,z+.031,.053,.091,1.19,'steel')
    if r.random()<.167 and k not in (0,12):
        # 从下沿向外开启，仍在窗洞内
        t0=z+.071;top=z+1.215;reach=r.uniform(.102,.23)
        xx,xx2=(x2,b-.069) if side else (a+.068,x1)
        t.quad((xx,depth-reach,t0),(xx2,depth-reach,t0),(xx2,depth-.063,top),(xx,depth-.063,top),tint)
        t.box(xx,depth-reach-.024,t0-.014,xx2,depth-reach+.034,t0+.031,'topframe')
        for xx0 in (xx,xx2):t.beam((xx0,depth-reach,t0),(xx0,depth-.063,top),.041,.05,'steel')
    # 窗挡在玻璃前形成交替的窄明暗带，竖向通跨。近邻固定扇在同一窗洞内。
    mid=(a+b)/2
    if paired:
        t.block(mid,.067,h,.096,.646,3.901,'cloud')
        t.block(mid,-.272,h,.108,.042,3.889,'porcelain')
    if k==0 or k==8:
        t.box(a,-.023,h-.014,b,-.002,h+.04,'alloy')
def band(t,lo,hi,h,depth=.187):
    # 楼间玻璃带连续跨角。梁底、顶压条及防火背衬
    t.box(lo,.274,h,hi,.479,h+1.786,'charcoal')
    t.box(lo,.003,h+1.746,hi,.456,h+3.917,'porcelain')
    glazed(t,lo,hi,depth,h+.03,h+1.781,max(1,round((hi-lo)/1.287)),1,'black',.13,.05,('night','navy','smoked','night'),1,.0)
    for u in (.05,1.745):t.box(lo,-.031,h+u-.031,hi,.254,h+u+.053,'steel')
def skin(t,width,k,tag,H):
    if k>1 or tag not in ('南翼','北翼'):return False
    east=k==1;south=tag=='南翼'
    if not south and not east:return False
    n=7 if east else 20
    span=width/n
    # 东南角四跨实墙挂字，北翼相反。南立面玻璃腰线从折槽起绕到东面。
    for j in range(13):
        z=8.4+3.9*j
        if j==7:
            band(t,0. if east else span*7.,width,z)
            if east:continue
        stop=n if j!=7 else 7
        for i in range(stop):
            x=span*i;end=x+span
            if (east and ((south and i<4 and j>=8)or (not south and i>=3))) or (east and j<3 and ((south and i>=5)or (not south and i<5))):
                t.box(x,.0,z,end,.471,z+3.9,'porcelain')
                continue
            if not east and i==7 and j<7:
                # 深色竖槽落到架空层。西侧实墙与横向玻璃带在此转折。
                t.box(x,.281,z,end,.501,z+3.901,'steel')
                t.block(x+.216,.149,z,.249,.431,3.91,'charcoal')
                t.block(end-.17,.106,z,.184,.391,3.914,'alloy')
                t.panel(x+.316,end-.361,.122,z+.044,z+3.85,'smoked')
                for a in (x+.401,end-.416):t.block(a,.081,z+.02,.063,.122,3.86,'steel')
                continue
            e=span*(.149 if east else .223)
            a=x+e;b=end-e
            t.box(x,.001,z,end,.49,z+1.018,'porcelain')
            t.box(x,.001,z+2.907,end,.49,z+3.9,'porcelain')
            t.box(x,.001,z+1.009,a,.51,z+2.908,'porcelain')
            t.box(b,.001,z+1.009,end,.51,z+2.908,'porcelain')
            slot(t,a,b,z,j,i%2,stable(('邵武',tag,k,j,i)),True)
            # 窄板略前后错位，前缘压条留缝
            if not east:
                t.box(x-.004,-.203,z+.005,a-.031,.061,z+3.899,'cloud')
                t.panel(a-.062,a-.031,-.206,z+.051,z+3.884,'whiteframe')
                if i==n-1:t.box(b+.022,-.153,z,end,.047,z+3.9,'cloud')
    for i in range(n+1):
        x=min(width-.018,max(.018,i*span))
        for z,top in [(8.376,35.681),(37.469,H-.276)]:
            t.panel(x-.009,x+.009,-.006,z,top,'silver')
    # 顶部百叶夹在窄白肋之间，题名角和东北角收成无窗金属板。
    t.box(.0,.18,H-.361,width,.469,H+5.962,'charcoal')
    for i in range(n):
        lo=i*span;hi=lo+span;mid=(lo+hi)*.5
        blank=east and ((south and i<4) or (not south and i>=3))
        if blank:
            t.box(lo,.0,H-.302,hi,.48,H+5.99,'porcelain')
            continue
        ratio=.648 if east else .496
        a=mid-span*.5*ratio;b=mid+span*.5*ratio
        for q,r in [(lo,a),(b,hi)]:t.box(q,-.006,H-.32,r,.279,H+5.99,'porcelain')
        t.panel(a,b,.126,H-.251,H+5.781,'vent')
        for h in np.arange(.021,5.749,.247):
            t.box(a,.043,H+h-.034,b,.169,H+h,'steel',cap='alloy')
        for x in (a+.014,b-.014,mid):
            t.block(x,-.096,H-.314,.067,.483,6.251,'cloud')
        t.box(a,-.013,H+5.69,b,.313,H+5.981,'porcelain')
        t.box(a,-.017,H-.311,b,.317,H+.089,'cloud')
    t.box(-.019,-.14,H+5.952,width+.035,.572,H+6.022,'whiteframe',cap='metal')
    return True
def high_link(g):
    # 中庭上方的白色三层跨桥在 SWNEW07 上有六个开间。内侧仍保留原廊与竖向支撑。
    w=16.39;s=g.at(55.10,17.271,90.)
    s.box(.0,.741,45.651,w,5.324,65.254,'slate',cap='rooflight')
    s.box(-.06,.334,45.507,w+.041,5.414,45.773,'cloud')
    for j in range(3):
        z=45.742+4.11*j
        s.box(0.,.339,z,w,1.141,z+1.016,'porcelain')
        s.box(0.,.339,z+2.924,w,1.141,z+4.114,'porcelain')
        for i in range(6):
            a=w/6*i;b=a+w/6
            s.box(a,.338,z+1.014,a+.617,.936,z+2.931,'porcelain')
            s.box(b-.617,.338,z+1.014,b,.936,z+2.931,'porcelain')
            t=s.at(0,.331)
            slot(t,a+.616,b-.616,z,j+8,i%2,stable(('上桥',i,j)),False)
            s.block(a+.072,.331,z+.001,.036,.092,4.1,'silver')
    s.box(0.,.334,58.067,w,.843,59.672,'porcelain')
    for i in range(6):
        x0=i*w/6;x1=x0+w/6
        s.panel(x0,x1,.683,59.672,65.162,'vent')
        for h in np.arange(59.677,65.053,.223):
            s.box(x0,.487,h,x1,.683,h+.042,'steel',cap='alloy')
        for a in (x0,x1-.58):
            s.block(a+.29,.414,59.529,.582,.669,5.608,'porcelain')
        s.block(x0+.5*w/6,.327,59.534,.096,.752,5.632,'whiteframe')
    s.box(.0,.193,65.106,w,5.384,65.332,'cloud',cap='metal')
    # 玻璃过厅上口后退半步，栏杆立在挑板内。底部刻出金属泛水和嵌灯。
    s.box(.0,-.276,44.052,w,.972,44.241,'alloy',cap='roof')
    for z in (37.11,40.83,43.951):s.block(.5*w,-.347,z,w,.109,.123,'steel')
    for j in range(12):
        x=.04+j*(w-.08)/11.
        s.block(x,-.331,37.057,.053,.071,6.97,'metal')
        s.block(x,-.164,44.243,.057,.07,.933,'steel')
    for z in (44.367,45.174):s.box(.0,-.193,z,w,-.103,z+.058,'alloy')
def screen(s):
    # 列间深色玻璃、白色薄肋与橙色返板是三条独立的进深。
    w=33.05;n=18
    for i in range(n):
        a=i*w/n;b=(i+1)*w/n
        t=s.at(a,0.)
        x=b-a;z=7.64;e=17.54
        low=z+1.923+.198*sin(pi*i/(n-1))
        t.box(.0,-.112,z,x,.074,low,'tangerine')
        t.box(.0,-.112,e-2.071,x,.074,e,'tangerine')
        t.box(x-.302,-.711,z,x-.196,.044,e,'tangerine')
        t.quad((x-.684,-.117,z),(x-.303,-.719,z),(x-.303,-.719,e),(x-.684,-.117,e),'tangerine')
        glazed(t,.016,x-.288,-.087,low-.003,e-2.076,2,2,'steel',.122,.046,('night','gshade','petrol','smoked'),1,.008)
        for y in [-.71,-.163]:
            t.block(x-.124,y,z,.196,.047,e-z,'porcelain')
        t.box(x-.214,-.709,z,x-.04,.079,e,'porcelain')
        for h in (z+.42,low,e-2.073,e-.429):
            t.box(.0,-.141,h-.021,x-.533,-.069,h+.022,'peach')
    for a in (-.413,w-.17):s.box(a,-.719,7.372,a+.411,.174,17.828,'cloud')
    for z in (7.293,17.513):s.box(-.44,-.743,z,w+.332,.197,z+.242,'porcelain',cap='alloy')
    s.box(-.43,-.601,7.163,w+.331,3.062,7.348,'cloud',cap='pale')
    for x in np.linspace(.44,w-.48,18):
        s.block(x,.771,7.131,.26,.26,.045,'steel')
        s.tube(x,.771,7.124,7.135,.083,'silver',8)
def campus_entry(g):
    # 每段橙色雨蓬从柱边收进，端部留排雨水间隔。
    for s,l,n in [(g.at(-13.9,.0),69.,10),(g.at(55.1,0.,90.),50.24,7)]:
        for i in range(n):
            a=i*l/n+.137;b=(i+1)*l/n-.317
            if n==7 and i in (3,4):continue
            s.box(a,-1.314,3.486,b,1.411,3.666,'peach',cap='tangerine')
            s.box(a,-1.367,3.481,b,-1.289,3.604,'metal')
            for x in [a+.34,b-.34]:
                s.beam((x,1.429,3.857),(x,-1.212,3.331),.093,.128,'steel')
            for y in [-1.184,-.153,.863]:s.box(a,y,3.435,b,y+.041,3.498,'alloy')
            s.block(.5*(a+b),.596,3.394,.944,.117,.067,'warmbulb')
        for i in range(n+1):
            x=i*l/n
            s.flat(x-.021,-3.077,x+.019,.486,.112,'slate')
    s=g.at(57.516,30.074,90.)
    # 入口的落水槽和地面分缝。层位低于已有行人路径。
    for y in [-.593,-3.091]:
        s.box(-15.13,y,.101,18.72,y+.118,.113,'metal')
        for x in np.arange(-15.022,18.626,.197):s.flat(x,y+.018,x+.043,y+.097,.115,'dark')
    for x in np.arange(-15.024,18.623,2.43):s.flat(x,-3.22,x+.016,.889,.111,'concrete')
    for x in (-7.61,-6.359,-5.146,5.364,6.657,7.886):
        s.tube(x,.03,.107,.694,.081,'steel',12,.069)
        s.tube(x,.03,.531,.566,.081,'silver',12)
        s.tube(x,.03,.688,.715,.073,'alloy',12)

