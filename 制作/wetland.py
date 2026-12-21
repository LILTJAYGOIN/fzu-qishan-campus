"""林下细节、亲水缓坡与雨后水分图。地面坐标随路线固定，不随相机漂移。"""
from streets import *
from grow import blade,grow,shift
import cv2
from scipy.ndimage import gaussian_filter
VEG='16 植物与水生群落'
def template(sc):
    rng=random.Random(410753);u=rng.uniform
    for variant in range(3):
        g=sc.new('Patch'+str(variant),VEG,('林下蕨类','沿岸麦冬丛','低草地与落叶芽')[variant],template=True,style=14,plant='herbs')
        for i in range(18 if variant==0 else 23):
            a=2.4*i
            base=shift((.0,.0,-.061),u(.0,.87),a,.013)
            height=u(.172,.542) if variant==0 else u(.133,.38) if variant==1 else u(.099,.211)
            for j in range(5 if variant==0 else 7):
                theta=j*2.4+a+u(-.64,.64)
                p=shift(base,height*u(.09,.45),theta,height*u(.57,1.04))
                q=shift(p,height*u(.251,.89),theta+.11,height*u(-.057,.56))
                if variant==0:
                    blade(g,base,height*u(.32,.685),height*u(.65,1.49),theta,u(.27,1.46),u(-.874,1.14),rng.choice([231,233,231,233,234,235]))
                else:
                    off=height*(.079 if variant==1 else .052)
                    m=rng.choice(['limegrass','weed','grassdark','pine2','leafgreen','limegrass'])
                    if m in ('weed','limegrass'):
                        blade(g,base,off*2.96,height*1.31,theta,u(.33,1.33),u(-1.6,1.6),m)
                    else:
                        r=shift(p,off,theta+pi/2,.0)
                        g.quad(base,p,r,shift(base,.023,theta+pi/2,.0),m)
                        g.tri(p,q,r,m)
    g=sc.new('GrassB',VEG,'不规则堤坡草甸',template=True,style=14,plant='groundcover')
    for j in range(82):
        a=u(0,tau)
        x=u(-1.01,.98);y=u(-.66,.66)
        h=u(.108,.416)
        for t in range(3):
            a+=2.413
            blade(g,(x,y,-.081),h*u(.27,.52),h*u(.82,1.39),a,u(.65,1.47),u(-1.64,1.64),rng.choice([234,235,232,232,93]))
    # 落叶不合并为面，按物理尺寸随机折起边缘
    for k in range(3):
        g=sc.new('Shed'+str(k),VEG,'雨后路缘落叶 '+str(k+1),template=True,style=15,plant='litter',nocast=True)
        for j in range(19 if k==1 else 11):
            x=u(-1.37,1.4);y=u(-.26,.22);a=u(0,2*pi);r=u(.038,.113)
            c=(x,y,u(.002,.009));v=shift(c,r,a,u(.004,.02));p=shift(c,r,a+pi,u(.004,.012))
            a1=shift(c,u(.21,.51)*r,a+1.54,.006);a2=shift(c,r*u(.25,.38),a-1.57,.012)
            m=rng.choice(['wetbark','mossbark','fallen','fallen2','slip','mulch','sprout','dusk'])
            g.tri(v,a1,p,m);g.tri(p,a2,v,m)
    for k in range(3):
        g=sc.new('Cushion'+str(k),VEG,'修剪色叶篱 '+str(k+1),template=True,style=14,plant='leaflets')
        for i in range(32):
            p=(u(-.53,.51),u(-.56,.56),u(-.065,.01))
            for j in range(3):
                a=u(.0,tau);h=u(.091,.214)
                m=[93,236,237][k]
                blade(g,p,h*1.11,h,a,u(.13,1.33),u(-1.5,1.51),m)
    for variant in range(2):
        g=sc.new('Scrub'+str(variant),VEG,'团生小叶灌丛 '+str(variant+1),template=True,style=3,plant='shrub')
        for n in range(22):
            a=2.399*n;f=n/22.;d=sin(f*1.61)
            q=shift((.0,.0,.23),d*u(.71,1.16),a,u(.24,.48)+(.94 if variant else .48)*cos(f*1.76))
            g.rod((.0,.0,-.11),q,.022,'bark2',3,.009)
            for i in range(7):
                m=rng.choice([95,81,82,199,199,93]if variant else [200,209,93,212,93,84])
                blade(g,q,u(.33,.67),u(.37,.74),a+i*2.4,u(-.88,1.4),u(-1.47,1.47),m)
def damp(sc,st,plant):
    # R 树冠与根部，G 道路/建筑边缘，B 轮迹，A 近岸湿带
    N=4096;s=N/1536.;cx=N*.5;cy=N*.5-205*s
    def ij(x,y):return (round(cx+x*s),round(cy+y*s))
    def raw():return np.zeros((N,N),'u1')
    def fill(p):
        a=raw()
        for q in polygons(p):
            cv2.fillPoly(a,[np.rint(np.array(t.coords)*s+[cx,cy]).astype('i4') for t in rings(q)],255)
        return a
    near=fill(union([st.built,st.road,st.apron,*st.custom]))
    q=raw()
    for x,y,z,k,name in plant:
        if z>2.5:continue
        c=ij(x,y)
        cv2.circle(q,c,max(1,round(.58*k*s)),255,-1)
    D=cv2.distanceTransform(255-q,cv2.DIST_L2,3)/s
    A=np.uint8(np.clip((.564*np.exp(-D*.438)+.467*np.exp(-D*2.97))*255.,0.,255.))
    def bank(p,d):
        img=cv2.morphologyEx(p,cv2.MORPH_GRADIENT,np.ones((3,3),'u1'))
        dd=cv2.distanceTransform(255-img,cv2.DIST_L2,3)/s
        return np.uint8(255*np.exp(-dd/d))
    B=np.maximum(bank(near,.71),bank(fill(st.carriage),.74))
    C=raw()
    for k,t in graph().items():
        if t.width<4.3 or t.level>=2:continue
        a=t.width*.5;b=t.corridor*.5
        for sig in [-1,1]:
            n=2 if a-b>6.41 else 1
            for c in range(n):
                center=b+(a-b)*(c+.5)/n
                for w in (-.754,.754):
                    ln=t.L.offset_curve((center+w)*sig)
                    for L in lineparts(ln):
                        cv2.polylines(C,[np.int32(np.asarray(L.coords)*s+[cx,cy])],False,202,1,cv2.LINE_AA)
    C=cv2.GaussianBlur(C,(5,5),.76)
    # 新铺的福万广场完整盖过原道路线。以花池、旱喷、排水缝重建接水边界。
    # 保留建筑、植被的局地影响，旧数据不能穿透新地坪。
    import fuwansquare as fw
    z=fw.opening()
    lines=[z,*(Polygon(fw.arc(0.,0.,r,i,j,27)+fw.arc(0.,0.,R,j,i,27))for i,j,r,R in fw.basins)]
    hard=fw.axis.poly(z)
    mask=fill(hard)
    edge=cv2.morphologyEx(mask,cv2.MORPH_GRADIENT,np.ones((3,3),'u1'))
    def add_lip(q):
        for v in polygons(q):
            cv2.polylines(edge,[np.rint(np.array(t.coords)*s+[cx,cy]).astype('i4')for t in rings(v)],True,255,1)
    for q0 in lines[1:]:add_lip(fw.axis.poly(q0))
    for j in [-1.,1.]:
        y=j*4.851-.058
        add_lip(fw.axis.poly(rect(102.21,y-.041,153.96,y+.043)))
    add_lip(st.built.intersection(hard))
    distance=cv2.distanceTransform(255-edge,cv2.DIST_L2,3)/s
    inside=mask!=0
    B[inside]=np.uint8(255*np.exp(-distance[inside]/.489))
    C[inside]=0
    D=bank(fill(st.lakes),2.9)
    tex=np.dstack([A,B,C,D])
    np.savez_compressed(OUTPUT/'湿度分布.npz',tex=tex)
    sc.info['soil']={'N':N,'center':[0.,205.],'width':1536.}
def complete(sc,st,plant,ok):
    rng=random.Random(32802);u=rng.uniform
    template(sc)
    # 固定团簇。草地保留连续开敞面，林下植物沿树冠外缘偏置
    for x,y,z,s,key in plant:
        if z>.05 or key.startswith('forest')or rng.random()<.19:continue
        t=Frame(x,y,u(0,360))
        for q in range(rng.randint(2,7)):
            p=t.p(u(-1.64,1.33)*s,u(.57,3.211)*s)
            if not ok(*p,1.31,.32,True,True):continue
            name=rng.choice(['Patch0','Patch0','Patch1','Patch2','GrassB','Scrub0','Scrub1'])
            sc.instance(name,*p,-.131,u(.0,360.),u(.421,1.379),u(.0,71.))
    # 在护岸的上下两个高度种植，覆盖水面之上整齐的坡脚接缝
    forbidden=union([st.built,st.road,st.parking,*st.custom])
    sh.prepare(forbidden)
    from bank import hard
    sh.prepare(st.lakes)
    for water in [st.lakes]:
        for p in polygons(water):
            p=sh.orient_polygons(p)
            for ring in rings(p):
                for x,y,a in sample(ring,1.07,1.3):
                    f=Frame(x,y,a)
                    factor=sin(x*.15+y*.21)+.42*sin(y*.79-x*.29)
                    if factor<-.66 or forbidden.contains(Point(x,y)) or hard(x,y):continue
                    t=f.p(u(-.14,.14),u(-1.23,-.572))
                    s=u(.453,1.15)
                    if not sh.contains_xy(st.lakes,*t):sc.instance('GrassB',*t,-.181,a+u(-17,17),(s*1.37,s*.712,s*.807),u(.0,1.))
                    if factor>.31:
                        sc.instance(rng.choice(['Patch0','Patch1','Patch1','Scrub0']),*f.p(u(-.7,.82),u(-1.35,-.461)),-.179,u(.0,360),u(.51,1.336),u(.0,1.))
                    if factor>.0:
                        sc.instance('Reeds',*f.p(.0,u(1.46,2.15)),-1.467,u(.0,360),u(.61,1.16),u(.0,1.))
    sh.prepare(st.carriage);sh.prepare(st.walks)
    for k,s in graph().items():
        if s.level==3:continue
        for sig in [-1,1]:
            for x,y,a in sample(s.L,3.81,3.4,1.8):
                f=Frame(x,y,a)
                p=f.p(.0,sig*(s.width*.5-u(.15,.56)))
                if rng.random()<.51 and st.carriage.contains(Point(p)):
                    sc.instance('Shed'+str(rng.randrange(3)),*p,ROAD+.006,a,u(.51,1.23),u(.01,1.))
                if rng.random()<.306:
                    pt=f.p(.41,sig*(s.width*.5+u(.64,2.74)))
                    if st.walks.contains(Point(pt)):sc.instance('Shed0',*pt,WALK+.013,a+u(-9.,12.),u(.49,1.14),u(.0,1.))
    # 两条湖湾交接时只取并集外缘。凹湾或尖角的短法线可能落回另一岸，再核对根部
    sh.prepare(st.lakes)
    for tag in ['GrassB','Patch0','Patch1','Patch2','Scrub0','Scrub1']:
        m=sc.mesh[tag]
        m.inst=[v for v in m.inst if not sh.contains_xy(st.lakes,v[0],v[1])]
    # 乔木最终移栽和局部落点复用之后，在 landscape 调用 damp。
    sc.info['low_plants']={k:len(m.inst) for k,m in sc.mesh.items()if m.meta.get('plant') in ('groundcover','herbs','shrubs','litter','leaflets','shrub')}
    sc.note('林下、缓坡、色叶篱',sum(sc.info['low_plants'].values()))

