"""实景近机位的两处院门。材质、铭牌和绿化以 P42_641、机械学院门照为依据。"""
from modules import *
from grow import blade,grow,shift,bent
def indoor_lamp(s,x,y,z):
    s.tube(x,y,z-.057,z+.036,.128,'steel',12)
    # soffit fixture bottom
    s.polygon(circle(x,y,.093,12),z-.058,'light',True)
def bollard(s,x,y,z):
    s.tube(x,y,z,z+.036,.145,'metal',9)
    s.tube(x,y,z+.028,z+.63,.073,'steel',10,.069)
    s.tube(x,y,z+.553,z+.6,.074,'paint',10)
    s.tube(x,y,z+.626,z+.657,.071,'alloy',10,.049)
def flag_sign(s,x,y,z,a):
    t=s.at(x,y,a,z)
    for k in [-1,1]:
        t.beam((-.167,.17*k,.0),(-.167,.0,.668),.032,.027,'traffic')
        t.beam((.167,.17*k,.0),(.167,.0,.668),.032,.027,'traffic')
        p=t.at(0,0,0 if k<0 else 180)
        p.quad((-.18,-.16,.045),(.18,-.16,.045),(.18,-.015,.635),(-.18,-.015,.635),'yellow')
        p.tri((-.114,-.112,.265),(.111,-.112,.265),(0,-.058,.471),'jet')
        p.tri((-.089,-.113,.277),(.091,-.113,.277),(0,-.071,.442),'traffic')
        p.beam((0,-.106,.303),(.0,-.086,.403),.024,.019,'black')
    t.rod((-.201,.0,.666),(.201,.0,.666),.022,'traffic')
def notice(s,x,y,z,w,h,n,m=2):
    t=s.at(x,y,z=z)
    t.block(0,0,0,w,.142,h,'grayframe')
    for a in [-1,1]:t.block(w*.5*a,-.077,0,.048,.069,h,'chrome')
    t.box(-w*.5,-.092,h*.842,w*.5,-.068,h,'navyblue')
    for i in range(n):
        for j in range(m):
            a=(i+.56)*w/n-w*.5;b=(j+.093)*h*.806/m
            t.block(a,-.081,b,w*.834/n,.021,.828*h*.806/m,'linen' if (i+j*4)%5==0 else 'white')
            for v in range(5):
                t.panel(a-w*.36/n,a+w*(.301 if v!=3 else .172)/n,-.096,b+h*(.522-v*.089)/m,b+h*(.538-v*.089)/m,'grayframe' if v else 'red')
def specimen(sc,j):
    key='WPhotinia%d'%j
    if key in sc.mesh:return key
    g=sc.new(key,'16 植物与水生群落','化学院 · 修剪小乔木 '+str(j+1),template=True,style=3,plant='specimen')
    rng=random.Random(26+j);u=rng.uniform
    axis=[(0.,.0,-.087),(.03,.04,.48),(-.084,.041,1.6),(-.12,.01,2.21),(-.061,.043,3.12),(-.26,-.17,4.12)]
    lean=(.159,-.261,.113,-.319,.215,.004)[j]
    axis=[(x+lean*(z/4.1)**2,y-.4*lean*z,z) for x,y,z in axis]
    grow(g,axis,[.193,.132,.112,.088,.064,.027],'bark2',9,.431)
    # 左侧有宽冠低分枝，右侧较疏，两到三条不对称侧干。细枝分布与花篱错开。
    for i in range(2+(j+1)%2):
        a=1.044*j+2.398*i
        p=axis[1] if i else (axis[0][0],axis[0][1],.063)
        joint=shift(p,u(.091,.291),a,u(.573,1.162))
        q=shift(joint,u(.409,.711),a+.082,u(.405,1.086))
        end=shift(q,u(.208,.526),a-.382,u(.584,1.152))
        grow(g,[p,joint,q,end],[.071,.059,.041,.016],'bark4',7,seed=a,flute=.133)
        for k in range(5):
            l=lerp(q,end,u(.07,.994))
            tip=shift(l,u(.402,.818),a+2.393*k,u(.309,.836))
            bent(g,l,tip,.021,.006,rng,'mossbark',5,2)
            for t in range(15):
                V=a+2.399*t
                blade(g,lerp(l,tip,.289+t*.05),u(.198,.31),u(.181,.37),V,u(-.863,.837),u(-1.119,1.101),rng.choice(['ficus','manga','leaf3','kermes','leaf5']))
    for i in range(23):
        f=i/23;angle=2.3998*i+.297*j
        reach=1.118+.116*sin(j*.941)+.237*cos(angle-2.109*j)+.119*sin(3.*angle+j)
        # 沿主干真实分叉，杜绝同一高度并排放射的几组粗枝。
        h=(1.017 if j==3 else 1.23)+2.712*f+.196*sin(i*2.113+j)
        seg=min(4,max(1,int(np.searchsorted([v[2] for v in axis],h))-1))
        weight=min(1.,(h-axis[seg][2])/(axis[seg+1][2]-axis[seg][2]))
        x=lerp(axis[seg],axis[seg+1],weight)
        p=shift(x,reach*u(.63,1.09)*(1-.37*f),angle,u(.63,1.01)+lean*sin(angle*2.))
        bent(g,x,p,.062,.031,rng,'bark3',6,3)
        for k in range(6):
            a=angle+u(-1.28,1.24)
            q=shift(p,(1.-.29*f)*u(.421,1.191)*reach,a,u(.156,.84))
            # P42_641 左侧檵木偏深紫，右侧铜红与青色并存。嫩叶成簇，以梢头为单位变色。
            flush=rng.random()<(.146,.084,.161,.215,.297,.212)[j]+.193*f
            mature=rng.choice(['ficus','russet','manga','manga2','ficus2','leaf5'] if j<3 else ['ficus','russet','leaf3','leaf5','kermes','ficus2','manga2'])
            bent(g,p,q,.029,.012,rng,'bark',4,2)
            for l in range(5):
                r=shift(q,u(.091,.72),a+2.4*l,u(-.29,.667))
                g.rod(q,r,.011,'bark2',4,.004)
                for m in range(4):
                    b=2.4*m+a;red=flush and rng.random()<.772
                    leaf=mature if not red else ('kermes' if j>=3 or rng.random()<.57 else 'russet')
                    per=.618 if sin(i*.87+a*1.27+2.*j)<-.468 else 1.
                    blade(g,r,per*u(.207,.447),per*u(.193,.422),b,u(-.64,1.22),u(-1.39,1.46),leaf)
                    if m in (1,3):
                        twig=shift(r,u(.122,.308),b,u(-.066,.262))
                        g.rod(r,twig,.0038,'wetbark',3,.0013)
                        for t in range(3):
                            blade(g,lerp(r,twig,(t+1)/3),u(.082,.169),u(.077,.157),b+2.39*t,u(-.38,.56),u(-1.32,1.12),leaf if t<2 else rng.choice(['russet','kermes','kermes'] if flush else ['manga2','laurel2','laurel']))
    return key
def cyc(sc):
    if 'MXcyc' in sc.mesh:return
    g=sc.new('MXcyc','16 植物与水生群落','机械学院 · 苏铁形灌木',template=True,style=3,plant='cycad')
    rng=random.Random(960);u=rng.uniform
    g.tube(0,0,-.06,.664,.147,'bark3',9,.214)
    for i in range(8):g.tube(0,0,i*.075,i*.075+.097,.206,'wetbark',8,.166)
    for i in range(28):
        a=i*2.395;f=i/28
        v=u(.91,1.35)*(1-f*.22)
        h=u(1.32,2.46)+.67*f;drop=u(1.65,2.08)-.74*f
        def knot(t):return (v*cos(a)*t,v*sin(a)*t,.646+(h*t-drop*t*t))
        for j in range(6):
            g.rod(knot(j/6),knot((j+1)/6),.016-.002*j,'pine2',4,.015-.002*j)
        for d in [-1,1]:
            for k in range(22):
                t=.22+.036*k
                c=knot(t);p=knot(t+.034)
                v1=shift(c,u(.16,.253)*sin(pi*t)**.53,a+d*1.11,u(-.02,.056))
                g.tri(c,v1,p,rng.choice(['pine','pine2','grassdark','mossbark','leafgreen']))
def bed(s,x,y,z,w,d,h=0.44,red=False):
    from botany import foliage
    rng=random.Random(stable((x,y,z)))
    u=rng.uniform
    s.block(x,y,z,w+.18,d+.17,.227,'step',cap='topsoil')
    s.block(x,y,z+.227,w-.12,d-.14,h-.16,'maroon' if red else 'hedges')
    # 围绕四边和篱面分布的小叶
    for i in range(int(w*d*9.6)):
        dx=u(-w*.5+.03,w*.5-.03);dy=u(-d*.5+.04,d*.5-.04)
        hz=z+h+u(-.014,.067)+.051*sin(dy*3.102+x)
        if i%4==0:
            dx=(1 if dx>.0 else -1)*(w*.5-.063)
            hz=z+u(.175,h+.062)
        elif i%5==0:
            dy=(1 if dy>.0 else -1)*(d*.5-.068);hz=z+u(.186,h+.013)
        foliage(s,(x+dx,y+dy,hz),u(.136,.249),u(0,6.28),rng,(['kermes','kermes','kermes','russet'] if sin(dy*1.17+.318*x+dx)>.0 else ['leaf3','laurel','kermes','kermes']) if red else ['greenbud','laurel2','hedge','butter'],6)
def chemistry(s):
    sc=s.scene
    from loropetalum import terrace,hardware
    # 光面花岗石外缘、分格与盲排水线
    for x in np.arange(-11.7,11.411,2.54):
        s.flat(x,-26.397,x+.189,20,.165,'plaza')
        for y in np.arange(-24.4,5.81,2.61):
            s.flat(x+.189,y,x+2.54,y+.192,.165,'plaza')
            if y< -4.4:
                s.flat(x+.28,y+.264,x+2.45,y+.354,.166,'stoneGrey')
                s.flat(x+.28,y+2.463,x+2.45,y+2.521,.166,'stoneGrey')
                for a in [x+.28,x+2.368]:s.flat(a,y+.323,a+.082,y+2.501,.167,'stoneGrey')
                # 实景小方砖填心，井字边带浅于中间烧结砖。
                for ii in range(6):
                    for jj in range(6):
                        x0=x+.372+ii*.331;y0=y+.366+jj*.348
                        mat=['paver','pavement','paver','paver','stoneGrey','paver','pavement','paver'][stable((round(x0,2),round(y0,2)))%8]
                        s.flat(x0,y0,x0+.321,y0+.338,.168,mat)
                        s.flat(x0+.145,y0+.16,x0+.176,y0+.191,.169,'slate')
    s.flat(-10.36,-4.63,10.4,-4.436,.168,'metal')
    for x in np.arange(-10.29,10.4,.106):s.flat(x,-4.609,x+.057,-4.456,.169,'black')
    for x,d in [(-8.88,-1),(8.87,1)]:
        terrace(s,x,1.572,.153,2.68,13.934,.64,d<0)
        terrace(s,x+d*1.38,-8.754,.151,1.39,6.749,.499,True)
        for i,yy in enumerate([-2.61,1.547,5.631]):
            key=specimen(sc,(1 if d<0 else 0)*3+i)
            scale=([.979,1.071,.891] if d<0 else [1.114,.898,.856])[i]
            yy+=([-.042,.268,-.526] if d<0 else [.647,-.015,.398])[i]
            s.instance(key,x+d*(i*.239),yy,.487,(i*31+17*d),((.851 if d<0 else .941)*scale,(.967 if i==0 else .856)*scale,([1.052,1.038,1.162] if d<0 else [.941,1.028,1.063])[i]*scale),20.7+i+d)
        if 'Bush' in sc.mesh:s.instance('Bush',x-d*.81,-5.36,.426,d*109.,.63,27.64*d)
    # P 40415—40433 两跑之间留约2.46米平台。总高及抬阶高度按入口透视估算。
    for y0,y1,z0,z1,n in [(-3.836,1.646,.143,2.456,12),(4.103,7.665,2.456,3.901,8)]:
        rise=(z1-z0)/n;d=(y1-y0)/n
        s.stairs(0,y0,12.035,n,rise,d,z0,rail=False)
        if y0>0:s.box(-6.011,y0,.122,6.011,y1,z0-.055,'stoneGrey')
        for j in range(n):
            y=y0+d*j;z=z0+rise*(j+1)
            s.box(-6.033,y-.01,z-.021,6.033,y+.065,z+.005,'curb',(0,4))
            for a in [0,.051]:s.flat(-5.99,y+.106+a,5.99,y+.119+a,z+.007,'slate')
            for x in np.arange(-5.524+(j%2)*.828,5.88,1.888):s.flat(x,y+.071,x+.015,y+d-.027,z+.005,'slate')
    s.box(-6.027,1.641,.101,6.027,4.134,2.456,'stoneGrey',cap='step')
    for a in [-1,1]:
        x=6.111*a
        path=[(x,-3.836,.309),(x,1.646,2.633),(x,4.103,2.633),(x,7.686,4.047)]
        s.strip(path,.244,.364,'pale')
        for (x1,y1,z1),(x2,y2,z2) in zip(path,path[1:]):
            s.quad((x1,y1,.136),(x2,y2,.136),(x2,y2,z2),(x1,y1,z1),'stoneGrey')
        s.box(6.223*a,-3.738,.117,7.92*a,7.693,.481,'pale',cap='soil')
        s.block(a*6.612,4.12,.198,.509,6.92,2.236,'plinth')
        s.block(a*7.04,7.94,2.47,.799,1.238,1.426,'slab')
    for x in [-11.36,11.43]:
        s.block(x,7.98,4.,.33,7.03,3.574,'silver')
    hardware(s)
    # 实景入口两侧主立管和弯头
    t=s.at(12.174,0,-90)
    for xx in [-5.511,3.622]:
        t.box(xx-.34,-.523,.19,xx+.34,.09,20.87,'ac',cap='coping')
        for j in range(9):t.box(xx-.397,-.557,.39+j*2.476,xx+.395,-.007,.496+j*2.476,'grayframe')
        t.box(xx-.25,-.107,20.84,xx+.25,2.5,21.331,'pipe')
        t.box(xx-.298,-.414,20.389,xx+.298,.346,21.313,'alloy')
    # 靠窗一侧洗涤塔和立管的局部色差由设备材质提供。
    notice(s,-7.98,17.22,4.92,3.47,1.813,5)
    for x in [-4.892,-4.56]:s.block(x,-4.826,.161,.19,.374,.717,'pavement')
    flag_sign(s,8.021,-11.82,.168,-18)


