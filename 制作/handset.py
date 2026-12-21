"""日晷交谈者左掌的小物。以手掌三角网拟合局部刚性姿态，避免器物跟着指尖弯折。"""
import numpy as np
from math import sin,cos,pi,tau
from cadence import normalise
def geom():
    v=[];f=[];t=[]
    def shape(x,y,z,w,d,h,r,color):
        n=len(v)
        # 机身薄边，四角由半径和切线确定。屏幕面朝局部 -Y。
        p=[]
        for i,(a,b) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            for theta in np.linspace(i*pi/2,(i+1)*pi/2,5):
                p.append((x+a*(w/2-r)+cos(theta)*r,z+b*(h/2-r)+sin(theta)*r))
        m=len(p)
        for i in (-1,1):
            v.extend([(u,y+d/2*i,k)for u,k in p])
        for q in range(m):
            j=n+q;k=n+(q+1)%m
            f.extend([(j+m,k+m,k),(k,j,j+m)])
            t.extend([color,color])
        for q in range(1,m-1):
            j=n+q
            f.extend([(n,j,j+1),(n+m,j+1+m,j+m)])
            t.extend([color,color])
    shape(0,0,0,.073,.009,.151,.009,[32,48,47])
    shape(0,-.0047,0,.068,.001,.144,.007,[13,21,26])
    shape(0,-.0055,0,.065,.0008,.141,.006,[166,204,219])
    shape(0,-.00596,.061,.021,.00038,.006,.002,[14,22,24])
    shape(-.017,.006,.052,.031,.006,.034,.007,[46,57,55])
    for z in [.045,.06]:shape(-.017,.0098,z,.012,.002,.012,.0058,[17,19,19])
    shape(-.0367,.0,.011,.0016,.003,.019,.0006,[112,126,124])
    shape(0.,-.00605,-.008,.060,.00020,.102,.004,[226,234,232])
    shape(.007,-.00628,-.022,.039,.00016,.018,.004,[46,131,197])
    shape(-.006,-.00626,.023,.042,.00017,.016,.004,[175,192,201])
    return np.array(v)*np.array([1.054,1.,1.064]),np.array(f),np.array(t)/255.
def attach(h,frames,faces,c):
    v,f,t=geom()
    p=h.P
    # 掌心位置按原始左手大鱼际、食指根和拇指内侧求得。握持处靠近背壳。
    center=np.array([.041,.2645,.795])
    mask=(p[:,1]>.207)&(p[:,2]>.777)&(p[:,2]<.875)&(p[:,0]>-.027)
    rest=p[mask]
    mean=rest.mean(0)
    s=rest-mean
    out=[];errors=[]
    normal=np.zeros_like(v)
    j=v[f]
    n=normalise(np.cross(j[:,1]-j[:,0],j[:,2]-j[:,0]))
    for i in range(3):np.add.at(normal,f[:,i],n)
    normal=normalise(normal)
    for q in frames:
        hand=q[:len(p),:3][mask].astype(float)
        avg=hand.mean(0)
        U,_,V=np.linalg.svd(s.T@(hand-avg))
        M=U@np.diag([1.,1.,np.linalg.det(U@V)])@V
        xy=(v+center-mean)@M+avg
        out.append(np.column_stack((xy,normal@M)))
        errors.append(np.sqrt(np.mean(np.sum((s@M+avg-hand)**2,axis=1))))
    if max(errors)>.008:raise ValueError(('左掌畸变',max(errors)))
    idx=f+frames.shape[1]
    return np.concatenate([frames,np.asarray(out,np.float32)],axis=1),np.concatenate([faces,idx]),np.concatenate([c,np.repeat(t[:,None,:],4,axis=1)])

