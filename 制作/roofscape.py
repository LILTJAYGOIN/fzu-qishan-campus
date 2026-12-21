"""晋江楼屋顶。JA01 背面设备带和 HG04 空调组、塔下草带。"""
from modules import *
from building_detail import duct,roofplant
def plantline(p,x,y,n=5,d=2.1,s=.84):
    a=p.at(x,y)
    w=(n-1)*d+1.47*s;u=-.736*s;v=w+u
    a.box(u-.369,-1.414,.0,v+.374,1.337,.127,'coping',cap='concrete')
    for i in range(n):roofplant(a,i*d,0,.128,s,3,180)
    for k in range(3):
        yy=.793+k*.157
        a.rod((u,yy,.369),(v+.21,yy,.369),.048,'alloy' if k!=1 else 'metal',7)
        for j in range(n):
            x=j*d+.298-.116*k
            duct(a,[(x,.544,.619),(x,.676,.618),(x,yy,.415)],.034,'pipe' if k!=1 else 'slate')
        duct(a,[(v+.21,yy,.369),(v+.362,yy,.262),(v+.362,yy,.072)],.046,'topframe')
    for t in np.linspace(u+.18,v-.122,n):a.block(t,.938,.112,.17,.617,.224,'concrete')
def terraceplant(b):
    u=b.at(z=21.174)
    # 光照、绿地、检修路之间留出一圈排水明沟和砂砾
    u.box(-10.205,20.11,-.069,19.623,30.39,.134,'paver',cap='rooflight')
    u.box(-10.194,30.381,-.044,19.622,31.24,.031,'roofdark')
    u.box(19.627,20.243,-.047,34.471,22.082,.036,'pavement',cap='tile')
    for x in [-9.639,18.71]:
        u.box(x,20.302,.088,x+.116,30.404,.246,'coping')
    for y in [20.374,30.236]:
        u.box(-9.612,y,.127,19.232,y+.054,.213,'silver')
    for k in [0,1,2]:plantline(u.at(z=.132),-7.388,21.896+k*3.353,12,2.219,.914)
    plantline(u,26.331,21.557,5,1.798,.887)
    plantline(u,27.438,-17.897,4,1.727,.974)
    # 桥屋设备带沿地面的管槽接回塔楼
    for j in range(3):
        y=-16.575+j*.161
        u.box(23.036,y,.064,34.265,y+.099,.188,'topframe' if j==2 else 'silver')
        u.box(22.945,y,.0,23.282,y+.155,.56,'metal')
    for x in [32.88,33.126]:
        u.rod((x,22.799,.239),(41.392,22.799+(x-32.88),.239),.084,'pipe',9)
        u.rod((41.392,22.799+(x-32.88),.239),(41.392,21.229,.237),.084,'pipe',9)
    # 内庭连墙侧的收头、检修路和北花园小风帽
    u.box(23.969,16.528,-.691,42.822,19.844,-.03,'new',cap='concrete')
    for i in range(3):u.block(27.72+i*5.43,18.93,-9.969,.42,.661,9.28,'new')
    u.box(23.981,15.935,-.677,42.822,16.743,.138,'new')
    for x in [18.923,20.393,21.751]:
        u.box(x,20.193,.003,x+1.113,22.082,.566,'silvergrey')
        u.box(x-.057,20.142,.544,x+1.176,22.19,.651,'coping')
    u.flat(-12.04,21.208,-10.265,34.637,.043,'tile')
    # 东侧草面主路拐向北段天井
    u.flat(55.819,14.935,58.867,16.467,.046,'tile')
    u.flat(55.862,16.381,57.361,20.864,.041,'tile')
    u.flat(44.493,19.419,57.271,20.902,.053,'tile')
    u.flat(42.173,20.835,43.69,28.522,.031,'tile')
    u.box(36.389,23.43,.001,44.873,28.952,.126,'curb',cap='paver')
    for i in range(3):
        roofplant(u,38.113+i*2.167,26.281,.125,.752,3)
    # 泛水、线性排水和格栅，避开草地横向通行
    rng=random.Random(4211)
    for x0,y0,x1,y1,h in [(-38.66,19.51,45.91,36.45,21.104),(45.9,-21.44,64.87,36.45,21.104),(-12.61,-58.47,41.8,-40.35,20.994),(16.17,-73.04,69.56,-58.66,11.006)]:
        for j,(p,w) in enumerate(sides(b.at((x0+x1)*.5,(y0+y1)*.5,z=h),x1-x0,y1-y0)):
            p.box(.23,.293,-.151,w-.221,.387,.017,'stoneGrey')
            p.flat(.391,.414,w-.334,.476,.008,'metal')
            for x in np.arange(1.53,w-.694,7.191):
                p.box(x-.133,.457,-.031,x+.134,.761,.021,'iron',cap='jet')
                for dp in np.arange(-.116,.121,.05):p.flat(x+dp,.467,x+dp+.021,.745,.032,'alloy')
            if j in (1,3):continue
            for x in np.linspace(.42,w-.57,max(2,int(w/1.331))):
                p.flat(x,.381,x+.009,1.454,.012,'iron')
    # 小天井、南前场的指引和柱顶钢带
    for s in [b.at(-4.91,-53),b.at(-6.,-41.)]:
        for j,(p,w) in enumerate(sides(s,4.744,5.111)):
            if s.x!=b.p(-4.91,-53.)[0]:continue
            for x in np.arange(1.11,w-.17,1.141):p.panel(x,x+.02,-.003,.478,10.426,'dark')
            for z in np.arange(.951,10.31,1.215):p.panel(.002,w-.02,-.002,z,z+.019,'dark')
    # 迎客铺地。两色花岗岩窄条，穿过室外跨
    for x in [-16.339,-11.233,-6.031,-1.267,3.43,8.577,13.446]:
        if -8.87<x<-2.:continue
        for y in [-70.66,-61.163,-47.381]:
            b.flat(x,y,x+.341,y+5.771,.133,'paver')
    for x in np.arange(-17.,16.92,2.63):
        b.flat(x,-73.639,x+.024,-55.651,.13,'slate')
    b.flat(-19.422,-72.543,16.691,-72.274,.134,'iron')
    for x in np.arange(-19.385,16.531,.086):b.flat(x,-72.525,x+.038,-72.286,.142,'metal')


def sedum(sc):
    """在真实草面上生成叶丛。遮挡区由 J02 本身的网格投影决定，检修路与风机槽留空。
    JA01、HG04 显示连续草甸和局部裸斑，高度和植物品种为近似。
    """
    b=base(690,598,16.38)
    p,m=sc.mesh['J02'].asarray()
    angle=np.array([[b.c,-b.s],[b.s,b.c]])
    xy=(p[:,:,:2]-[b.x,b.y])@angle
    z=p[:,:,2]
    high=z.max(1);low=z.min(1)
    ids=np.flatnonzero((m==mat('lawn'))&(low>19.98)&(high-low<.003))
    rng=random.Random(15628);u=rng.uniform;ch=rng.choice
    maps=[]
    for i in ids:
        h=float(z[i][0])
        cover=Polygon(xy[i]).buffer(-.151)
        x0,y0,x1,y1=cover.bounds
        hit=np.flatnonzero((high>h+.002)&(low<h+1.9)&(xy[:,:,0].min(1)<x1+.3)&(xy[:,:,0].max(1)>x0-.3)&
                           (xy[:,:,1].min(1)<y1+.3)&(xy[:,:,1].max(1)>y0-.3))
        # 竖向管线、栏杆的底点也有直径。
        trim=sh.union_all(sh.convex_hull(sh.polygons(xy[hit]))).buffer(.173,quad_segs=2)
        clean=cover.difference(trim).buffer(-.023).simplify(.013)
        sh.prepare(clean)
        count=0
        for _ in range(round(cover.area*.982)):
            x,y=u(x0,x1),u(y0,y1)
            if not sh.contains_xy(clean,x,y):continue
            s=sin(x*.327+y*.518)+cos(y*.73-x*.121)+sin(x*1.11)
            if s<u(-2.74,1.96):continue
            for j in range(rng.randint(1,4)):
                v=x+u(-.597,.633);w=y+u(-.471,.536)
                if not sh.contains_xy(clean,v,w):continue
                a=ch(['Patch2','Patch2','GrassB','Mondo0','Mondo2'])
                r=u(.374,.776)
                sc.instance(a,*b.p(v,w,h+.003),u(0,360),(r,.84*r,u(.143,.523)),u(0,1))
                count+=1
        maps.append(dict(level=round(h,3),area=round(clean.area,2),herbs=count))
    sc.info['jinjiangMeadow']=maps

