"""化院台阶两侧的小叶篱、树池和扶手。P42_641 照片，只估计外观和高度。
场景坐标为 W11 入口，沿台阶向上为局部 Y。修剪面不采用闭合色块。
"""
from geo import *
from grow import blade,grow,shift
def plants(sc):
    if 'ChemHedge0'in sc.mesh:return
    for i in range(12):
        g=sc.new('ChemHedge'+str(i),'16 植物与水生群落','化院 · 檵木和新梢 '+str(i+1),template=True,style=3,plant='shrub')
        rng=random.Random(62345+i*101);u=rng.uniform
        if i<7:
            below=['kermes','kermes','kermes','leaf3','ficus'] if i in (1,3,4) else ['kermes','leaf3','manga','leaf3','ficus2']
            upper=(['kermes']*5+['russet'])if i!=6 else ['kermes','laurel2','ficus','ficus2']
        else:
            below=['leaf3','camphor','ficus','laurel','ficus']
            upper=['laurel','leaf5','laurel2','manga2','greenbud','ficus2']
        base=(u(-.035,.037),u(-.031,.041),u(.105,.157))
        grow(g,[(0,0,-.059),base],[.018,.011],'bark4',5)
        theta=u(0,tau)
        for j in range(8):
            a=j*2.397+theta
            r=.033+.138*(j/8)**.71
            m=shift(base,r*.624,a+.29,u(.069,.143))
            tip=shift(base,r,a,.376+.031*sin(4.*a)-.041*(j/8)**2)
            grow(g,[base,m,tip],[.007,.005,.0019],rng.choice(['bark5','wetbark','bark3']),3)
            for k in range(6):
                p=lerp(m,tip,k*.194)
                b=2.395*k+a+u(-.154,.163)
                L=u(.128,.196)
                blade(g,p,L*u(.751,1.172),L,b,u(-.92,.54)+.132*k,u(-1.286,1.26),rng.choice(below if k<3 else upper))
            for k in range(4):
                b=a+1.566*k
                L=u(.091,.174)
                blade(g,shift(tip,.033,b,u(-.028,.011)),L*u(.775,1.136),L,b,u(.044,.726),u(-1.272,1.279),rng.choice(upper))
def terrace(s,x,y,z,w,d,h=.44,red=False):
    plants(s.scene)
    rng=random.Random(stable(('檵木形',x,y)))
    u=rng.uniform
    main=w>2.
    left=x<0.
    # 带台沿的硬石树池。土面比上缘低。分块按大致石板长度。
    s.block(x,y,z,w+.157,d+.168,.158,'step',cap='topsoil')
    for sign in (-1,1):
        for a,b,width,depth,n in [(x+sign*(w/2+.035),y,.137,d+.19,round(d/.862)),(x,y+sign*(d*.5+.029),w-.076,.133,round(w/.904))]:
            for j in range(n):
                vertical=width<depth
                dx,dy=(.0,depth/n) if vertical else (width/n,.0)
                m=(j+.5-n*.5)
                rx,ry=a+m*dx,b+m*dy
                ww=width if vertical else dx-.007;dd=dy-.007 if vertical else depth
                s.block(rx,ry,z,ww,dd,u(.208,.213),rng.choice(['curb','curb','pavement']))
    # 外侧较低的绿篱与近梯口的紫叶方篱分段。没有立杆的一边收一段绿叶缓冲。
    rows=round((w-.274)/.232)
    cols=round((d-.336)/.235)
    for j in range(cols):
        t=j/(cols-1)
        for i in range(rows):
            u0=i/(rows-1);dx=(u0-.5)*(w-.298);dy=(t-.5)*(d-.321)
            X=x+dx+u(-.051,.054);Y=y+dy+u(-.061,.062)
            if main and left and hypot(X+8.84,Y+4.566)<.136:continue
            end=min(.0+t,1.-t)
            trim=.5*sin(X*2.918+.334*Y)+.267*cos(4.371*Y)+.228*sin(2.42*X-1.8*Y)
            scar=.49*sin(X*1.616+1.86*Y)+.504*cos(1.94*X-.783*Y)
            # 檵木矮篱和台阶上方树下散生的常绿灌丛留有裸土。
            if main:
                if Y>-2.547 and ((left and u0<.4) or (not left and u0>.688)) and scar>.26:continue
                if Y>-.699 and (scar>.626 or rng.random()<.416):continue
                pigment=(left and (Y<-1.891 or scar<-.167)) or (not left and Y>1.2 and trim<-.016)
                H=(.714 if left else .535) if Y<-2.711 else (.371+.101*scar)
            else:
                pigment=(Y>-7.99 or not left and Y<-6.467)
                H=(.666 if not left else .468) +(.188 if left and pigment else .0)
            if rng.random()<.052 and trim<-.31:continue
            H=max(.194,H+trim*.076+u(-.024,.036)-.048*max(0.,.663-u0)*sin(Y*.417))
            key=rng.choice([0,1,1,3,4,4,5] if scar<.59 else [0,2,4,5,6])if pigment else rng.randrange(7,12)
            scale=u(.818,1.029) if i in (0,rows-1) or j in (0,cols-1)else u(.876,1.095)
            s.instance('ChemHedge'+str(key),X,Y,z+.163,u(0.,360.),(scale,scale*u(.894,1.19),H/.565),u(.0,51.))
    # 修剪过的篱脚从石条内侧露出小枝和点生马蹄金。尖叶不伸进通道。
    edge=random.Random(stable(('化院石沿',x,y)))
    for side in [-1,1]:
        for j in range(round(d*5.218)):
            Y=edge.uniform(y-d/2+.045,y+d/2-.077)
            X=x+side*(w*.5-edge.uniform(.058,.154))
            if edge.random()<.37+.222*cos(2.44*Y+.82*X):continue
            m=s.at(X,Y,edge.uniform(0.,360.),z+.164)
            m.rod((0,0,-.008),(.109,.018,.06),.009,'wetbark',4,.0028)
            for k in range(edge.randrange(5,10)):
                q=k*2.416
                length=edge.uniform(.051,.168)
                blade(m,(.011*k,0,.005*k),length*.59,length,q,edge.uniform(.27,1.271),edge.uniform(-.72,.76),edge.choice(['ficus','ficus2','leaf3','greenbud','fallen']))
    if left and main:
        # 广场照片上树前的浅色细杆。照片辨不出功能，不添加文字标记。
        X,Y=-8.84,-4.566
        s.tube(X,Y,z+.08,z+3.978,.083,'whiteframe',12,.057)
        s.tube(X,Y,z+3.936,z+4.008,.127,'metal')
        s.block(X,Y+.06,z+4.001,.549,.268,.109,'alloy')
        s.block(X,Y-.015,z+3.967,.29,.117,.047,'light')
    # 落叶停在石沿和路边。使用与主体不同的随机序列，不改变乔木的种类。
    for _ in range(22):
        c=rng.choice([-1,1]);y0=u(y-d/2,y+d/2)
        for j in range(rng.randrange(1,6)):
            X=x+c*(w/2+u(.129,.379));Y=y0+rng.gauss(.0,.151)
            if abs(X)>11.268 or abs(X)<7.51 or Y>-4.752 or abs(Y-y)>d/2+.073:continue
            p=s.at(X,Y,u(-180.,180.),.172)
            D=u(.029,.059);W=u(.01,.027)
            m=rng.choice(['bark3','fallen','fallen2','slip','russet','mulch'])
            for i in (-1.,1.):p.quad((-D,.0,.006),(-D*.22,i*W,.013),(D,0,.003),(D*.34,0,.001),m)
def hardware(s):
    # 暗色双跑扶手、斜段与平台连续。立杆按踏步取位，落脚压在台板上面。
    for sign in [-1.,1.]:
        x=sign*5.774
        corners=[]
        for y0,y1,z0,z1,n in [(-3.836,1.646,.143,2.456,12),(4.103,7.665,2.456,3.901,8)]:
            rise=(z1-z0)/n;d=(y1-y0)/n
            def rail(y):return z0+rise*((y-y0)/d+.5)+.932
            corners.extend([(x,y0-d*.5,rail(y0-d*.5)),(x,y1-d*.5,rail(y1-d*.5))])
            for j in list(range(0,n,3))+([n-1] if (n-1)%3 else []):
                y=y0+d*(j+.5)
                z=z0+rise*(j+1)
                s.tube(x,y,z-.023,z+.024,.081,'steel',10)
                s.tube(x,y,z+.021,z+.088,.046,'iron',8)
                s.tube(x,y,z+.051,rail(y)+.009,.023,'iron',8)
                for a in range(4):s.tube(x+.063*cos(a*pi/2.),y+.063*sin(a*pi/2.),z+.016,z+.032,.011,'metal',6)
        nodes=[(x,corners[0][1],.164),*corners,(x,8.098,4.833),(x,8.098,3.869)]
        for a,b in zip(nodes,nodes[1:]):s.rod(a,b,.032,'iron',10)
        for a,b in zip(corners,corners[1:]):
            s.rod((*a[:2],a[2]-.122),(*b[:2],b[2]-.122),.011,'metal',7)
        for _,y,z in corners:s.tube(x,y,z-.031,z+.031,.033,'iron',10)
    # 正立面最下段两侧收边和横向防滑槽。
    for y0,y1,z0,z1,n in [(-3.836,1.646,.143,2.456,12),(4.103,7.665,2.456,3.901,8)]:
        for j in range(n):
            y=y0+(y1-y0)/n*j
            z=z0+(z1-z0)/n*(j+1)
            for i in range(8):
                x=-6.012+1.503*i
                s.box(x,y-.008,z-.109,x+.011,y+.002,z-.023,'slate',(0,))
                if (j*3+i)%9==0:
                    s.box(x+.143,y-.013,z-.032,x+.47,y+.068,z+.007,'stoneGrey',(0,4))

