"""独立可复算的弧长动画。导入 Blender 与离线渲染器都调用这一个模块。"""
from math import cos,sin,atan2,pi,floor
from bisect import bisect_right
import numpy as np
def station(t,a,b,p):
    # 道口的起步和停步各走一段速度线性渐变的弧长，步频随实际位移。
    if t<a+p:return a+.25*max(0.,t-a+p)**2/p
    if t>b-p:return b-.25*max(0.,b-t+p)**2/p
    return t
class Paths:
    def __init__(self,meta):
        self.q={}
        self.support={}
        for k,(pts,loop) in meta.items():
            raw=np.array(pts,float)
            p=raw[:,:3]
            t=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
            ids=np.r_[True,np.diff(t)>1.e-4]
            self.q[k]=p[ids],t[ids],loop
            if raw.shape[1]==5:self.support[k]=raw[ids,3:].T,t[ids]
    def value(self,k,t):
        pts,s,loop=self.q[k]
        t=t%s[-1] if loop else min(s[-1],max(0.,t))
        i=max(1,min(len(s)-1,bisect_right(s,t)))
        return pts[i-1]+(pts[i]-pts[i-1])*((t-s[i-1])/(s[i]-s[i-1]))
    def sample(self,anim,seconds):
        name,spd,offset,dy=anim[:4]
        pts,s,loop=self.q[name]
        u=offset+spd*seconds
        if name=='院内步行·日晷':
            # 广场先照常走，接近同学略收步，再提速。速度变化也驱动鞋底和步相。
            a=u-15.865
            env=max(.0,1.-(a/5.682)**2)**2
            u+=env*(-.098*sin(1.163*a-.431)+.031*sin(2.319*a+.487))
        if loop:return u,u,0.,dy
        if len(anim)>4:
            lo,hi,pad=anim[4:7]
            pos=station(u,lo,hi,pad)
            return pos,pos,0.,dy
        # 端点处减速，保持横向偏移连续，朝向用三次插值过渡。
        # 走完一个来回累积步相，不回放反向动作。
        m=s[-1]-1.5
        j=floor((u-.75)/m)
        h=u-.75-j*m
        v=min(h,m-h)
        stop=min(m*.2,max(1.19,1.27*spd))
        roll=0.
        if v<stop:
            a=v/stop
            curve=v*a*(2.-a)
            h=curve if h<m*.5 else m-curve
            w=min(1.,a*1.47)
            roll=.5*(1.-w*w*(3.-2.*w))
            if h<m*.5:roll=-roll
        return h+m*j,.75+(m-h if j%2 else h),pi*(j+roll),dy
    def progress(self,anim,seconds):
        return self.sample(anim,seconds)[0]
    def phase(self,anim,seconds,scale,stride,seed):
        return (self.progress(anim,seconds)/(scale*stride)+seed)%1.
    def standby(self,anim,seconds):
        # 走到开口路段的停点，从步相过渡到双脚落地。环路上一直走动。
        if len(anim)<7 or self.q[anim[0]][2]:return 0.
        k,speed,offset,dy,a,b,p=anim
        u=offset+speed*seconds
        w=max(.0,min(1.,(min(u-a,b-u)/p+.964)/1.307))
        return 1.-w*w*(3.-2.*w)
    def pose(self,anim,seconds):
        name=anim[0]
        L,u,turn,dy=self.sample(anim,seconds)
        x,y,z=self.value(name,u)
        v=self.value(name,u+.42)-self.value(name,u-.42)
        a=atan2(v[1],v[0])
        if name in self.support:
            (dx,dy0),s=self.support[name]
            x+=np.interp(u,s,dx);y+=np.interp(u,s,dy0)
        return x-dy*sin(a),y+dy*cos(a),z,a+turn

