"""中楼节点。按已装配各段屋面顶标高定位。接头、女儿墙压顶、机电和排水为构造拟配。"""
from geo import *

def mount(g,x,y,j,low):
    z=[22.84,23.37,20.173,21.032,21.032,12.186,12.186,12.328][j]
    t=g.at(x,y)
    # 屋面找坡层下埋入 12 cm。承压板、灌浆层、肋板和螺母贴合柱脚。
    t.block(0.,0.,z-.121,.796,.791,.389,'concrete',cap='slab')
    t.block(0.,0.,z+.26,.694,.691,.042,'slate')
    t.block(0.,0.,z+.301,.648,.652,.059,'steel')
    for side in (-1,1):
        for b in (-1,1):
            t.tube(side*.26,b*.257,z+.352,z+.47,.021,'iron',7)
            t.tube(side*.26,b*.257,z+.357,z+.425,.043,'alloy',6)
    for a in range(4):
        h=t.at(0,0,90*a)
        for s in [-.015,.015]:h.tri((.12,s,z+.356),(.296,s,z+.356),(.12,s,z+.682),'metal')
    t.tube(.0,.0,z+.35,low+.184,.173,'sash',16,.113)
    for v in [z+.711,low+.03]:t.tube(.0,.0,v,v+.081,.188 if v<z+1. else .149,'alloy',12)
    t.block(.0,.0,low+.016,.364,.422,.115,'grayframe')
    for d in (-3.04,3.04):
        p=(.0,.0,max(z+.694,low-4.462))
        t.rod(p,(.0,d,low+.116),.087,'sash',9,.054)
        t.block(.0,d,low+.019,.256,.303,.101,'alloy')
    return z

def terrace(g,region,z,ordinal):
    """压顶防水翻边和板缝。走水线只画在扣去女儿墙的可见屋面。"""
    inset=region.buffer(-.476,join_style='mitre')
    outer=inset.buffer(.066,join_style='mitre')
    ring=outer.difference(inset.buffer(-.106,join_style='mitre'))
    g.prism(ring,z-.027,z+.119,'slate',cap='roof')
    g.polygon(inset.difference(inset.buffer(-.328,join_style='mitre')),z+.008,'stoneGrey')
    ix,iy,ex,ey=inset.bounds
    for i,x in enumerate(np.arange(ix+.913,ex-.39,1.354)):
        g.polygon(inset.intersection(rect(x-.012,iy,x+.012,ey)),z+.014,'stoneGrey' if i%3==2 else 'slate')
    for y in np.arange(iy+.501,ey-.483,3.131):
        g.polygon(inset.intersection(rect(ix,y-.014,ex,y+.014)),z+.015,'slate')
    points=list(region.exterior.coords)
    for a,b in zip(points,points[1:]):
        L=dist(a,b)
        if L<1.:continue
        f=g.at(*a,direction(a,b))
        h=z+(.53 if ordinal<0 else .394)
        f.box(.019,-.084,h-.062,L-.018,.219,h+.095,'stoneGrey',cap='pale')
        for x in np.arange(.779,L,1.324):
            f.box(x-.009,-.091,h+.016,x+.009,.224,h+.098,'slate')
    for i,(x,y) in enumerate([(ix+.436,iy+.424),(ex-.417,ey-.432)]):
        if not inset.contains(Point(x,y).buffer(.25)):continue
        g.block(x,y,z+.005,.39,.427,.023,'steel')
        for j in range(6):g.block(x+.053*j-.131,y,z+.023,.024,.374,.015,'grayframe')
    if ordinal==2:return
    x=(ix+ex)*.5+(.894 if ordinal<0 else 1.82)
    y=iy+2.183 if iy<-4. else ey-2.41
    if not inset.contains(Point(x,y).buffer(1.673)):return
    f=g.at(x,y,180 if iy>0 else 0)
    # 开合检修盖与两条压边。两侧屋顶的构件间距不共用一套排布。
    f.block(.0,.0,z+.003,1.81,1.331,.21,'plinth',cap='roof')
    f.block(.0,.0,z+.211,1.89,1.382,.112,'grayframe',cap='alloy')
    for j in range(5):f.block(.356*j-.714,0.,z+.301,.055,1.367,.057,'sash')
    for j in [-1,1]:f.block(j*.657,.677,z+.262,.194,.109,.082,'steel')
    for k in range(1+(ordinal==-1)):
        b=f.at(-1.813,-.284+k*.636)
        b.tube(.0,.0,z-.04,z+.238,.206,'plinth',8)
        b.tube(.0,.0,z+.211,z+.628,.109,'vent',12)
        b.tube(.0,.0,z+.574,z+.683,.228,'grayframe',14,.092)
        b.tube(.0,.0,z+.667,z+.697,.086,'alloy',10)
    if ordinal<0:
        for j in range(5):
            f.block(1.792+j*.733,0.,z+.019,.126,.876,.174,'stoneGrey')
        for v in (.0,.204,.401):
            p=[(1.391,v,z+.213),(4.714,v,z+.213),(4.819,v,z+.324),(4.819,v,z+.607)]
            for a,b in zip(p,p[1:]):f.rod(a,b,.043,'grayframe',7)
            f.tube(4.819,v,z+.391,z+.643,.071,'steel',9)

def shoulder(t,w,Z,beam,upper,steps):
    """玻璃梯塔靠向天井的短廊与折返栏杆。"""
    right=steps==1
    col=w-.733 if right else .745
    end=w-.129 if right else .123
    exposed=w-5.471 if right else 5.481
    t.block(col,-1.272,Z-.033,.438,.416,beam-Z-.048,'pale')
    t.block(col,-1.272,Z-.039,.577,.55,.26,'granite')
    t.block(col,-1.272,beam-.743,.542,.606,.482,'slab')
    a,b=sorted([end,exposed])
    t.box(a,-1.561,beam-.487,b,.118,beam,'ivory',cap='concrete')
    handrail(t,[(exposed,-1.48,beam),(end,-1.48,beam),(end,-.073,beam)],1.05,1.35)
    for u in np.linspace(a+.251,b-.23,4):
        t.box(u-.052,-1.456,beam-.564,u+.052,-.021,beam-.461,'stoneGrey')
        t.block(u,-.768,beam-.59,.124,.593,.041,'whiteframe')
    # 外墙立管和雨水弯头，脚部引到专门的格栅内。
    x=col+(-.481 if right else .471)
    t.tube(x,-.187,Z+.173,upper-.371,.076,'pipe',11)
    t.rod((x,-.187,upper-.456),(x,.531,upper-.456),.08,'pipe',9)
    for h in np.arange(Z+.691,upper-.443,1.81):
        t.tube(x,-.187,h,h+.047,.088,'steel',11)
        t.block(x,-.06,h,.053,.259,.044,'metal')
    t.rod((x,-.187,Z+.196),(x,-.339,Z+.043),.072,'pipe',9)
    t.block(x,-.378,Z+.012,.357,.327,.025,'steel')
    for j in range(6):t.block(x+.052*j-.13,-.378,Z+.031,.019,.271,.012,'grayframe')

