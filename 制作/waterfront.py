"""卧龙桥、日晷广场的实景细部与湿生带。"""
from modules import *
from grow import blade,shift
def plaza(g):
    """鸟瞰图 bird_02、03。灰白宽条四象限，绿篱内边围弧，十字径接盘面。"""
    from parterre import templates,quadrant
    templates(g.scene,g.mesh.zone)
    # 深浅两色为拼铺，色带和相邻石材共用 127 mm 铺面。
    cutouts=[]
    paving=rect(-21.,-20.89,20.,20.15)
    for sx in (-1,1):
        for sy in (-1,1):
            plot=Polygon([(sx*2.131,sy*2.183),(sx*2.131,sy*9.83),(sx*9.9,sy*9.83),(sx*9.9,sy*2.183)])
            plot=plot.difference(Point(0,0).buffer(8.081,quad_segs=32))
            quadrant(g,sx,sy,plot)
            box=rect(.51,.51,20.012 if sx>0 else 20.64,19.986 if sy>0 else 20.44)
            box=box.difference(rect(0,0,10.15,10.11))
            # 每区是宽度约 1.27 m、垂直于对角方向的深浅石材
            for i in range(-6,6):
                p=i*3.573+.52
                stripe=Polygon([(-23+p,-23),(24+p,24),(24+p+1.717,24),(-23+p+1.717,-23)]).intersection(box)
                stripe=affine_transform(stripe,[sx,0,0,sy,0,0])
                stripe=stripe.intersection(paving)
                cutouts.append(stripe)
                g.polygon(stripe,.127,'stoneGrey')
            for step in np.arange(10.43,20.1,2.741):
                g.flat(sx*step,sy*.3,sx*(step+.023),sy*19.94,.1286,'paver')
                g.flat(sx*.27,sy*step,sx*19.9,sy*(step+.023),.1284,'paver')
    g.polygon(paving.difference(sh.union_all(cutouts)),.127,'tile')
    # 四道浅石材边缘和截水缝，柱顶短灯
    for x in [-20.54,19.649]:
        g.flat(x-.091,-20.53,x+.101,19.98,.133,'stoneGrey')
    for y in [-20.23,19.868]:
        g.flat(-20.49,y-.08,19.99,y+.09,.137,'stoneGrey')
        for x in np.arange(-19.87,20.01,2.941):
            g.block(x,y,.143,.412,.138,.079,'metal')
            g.block(x,y,.194,.358,.106,.044,'warmbulb')
def pads(sc):
    from streets import JAX,waters,WZ
    from nelumbo import families
    families(sc)
    rng=random.Random(91879);u=rng.uniform
    c=0
    def patch(frame,name,P,su=False):
        nonlocal c
        lake=waters()[name].buffer(-.797)
        if su:
            B=union([rect(3.92,-36.21,18.61,-21.82),Point(12.31,1.92).buffer(10.),LineString([(-18.,6.23),(5.78,3.47)]).buffer(1.11),
                LineString([(11.,-5.1),(10.83,-10.06),(3.62,-11.09),(1.22,-12.48),(4.7,-16.26),(.82,-19.76),(1.72,-26.54)]).buffer(.966),
                LineString([(-19.1,-14.12),(-14.7,-19.28),(-6.19,-25.17),(.3,-27.81),(8.62,-29.92)]).buffer(1.236)])
        else:
            B=union([rect(-21.1,-20.89,20.06,20.17),rect(46.28,-16.8,290,17.56),rect(19.,-14.2,47.01,-6.5),rect(19.,7.71,47.17,14.61)])
        lake=lake.difference(frame.poly(B.buffer(.37)))
        sh.prepare(lake)
        placed=set()
        for x,y,rx,ry,theta,count in P:
            f=frame.at(x,y,theta)
            for j in range(count):
                t=u(0,tau)
                d=sqrt(rng.random())
                a=rx*cos(t)*d;b=ry*sin(t)*d
                if d+.161*sin(.833*a+b*.66)+.246*sin(.356*a-.724*b)>1.041:continue
                pt=f.p(a,b)
                cell=tuple(round(r*1.21) for r in pt)
                if cell in placed or not sh.contains_xy(lake,*pt):continue
                placed.add(cell)
                if d>.878 or rng.random()<.151:
                    k=rng.choice([5,4,6,10,11,11,12,13,14,12,13,14]);s=u(.411,.919)
                else:
                    k=rng.choice([0,1,1,2,2,3,4,5,6,6,7,8,9,10,11,15,15,16,17,17,18,19]);s=u(.791,1.271)
                sc.instance('Nelumbo'+str(k),*pt,WZ-.004,u(.0,360),(s,s*u(.799,1.116),u(.721,1.182)),u(.0,52.))
                c+=1
    patch(JAX,'思勤湖',[
        (25.36,6.091,1.293,.665,-21.,5),(22.062,4.862,1.041,.619,0.,2),
        (22.614,-6.783,1.036,.373,39.,3),
        (17.43,-27.76,10.14,7.66,1.9,221),(24.61,-23.72,7.28,6.48,24.,89),
        (31.6,-28.91,6.37,2.43,14.,21),(34.92,-33.5,3.,2.4,72.,6),(36.52,-28.38,2.84,3.674,17.,11),
        (26.03,-18.52,2.49,1.83,21.,7),(43.94,-26.99,2.41,2.94,15.,9),(46.3,-20.36,5.7,3.35,5.,29),
        (4.41,24.11,5.73,3.02,79.,45),(12.38,26.74,4.01,3.1,-16.,25),
        (21.63,26.9,11.3,2.36,-8.,82),(36.74,24.69,11.3,1.83,-17.,39),
        (44.5,20.21,5.,1.81,-43.,19),(74.52,-22.72,13.31,4.12,-2.,203),
        (86.41,-30.7,12.16,9.38,5.,381),(82.66,-38.64,4.35,6.1,12.,48),
        (66.3,-58.21,4.46,3.28,-62.,24),(57.47,-50.71,4.753,2.75,-36.,18),(63.1,-54.02,1.521,1.311,60.,5),
        (63.88,-61.913,1.29,3.181,21.,7),(58.1,-55.005,2.26,1.73,0.,5),(52.496,-51.47,1.05,1.17,14.,2),
        (69.39,-66.415,3.051,1.922,-29.,6)])
    patch(base(298,993,10),'致知湖',[
        (-5.23,-3.17,11.,18.,-4.,493),(-1.51,-16.21,8.2,5.,-21.,145),
        (-11.9,-30.9,10.73,6.3,-41.,158),(31.67,-6.67,9.22,7.1,20.,196),
        (19.37,-13.5,9.71,3.5,23.,59),(51.,3.1,6.,3.,-43.,47)],True)
    sc.info['nelumbo']=c


from gnomon import dial
