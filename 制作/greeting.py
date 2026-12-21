"""卧龙南桥末端。朝前方左侧轻抬手招呼，视线比抬手先到，下桥后放回。
延续先前的步相和站点。以 13 个步态周期隔开抬手，在 8a 至 8g 可见时段只招呼一次。"""
import numpy as np
from math import pi,cos,sin
CYCLES=13
START=.217
SCALE=.997
ORIGIN=39.21
def progress(h,u):
    # s 是相对桥头动作中心的米数，跨周期时首尾都是普通步行。
    period=h.d*SCALE
    return ((u-START)*period-ORIGIN+.5*CYCLES*period)%(CYCLES*period)-.5*CYCLES*period
def response(P,V,h,s,shift,root,elbow,m,n,w):
    from tailor import smooth,rotation,apply
    X=[1.,0.,0.];Y=[0.,1.,0.];Z=[0.,0.,1.]
    def cue(a,b,c,d):return smooth(a,b,s)*(1.-smooth(c,d,s))
    H=h.scale
    look=cue(-1.29,-.619,.42,.948)
    lift=cue(-.86,-.191,.394,.946)
    reach=cue(-.994,-.159,.472,1.024)
    roll=cue(-.086,.101,.151,.352)-.42*cue(.152,.302,.351,.522)
    neck=h.hip+shift+[0.,0.,.587*H]
    apply(P,V,h.face,rotation(Z,.411*look)@rotation(Y,-.079*look+.137*cue(.144,.291,.344,.603)),neck,neck)
    shoulder=root+shift
    axis=elbow+shift
    x,y,z=h.P.T/H
    wrist=shift+np.array([.046,.219,.91])*H
    palm=m*(1.-smooth(.842,.966,z))
    # 腕部略回旋，肘外展再屈伸。左臂从步行摆动相位连续接入。
    apply(P,V,palm,rotation(Z,1.38*lift)@rotation(X,roll*.221-.041*lift)@rotation(Y,.217*lift),wrist,wrist)
    curl=.124*(.76-.41*w)*(1.-lift)+lift*(1.877+.061*cos(s*8.))
    lean=.211*w*(1.-reach)+(-1.06+.087*sin(8.*s)+.034*w)*reach-.019
    apply(P,V,n,rotation(X,-.228*lift+.277*roll)@rotation(Y,-curl),axis,axis)
    apply(P,V,m,rotation(Z,.372*reach)@rotation(X,.223*reach)@rotation(Y,lean),shoulder,shoulder)
def frames(h,N):
    common=[h.stride(j/N,plaza=True)for j in range(N)]
    for i in range(CYCLES*N):
        s=progress(h,i/N)
        yield h.stride(i%N/N,greeting=s,plaza=True) if abs(s)<1.39 else common[i%N]

