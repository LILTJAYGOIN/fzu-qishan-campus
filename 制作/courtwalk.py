"""化院入口行走。保留右侧通行线，在五个步态周期内分配不等长步子。
摄像段主要使用第 4、5、1、2 周期。角色鞋底由场地建模和 supportstep 锁定。
"""
from math import sin,cos,tau
import numpy as np
CYCLES=5
SCALE=.978
SEED=.312
def timing(u):
    a=tau*u/CYCLES
    # 起伏为步幅的小部分。匀速重心保持不变，两侧腿的支撑时间随之改变。
    return u+.052*sin(a+.339)-.023*sin(2.*a-.47)+.0087*sin(3.*a+.713)
def generate(h,n):
    from tailor import smooth,rotation,apply
    x,y,z=h.P.T/h.scale
    torso=smooth(.767,1.339,z)
    neck=smooth(1.368,1.552,z)
    f=h.scale
    # 两臂均下垂。以骨架算出的上肢权重为主，袖根沿肩转动。
    arms=np.clip(sum(m for *_,m,v in h.upper),.0,1.)
    arms=np.maximum(arms,smooth(.154,.218,abs(y))*smooth(.674,.819,z)*(1.-smooth(1.237,1.46,z)))
    core=np.maximum(torso,arms)
    shoes=[(z<.052)&(y*side>.011) for side in [-1.,1.]]
    pelvis=smooth(.151,.753,z)*(1.-smooth(.926,1.413,z))*(1.-arms)
    lift_body=np.maximum(arms,smooth(.25,.791,z))
    from scipy.ndimage import gaussian_filter1d
    keyframes=np.array([h.stride(timing(j/n)%1.,roll=True)for j in range(CYCLES*n)])
    contact=[np.percentile(keyframes[:,subset,2],8.,axis=1)for subset in shoes]
    pressure=gaussian_filter1d(np.tanh((contact[0]-contact[1])/.038),n*.054,mode='wrap')
    for j in range(CYCLES*n):
        u=j/n
        a=tau*u/CYCLES
        gait=timing(u)
        q=gait*tau
        # 过门后向身侧稍看，再顺着来路走。只动上肢和头颈，不改变足底步相。
        glance=.5+.5*cos(a-.965)
        glance=glance**5
        soften=(.5+.5*cos(a-.529))**3
        breeze=(.5+.5*cos(a-2.702))**4
        # 看见湿滑提示牌，转头收一次右臂，转身结束后略迟半个身位松手。
        check=(.5+.5*cos(a-1.168))**15
        resume=(.5+.5*cos(a-2.252))**10
        A=keyframes[j].astype(float)
        P=A[:,:3].copy();V=A[:,3:].copy()
        shift=np.median(P[(z>.84)&(z<.935)&(abs(y)<.115)]-h.P[(z>.84)&(z<.935)&(abs(y)<.115)],axis=0)
        # 支撑侧由两只鞋的实际高度决定。位移从踝到髋渐增，肩部留少量反向倾角。
        support=pressure[j]
        trans=.0142*support+.0048*sin(q-.423)
        P[:,1]+=trans*lift_body
        P[:,2]-=pelvis*y*(.049*support)
        P[:,0]+=.009*pelvis*np.sin(q-.116)*(y/.183)
        hip=np.array([.0,trans,.887])*f+shift
        yaw=.085*cos(q-.183)+.031*sin(q-.042)+.183*glance-.087*resume-.015*sin(2.*a+.383)
        bank=.036*sin(q+.439)+.013*cos(2.*q+.226)+.019*support
        lean=.009*cos(2.*q-.309)+.016*sin(a+.417)
        M=rotation([0.,0.,1.],yaw)@rotation([1.,0.,0.],bank)@rotation([.0,1.,.0],lean)
        apply(P,V,core,M,hip,hip)
        face=M@np.array([.042,.0,.54])*f+hip
        apply(P,V,neck,
              rotation([0.,0.,1.],-.63*yaw+.411*glance-.147*sin(a+1.841))@rotation([1.,0.,0.],-.774*bank)@
              rotation([.0,1.,.0],-.713*lean+.054*cos(a+.141)+.021*cos(2.*q-.341)+.061*soften),face,face)
        for side,an,root,elbow,m,v in h.upper:
            mask=arms*smooth(-.036,.132,side*y)
            fore=np.maximum(mask*(1.-smooth(1.027,1.267,z)),v)
            h0=M@(root-h.hip)+hip
            e0=M@(elbow-h.hip)+hip
            reach=.793+.192*cos(a+.69*side)+.149*sin(a*2.-side)
            swing=side*(.208*reach*cos(q-.313)-.033*sin(q-.427))+.012
            # 肘部屈伸沿前摆加深，手回落时略有滞后。走过近处的两步幅度不同。
            bend=-.167-.153*reach*side*cos(q-.611)-.049*glance*(.5+.5*side)
            if side>0:
                bend-=.337*soften
                swing+=.067*soften
                spread=.021*soften-.031*breeze
            else:
                bend-=.239*breeze
                swing-=.071*breeze
                spread=.023*soften+.034*breeze
            tuck=.0
            if side<0:
                bend-=.443*check+.203*resume
                swing=.065*check+swing*(1.-.493*check)-.07*resume
                spread+=.042*check-.054*resume
                tuck=.176*check
            else:
                spread-=.083*glance+.029*resume
                swing+=.069*check-.081*breeze
            apply(P,V,fore,rotation([0.,0.,1.],tuck)@rotation([.0,1.,.0],bend),e0,e0)
            apply(P,V,mask,rotation([1.,.0,.0],-.046*side+.023*cos(q-.322)+spread)@
                    rotation([.0,1.,.0],swing)@rotation([0.,.0,1.],-.043*side*sin(q+.2)),h0,h0)
        yield h.drape(P,V)

