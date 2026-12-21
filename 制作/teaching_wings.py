"""西三至东一。放样由实地图层和总图折线约束。
+X 朝向广场。虚线连接段另作有穿透的连廊，不把整个楼的平面挤出为同一整块。
"""
from modules import *
from midservices import terrace
from vestibule import cut
# 基准沿用原来的四个局部原点。数值为图线在本地坐标中的读数，墙厚、造型和标高据图推定。
# 西三 P77342，西二 P77329、77354，西一 P47739、45348–45372，东一用填充端点及 P159064。
CONFIG={
'T01':(-214.43,-51.48,15.99,-36.45,40.18,-9.03,9.07,(-14.42,18.51,5.184),(19.14,26.88,-5.041)),
'T02':(-220.16,.02,1.94,-38.80,37.81,-8.95,9.17,(-24.31,3.83,7.072),None),
'T03':(-216.61,52.74,-12.14,-37.52,39.146,-10.076,8.057,(-15.47,17.46,2.291),None),
'T05':(-161.86,154.16,-44.08,-38.53,38.554,-8.174,9.949,None,(-.44,10.82,-4.985))}
def local(k):return Frame(*CONFIG[k][:3])
# midA05 的层带竖距和墙顶联合拟合见 wingfit。取整到可装配层高。
RISE=4.50
FIN=1.426
HEAD=3.536
Z=5*RISE
def plans(k):
    a,l,r,b,t,u,v=CONFIG[k][2:]
    region=rect(l,b,r,t)
    if u:region=region.difference(rect(u[0],u[2],u[1],t+.23))
    if v:region=region.difference(rect(v[0],b-.23,v[1],v[2]))
    if k=='T01':
        region=region.difference(union([rect(l-.21,5.69,-31.94,t+.08),rect(l-.16,b-.1,-31.94,-8.465)]))
    if k=='T02':
        region=region.difference(union([rect(l-.101,.51,-38.363,3.978),rect(3.81,8.51,20.66,t+.17)]))
    if k=='T03':region=region.difference(rect(l-.21,4.49,-32.973,t+.29))
    if k=='T05':
        region=region.union(rect(l,-8.731,-.44,b+.017)).union(rect(-40.439,-4.21,l+.06,5.978))
    return sh.orient_polygons(region.simplify(.015,preserve_topology=True))
def border(p,w,z,h,mat='ivory',d=.106):
    p.box(-.019,-d,z,w+.023,.21,z+h,mat,cap='pale')
    p.box(.04,-d+.008,z-.021,w-.04,-d+.067,z+.003,'metal')
def pipeway(p,x,z0,z1,r=.081):
    p.tube(x,-.169,z0,z1,r,'pipe',9)
    for z in np.arange(z0+.214,z1-.026,2.098):
        p.tube(x,-.169,z,z+.061,r+.016,'metal',9,cap=False)
        p.block(x,-.072,z+.014,.163,.227,.044,'iron')
    p.rod((x,-.169,z0),(x,-.329,z0-.137),r,'pipe',8)
    p.rod((x,-.169,z1),(x,.236,z1),r,'pipe',9)
    p.box(x-.224,-.555,.021,x+.202,-.062,.133,'slate')
    for dx in np.arange(-.149,.18,.052):
        p.block(x+dx,-.296,.112,.024,.342,.033,'iron')
def solid(p,width,top,body,windows=0):
    # 狭长楼梯端面。落水和小窗实凿在灰缝以后。
    for j in range(5):
        z=j*RISE
        bt=Bay(body,'ivory','grayframe',('navy','glass','smoked','blue'),3.1,.37,1.396,1.152,.317,2,.0,0,0,.489,False,2,.0,True)
        if windows==2:
            bt=vary(bt,ratio=.963/(width-2*bt.edge),sill=1.591,head=1.332,lips=False,frame='sash')
        window_row(p,width,RISE,z,vary(bt,ratio=bt.ratio if windows else 0.),n=1)
        border(p,width,z+RISE-.175,.163)
    p.box(.003,.0,.012,width,.494,.383,'plinth')
def endwindow(*args):return aperture(*args,teaching_end=True)
def east(g,origin,k,w,bt):
    # T1 福万广场前照。双凸墙垛、侧小窗、金属窗台和中间贯通的窄蓝窗。
    p=origin
    body=bt.body
    for j in (-1,1):
        wall=p.at(-w*.5 if j<0 else 5.281,0)
        solid(wall,w*.5-5.281,Z,body,2)
        wall.block(.136 if j<0 else w*.5-5.478,.142,.109,.237,.421,Z+.094,body)
        pipeway(p,j*5.598,.318,Z+.35)
        # 立面向广场外挑，暗色窗槽往后退。二至五层都是五扇，中间一列与墙垛后退。
        m=p.at(j*3.016,-1.928)
        for dx in (-2.293,2.293):
            m.block(dx,1.07,.0,.222,2.19,Z+HEAD-.097,body)
        m.box(-2.419,-.012,.042,2.412,2.322,RISE+.021,body)
        m.box(-2.432,-.052,.011,2.457,2.351,.451,'plinth',cap='slate')
        # 把首层门洞裁在实墙与上部投影之内。
        if j<0:m.box(-2.412,.052,3.813,2.453,2.294,RISE+.031,body)
        for floor in range(1,5):
            z=floor*RISE
            count=2
            s=m.at(-2.415,0)
            b=vary(bt,depth=.311,pitch=1.58,mull=2,head=.823,sill=1.049,edge=.781,style=0,
                   ratio=.632,frame='grayframe',floorband=.0,ac=.0,hood=0.,tall=False,lips=True)
            window_row(s,4.83,RISE,z,b,n=count,seed=17*floor+j,use=endwindow)
            s.box(0,.37,z,4.83,2.132,z+RISE,'steel')
            pitch=(4.83-2*b.edge)/count
            for jj in range(count):
                x=b.edge+pitch*(jj+.5);ww=pitch*b.ratio
                s.block(x,-.046,z+.472,ww+.034,.124,.537,'ivory')
                s.block(x,-.044,z+RISE-.847,ww+.079,.127,.103,'stone')
            border(s,4.83,z-.093,.183)
        m.box(-2.442,.0,Z-.021,2.436,2.451,Z+HEAD-.095,body,cap='roof')
        for z in [Z-.031,Z+HEAD-.939]:
            m.box(-2.529,-.136,z,2.507,2.513,z+.19,'porcelain')
        m.box(-2.475,-.083,Z+HEAD-.117,2.46,2.512,Z+HEAD,'pale',cap='coping')
    for j in range(1,5):
        z=j*RISE
        p.box(-.72,-1.526,z-.017,.72,.463,z+RISE,'ivory')
        glazed(p,-.586,.586,-1.625,z+.961,z+RISE-.814,2,1,'grayframe',.049,.046,('glass','blue','greenGlass'),1,.0)
        p.box(-.594,-1.698,z+3.115,.594,-1.583,z+3.174,'alloy')
        p.box(-.61,-1.672,z+.778,.61,-1.508,z+.955,'sash')
        if j==4:
            p.box(-.597,-1.636,z-.824,.598,-1.513,z+.822,'deepblue')
            for x in (-.567,.0,.567):
                p.box(x-.013,-1.663,z-.814,x+.013,-1.59,z+.813,'navyblue')
            for h in (-.808,.732):
                p.box(-.602,-1.677,z+h,.602,-1.528,z+h+.04,'bridgeCoat')
        if j==2:p.box(-.598,-1.666,z-.808,.594,-1.484,z+.87,'ivory')
    # 中窗上口是浅色封板和窄铝缝，檐墙高出左右平屋顶。
    p.box(-.709,-1.567,Z-.832,.711,.128,Z+HEAD-.214,body)
    p.box(-.633,-1.683,Z-.792,.631,-1.522,Z+.994,'cream')
    for v in [-.432,-.206,.0,.216,.422]:
        p.box(v-.027,-1.721,Z-.742,v+.027,-1.61,Z+.99,'stone')
    for v in np.arange(-5.112,5.13,.332):
        if abs(v)<.651:continue
        p.block(v,-1.985,Z+.297,.051,.123,HEAD-1.519,'sandstone' if abs(v)>3. else 'khaki')
    for x in [-2.314,2.315]:
        p.block(x,-1.995,Z+HEAD-.245,4.48,.153,.144,'grayframe')
    # 端部遮蔽候门区，外挑量按端头虚线约 2 m。
    cut(p,(-3.676,-2.317,-.07,3.676,3.931,3.735))
    p.box(-3.722,-2.032,-.148,3.741,4.068,.143,'plinth',cap='tile')
    p.box(-3.751,-2.16,3.579,3.758,4.002,3.792,'ivory')
    p.box(-5.443,-2.086,3.744,5.449,.182,4.483,'ivory',cap='pale')
    p.box(-5.442,-2.102,4.384,5.433,.193,4.521,'pale')
    p.box(-5.421,-2.104,3.686,5.42,.087,3.793,'stoneGrey')
    for j in (-1,1):
        p.block(j*3.684,1.014,.097,.203,5.944,3.648,'beige')
        p.block(j*3.711,-2.001,.121,.316,.253,3.606,'stone')
        p.block(j*4.585,-1.976,1.332,1.684,.179,.367,'ivory')
        p.block(j*(w*.5-1.865),-.023,1.26,3.571,.151,.317,'ivory')
        p.block(j*3.599,.962,.059,.107,5.946,.265,'plinth')
        p.block(j*2.111,.336,3.537,.376,1.273,.061,'light')
    for y in (-1.774,-1.246,1.91,2.44):
        p.block(0,y,3.548,7.219,.037,.041,'alloy')
    glazed(p,-3.71,3.71,3.776,.158,3.587,8,1,'grayframe',.119,.081,('petrol','glass','smoked','night'),1,.02)
    p.box(-3.713,3.514,2.582,3.715,3.863,2.707,'sash')
    p.box(-3.723,3.858,.12,3.727,4.171,3.713,'dark')
    for x in (-1.946,-1.746,1.746,1.946):
        p.block(x,3.553,1.0,.045,.046,.618,'chrome')
        for z in [1.031,1.579]:p.block(x,3.652,z,.047,.221,.042,'chrome')
    for y,z in [(-2.505,.087),(-2.966,.047)]:
        p.box(-3.81,y,-.137,3.821,y+.513,z,'plinth',cap='step')
    g.mesh.meta['front']=dict(依据='P 端头短虚线、T1 外侧照',二至五层主窗=[5,5,5,5],首层洞口宽=7.352,主体屋面=Z,端面墙顶=Z+HEAD,横向压顶=FIN+Z)

def street(p,k,name,w,b):
    # 街道一端据 P42。实墙留窄气窗与一列向北的楼梯条窗。
    W=w*.5;edge=-.168
    tower=-4.688 if k in ('T01','T03') else 4.336 if k=='T02' else 3.018
    p.box(-W,.0,-.072,W,.67,Z,b.body)
    for level in range(5):
        z=level*RISE
        border(p.at(-W,0),w,z+RISE-.189,.141,'ivory',.128)
        for x in (-.745*W,.745*W):
            p.block(x,-.083,z+1.615,.782,.198,.937,'pale')
            glazed(p,x-.33,x+.33,edge-.021,z+1.683,z+2.427,1,1,'grayframe',.085,.052,('night','smoked','gshade'),1,.0)
            p.block(x,-.168,z+1.578,.885,.364,.087,'ivory')
        glazed(p,tower-.627,tower+.627,-.124,z+.071,z+RISE-.384,2,3,'steel',.112,.066,('smoked','teal','blue'),1,.0)
        p.block(tower,-.163,z+RISE*.5,1.313,.224,.199,'metal')
    for dx in (-.769,.769):
        p.block(tower+dx,-.057,0.,.189,.581,Z+.417,'stone')
    p.block(0,-.024,.061,w+.041,.349,.442,'plinth')
    p.block(0,-.11,Z-.11,w+.132,.263,.276,'ivory')
    pipeway(p,-.88*W,.363,Z-.18)
    # 室内门套与西入口共同使用实体透明玻璃。字高收在门楣以内。
    q=p.at(.367 if tower<0 else -.351,-.272)
    portals(q,5.624,.489,3.137,name+'教学楼',False,b.body)
    q.box(-3.315,-.801,-.142,3.319,.106,.481,'plinth',cap='pavement')
    q.stairs(0,-2.165,6.57,3,.153,.482,.033)
    for a in [-3.132,3.132]:
        q.block(a,-.617,2.617,.193,.309,.221,'light')
        q.block(a,-.527,2.839,.249,.44,.102,'steel')
def classroom(p,w,k,bt,side,part):
    # 相邻几间教室按开间成组，分带变化百叶、窗帘和开启角度。
    rng=random.Random(stable((k,'翼',side,part)))
    if w<1.783:
        p.box(-.1,-.011,.0,w+.121,.706,Z,bt.body);return
    n=max(1,round(w/(3.896 if side<0 else 3.771)))
    if w<5.1:n=1
    warm=['glass','petrol','blue','gshade','greenGlass']
    hall=k in ('T03','T01')and side>0 and part==1 or k=='T05'and side<0 and part==1
    for j in range(5):
        z=RISE*j
        # 大教室的后墙是阶梯开间，采光带高出前门。
        back=side>0 and not hall or k=='T05'and side<0 and part==0
        floor=bt
        if hall:
            floor=vary(bt,ratio=.419 if k!='T05'else .548,sill=1.211,head=.816,pitch=3.678,mull=2,trim='pale',style=0,ac=.0)
        elif back:
            floor=vary(bt,ratio=.486 if j!=4 else .547,style=0,head=.94 if j<4 else .752,
               sill=1.406 if j<4 else 1.742,mull=2,frame='grayframe',ac=.033,hood=.129)
        else:
            floor=vary(bt,ratio=(.729,.685,.761,.698,.674)[(part+(k=='T01')+(k=='T02')*2)%5],
                frame='grayframe',style=0,head=.767,sill=.964,ac=.038 if j else 0.,hood=.11 if j in (0,4)else 0.)
        if j==0 and part==1 and hall:floor=vary(floor,head=1.514,sill=1.246)
        colors=[]
        for i in range(ceil(n/3)):
            token=rng.random()
            colors.append('blind'if token<.098 else 'smoked'if token<.21 else rng.choice(warm))
        def panes(q,x1,x2,bot,top,b,shade,seed):
            a=min(n-1,max(0,int(.5*(x1+x2)*n/w)))
            tint=colors[min(len(colors)-1,a//3)]
            if rng.random()<.168:tint=shade
            aperture(q,x1,x2,bot,top,b,tint,seed)
            if (a+1)%3==0 and a<n-1:
                # 竖向分缝和墙垛在同一轴线上叠层
                u=b.edge+(a+1)*(w-2*b.edge)/n
                q.block(u,-.017,z+.029,.049,.041,RISE-.207,'dusk')
                q.block(u+.039,-.014,z+.032,.031,.039,RISE-.206,'sandstone')
        if j==4 and back and not hall and w>12.:
            # 顶排竖向高侧窗
            floor=vary(floor,ratio=.563,sill=1.284,head=.787,mull=1,ac=.0,hood=.0)
            window_row(p,w,RISE,z,floor,n=2*n,seed=j+part*172)
        else:window_row(p,w,RISE,z,floor,n=n,use=panes,seed=j+part*172)
        if j>0:
            border(p,w,z-.061,.167,'ivory' if side>0 else 'pale')
        if j==0:p.box(-.059,-.082,-.227,w+.062,.491,.468,'plinth',cap='stoneGrey')
    border(p,w,Z-.123,.16,'ivory')
    if w>9.81:
        idx=n//2
        pipeway(p,.352 if part==2 else w-.346,.417,Z+.146,.069)
        if w>32.:pipeway(p,bt.edge+idx*(w-2*bt.edge)/n,.442,Z+.118,.072)
def edge_type(g,poly,k,name,bt):
    l,r,b,t,u,v=CONFIG[k][3:]
    for a,end in zip(poly.exterior.coords,list(poly.exterior.coords)[1:]):
        w=dist(a,end)
        if w<.002:continue
        p=g.at(*a,direction(a,end))
        x,y=lerp(a,end,.5)
        if abs(a[0]-end[0])>.036:
            side=1 if a[0]>end[0]else -1
            step=u if side>0 else v
            part=0 if not step or x<step[0]else 2 if x>step[1]else 1
            classroom(p,w,k,bt,side,part)
        elif x>=r-.363:
            east(g,p.at(w/2,0),k,w,bt)
        elif x<=l+.037 or (k=='T05'and x<l-1.831):
            # 西二、西三的凹口不横跨完整端面。由整片封面接替。
            if k=='T01'and w>9.:street(p.at(w/2,0),k,name,w,bt)
            if k in ('T02','T03','T05'):
                if k=='T02' and w>8. or k=='T03' and w>12. or k=='T05' and w>9.8:
                    street(g.at(l-.086 if k!='T05'else l-1.971,(t+b)/2 if k=='T02'else (4.49+b)/2 if k=='T03'else .876,-90),
                           k,name,t-b if k=='T02'else 4.49-b if k=='T03'else 10.211,bt)
                elif k=='T05':solid(p,w,Z,bt.body,0)
        else:solid(p,w,Z,bt.body,1 if w>3.012 else 0)
def build(g,k,name,ochre):
    l,r,b,t,u,v=CONFIG[k][3:]
    body={'T01':'khaki','T02':'honey','T03':'straw','T05':'sand'}[k]
    bt=vary(ochre,glass=('glass','petrol','teal','blue','gshade','greenGlass'),body=body,depth=.338,quality=2,
       lips=True,edge=.486,floorband=.0)
    poly=plans(k)
    g.footprint(poly,'五层翼楼',5,Z+FIN)
    core=poly.buffer(-.419,join_style='mitre')
    g.prism(core,-.231,Z-.047,'plinth',cap='roofdark')
    edge_type(g,poly,k,name,bt)
    g.prism(poly.difference(core),Z-.017,Z+.048,body,cap='roof')
    rim=poly.difference(poly.buffer(-.287,join_style='mitre'))
    g.prism(rim,Z-.148,Z+FIN-.071,body,cap='stoneGrey')
    # 分片压顶、两侧滴水条和伸缩缝延续至转角。
    for p0,p1 in zip(poly.exterior.coords,list(poly.exterior.coords)[1:]):
        w=dist(p0,p1)
        s=g.at(*p0,direction(p0,p1))
        s.box(-.075,-.068,Z+FIN-.151,w+.061,.356,Z+FIN,'stoneGrey',cap='pale')
        s.box(-.032,-.082,Z+FIN-.217,w+.048,.011,Z+FIN-.146,'ivory')
        for t0 in np.arange(.569,w-.094,1.204):
            s.box(t0-.014,-.081,Z+FIN-.109,t0+.014,.319,Z+FIN+.011,'slate')
    top=poly.buffer(-.296,join_style='mitre')
    g.polygon(top,Z+.026,'roofdark' if k!='T05'else 'roof')
    terrace(g,poly,Z+.052,-1)
    from teaching_passage import courtyard,equipment
    courtyard(g,k,bt)
    equipment(g,k,bt)

