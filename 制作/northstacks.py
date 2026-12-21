"""图书馆北馆靠钟楼的东北翼。
P 47451 定首层廊线，47452 至 47455、47479 定五根中柱外缘。
LS03 与鸟03 可见架空开口、方格铺地和环路。开窗细部与车辆为外观估计。
"""
from geo import *
origin=(41.2505,23.7255)
end=(9.043,55.216)
alpha=direction(origin,end)
local=Frame(*origin,alpha)
cuts=[0.,7.498,15.022,22.489,29.975,37.519,dist(origin,end)]
D=3.071
def anchor():return base(435,790,16.08).at(*origin,alpha)
def court():
    # 朝楼看，X 正向为钟楼，Y 正向深入馆内。
    f=anchor();x0,y0=f.local(*base(435.27,791.23,16.08).p())
    def toe(x):return y0-sqrt((76.41-2.595)**2-(x-x0)**2)
    return Polygon([(-.271,.471),(-.41,-18.534),(-.483,-18.923),(-1.296,-20.436),(-2.619,-21.03),
             (-2.953,-21.295),(-1.976,toe(-1.976))]+[(x,toe(x))for x in np.linspace(-1.802,43.336,48)]+
             [(43.312,-18.06),(41.778,-15.714),(40.449,-13.15),(40.311,-11.818),(40.976,-7.081),
              (42.373,-5.896),(44.711,-5.258),(44.754,.46)])
def bounds():
    f=anchor()
    return f,[(-.887,-21.472,40.986,2.361),(40.413,-13.893,44.642,1.731),(1.79,-24.495,32.841,-19.8)]
def mass(g,wing,h):
    q=Polygon(wing)
    # 原始地图北翼一层缩进约 6.65 m。两侧相邻入口以独立侧石相接。
    gallery=local.poly([(.46,1.89),(.464,6.643),(44.56,6.709),(44.59,1.796)])
    lower=q.difference(gallery)
    g.prism(lower,-.21,4.526,'lib')
    g.prism(q,4.526,h,'lib',cap='rooflight',bottom=True)
def wingtip():return [(-4.839,63.71),(-3,18.4),(9,10.866),(51.98,11.424),
                       local.p(-7.604,1.297),local.p(-7.599,D),local.p(47.244,D),local.p(47.244,1.909)]
def detail(g):
    from landmarks import library_screen,granite
    s=g.at(*origin,alpha)
    a=local.p(-7.511,D);b=local.p(cuts[-1]+7.511,D)
    library_screen(g,a,b,4,6,2.7,stations=[x+7.511 for x in cuts])
    # 实墙的竖向窄窗从通高中柱退后。窄面收头接原转角。
    h=18.5;H=22.57
    granite(s,-7.647,-.459,.193,H-.08,2.976,-.19,'lib',-5.782,[(1.041,4.397),(5.16,8.91),(9.70,13.41),(14.33,18.009),(18.914,21.617)])
    granite(s,cuts[-1]+.44,52.728,.249,H-.091,3.141,-.18,'lib',50.877,[(4.97,8.52),(9.459,13.011),(13.965,17.564)])
    s.box(-7.663,.157,H-.176,-.451,3.121,H+.004,'granite',cap='coping')
    s.box(45.432,.21,H-.123,52.731,3.471,H+.011,'granite',cap='coping')
    s.box(-16.289,1.238,.051,-7.483,2.761,H-.029,'lib',cap='alloy')
    for z in np.arange(1.16,H,.754):
        s.box(-16.266,1.225,z-.011,-7.508,1.265,z+.013,'libshadow')
    t=s.related('L02Opening','北馆东北 · 架空首层与内窗',kind='detail',src='P47451 + LS03')
    t.prism(Polygon([(-.492,.38),(45.536,.38),(45.536,3.118),(44.578,3.118),(44.578,6.71),(.437,6.65),(.437,3.131),(-.492,3.131)]),-.115,.092,'step',cap='paver')
    for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
        # 楼板不跨过三层读者空间的窗面。柱背与内窗之间保留约 3.5 m。
        l=a+.468;r=b-.457
        t.box(l,.46,4.115,r,6.738,4.625,'lib',cap='plinth')
        t.box(l,.29,4.04,r,1.597,4.541,'slab',cap='paver')
        t.box(l,.215,4.334,r,.327,4.399,'libshadow')
        for i in range(1,5):
            x=l+(r-l)*i/5.
            t.panel(x-.009,x+.011,.283,4.035,4.482,'libshadow')
            t.box(x-.011,.513,4.098,x+.01,6.505,4.13,'granite')
        z0=.51 if j not in (0,4) else .123
        y=6.43+.011*j
        t.box(l,y,.092,r,y+.35,4.128,'granite',cap='alloy')
        t.box(l,y-.164,.113,r,y+.032,z0,'plinth')
        for i in range(5):
            x=l+(r-l)*i/5.;X=l+(r-l)*(i+1)/5.
            t.panel(x,X,y-.014,z0,2.913,('navy','gshade','night','smoked','blue')[(i+3*j)%5])
            t.panel(x,X,y-.013,2.995,3.846,'navy')
            t.block(x,y-.087,z0,.084,.127,3.861-z0,'iron')
            if j in (0,4) and i in (1,2):
                t.tube(X-.086 if i==1 else x+.086,y-.179,.864,1.832,.017,'alloy')
        for z in (z0,2.934,3.849):t.box(l,y-.128,z,r,y+.027,z+.08,'metal')
        for x in (l+.836,r-.842):
            t.block(x,3.766,4.068,.167,.965,.092,'iron')
            t.block(x,3.76,4.052,.112,.831,.022,'ivory')
        for s0 in (.108,2.057,4.187,6.03):t.box(l,s0,.091,r,s0+.016,.095,'stoneGrey')
        for x in np.linspace(l,r,6):t.box(x,.395,.092,x+.015,6.462,.097,'stoneGrey')
    g.scene.info['neLibrary']={'origin':origin,'axis':alpha,'posts':cuts,'inner_wall_y':[6.643,6.709],
              'source':'P 47451..47455,47479。廊内窗、灯和石材拼缝为估计。'}


def padzone():
    return anchor().poly(court().buffer(.381,quad_segs=4))
def landing(sc,st):
    from streets import PL
    f=anchor()
    zone=padzone()
    sh.prepare(zone)
    # 尽量只更改铺地内的位置。把原来落在停车区内的绿化剔出，保留两端的树荫。
    edited={}
    for k,m in sc.mesh.items():
        if not m.inst or k.endswith('_end') or m.anim:continue
        if not (m.meta.get('plant') or k in ('Garden','Bush','GrassB','Bench','Walklight','Litterbin')or k.startswith(('Shed','Patch','Boug','Scrub','Chip','Mondo','Tuft','Sedge'))):continue
        P=np.asarray(m.inst)
        drop=sh.contains_xy(zone,P[:,0],P[:,1])&(P[:,2]<.19)
        if drop.any():
            edited[k]=int(drop.sum())
            m.inst=[tuple(q)for q in P[~drop].tolist()]
    st.plants=[a for a in st.plants if not sh.contains_xy(zone,*a[:2])]
    s=sc.new('LG03',PL,'北馆入口 · 方格石坪',f,kind='environment',src='P 159101、159102 + LS03 + 鸟03',check='东北停车带边型以 P 和鸟03 约束。非固定车辆数量和种类为推定。')
    tile=court()
    assert tile.is_valid
    s.prism(tile,-.164,.086,'curb',cap='slate')
    edge=tile.difference(tile.buffer(-.269,join_style='mitre'))
    s.polygon(edge,.09,'paver')
    rng=random.Random(798216);u=rng.uniform
    # 鸟03 中浅色大方格连续通过空车位，紧靠车道的一列沿曲线裁切。
    for i in range(14):
        x=-2.839+3.421*i
        band=rect(x-.108,-30.,x+.108,.45).intersection(tile)
        s.polygon(band,.093,'concrete')
        for j in range(8):
            y=-.134-3.412*j
            if i==0:s.polygon(rect(-3.,y-.106,46.,y+.106).intersection(tile),.094,'concrete')
            lower=rect(x+.117,y-3.295,x+3.304,y-.117).intersection(tile.buffer(-.268,join_style='mitre'))
            if lower.is_empty or lower.area<.1:continue
            if rng.random()<.172:
                s.polygon(lower,.094,rng.choice(['paver','stoneGrey','slate','stoneGrey']))
            for step in (.77,1.59,2.403):
                s.polygon(rect(x+.106,y-step-.008,x+3.305,y-step+.009).intersection(lower),.095,'plinth')
                s.polygon(rect(x+step-.011,y-3.293,x+step+.011,y-.113).intersection(lower),.0955,'plinth')
    for x in (2.43,20.67,34.389):
        s.tube(x,-1.821,.086,.103,.339,'metal',24)
        s.tube(x,-1.821,.102,.112,.298,'steel',20)
        for j in (-1,1):s.block(x+j*.16,-1.821,.113,.017,.353,.005,'metal')
    # 短向停放一排，另一排较松。保留约六米宽的中间通行带以及人行入口。
    cars=[]
    for k,x,y,a,sz in [(1,3.514,-4.236,90.92,.96),(0,6.723,-4.351,-87.61,.961),
        (4,16.406,-4.484,88.177,1.033),(6,19.409,-4.61,87.18,.977),
        (3,26.613,-4.63,-89.2,.907),(1,30.114,-4.576,91.26,.984),(5,36.812,-4.61,89.36,.978),
        (0,7.437,-15.407,-92.14,.941),(2,10.772,-15.32,92.62,.922),
        (1,23.661,-15.099,87.23,.91),(4,27.067,-15.224,-91.77,.989),
        (3,34.363,-15.27,88.11,.947),(2,37.287,-15.19,91.17,.968)]:
        footprint=Frame(x,y,a).poly(rect(-2.537*sz,-1.119*sz,2.537*sz,1.119*sz))
        if not tile.covers(footprint):continue
        assert not any(previous.intersects(footprint)for previous in cars)
        cars.append(footprint)
        s.instance('Car'+str(k),x,y,.096,a,sz,u(.51,33.29))
    # 车头止挡与排水口。石坪与车行道保持相同雨后水位。
    for x in (3.43,6.882,16.501,19.507,26.438,30.1,36.818):
        for sign in (-1,1):
            t=s.at(x+sign*.681,-2.072)
            t.block(.0,.0,.09,.623,.149,.134,'dark')
            t.block(.0,.0,.169,.24,.154,.058,'amber')
    for x in [2.14,7.49,22.66,28.324]:
        y=-1.261
        s.block(x,y,.096,1.173,.221,.012,'dark')
        for j in range(14):s.block(x-.523+j*.08,y,.108,.042,.232,.009,'metal')
    sc.info['neLanding']={'area':tile.area,'polygon':sh.to_wkt(tile,rounding_precision=3),'reused':edited,'cars':len(cars)}

