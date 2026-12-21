"""文源路开场，连续云台与飞行轨迹。
三段是同一次摄影。系留到同一组日照和反射平面。世界单位为米、秒、弧度。
"""
from math import pi,cos,sin,atan2,hypot,radians
from bisect import bisect_right
import numpy as np
class Lift:
    def __init__(self,coords):
        # t,局部X,Y,高度,航向,俯角,视轴长度。横摇在到路口前开始，随后跟住环资南楼。
        knots=[
           [0.,-107.81,-201.72,9.236,16.56,-1.73,183.46],
           [2.9,-84.78,-201.7,11.91,16.56,-3.27,170.43],
           [5.46,-61.06,-201.69,14.724,16.56,-5.42,153.78],
           [6.,-55.67,-201.69,15.356,17.18,-5.87,149.76],
           [7.7,-37.76,-201.693,17.35,33.761,-7.61,128.34],
           [9.6,-16.66,-201.57,19.349,66.11,-9.34,109.14],
           [12.,10.761,-200.84,21.23,105.734,-10.94,66.58],
           [13.73,28.66,-196.851,22.541,130.27,-13.41,61.76],
           [15.21,40.63,-185.723,24.08,143.472,-15.47,61.14],
           [16.5,48.13,-172.81,25.78,151.54,-16.531,65.88]]
        self.times=[k[0]for k in knots]
        self.v=np.array([[*coords(x,y,z),radians(r),radians(p),30.65,D] for _,x,y,z,r,p,D in knots])
        dt=np.diff(self.times)[:,None]
        v=np.diff(self.v,axis=0)/dt
        d=(v[1:]*dt[:-1]+v[:-1]*dt[1:])/(dt[1:]+dt[:-1])
        d=np.where(v[1:]*v[:-1]>0,d,0.)
        self.tangent=np.vstack([v[0],d,v[-1]])
        self.tangent[3,3]=radians(2.5)
        self.tangent[4,3]=radians(15.84)
        self.tangent[5,3]=radians(17.67)
        self.tangent[-1,3]=radians(4.173)
        self.tangent[6,1]=.5*(v[5,1]+v[6,1])
    def __call__(self,t):
        k=max(0,min(len(self.times)-2,bisect_right(self.times,t)-1))
        dt=self.times[k+1]-self.times[k];a=(t-self.times[k])/dt;b=1.-a
        return self.v[k]*(1.+a+a)*b*b+self.v[k+1]*(1.+b+b)*a*a+dt*a*b*(b*self.tangent[k]-a*self.tangent[k+1])
def link(shots,world,basis):
    track=Lift(lambda x,y,z:world(*basis(x,y,z)))
    common=world(*basis(18.,-136.27,11.))
    for part in shots[:3]:
        part.join=track
        part.center=np.array(common)
        part.width=357
        keys=[]
        for t in np.linspace(part.t0,part.t1,7):
            x,y,z,r,p,l,d=track(t)
            def uv(x,y,z):return (x/(100/73.9665)+430,790-y/(100/73.9665),z)
            keys.append((uv(x,y,z),uv(x+d*cos(p)*cos(r),y+d*cos(p)*sin(r),z+d*sin(p)),l))
        part.keys=keys


def waterline(shots,world,basis,spline):
    """卧龙桥到日晷。间隔 1.5 s 的同一条曲率连续的轨迹，逐段共用光照缓存。"""
    selection=[next(s for s in shots if s.id==k) for k in ('8a','8b','8f')]
    start=selection[0].t0
    total=selection[-1].t1-start
    assert round(total*24.)==288
    # 以图书馆中庭为主轴，最后将俯仰压回水平，让外圈年份进入画面。
    nodes=[(44.75,-.391,4.187,196.71,2.29,114.1),
           (38.881,-.213,2.735,196.77,3.13,99.8),
           (32.731,-.158,2.459,196.794,3.937,83.1),
           (26.542,-.365,3.43,196.546,3.549,71.7),
           (20.673,-.865,4.87,196.032,2.798,56.77),
           (15.054,-1.306,5.193,195.132,2.797,43.51),
           (10.422,-1.097,4.143,194.624,2.603,34.61),
           (7.38,-.495,2.65,195.234,2.447,29.77),
           (5.766,-.053,1.953,196.257,1.535,24.61)]
    # 只使用缓慢变化的焦距。俯视时保证题字和两翼同时可见。
    data=[[ *world(*basis(x,y,z)),radians(yaw),radians(pitch),focal,d] for (x,y,z,yaw,pitch,d),focal in zip(nodes,[17.96,17.96,17.96,17.92,17.76,17.42,16.61,15.19,13.992])]
    path=spline(data)
    def move(t):return path((t-start)/total)
    ctr=world(*basis(-32.04,.18,8.91))
    for s in selection:
        s.join=move
        s.width=266
        s.center=np.array(ctr)
        s.keys=[]
        for t in np.linspace(s.t0,s.t1,7):
            x,y,z,yaw,pit,l,d=move(t)
            def locate(x,y,z):return (x/(100/73.9665)+430,790-y/(100/73.9665),z)
            s.keys.append((locate(x,y,z),locate(x+d*cos(pit)*cos(yaw),y+d*cos(pit)*sin(yaw),z+d*sin(pit)),l))

