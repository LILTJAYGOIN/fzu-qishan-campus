"""图书馆东广场南北两翼草岸。原地形外露区内补草坪和未齐剪的林缘。
使用既有地面投影限定建模。不得高于路面侵入通道。草茎、割茬、穗、落叶为实体。
"""
from geo import *
from grow import shift
Z=-.132
F=base(435,790,16.08)
def margin(ground):
    # 广场两侧，不延伸到临湖岸脚。只在原有草地覆面。
    mask=union(F.poly(rect(65.,min(18.*side,63.*side),110.,max(18.*side,63.*side))) for side in (-1,1))
    x0,y0,x1,y1=mask.bounds
    cuts=[]
    for k,p in ground:
        if k.startswith(('Land','Mt','Out','S01','Br02','PkVe')):continue
        if len(p)<1:continue
        x,y,z=p.transpose(2,0,1)
        keep=((z.min(1)<.52)&(z.max(1)>Z+.002)&(x.max(1)>x0)&(x.min(1)<x1)&(y.max(1)>y0)&(y.min(1)<y1))
        if np.any(keep):
            v=sh.convex_hull(sh.multipoints(p[keep,:,:2].astype(float)))
            v=v[sh.intersects(mask,v)]
            if len(v):
                cuts.extend(v[sh.area(v)>.008])
    area=mask.difference(union(cuts)).buffer(-.146,quad_segs=3)
    return union(g for g in polygons(area) if g.area>4.31)
def tuft(sc,zone):
    for j in range(8):
        g=sc.new('TuftEast'+str(j),zone,'东广场 · 草坪边梢 '+str(j+1),template=True,style=0,plant='herb')
        rng=random.Random(3711+j)
        u=rng.uniform;ch=rng.choice
        colour=['boxwood','leafgreen','grassdark','natural','grassdark','tea','leafgreen'] if j<5 else ['boxwood','yellowgreen','tea','grassdark','pine2','leafgreen']
        length=[.052,.104,.066,.097,.059,.109,.149,.166][j]
        # 同一根茎的叶鞘先直后斜，向未修剪外缘伏倒。
        for i in range(15 if j<6 else 11):
            a0=u(0.,tau)
            root=shift((.0,.0,-.013),.157*sqrt(rng.random()),a0,.0)
            for m in range(rng.randrange(3,7)):
                a=a0+2.396*m
                h=length*u(.617,1.33)
                w=u(.0032,.0086)
                v=shift(root,.24*h,a,.74*h)
                tip=shift(v,u(.233,.81)*h,a+.219,u(-.212,.469)*h)
                def pt(p,m,t=1.):return shift(p,w*t,m+pi*.5,.0)
                mat='fallen2' if rng.random()<.017 else ch(colour)
                g.quad(pt(root,a),pt(root,a,-1.),pt(v,a,-.751),pt(v,a,.751),mat)
                g.tri(pt(v,a,.751),pt(v,a,-.751),tip,mat)
            if j>5 and i in (3,6,9):
                tip=shift(root,u(.011,.063),a0,u(.163,.307))
                g.rod(root,tip,.00176,'natural',3,.0011)
                head=shift(tip,.009,a0,.043)
                g.rod(tip,head,.0056,ch(['slip','fallen2','mossbark']),4,.0021)
        for _ in range(1 if j<5 else 4):
            s=g.at(u(-.153,.153),u(-.116,.123),u(.0,360.),.016)
            mat=ch(['fallen','slip','mulch','fallen2','wetedge'])
            w=u(.014,.031);d=u(.039,.084)
            for side in (-1,1):s.quad((-d,.0,.0),(-d*.031,side*w,.008),(d,.0,.014),(d*.12,.0,.0),mat)
def saw(x,y):
    return .386*sin(x*1.042+y*.619)+.285*cos(y*2.13-x*.848)+.141*sin(x*4.03+y*5.431)+.188*cos(x*.393-y*.648)
def cover(sc,st):
    from placement import static
    from streets import PL
    from scipy.spatial import Delaunay
    a=margin(static(sc)).difference(st.lakes.buffer(.726)).difference(st.road.buffer(.084)).difference(st.built.buffer(.36))
    sh.prepare(a)
    g=sc.new('PkVe',PL,'图书馆 · 东广场两侧草岸',kind='environment',src='P + bird_02 + hg02',check='图书馆外草坪边界受铺砖、湖岸及道路约束。草皮起伏、草梢、割茬及枯叶为估算。')
    tuft(sc,PL)
    rng=np.random.default_rng(781907)
    pos=random.Random(8243);u=pos.uniform
    from shore import grove,texture
    stones,markers=grove(sc,st,a)
    nt=0;area=0.;roots=0
    for poly in polygons(a):
        if poly.area<3.2:continue
        lo,bt,hi,up=poly.bounds
        per=sh.segmentize(poly,.529).boundary
        xy=rng.uniform([lo,bt],[hi,up],size=(int((hi-lo)*(up-bt)*3.182),2))
        xy=xy[sh.contains_xy(poly,xy[:,0],xy[:,1])]
        if len(xy)<4:continue
        v=np.vstack((xy,sh.get_coordinates(per)))
        v=np.unique(v,axis=0)
        tri=Delaunay(v)
        edge=sh.distance(sh.points(v),per)
        # 高差约 10 cm。草坪靠近路缘和水边收回到场地原有标高。
        z=Z-.003+np.minimum(1.,edge/1.428)*[.058+.033*saw(x,y)+u(-.009,.009)for x,y in v]
        pts=np.column_stack((v,z))
        faces=tri.simplices
        ok=sh.covers(poly,sh.polygons(v[faces]))
        split,number=texture(stones,poly,st,markers,tri,pts,ok)
        roots+=number
        uncut=ok.copy();uncut[list(split)]=False
        for row in faces[uncut]:g.mesh.face(*pts[row],pts[row[2]],'ground')
        area+=poly.area
        loc=rng.uniform([lo,bt],[hi,up],size=(int((up-bt)*(hi-lo)*13),2))
        loc=loc[sh.contains_xy(poly,loc[:,0],loc[:,1])]
        ids=tri.find_simplex(loc)
        for (x,y),idx,d in zip(loc,ids,sh.distance(sh.points(loc),per)):
            if idx<0 or d<.162:continue
            tile=saw(x,y)
            outer=d<1.37+.257*tile
            if pos.random()>(.49+tile*.469 if outer else .138+.321*tile):continue
            U=tri.transform[idx]
            u0,u1=U[:2]@([x,y]-U[2])
            h=np.dot([u0,u1,1.-u0-u1],z[faces[idx]]) if ok[idx] else Z
            tall=outer and tile>.136 and pos.random()<.479
            key=pos.choice([5,6,7]) if tall else pos.randrange(6)
            scale=u(.637,1.394) if d>.441 else u(.544,.786)
            nt+=1;g.instance('TuftEast'+str(key),x,y,max(Z,h),u(.0,360.),(scale,scale,scale*u(.713,1.187)),u(.0,31.))
    sc.info['libraryVerge']={'area_m2':round(area,2),'tufts':nt,'roots':roots,'local_frame':[435,790,16.08]}
if __name__=='__main__':
    with zipfile.ZipFile(OUTPUT/'qishan.zip') as z:
        doc=json.loads(z.read('scene.json'))
        area=margin((o['key'],np.load(io.BytesIO(z.read(o['key']+'_p.npy'))))for o in doc['objects'] if not o['props'].get('template'))
        print(round(area.area,3),[round(x.area,3) for x in polygons(area)])
        print([(x,y,round(area.distance(Point(F.p(x,y))),3))for x,y in [(84.5,-29.7),(81.9,-31.4),(72.5,41.8),(87.7,33.5)]])

