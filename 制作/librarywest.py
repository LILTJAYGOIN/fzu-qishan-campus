"""南馆西南翼。总平面 P 77225—77229、77316、77319—77321 为九根前柱。
P 77324 与 77327 两端折面和内凹柱廊，原有东翼摄影定标独立保留。
"""
from modules import *
posts=[
(77225,-60.44,-15.39,-60.07,-15.94),(77316,-55.35,-21.88,-55.74,-21.41),
(77229,-51.10,-27.33,-50.71,-27.80),(77321,-46.01,-33.82,-46.38,-33.28),
(77320,-41.37,-39.74,-41.77,-39.28),(77319,-36.65,-45.69,-37.13,-45.20),
(77227,-32.04,-51.69,-32.41,-51.14),(77226,-27.40,-57.61,-27.77,-57.06),
(77228,-23.07,-63.08,-23.58,-62.41)]
angle=-51.907954526
frame=Frame(-60.255,-15.665,angle)
points=[(i,(x+u)*.5,(y+v)*.5)for i,x,y,u,v in posts]
cuts=[frame.local(x,y)[0]for i,x,y in points]
line=.012
depth=2.133
def edgeback(x):return frame.p(x,depth)
def outline():
    return [(-72.03,-5.17),(-62.42,-14.64),(-59.93,-12.72),edgeback(-2.034),edgeback(cuts[-1]+.394),
            (-17.05,-57.77),(-16.22,-59.77),(-6.47,-69.37)]
def build(g):
    from landmarks import granite
    import weststacks
    weststacks.build(g)
    h=23.02;H=h+4.07
    def wall(p,q,slot,d,near=False):
        s=g.at(*p,direction(p,q));w=dist(p,q)
        # 在屋面轮廓外包 0.49 m，竖窗仍退入 0.402 m。
        sl=[(5.32+4.502*j,8.527+4.502*j)for j in range(4)] if near else None
        granite(s,.0,w,-.491,H-.118,d,-.045,'lib',slot,sl)
        if near:s.box(0.,-.547,2.13,w,-.466,2.972,'steel',cap='metal')
        s.box(.0,-.513,H-.122,w,d-.24,H+.021,'lib',cap='alloy')
        return s
    z=outline()
    wall(z[0],z[1],2.734,2.228,True)
    wall(z[-2],z[-1],10.583,2.248)
    # 两端石材侧墙接到内凹的带窗体和屋面，不将西南面推回到东翼的轴线上。
    def fold(a,b):
        s=g.at(*a,direction(a,b));width=dist(a,b)
        s.box(-.025,-.021,.047,width+.018,.981,H-.164,'lib',cap='eave')
        s.box(-.012,-.046,H-.176,width+.018,1.017,H-.012,'slab',cap='alloy')
        s.box(-.01,-.078,.039,width+.017,.043,.713,'plinth')
        for j in range(1,36):
            zz=.42+.753*j
            s.panel(.0,width,-.036,zz-.011,zz+.007,'libshadow')
    fold(z[1],z[2])
    fold(z[2],edgeback(.023))
    q=frame.p(cuts[-1]+.381,line)
    # 门洞外侧的回折随柱线偏角处理。槽口以钻石形石柱落地。
    fold(q,(-17.05,-57.77))
    fold((-17.05,-57.77),(-16.22,-59.77))
    # 西南室外通道压到柱下，入口车挡、树阵和道路仍归花园和街道组。
    s=g.at(*frame.p(.0,.0),angle)
    s.box(-2.434,-1.355,-.123,cuts[-1]+.423,depth+.16,.103,'curb',cap='pavement')
    for i,x in enumerate(cuts):
        s.flat(x-.017,-1.329,x+.017,.037,.106,'stoneGrey')
        if i%4==0:
            for h in [.257,23.429]:
                s.block(x,-.041,h,.773,.172,.115,'granite')
    drift=np.asarray([dist(frame.p(x,line),(u,v))for x,(_,u,v) in zip(cuts,points)])
    g.scene.info['L01west']={'sources':[i for i,u,v in points],'angle':angle,
        'centres':[(u,v) for _,u,v in points],'span_m':np.diff(cuts).round(4).tolist(),
        'front_error_m':drift.round(4).tolist(),'uncertain':'西南折角、顶部金属构架及窗型依 LS06 估计。齐柱误差为对图误差。'}

