"""护岸与淹水坡。湖边每段坡面同时生成临水植株锚点，避免横跨等高线的平草片。"""
from streets import *
from grow import shift
from math import exp
def hard(x,y):
    a,b=JAX.local(x,y)
    if 14.21<a<14.55 and -20.94<b<20.24 or -21.3<a<20.22 and (abs(b-20.109)<.23 or abs(b+20.825)<.23):return True
    if 46.16<a<46.56 and abs(b)<17.72 or 46.26<a<281. and (abs(b-17.442)<.23 or abs(b+16.682)<.23):return True
    return False
def tuft(sc):
    rng=random.Random(421627);u=rng.uniform
    zone='16 植物与水生群落'
    for k in range(4):
        g=sc.new('Sedge'+str(k),zone,('细叶薹草','水岸草束','苔草折叶','长叶蒲草')[k],template=True,style=14,plant='herbs')
        n=[33,31,25,41][k]
        for i in range(n):
            a=2.39996*i+u(-.431,.34)
            h=u(.126,.376)*[.81,1.45,1.,2.4][k]
            rad=h*u(.009,.167)
            base=shift((0.,0.,-.04),rad,a,-.031)
            mid=shift(base,h*u(.09,.331),a,h*.667)
            end=shift(mid,h*u(.19,.431),a+u(-.37,.28),h*u(.04,.353))
            al=a+u(.527,2.73);wid=u(.008,.02)*(1.33 if k>1 else .89)
            l=shift(base,-wid*.46,al,.0);r=shift(base,wid*.54,al,.0)
            sl=shift(mid,-wid*.49,al,.0);sr=shift(mid,wid*.438,al,.0)
            m=rng.choice(['pine','pine2','leafgreen','grassdark','lotus','lawn','ground','lawn2'] if k!=2 else ['natural','wetedge','piece','fallen2','sprout','pine2'])
            g.quad(l,r,sr,sl,m);g.tri(sl,sr,end,m)
            if i in [6,12,18] and k==3:
                g.rod(base,end,.006,'pine',3)
                g.rod(end,shift(end,.011,a,.158),.016,'fallen',4,.011)
    for n in range(3):
        g=sc.new('Cobbles'+str(n),zone,'水岸碎石与苔藓 '+str(n+1),template=True,style=14,plant='gravel')
        for j in range(7):
            x=u(-.42,.39);y=u(-.27,.29)
            r=u(.044,.117)*(1.3 if j else 2.3)
            p=(x,y,-r*.666)
            tint=rng.choice(['piece','slate','topsoil','slip','pebble','wetedge','mossbark'])
            v=[shift(p,r*u(.87,1.31),k*1.0472,u(.43,1.1)*r)for k in range(6)]
            top=[lerp(t,shift(p,.031,.4,r*1.92),u(.441,.79))for t in v]
            for k in range(6):
                g.quad(v[k-1],v[k],top[k],top[k-1],tint)
                g.tri((x+.011,y+.013,r*.841),top[k-1],top[k],'wetedge' if k==3 else tint)
                g.tri(v[k],v[k-1],p,tint)
def beach(g,sc,st):
    tuft(sc)
    rng=random.Random(537192);u=rng.uniform
    tot=0
    extra=random.Random(76111);shoregrass=0
    for p in polygons(st.lakes):
        p=sh.orient_polygons(p)
        for ring in rings(p):
            c=list(sh.segmentize(ring,.891).coords)
            def row(k):
                x,y=c[k];a,b=c[k-1]if k else c[-2];xx,yy=c[k+1]
                th=radians(direction((a,b),(xx,yy)))
                w=1.93+.581*sin(x*.244+y*.197)+.425*cos(.167*x-y*.062)+.157*sin(x*2.-y*1.5)+u(-.083,.097)
                D=hard(x,y)
                if D:w=.019
                def off(t,z):
                    return x-sin(th)*w*t,y+cos(th)*w*t,z
                # 岸肩稍起，草坡中段放缓。细土线只在一部分岸段露出
                wet=sin(x*.39+y*.46)+.4*cos(x*1.233-y*.231)
                lip=min(-.866,-1.189+.201*wet+u(-.086,.037))
                return [(x,y,-.129),off(.241,-.252+u(-.054,.061)),off(.639,-.653+u(-.096,.097)),off(.918,lip),off(1.,-1.417),off(1.02,-2.054)],D
            prior,B=row(0);first=prior,B
            for i in range(1,len(c)):
                now,H=row(i) if i+1<len(c) else first
                x,y=c[i]
                if not H and not B:
                    mat=['ground','ground','ground','topsoil'if cos(.297*y-.257*x)>.39 else 'wetedge','piece']
                    # 土色阈值随岸坡起伏在连续表面混合，防止整面三角形跳成另一种土壤。
                    if -68.<JAX.local(x,y)[1]<-22. and -9.<JAX.local(x,y)[0]<15.:mat[3]='ground'
                    for j in range(5):g.quad(prior[j],now[j],now[j+1],prior[j+1],mat[j])
                    wet=sin(.33*x+.17*y)+.7*cos(.891*x-.281*y)+.61*cos(.411*x-.173*y)
                    degree=direction(prior[0][:2],now[0][:2])
                    shoregrass+=near_bank(sc,prior,now,degree,extra)
                    if wet>-.66:
                        for q in range(1+int(max(.1,wet+.72)*1.96)):
                            k=rng.choice([0,1,1,2,2,2,3])
                            a=rng.random()
                            m=lerp(prior[k],now[k],a);n=lerp(prior[k+1],now[k+1],a)
                            cx,cy,z=lerp(m,n,u(.05,.96));r=u(.612,1.353)
                            b=rng.choice([0,1,1,2,3] if k>1 else [0,0,1,1,2])
                            sc.instance('Sedge'+str(b),cx,cy,z-.017,degree+u(-54,54),(r*1.29,r,r*u(.6,1.31)),u(0.,27.))
                            tot+=1
                    if -.996<wet<.535 and rng.random()<.56:
                        A=rng.random()
                        xx,yy,z=lerp(lerp(prior[3],now[3],A),lerp(prior[4],now[4],A),u(.04,.411))
                        r=u(.71,1.41)
                        sc.instance('Cobbles'+str(rng.randrange(3)),xx,yy,z-.022,degree,(r*1.3,r*.71,r*.863),u(.0,3.1))
                elif not(H and B):
                    for j in range(5):g.quad(prior[j],now[j],now[j+1],prior[j+1],'topsoil')
                prior=now;B=H
    sc.info['tufts']=tot+shoregrass
    sc.info['shoreScatter']=shoregrass


def near_bank(sc,prior,now,direction,rng):
    """临水转折处，按已生成坡面三角形的重心坐标布点。
    草束从泥和石缝中长出。分簇长度与岸段的实际长度挂钩，避免分段过密时成排。
    """
    x,y=now[0][:2]
    xx,yy=JAX.local(x,y)
    if not (-68.<xx<19. and (18.77<abs(yy)<96.)):return 0
    length=dist(prior[0],now[0])
    if length<.017:return 0
    r=rng.uniform
    roll=.446+.343*sin(1.387*x+.627*y)+.252*sin(.294*x-.523*y)+.212*cos(2.3*y+.792*x)
    if -6.<xx<2. and -37.<yy<-20.82:roll=max(roll,.417+.213*cos(x+1.41*y))
    n=round((9+max(0,roll)*6.864)*length)
    def triangle(k,a,b):
        # 0 1 2 与 0 2 3 两片，岸面与主要渲染器取相同对角线
        p0,p1,p2,p3=prior[k],now[k],now[k+1],prior[k+1]
        if a>b:return [p0[j]*(1-a)+p1[j]*(a-b)+p2[j]*b for j in range(3)]
        return [p0[j]*(1-b)+p2[j]*a+p3[j]*(b-a) for j in range(3)]
    num=0
    for i in range(n):
        k=rng.choice([0,0,1,1,1,2,2,2,2,3])
        a=(i+r(.064,.943))/n
        b=r(.02,.99)
        cx,cy,z=triangle(k,a,b)
        scale=r(.56,1.19)
        if z<-1.18 or (k==3 and r(.0,1.)<.44):
            name='Cobbles'+str(rng.randrange(3))
            tall=r(.632,.963)
            scale*=.879
        elif roll<-.123 or (r(0.,1.)<.27 and k in (0,1)):
            name=rng.choice(['Sedge0','Sedge2','Sedge2','Sedge0'])
            tall=r(.523,.769)
        else:
            name=rng.choice(['Sedge0','Sedge0','Sedge1'] if k==0 else ['Sedge0','Sedge1','Sedge1','Sedge2','Sedge3' if roll>.483 else 'Sedge2'])
            tall=r(.631,1.14)
        sc.instance(name,cx,cy,z-.019,direction+r(-29,39),(scale*r(.93,1.38),scale*.96,scale*tall),r(0.,31.))
        num+=1
    if -67.8<yy<-22.1 and -9.<xx<15.:
        # 额外的短草、泥边和碎石使用局部独立种子。按离岸线的高度落到两片三角面。
        chance=random.Random(stable(('bankGaps',round(x,3),round(y,3))))
        pick=chance.uniform
        for j in range(round((6.94+2.669*roll)*length)):
            a=pick(.017,.983)
            t=chance.choice([1,1,1,2,2,2,3])
            cx,cy,z=triangle(t,a,pick(.018,.977))
            if z< -1.349:continue
            theta=pick(0,tau)
            if z< -1.06 or chance.random()<.15:
                name='Cobbles'+str(chance.randrange(3))
                scale=pick(.281,.73)
                pos=(scale*1.21,scale*.761,scale)
                sc.instance(name,cx,cy,z-.013,direction+pick(-71.,59.),pos,pick(.03,56.4))
                num+=1
                continue
            for m in range(chance.randrange(2,5)):
                xx0,yy0,zz0=triangle(t,min(.994,max(.003,a+pick(-.177,.119))),pick(.033,.961))
                if zz0< -1.174:continue
                name=chance.choice(['Sedge0','Sedge0','Sedge1','Sedge2','Sedge3' if t>1 else 'Sedge1'])
                scl=pick(.58,1.21)
                sc.instance(name,xx0,yy0,zz0-.017,degrees(theta)+pick(0.,68.),(scl*1.286,scl*1.227,scl*pick(.594,1.249)),pick(0.,96.))
                num+=1
    return num
