"""泉港楼南入口。Q2 取两侧花组、深色石材门套和右扇院牌。配植及牌面按夏季日常状态推定。"""
from geo import *
def plate(q):
    from nameplate import inscription
    s=q.at(2.231,-.486,z=1.562)
    s.box(-.301,-.031,-.212,.301,.055,.216,'steel')
    s.panel(-.293,.293,-.034,-.204,.207,'silver')
    for i in [-1,1]:
        for j in [-1,1]:
            s.rod((i*.27,-.042,j*.183),(i*.27,-.027,j*.183),.008,'chrome')
    for area in triangles(inscription().simplify(.00142)):
        for row in area:
            s.tri(*[(.021+a*.336,-.038,.113+b*.336) for a,b in row],'garnet')
    s.write('化工学院',.0,-.039,-.031,.099,'ink','simkai',1.219)
    # 下方的英语不按旧牌臆写全称。留一层拉丝反光的衬条和定位线。
    for z in (-.138,-.133):s.block(.0,-.036,z,.361,.004,.003,'ash')

def flower(s,seed):
    r=random.Random(seed);u=r.uniform
    sc=u(.81,1.097)
    for h,h2,w,w2,m in [
        (.0,.026,.14,.142,'plinth'),(.024,.041,.135,.119,'bronze'),
        (.036,.241,.118,.164,'garnet'),(.204,.217,.162,.166,'coffee'),
        (.218,.249,.166,.174,'terra'),(.248,.257,.174,.171,'garnet'),
        (.255,.258,.153,.153,'topsoil')]:
        s.tube(0,0,h*sc,h2*sc,w*sc,m,17,top=w2*sc)
    def blade(a,h,tilt,flower):
        # 叶基处耳垂，叶端随重量下垂。侧脉随纵向拱度转向，叶柄与中肋共用端点。
        ca,sa=cos(a),sin(a)
        L=u(.074,.115) if flower else u(.124,.215)
        width=L*(u(.366,.511) if flower else u(.278,.38))
        roll=u(-.424,.447)
        curl=u(.23,.52)
        d=u(-.33,.36)
        def pos(t,k):
            w=width*(.77*sin(pi*t**.627)**.83+.254*(1.-t)**3)
            ky=w*k*(1.+.084*k)
            # 叶心起瓣，左右各一条扭转的叶缘。
            f=L*(t-.127*abs(k)**1.7*(1.-t)**9)
            x=f*cos(tilt)
            y=ky+d*L*sin(t*pi)*.33
            z=f*sin(tilt)+L*curl*(sin(t*pi)*.39-t*t*(.911 if not flower else .139))
            z+=abs(k)**1.55*w*.227+ky*(roll+.427*(t-.57))
            return (h[0]+sc*(x*ca-y*sa),h[1]+sc*(x*sa+y*ca),h[2]+sc*z)
        # 这里是实体叶片，单独用实色材质。不能给每个小三角形套一层树冠枝簇的镂空纹。
        m=r.choice(['scarlet','red','vermilion','sign','red'] if flower else ['green','frond','frond3','green','frond','green'])
        steps=10;ws=(-1.,-.43,0.,.479,1.)
        for i in range(steps):
            t=i/steps;b=(i+1)/steps
            for l,k in zip(ws,ws[1:]):
                if i==steps-1:s.tri(pos(t,l),pos(1.,0.),pos(t,k),m)
                else:s.quad(pos(t,l),pos(b,l),pos(b,k),pos(t,k),m)
            if not flower and i<8:
                s.rod(pos(t,0.),pos(b,0.),.00141-.00093*t,'frond2',3,.00141-.00093*b)
            if not flower and i in [1,3,5]:
                for k in [-.724,.726]:
                    s.rod(pos(t,.0),pos(b+.087,k),.00055,'frond2',3,.00021)
        if flower:
            start=pos(.102,0.)
            e=u(.019,.043)*sc
            end=(start[0]+ca*e,start[1]+sa*e,start[2]+u(.033,.061)*sc)
            s.rod(start,end,.0042,'cream',7,.0022)
    for j in range(32):
        bloom=j>25
        a=j*2.399963+u(-.78,.76)
        c,b=cos(a),sin(a)
        z=.245*sc
        base=(u(.011,.074)*c,u(.023,.081)*b,z)
        H=(u(.216,.36) if bloom else u(.057,.234))*sc
        L=(u(.038,.128) if bloom else u(.052,.149))*sc
        end=(L*c,L*b,H+z)
        elbow=lerp(base,end,.605)
        elbow=(elbow[0]*.843,elbow[1]*.834,elbow[2]+.016)
        s.rod(base,elbow,.004,'green',4)
        s.rod(elbow,end,.004,'frond',4,.00238)
        tilt=u(.49,1.081) if bloom else u(.049,.843)
        blade(a+u(-.415,.306),end,tilt,bloom)

def dressing(g,q):
    plate(q)
    for i,(x,y)in enumerate([(-3.972,-.731),(-3.526,-.814),(-3.09,-.671),(3.087,-.844),(3.576,-.693),(3.946,-.908)]):
        flower(q.at(x,y,(i*77+24)%360,.176),5396021+i*356)
    # 入口顶部的检修盖板、横撑和吊装点可透过竖向铝方通看到。
    for y in (-6.211,-4.388,-2.47,-.134,2.42,4.684,6.152):
        g.block(0,y,3.191,9.756,.041,.054,'steel')
    for i in (-1,1):
        for y in (-4.394,4.691):
            g.block(i*1.876,y,3.196,.731,.726,.022,'grayframe')
            g.block(i*1.876,y,3.191,.717,.711,.011,'whiteframe')
    for x in (-2.66,2.375):
        for y in (-4.293,.033,4.347):
            g.tube(x,y,3.109,3.171,.083,'metal',14)
            g.tube(x,y,2.759,2.793,.174,'silver',18,top=.16,cap=False)
            g.tube(x,y,2.743,2.765,.156,'halogen',18,top=.17,cap=False)
    # 通廊末端横栏和两条拦索。侧面通行，扶手在开口处回收。
    for a,b in [(-4.207,4.71)]:
        for x in np.linspace(a,b,ceil((b-a)/1.225)+1):
            g.tube(x,7.162,.127,1.166,.026,'alloy',9)
            g.tube(x,7.162,.137,.183,.061,'chrome',10)
            for z in [.427,.743,1.074]:
                g.rod((x,7.162,z),(x,7.103,z),.015,'steel',7)
        for z,r in [(.227,.011),(.428,.013),(.742,.014),(1.073,.013),(1.162,.035)]:
            g.rod((a,7.112,z),(b,7.112,z),r,'chrome',9)

