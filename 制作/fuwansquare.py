"""福万广场和通向旗台的石径。坐标由图书馆柱列、P 的两条步道边线共同确定。"""
from fuwan import front
from geo import *
from streets import PL,spline
axis=base(435.27,791.23,151.756)
FX=162.213
Z=.095
basins=[(-25.684,-8.553,86.718,94.271),(6.472,23.529,87.131,95.463)]
def slab():
    # P159098、159125 由钟楼向南馆依次取点。斜面距轴线相同，端口接两侧环路。
    rim=spline([(80.35,-55.68),(86.45,-49.13),(90.32,-44.17),(93.61,-38.84),(96.06,-33.39),
        (98.76,-25.7),(100.52,-17.35),(101.25,-12.44),(101.98,-5.03),(101.99,4.78),(100.12,19.54),
        (98.15,27.32),(94.95,35.79),(91.26,42.65),(81.57,57.82)],res=1.02,metric=True)
    return Polygon([(51.09,-34.019),(54.911,-39.621),(69.871,-47.12),(77.31,-52.88),
                  *rim,(78.73,55.05),(72.19,47.242),(56.47,37.847),(51.124,33.547)])
def way():
    return Polygon([(100.764,-5.02),(153.99,-5.06),(154.06,-9.83),(160.76,-9.79),(166.20,-10.43),
        (166.388,10.36),(161.70,9.94),(153.86,9.86),(153.96,5.01),(100.764,4.78)])
@lru_cache(None)
def opening():return slab().union(way())
@lru_cache(None)
def region():
    return axis.poly(opening().buffer(.481,quad_segs=4).union(rect(97.2,-10.37,154.17,9.273)))
def steer(uv):
    # 旧步行线穿越 P 的旗台台座。只在东西两侧过渡，过广场时从前坪绕过。
    x,y=axis.local(*uv.T)
    q=(x>154.)&(x<167.)&(abs(y)<9.681)
    t=np.clip((abs(y[q])-4.032)/5.649,.0,1.)
    x[q]=155.021+(x[q]-155.021)*(t*t*(3-2*t))
    return np.column_stack(axis.p(x,y))
def build(sc):
    g=sc.new('LG04',PL,'福万广场 · 露天石坪与弧形旱喷',axis,kind='environment',
        src='P159098、159125 + LS06 + 福万A01/D02',check='广场轮廓与步道按 P，石材格带、两道停水弧槽和喷头按照片估计。')
    v=opening()
    assert v.is_valid and not v.interiors
    g.prism(v,-.17,Z,'plinth',cap='paver')
    g.polygon(v.difference(v.buffer(-.417,join_style='mitre')),Z+.004,'slab')
    # 灰板大缝在广场中的间隔对应半个开间，居中两道纵带延伸到旗台。
    for j in range(-15,16):
        y=-.173+3.754*j
        edge=165.89 if abs(j)<=1 else 102.149
        g.polygon(v.intersection(rect(50.,y-.14,edge,y+.143)),Z+.007,'sandstone')
        g.polygon(v.intersection(rect(50.,y+.144,edge,y+.16)),Z+.008,'slate')
    for j,x in enumerate(np.arange(52.819,166.,3.753)):
        q=v.intersection(rect(x-.112,-59.,x+.114,59.))
        g.polygon(q,Z+.01,'sandstone' if j<14 else 'stoneGrey')
        # 伸缩缝与沿步道两侧排水槽
        if j%2==1:g.polygon(v.intersection(rect(x-.122,-57.,x-.108,57.)),Z+.011,'slate')
    for j in (-1,1):
        y=4.851*j-.058
        g.block(127.95,y,Z+.006,52.07,.253,.021,'stoneGrey')
        for x in np.arange(102.2,154.,.893):
            g.block(x,y,Z+.026,.828,.091,.014,'iron')
            for u in (-.314,-.108,.101,.304):g.block(x+u,y,Z+.038,.044,.098,.019,'steel')
    for a,b,i,o in basins:
        basin(g,a,b,i,o)
    flag(sc)
    beds(g)
    sc.info['fuwan']={'surface_m2':round(v.area,2),'axis':(axis.x,axis.y,axis.a),'basins':basins,'mast':axis.p(FX,0)}
def basin(g,a,b,i,o):
    def field(r,R,d=0.,n=31):
        return Polygon(arc(0,0,r,a+d,b-d,n)+arc(0.,0.,R,b-d,a+d,n))
    p=field(i,o)
    assert slab().contains(p)
    inner=field(i+.442,o-.442,.291)
    g.prism(p.difference(inner),Z,.212,'granite',cap='sandstone')
    g.polygon(inner,.112,'stoneGrey')
    g.polygon(field(i+.503,o-.503,.349).difference(field(i+.683,o-.683,.492)),.117,'slate')
    n=round((b-a)*1.16)
    for j in range(n):
        u=a+(b-a)*(j+.5)/n
        t=g.at(0,0,u)
        if j%3==1:
            t.block((i+o)*.5,0,.111,o-i-.866,.019,.008,'plinth')
        for d,r in enumerate((i+.207,o-.214)):
            t.tube(r,0,.211,.315,.135,'iron',10,.104)
            t.tube(r,0,.311,.342,.078,'brass',8,.066)
            t.block(r,.386,.209,.434,.019,.011,'slate')
            if j%2==d:
                s=i+1.33 if not d else o-1.33
                t.tube(s,0,.112,.151,.232,'steel',12,.205)
                t.tube(s,0,.151,.157,.158,'iron',10)
                t.tube(s,0,.157,.183,.074,'bronze',9,.048)
    for u in np.linspace(a+.47,b-.47,34):
        t=g.at(0,0,u)
        t.box(i+.718,-.014,.112,o-.711,.008,.117,'plinth')
def flag(sc):
    t=sc.new('LG05',PL,'福万广场 · 旗台与白石栏',axis.at(FX,0),kind='environment',
        src='P45602–45625、P159098、P159125、福万A03/A04、C02、D03',check='两重白栏、旗杆轴线与侧阶用图点，杆高和栏板按照片比例估计。')
    from arcfront import dais
    dais(sc,t,Z)
# 航拍里两列各四池。配植按 D02 的暗绿层冠摹形，不推断具体品种。
PITS=[(x,s*(7.331 if j%2 else 7.447)-.116)for s in (-1,1)for j,x in enumerate((110.181,122.613,135.013,147.42))]
BEDS=((-10.742,14.92),(30.125,55.643))
def beds(g):
    for x,y in PITS:
        t=g.at(x,y)
        t.block(0.,0.,-.161,4.25,4.25,.215,'plinth',cap='paver')
        t.block(0.,0.,.052,3.136,3.136,.419,'brickpaver',cap='topsoil')
        for j in range(4):
            u=t.at(0.,0.,j*90.)
            u.block(0.,-1.561,.432,3.314,.178,.073,'slab',cap='tile')
            for z in [.147,.251,.352]:
                u.block(.0,-1.569,z,3.13,.009,.01,'granite')
                for a in range(13):
                    v=-1.455+a*.235+(.1 if .2<z<.3 else 0.)
                    u.block(v,-1.571,z,.009,.008,.092,'granite')
    s=g.at(*axis.local(*front.p()),front.a-axis.a)
    for l,r in BEDS:
        # 门前两道长条绿地和苏铁，入口留出两跨净通道。
        s.box(l,-4.491,.094,r,.235,.268,'granite',cap='coping')
        s.box(l+.146,-4.331,.251,r-.139,.063,.296,'topsoil',cap='lawn2')
        for x in np.arange(l+.59,r,.83):s.flat(x-.009,-4.489,x+.009,-4.333,.272,'stoneGrey')
        for x in (l+.429,r-.475):
            for j in range(5):s.block(x+j*.05,-4.697,.103,.028,.291,.012,'iron')
        for x in (l+.242,r-.291):
            s.tube(x,-3.477,.24,.527,.101,'iron',10,.056)
            s.tube(x,-3.477,.524,.621,.079,'silvergrey',10)
def cloud(sc,i):
    from grow import blade,shift,grow
    k='FoPrune'+str(i)
    g=sc.new(k,'16 植物与水生群落','福万广场 · 层剪常绿小乔木 '+str(i+1),template=True,style=3,plant='specimen')
    rng=random.Random(3965023+29*i);u=rng.uniform
    drift=u(-.096,.094)
    def stem(z):return (drift*z*.34,.041*sin(z*2.1+i),z)
    grow(g,[stem(z)for z in (-.113,.129,.752,1.398,2.433,2.98)],[.178,.133,.107,.078,.044,.017],'wetbark',8,i)
    for j,(z,w,h)in enumerate([(.883,1.249,.361),(1.471,1.159,.347),(2.029,1.046,.337),(2.539,.925,.341),(2.99,.717,.449)]):
        z+=u(-.044,.036)
        w*=u(.93,1.099)
        for a in range(13):
            A=2.3998*a+1.072*i+j*.21+u(-.128,.138)
            rad=w*u(.738,1.032)
            p=stem(z-u(.22,.38));q=shift(p,rad*.49,A,.171)
            b=shift(stem(z),rad*.787,A+.041,.0)
            grow(g,[p,q,b],[.049-.003*j,.023,.008],'bark2',5,A)
            for n in range(10):
                t=A+u(-.413,.369)
                d=w*(.162+.833*((n+.212)/10.)**.64)
                height=((1.-(d/w)**2)**.5)*h
                r=shift(stem(z),d,t,u(-height*.68,height))
                g.rod(lerp(p,b,d/w),r,.009,'mossbark',4,.003)
                for f in range(6):
                    a1=t+2.3998*f
                    s=shift(r,u(.041,.179),a1,u(-.106,.117))
                    blade(g,s,u(.163,.271),u(.159,.335),a1,u(-.598,.61),u(-1.11,1.12),rng.choice(
                        ['ficus','ficus2','manga2','laurel','leaf3','leaf5'] if s[2]<z+.093 else
                        ['ficus2','camphor','laurel2','leaf2','leaf3','laurel']))
                    if f%2 and n>5:
                        blade(g,s,u(.069,.131),u(.093,.142),t+u(-.68,.68),u(-.277,.653),u(-1.01,1.14),rng.choice(['leaf2','laurel','leaf5','laurel2']))
    return k
def plant(sc,st):
    from botany import tie
    from entrances import cyc
    zone=region()
    sh.prepare(zone)
    # 保持高架层与周边既有散布。只清理广场和旗台步道内的旧地面实例。
    edited={}
    for k,m in sc.mesh.items():
        if not m.inst or k.endswith('_end') or m.anim:continue
        if not (m.meta.get('plant') or k in ('Garden','Bush','GrassB','Bench','Walklight','Litterbin','Lantern','LampBase','Grate')
           or k.startswith(('Shed','Patch','Boug','Scrub','Chip','Mondo','Tuft','Sedge'))):continue
        P=np.asarray(m.inst)
        drop=sh.contains_xy(zone,P[:,0],P[:,1])&(P[:,2]<.332)
        if drop.any():
            edited[k]=int(drop.sum())
            m.inst=[tuple(q)for q in P[~drop].tolist()]
    tie(sc)
    st.plants=[a for a in st.plants if not sh.contains_xy(zone,*a[:2])]
    rng=random.Random(65238);u=rng.uniform
    templates=[cloud(sc,i)for i in range(4)]
    cyc(sc)
    def put(k,a,x,y,z,s,h=1.):
        sc.instance(k,*a.p(x,y,z),u(0,360),(s*u(.93,1.07),s*u(.93,1.083),s*h),u(.03,.97))
    for i,(x,y)in enumerate(PITS):
        put(templates[(i+int(i>3))%4],axis,x,y,.464,u(.928,1.073),u(.912,1.076))
        for j in range(33):
            u0,v0=u(-1.321,1.294),u(-1.318,1.309)
            if hypot(u0,v0)<.429:continue
            put('Parterre'+str(rng.randrange(4,10)),axis,x+u0,y+v0,.46,u(.813,1.093),.847)
        for j in range(36):
            side=j//9;d=j%9
            v1,v2=[(1.219,.01),(.0,1.253),(-1.242,0.),(0.,-1.249)][side]
            put('Parterre'+str(rng.choice([4,8,9])),axis,x+v1-v2*(d-4)/4.416,y+v2+v1*(d-4)/4.416,.464,u(1.,1.106),.93)
    for l,r in BEDS:
        for i in range(7):
            x=l+2.091+i*(r-l-4.041)/6.+u(-.316,.318)
            put('MXcyc',front,x,u(-2.928,-2.434),.284,u(.716,.934),u(.927,1.097))
            put('Bush',front,x+u(1.241,1.538),u(-2.26,-1.276),.286,u(.629,1.253),u(.815,1.177))
            for j in range(4):
                put(rng.choice(['Scrub0','Scrub1','Mondo2','Mondo3','Mondo4']),front,x+u(-1.34,1.38),u(-3.742,-1.663),.289,u(.391,.704))
        for i in range(85):
            x=l+.196+(r-l-.389)*i/84.
            for j in range(2):
                put('Parterre'+str(rng.choice([5,6,7,7,9])),front,x+u(-.044,.035),-4.066+j*.254+u(-.038,.033),.284,u(.922,1.121),.872+.12*cos(i*.196))
    sc.info['fuwan'].update(pits=PITS,clear=edited)

