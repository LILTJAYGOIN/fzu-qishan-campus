"""图书馆阶梯两侧的活动花盆。linHall01 确证双侧阶梯式陈列。
具体梯段和保留时段未核实，按合影所见作可移除的独立资产。"""
from geo import *
def add(s):
    from grow import shift,grow,blade
    g=s.related('L03Pots','中庭 · 阶梯花盆与修剪榕',kind='detail',src='linHall01')
    rng=random.Random(470843);u=rng.uniform
    # grow 和 blade 内部直接写世界坐标。经过同一个台阶局部框架再提交每个四边形。
    class Twig:
        def __init__(self,t):
            self.mesh=self
            self.face=t.quad
    def square(t,z,h,a,b,m):
        for j in range(4):
            q=t.at(a=90*j)
            q.quad((-a,-a,z),(a,-a,z),(b,-b,z+h),(-b,-b,z+h),m)
    spots=[]
    for side in [-1,1]:
        for y0,y1,z0,z1,n in [(0,5.492,.086,2.439,16),(9.951,14.976,2.439,4.552,15)]:
            r=(y1-y0)/n
            for j in range(1,n,3):
                z=z0+(j+1)*(z1-z0)/n
                y=y0+(j+.47)*r
                x=side*u(3.544,3.781)
                t=g.at(x,y,u(-4.59,5.75),z)
                low=.125;high=u(.167,.179);h=u(.287,.351)
                m=rng.choice(['terra','dusk','dusk','terra','trail'])
                t.block(0,0,.001,.247,.247,.023,'coffee')
                square(t,.018,h-.066,low,high,m)
                square(t,h-.048,.012,high,high+.019,'bronze')
                square(t,h-.036,.036,high+.019,high+.015,m)
                for a in range(0,360,90):t.at(a=a).box(-high-.012,-high-.016,h-.018,high+.016,-high+.009,h+.003,m)
                t.block(.0,.0,h-.06,2*high-.009,2*high-.006,.037,'mulch',cap='soil')
                plant=Twig(t)
                p=(0.,.0,h-.06)
                m1=(u(-.038,.032),u(-.019,.03),h+.152);mid=(u(-.05,.06),u(-.039,.061),h+u(.308,.459))
                grow(plant,[p,m1,mid],[.042,.026,.013],'bark5',6)
                radi=u(.283,.42)
                for k in range(14):
                    theta=2.397*k+.59*side
                    f=(k+.5)/14.
                    o=lerp(m1,mid,u(.3,1))
                    a=shift(mid,radi*f*.67,theta+.18,.172-.182*f)
                    b=shift(mid,radi*f,theta,.257-.248*f*f+u(-.051,.013))
                    grow(plant,[o,a,b],[.0101,.006,.0017],'wetbark',4)
                    for j0 in range(10):
                        q=lerp(a,b,j0/10.)
                        phi=theta+j0*2.391
                        u1=shift(q,.081,phi,u(.037,.115))
                        col=rng.choice(['ficus','laurel','ficus2','leaf5'] if j0>4 else ['manga','leaf3','leaf5','ficus'])
                        blade(plant,q,u(.109,.178),u(.121,.193),phi,u(-.19,.633),u(-1.25,1.25),col)
                        blade(plant,u1,u(.068,.131),u(.071,.149),phi+.136,u(-.47,.424),u(-1.36,1.47),col)
                spots.append((round(x,4),round(y,4),round(z,4)))
    g.scene.info['eastStairPots']=spots

