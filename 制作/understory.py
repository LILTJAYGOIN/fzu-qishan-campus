"""图书馆东南临水林下。按冠幅、裸土、阴湿和坡边分层。局部配植形式取自校园草岸，非植物普查。"""
from geo import *
from grow import shift,blade,grow
def rosette(sc,i):
    g=sc.new('BankFern'+str(i),'16 植物与水生群落','岸缘 · 细长分裂叶 '+str(i+1),
             template=True,style=3,plant='shrub')
    rng=random.Random(19113+i*729);u=rng.uniform
    # 从蓬心向不同方向下弯，每根羽轴两侧交错，卷叶和枯叶只在外缘。
    for j in range(9+i%3):
        angle=j*2.4+u(-.294,.331)
        L=u(.212,.462)+.016*j
        bend=u(-.436,.476)
        young=j<3
        rise=u(.237,.409) if not young else u(.39,.61)
        if young:L*=.721
        tip=rise*(u(.092,.319)if young else u(.731,1.036))
        hue=rng.choice(['boxwood','ficus','greenbud','laurel2'] if young else ['manga','ficus2','laurel','leaf3','camphor'])
        if j>8 and i in [0,3]:hue='fallen2'
        def sample(d):
            z=rise*(1.-(1.-d)**2)-tip*d*d*d
            return shift((.0,.0,-.023),L*d**1.23,angle+bend*d,z)
        grow(g,[sample(d/5.)for d in range(6)],[.0058,.0045,.0035,.0031,.0022,.0012],'sprout',3,angle)
        for side in (-1.,1.):
            for k in range(12):
                x=(k+.21*side)/15.+.191
                lt=.022+.069*sin(pi*x)**1.183
                blade(g,sample(x),lt*.367,lt,angle+bend*x+side*u(.76,1.394),.332-.735*x+u(-.097,.23),side*.293,hue)
    g.mesh.bake()
def creepers(sc,i):
    g=sc.new('BankSprout'+str(i),'16 植物与水生群落','榕下 · 匍匐小叶 '+str(i+1),
             template=True,style=3,plant='shrub')
    rng=random.Random(30672+i*14);u=rng.uniform
    for j in range(9):
        a=j*2.3999+u(-.559,.432)
        L=u(.105,.381)
        mid=shift((0.,0.,-.015),L*.58,a-.217,.026)
        end=shift((0.,0.,.0),L,a,u(.013,.057))
        grow(g,[(0.,0.,-.061),mid,end],[.005,.003,.002],'bark5',3,a)
        for k in range(5):
            p=lerp(mid,end,(k+.41)*.199)
            d=a+k*2.391
            stalk=shift(p,u(.004,.063),d,u(.013,.078))
            g.rod(p,stalk,.0019,'sprout',3,.001)
            c=rng.choice(['ficus2','greenbud','camphor','ficus','sprout','leaf3'])
            for t in range(rng.randrange(1,4)):
                size=u(.04,.088)
                blade(g,stalk,.87*size,size,d+2.101*t,u(-.124,.591),u(-.316,.542),c)
    g.mesh.bake()
def populate(g,poly,tri,ok,height,stones):
    from shoretrees import STEMS
    from anchors import zone
    sc=g.scene
    if not poly.intersects(rect(95.,-34.,122.5,7.1)):return
    if 'BankFern0' not in sc.mesh:
        for i in range(5):rosette(sc,i)
        for i in range(3):creepers(sc,i)
    f=zone()
    rng=random.Random(741421);u=rng.uniform
    count=0
    near=[(x,y,r) for _,x,y,r,*_ in STEMS]
    def eligible(x,y):
        if not sh.contains_xy(poly,x,y)or not sh.contains_xy(f,x,y):return False
        k=tri.find_simplex([x,y])
        if k<0 or not ok[k]:return False
        if any(hypot(x-a,y-b)<r+.113 for a,b,r in near):return False
        if any(hypot(x-a,y-b)<w*.45 for a,b,w,*_ in stones):return False
        return True
    # 围绕裸土的不等长弧。大树冠边缘漏光处，留出成片地被和开口，树前保持通透。
    for i,(tx,ty,radius) in enumerate(near):
        bgr=i in (0,3,7,9)
        for _ in range(3 if bgr else 5+(i==4)*4):
            base=u(0.,tau)
            x0=tx+u(.628,1.591)*cos(base)
            y0=ty+u(.691,1.451)*sin(base)
            shade=cos(base+.415)
            small=bgr and u(.0,1.)<.78
            for j in range(rng.randint(4,11)):
                a=base+.54*rng.gauss(0.,1.)
                x=x0+.474*cos(a)+rng.gauss(.0,.194)
                y=y0+.442*sin(a)+rng.gauss(.0,.312)
                if not eligible(x,y):continue
                if not small and j%4==1 and shade<.521:
                    key='BankFern'+str(rng.randrange(5))
                    size=u(.671,1.364)*(1.317 if i==4 else .92)
                elif j%5==3:
                    key=rng.choice(['Mondo0','Mondo1','Mondo3','TuftEast1','TuftEast3'])
                    size=u(.612,1.229)
                else:
                    key='BankSprout'+str(rng.randrange(3))
                    size=u(.461,1.32)
                g.instance(key,x,y,height(x,y)-.001,u(.0,360.),(size,size*u(.889,1.149),size*u(.769,1.19)),u(.0,127.))
                count+=1
    # 背阴草坪上有错落掉枝、腐叶与割茬。不在全域反复拷贝同一块。
    for j in range(63):
        t=rng.randrange(len(near));cx,cy,r=near[t]
        a=u(0.,tau)
        x=cx+u(1.06,3.333)*cos(a)
        y=cy+u(1.167,3.8)*sin(a)
        if not eligible(x,y):continue
        if j%5==3:
            points=[]
            for n in range(4):
                s=n*u(.108,.153);u1=x+s*cos(a+n*.076);v1=y+s*sin(a+n*.076)
                if not eligible(u1,v1):break
                points.append((u1,v1,height(u1,v1)+.015))
            if len(points)>1:grow(g,points,[.013,.012,.007,.0037][:len(points)],'wetbark',5,a)
        for k in range(rng.randrange(3,16)):
            X=x+rng.gauss(.0,.373);Y=y+rng.gauss(.0,.29)
            if not eligible(X,Y):continue
            p=(X,Y,height(X,Y)+.012)
            c=rng.choice(['fallen','slip','fallen2','mulch','manga2','bark4'])
            theta=a+u(-1.575,.691)
            size=u(.073,.192)
            blade(g,p,size*u(.25,.573),size,theta,u(-.043,.071),u(-.26,.321),c)
    sc.info['lowShoreGreen']=sc.info.get('lowShoreGreen',0)+count

