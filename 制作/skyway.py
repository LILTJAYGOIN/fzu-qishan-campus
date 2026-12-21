"""循弧入湖 · 连续摄影轨道。米制坐标。位置、云台朝向、俯仰与镜头视角各自连续二阶导数。
各段共用同一个函数，不切换摄影机，不在分界重置相位。只依赖 NumPy，可在 Blender 回读。
"""
from camera_ref import ROOT,M,FPS,WIDTH,HEIGHT,BEAT,mapUV,world,basis,mainroad,W,J,A,L,E,C,N,pi,atan2,hypot,sqrt,radians,degrees,sin,cos
from camera_ref import CUTS as ARCHIVE
from controls import mark_path
import numpy as np
from bisect import bisect_right

class ContinuousSpline:
    def __init__(self,x,values):
        self.times=x=np.array(x,dtype='d')
        self.v=y=np.array(values,dtype='d')
        h=np.diff(x)
        assert np.all(h>0.)
        n=len(y)
        # 以秒为自变量，用非等时的小段拟合自然三次样条。用一次三对角求解。
        q=np.diff(y,axis=0)/h[:,None]
        f=np.zeros_like(y)
        f[1:-1]=6.*np.diff(q,axis=0)
        diag=np.ones(n)
        diag[1:-1]=2*(h[:-1]+h[1:])
        for i in range(2,n-1):
            r=h[i-1]/diag[i-1];diag[i]-=r*h[i-1];f[i]-=r*f[i-1]
        for i in range(n-2,0,-1):f[i]=(f[i]-h[i]*f[i+1])/diag[i]
        self.c=np.stack([y[:-1],q-h[:,None]*(2*f[:-1]+f[1:])/6.,.5*f[:-1],
                         np.diff(f,axis=0)/(h[:,None]*6.)],axis=1)
    def __call__(self,t):
        i=max(0,min(bisect_right(self.times,t)-1,len(self.c)-1))
        a,b,c,d=self.c[i]
        u=t-self.times[i]
        return ((d*u+c)*u+b)*u+a

class Travel:
    def __init__(self):
        self.marks=[];self.frames=[];self.rows=[];self.names=[]
        mark_path(self)
        self.total=self.frames[-1]
        # 从东门回望完成到离开南馆，用同一个视角。校名石以前和转出馆角以后才缓变。
        times={n:t/FPS for t,n,_,_ in self.marks}
        self.fixed_span=(times['7b'],times['9a'])
        self.spline=ContinuousSpline(np.array(self.frames)/FPS,self.rows)
    def marker(self,k,title=None,watch=None):
        a=ARCHIVE[k]
        self.marks.append((self.frames[-1] if self.frames else 0,k,title or a.title,watch or a.watch))
    def key(self,dt,u,v,h,pan,tilt,focal,focus=100.,label=''):
        t=(self.frames[-1]if self.frames else 0)+round(dt*FPS)
        assert not self.frames or t>self.frames[-1],(label,t)
        yaw=radians(pan)
        if self.rows:yaw+=2*pi*round((self.rows[-1][3]-yaw)/(2*pi))
        self.frames.append(t);self.names.append(label)
        self.rows.append([*world(u,v,h),yaw,radians(tilt),focal,focus])
    def aim(self,dt,u,v,h,x,y,z,lens,label=''):
        d=(x-u)*M;e=(v-y)*M;a=z-h;k=hypot(d,e)
        self.key(dt,u,v,h,degrees(atan2(e,d)),degrees(atan2(a,k)),lens,hypot(k,a),label)
    def sample(self,dt,k,alpha,pan=None,tilt=None,mm=None,H=None,U=None,V=None,d=None):
        # 从已审核机位取点，去掉原来各镜头独立的微动。全线只叠一次连续相位。
        s=ARCHIVE[k];t=s.t0+alpha*s.dur
        p=s.join(t)if hasattr(s,'join')else s.spline(alpha-s.ease*sin(2*pi*alpha)/(2*pi))
        u,v,z=mapUV(*p[:3])
        def pick(j,default):return default if j is None else j
        self.key(dt,pick(U,u),pick(V,v),pick(H,z),pick(pan,degrees(p[3])),pick(tilt,degrees(p[4])),
                 pick(mm,p[5]),pick(d,p[6]),k+' '+str(round(alpha,5)))
    def __call__(self,t):
        x,y,z,yaw,pit,lens,D=self.spline(t)
        start,end=self.fixed_span
        q=min(1.,max(0.,max(start-t,t-end)/3.15))
        lens=21.62+(lens-21.62)*q*q*q*(10.-15.*q+6.*q*q)
        x+=.023*sin(t*1.31)+.011*cos(t*2.33)
        y+=.025*cos(t*1.06+.83)
        z+=.027*sin(t*1.16)
        yaw+=.00026*sin(t*1.42)+.00013*sin(t*3.17+.662)
        pit+=.00024*cos(t*1.74+.21)
        return x,y,z,yaw,pit,lens,D
    def look(self,t):
        x,y,z,yaw,pit,lens,D=self(t)
        return ((x,y,z),(x+D*cos(pit)*cos(yaw),y+D*cos(pit)*sin(yaw),z+D*sin(pit)),lens)

MASTER=Travel()
TOTAL=MASTER.total
class Chapter:
    def __init__(self,mark,end):
        self.start,self.id,self.title,self.watch=mark
        self.end=end;self.length=end-self.start;self.part=int(self.id[0])
        self.t0=self.start/FPS;self.t1=end/FPS;self.dur=self.length/FPS
        assert self.length>0.
        self.ease=.0
        ts=np.linspace(self.t0,self.t1,11)
        self.keys=[(mapUV(*a),mapUV(*b),m)for a,b,m in [self(t)for t in ts]]
        pts=np.array([[self(t)[0],self(t)[1]]for t in ts])
        center=np.mean(pts[:,0,:]*.38+pts[:,1,:]*.62,axis=0)
        self.center=center
        self.center[2]=min(47.,self.center[2])
        self.width=round(max(ARCHIVE[self.id].width,np.linalg.norm(pts[:,:,:2]-center[:2],axis=-1).max()*2.29+55.),1)
    def coords(self,t):return MASTER(t)
    def __call__(self,t):return MASTER.look(t)
    def at(self,f):return self(self.t0+f*self.dur)
    def seconds(self,index):return (self.start+index+.5)/FPS
    def config(self):
        return dict(id=self.id,part=self.part,name=self.title,frame_in=self.start,frame_out_exclusive=self.end,
                    fps=FPS,required=self.watch,keys=self.keys,seconds=self.dur,shadow_width=self.width,
                    ease=0.,camera='main',splice=False)
starts=[u[0]for u in MASTER.marks]
Shots=[Chapter(mark,end)for mark,end in zip(MASTER.marks,starts[1:]+[TOTAL])]
CUTS={s.id:s for s in Shots}
assert set(CUTS)==set(ARCHIVE)
def at_frame(frame):return Shots[max(0,bisect_right(starts,frame)-1)]
if __name__=='__main__':
    print(len(MASTER.rows),'knots',TOTAL,TOTAL/FPS)
    print(' / '.join(f'{s.id} {s.t0:.2f}'for s in Shots))

