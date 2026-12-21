"""紫金楼门口的九个完整步态周期。路线和下肢沿用同一套标定。
沿路线预测前方切线，先转视线，再转肩，最后是背负物。扶带的手随肩带。
"""
from math import atan2,sin,cos,tau
import numpy as np
from motion import Paths
from concourse import landing
CYCLES=9
ORIGINAL_SEED=.287
SCALE=.989
def frames(h,base):
    from tailor import smooth,rotation,apply
    path=Paths({'N':[landing(),False]})
    def heading(s):
        v=path.value('N',s+.42)-path.value('N',s-.42)
        a=atan2(v[1],v[0])
        return a-tau if a>.0 else a
    x,y,z=h.P.T/h.scale
    # 书与衣襟连在同一网格，书本沿左臂运动。书包的下缘滞后，肩带上端固定。
    straps=smooth(.118,.186,-x)*smooth(.842,.939,z)*(1.-smooth(1.313,1.454,z))
    bottom=straps*(1.-smooth(1.032,1.31,z))
    core=smooth(.824,1.368,z)
    hand=smooth(.729,1.063,z)*smooth(.121,.236,abs(y))*(1.-smooth(1.31,1.521,z))
    trunk=np.maximum(core,hand)
    face=smooth(1.427,1.589,z)
    for j in range(len(base)*CYCLES):
        # 进度为米。步相按原片步长换算，平移及转弯处鞋底修正另由 supportstep 负责。
        u=j/len(base)
        s=(u-ORIGINAL_SEED)*h.d*SCALE
        q=tau*u
        def lead(m):
            # 移动平均抑制弧线首尾与门槛短线段的方向折点。
            return sum(k*(heading(s+m+d)-heading(s+d)) for k,d in ((.375,-.149),(.25,.0),(.375,.149)))
        across=smooth(1.77,3.071,s)*(1.-smooth(5.492,6.927,s))
        yaw=np.clip(.641*lead(.416),-.221,.191)*across
        gaze=np.clip(lead(.914),-.538,.427)*across-yaw
        gaze+=.058*smooth(5.683,6.723,s)*(1.-smooth(7.02,7.823,s))
        bank=np.clip(.141*(heading(s+.49)-heading(s-.49)),-.093,.093)*across
        # 向右拐时身体向右微倾。书包有滞后，离开弧段后略有回弹。
        a0=base[j%len(base)].astype(float)
        p,n=a0[:,:3].copy(),a0[:,3:].copy()
        hip=np.array([0.,0.,.878])*h.scale
        q0=rotation([0.,0.,1.],yaw)@rotation([1.,0.,0.],-bank)
        apply(p,n,trunk,q0,hip,hip)
        c=hip+q0@np.array([.059,.0,.59])*h.scale
        nod=.029*cos(q-.39)+.094*np.exp(-((s-2.857)/.594)**2)-.045*np.exp(-((s-4.653)/.793)**2)
        apply(p,n,face,rotation([0.,0.,1.],gaze)@rotation([0.,1.,0.],nod)@rotation([1.,0.,0.],.634*bank),c,c)
        inertia=.581*lead(-.293)*across
        mount=hip+q0@np.array([-.108,.0,.499])*h.scale
        q1=rotation([0.,0.,1.],inertia-.119*cos(q-.583))@rotation([0.,1.,0.],.034+.041*sin(2.*q-1.053))
        apply(p,n,straps,q1,mount,mount)
        p[:,1]+=bottom*(.012*sin(q-.379)+.278*bank)
        p[:,2]+=bottom*(.009*sin(q*2.-.946))
        # 到门边时将左臂稍收近身，转完再松开，右手仍靠在肩带上。
        left=hand*smooth(.106,.214,y)*smooth(.49,.87,z)
        hold=.068*sin(q-.208)+.127*np.exp(-((s-3.23)/.787)**2)
        root=hip+q0@np.array([.0,.187,.47])*h.scale
        apply(p,n,left,rotation([0.,1.,0.],-hold),root,root)
        yield h.drape(p,n)

