"""西院首层以总图 159719 至 159737 和三处合影可见地坪为依据。"""
from modules import *
from jiaxi import inscribed_stone
W=base(150,750,16.53)
def sectors():
    return [
        [(2.8,-113.8),(2.8,-122.2),(-16.5,-122.4),(-16.5,-126.),(14.9,-126.),(14.9,-113.9)],
        rect(-50.33,-122.38,-24.71,-113.97),rect(-47.4,-87.41,-23.04,-81.17),
        rect(-17.,-87.24,3.7,-81.052),rect(-16.492,-76.14,4.12,-70.543),rect(-46.8,-76.23,-24.145,-70.38),
        rect(-47.77,-42.21,-29.43,-31.357),rect(-27.1,-41.1,-14.18,-31.39),rect(-12.084,-42.933,7.661,-31.412),
        rect(-54.133,-24.322,-30.801,-18.451),rect(-13.079,-24.615,6.334,-17.231),
        [(-42.4,22.4),(-45.5,22.4),(-45.6,11.2),(-37.6,11.2),(-37.4,15.3),(-32.7,15.3),(-32.7,11.2),(2.2,11.4),(2.1,22.4),(-13.3,22.3),(-13.4,18.3),(-18.2,18.3),(-18.3,22.4),(-36.6,22.3)],
        [(4.6,53.4),(-38.7,53.3),(-38.8,65.4),(9.2,65.5),(9.7,63.5)],
        rect(6.52,11.541,12.811,17.164),rect(17.35,54.125,23.978,64.74),rect(18.166,-126.,24.2,-113.44)]
def basins():
    return [Polygon(p) if type(p)==list else p for p in sectors()]
def pits():
    return [(x,y)for y,n in [(-20.54,4),(-40.42,6),(-45.18,6)]for x in [37.998,42.842,47.603,52.359,57.167,61.969][:n]]
def quadrangles(sc,zone,f):
    s=sc.new('W04',zone,'环安、生工院落和步廊',f,kind='environment',src='P+M+JX4+JX5')
    v=sc.new('W08',zone,'材料、化学实验楼和嘉锡楼前坪',f,kind='environment',src='P+B1+JX1+JX2+JX3+JX4')
    for j,(y0,y1)in enumerate([(-133.56,-108.667),(-90.858,-65.91)]):
        # P 的露天过厅之间用园路衔接，青色顶棚在东端
        s.flat(-61.,y0,33.11,y1,.117,'paver')
        s.flat(-21.839,y0,-18.16,y1,.124,'concrete')
        if j==0:corridor(s,(-50.535,y0),(-50.535,y1),2.96,3.969,7.88,False,1,'ivory','roof',(.88,9.562,18.55))
        pergola(s,(29.61,y0),(29.61,y1+6.31),6.17,3.965,5.62,True)
        for x in [-10.644,-5.78,20.18]:
            s.flat(x-.133,y0,x+.133,y1,.123,'retaining')
    for y0,y1 in [(-48.19,-12.86),(4.54,29.847),(47.14,72.481)]:
        end=31.46 if y0<.0 else 33.225
        v.flat(-61.522,y0,end,y1,.112,'paver')
        for x in np.arange(-60.,28.91,6.2):v.flat(x-.115,y0,x+.115,y1,.118,'step')
        for yy in np.arange(y0,y1,5.946):v.flat(-59.99,yy,min(32.88,end),yy+.193,.12,'curb')
    for i,p in enumerate(basins()):
        if i==1:continue  # P159744 与卫星图交叉核实为浅色屋面
        t=s if i<6 else v
        t.prism(p.buffer(.141,join_style=2),.097,.245,'curb')
        t.prism(p,.246,.263,'soil',cap=['lawn','grassdark','lawn2','lawn'][i%4])
    for x,y,r in [(10.117,-75.27,3.622),(-20.554,-34.417,3.44),(-39.18,22.93,2.421),(10.96,56.781,3.905)]:
        p=Point(x,y)
        t=s if y<-61 else v
        t.prism(p.buffer(r+.39),.071,.32,'concrete',cap='step')
        t.prism(p.buffer(r),.321,.339,'soil',cap='mulch')
    inscribed_stone(s,10.445,-75.504,'源',None,2.17)
    # 环安门口铺地。按条带相交拆面，深浅石板在同一标高，十字交点以纵向为准。
    # 台阶之前有一道 18 毫米缓接，沿着内院的旧砖向门外抬高。
    a,b=31.459,32.94
    v.quad((a,-48.055,.115),(b,-48.055,.13),(b,-12.711,.13),(a,-12.711,.115),'pavement')
    space=rect(b,-48.055,73.611,-12.711)
    v.flat(32.021,-12.76,73.501,-11.904,.136,'paver')
    yy=[-46.923,-39.194,-34.817,-26.061,-21.788,-16.434]
    xx=[35.312,45.242,55.14,64.364,72.04]
    ybars=sh.union_all([rect(b,y-.374,73.611,y+.382)for y in yy])
    ycores=sh.union_all([rect(b,y-.156,73.611,y+.195)for y in yy])
    xbars=sh.union_all([rect(x-.432,-48.055,x+.436,-12.711)for x in xx])
    xcores=sh.union_all([rect(x-.228,-48.055,x+.224,-12.711)for x in xx])
    tiles=[(space.difference(ybars.union(xbars)),'pavement'),
           (ybars.difference(ycores.union(xbars)),'slate'),(ycores.difference(xbars),'step'),
           (xbars.difference(xcores),'stoneGrey'),(xcores,'curb')]
    assert abs(sum(p.area for p,_ in tiles)-space.area)<.0005
    for p,m in tiles:v.polygon(p,.13,m)
    for j,(x,y)in enumerate(pits()):
        u=v.at(x,y,-.711 if j%5 else .78)
        u.box(-1.062,-1.066,.127,1.07,1.06,.224,'curb',cap='pavement')
        u.box(-.899,-.903,.17,.908,.909,.236,'slate',cap='mulch')
        for d in [-1,1]:
            for n in range(9):u.block(n*.19-.752,.793*d,.236,.121,.139,.015,'soil')
    for x in [34.651,53.1,69.632]:
        for y in [-37.112,-23.331]:
            t=v.at(x,y)
            t.block(0,0,.135,.245,1.03,.028,'metal')
            for j in range(19):t.block(0,.051*j-.461,.163,.216,.031,.008,'jet')
    # 门厅收边花坛和藤蔓地被
    for x,w in [(36.,3.806),(44.5,4.977),(68.362,5.655)]:
        v.block(x,-13.849,.129,w,1.22,.231,'curb',cap='mulch')
    for y in [-42.43,-18.073]:
        v.block(71.107,y,.129,2.19,6.454,.208,'curb',cap='mulch')
    v.flat(53.516,-14.854,62.773,-12.734,.163,'step')
    v.flat(54.566,-15.911,62.509,-14.807,.15,'paver')
def cultivate(sc,st,plant):
    # 第一次建模后地坪改动。铺地内的灌木和乔木由园林图接管。
    area=W.poly(union([rect(-61.674,-151.889,33.771,89.879),rect(33.522,-48.635,73.98,-11.6)]))
    sh.prepare(area)
    wider=area.union(W.poly(rect(-58.22,-155.119,33.771,-150.71)))
    for k,m in sc.mesh.items():
        if (m.meta.get('plant') or k.startswith(('Car','Bike','Student'))) and not k.endswith('_end') and m.inst:
            P=np.array(m.inst)
            keep=~sh.contains_xy(wider if k.startswith("Student") else area,P[:,0],P[:,1])
            if k in ('Garden','Bush') and m.meta.get('plant'):keep|=np.abs(P[:,2]-.259)<.0009
            m.inst=[tuple(p) for p in P[keep].tolist()]
    P=np.array([p[:2]for p in plant])
    plant=[p for p,m in zip(plant,sh.contains_xy(area,P[:,0],P[:,1]))if not m]
    from westplants import understorey
    understorey(sc,W,plant,basins(),pits())
    return plant

