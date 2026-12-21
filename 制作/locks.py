"""化院近景人物。保留授权人体原网格，在发尾附加随头部与步相摆动的细束。
每束按头发外轮廓截面取样，发根附着在原顶点。接近肩部时降低摆幅。
"""
from geo import *
from scipy.ndimage import gaussian_filter1d
from cadence import normalise
def hair(h,frames):
    from tailor import FILES,model,sample,smooth
    _,_,_,uv,tex=model(FILES[3])
    r,g,b=sample(tex,uv).T/255.
    x,y,z=h.P.T
    mask=(r-g>.19)&(r-b>.275)&(b<.404)&(z>1.251)&((abs(y)>.067)|(x<.018)|(z>1.549))
    assert mask.sum()>800
    P=np.concatenate((frames,np.column_stack((h.P,h.N))[None].astype('f4')),axis=0).astype(float)
    xyz=P[:,:,:3];N=P[:,:,3:]
    # 发梢随步子的横向加速度和头部摆动滞后，转头后收回。
    w=tau*np.arange(len(frames))/len(frames)
    centers=xyz[:,z>1.566].mean(axis=1)
    swing=centers[:-1]-np.roll(centers[:-1],3,axis=0)
    val=np.column_stack([-.22*swing[:,0]+.0021*np.cos(5*w+.121),
                         -.39*swing[:,1]+.0076*np.sin(5*w-.717)+.0064*np.sin(2*w+.494),
                         -.28*swing[:,2]+.0039*np.sin(10*w-.687)])
    # 头顶质心和两鬓连线给出转动。用周期延迟曲线计算发梢相对于颈部的惯性。
    side=[xyz[:-1,(z>1.492)&(z<1.591)&(sign*y>.067),:2].mean(1) for sign in (-1.,1.)]
    cross=side[1]-side[0]
    yaw=np.unwrap(np.arctan2(-cross[:,0],cross[:,1]))
    lag=gaussian_filter1d(np.roll(yaw,5)-yaw,1.48,mode='wrap')
    settle=gaussian_filter1d(np.roll(yaw,10)-np.roll(yaw,5),2.13,mode='wrap')
    twist=np.append(np.clip(1.23*lag-.601*settle,-.284,.284),0.)
    val=gaussian_filter1d(val,1.177,axis=0,mode='wrap')
    val=np.vstack((val,[0.,0.,0.]))
    val=np.clip(val*[1.29,1.382,1.104],-.026,.026)
    spring=smooth(.0,.217,1.558-z)*(1.-smooth(.0,.052,1.326-z)*.525)
    spring*=mask
    curve=.67+.304*np.sin(x*67.61+31.7*y+.19)
    # 同一束中连续顶点按距发根的长度逐级增加偏位。
    fall=spring*(.861+.128*np.sin(y*37.7-.3))
    s=twist[:,None]*fall[None,:]
    dx=xyz[:,:,0]-np.r_[centers[:,0]][:,None]
    dy=xyz[:,:,1]-np.r_[centers[:,1]][:,None]
    xyz[:,:,0]-=s*dy
    xyz[:,:,1]+=s*dx
    xyz+=val[:,None,:]*(curve*spring)[None,:,None]
    # 外轮廓发束。沿扫描断面选锚点，胸前留出领口。法线随原姿态转动。
    rng=random.Random(44331);u=rng.uniform
    T=[];C=[];V=[];start=len(x)
    phase=np.append(w,0.)
    for j in range(116):
        theta=(.788+4.708*((j*43)%116)/116)+u(-.037,.038)
        ca=cos(theta);sa=sin(theta)
        radius=(x-.012)*ca+y*sa
        hemi=np.abs((x-.012)*sa-y*ca)
        top=u(1.458,1.594)
        low=u(1.347,1.411)
        cap=mask & (radius>.046)&(hemi<.051)&(z>1.338)
        n=8;guide=[]
        for t in np.linspace(0.,1.,n):
            h0=top*(1.-t)+low*t
            score=radius-2.77*abs(z-h0)-.86*hemi
            q=np.argmax(np.where(cap,score,-1.e4));guide.append(q)
        if len(set(guide))<5:continue
        way=xyz[:,guide].copy()
        way[:,1:-1]=.25*(way[:,2:]+2.*way[:,1:-1]+way[:,:-2])
        axis=N[:,guide]
        outward=normalise(.467*axis+.533*np.array([ca,sa,.0]))
        side=normalise(np.cross(outward,[0.,0.,1.]))
        seed=u(.0,tau);rad=u(.004,.018)
        length=u(.013,.048)
        if j%5==0:rad+=.011
        line=way.copy()
        for i,t in enumerate(np.linspace(0.,1.,n)):
            # 自交的风险集中在衣领，低处的小束自然向轮廓外翻。
            lift=.012*cos(t*4.96+seed)
            dr=sin(t*pi)*lift
            pulse=(.009*np.sin(5*phase+seed)+.004*np.sin(9*phase-.41))*t*t
            pulse[-1]=.0
            # 外翻的小束在收头时继续沿切向运动，抬肩一侧贴近领口。
            swing=twist*(.048+.037*sin(seed))*t*t
            line[:,i]+=outward[:,i]*(rad*sin(.83*pi*t)+.012*t)+side[:,i]*(dr+(pulse+swing)[:,None])
            line[:,i,2]-=t*t*(length-.006*np.sin(5*phase+seed))
        width=u(.0038,.0082) if j%4==0 else u(.0015,.0049)
        for k in range(n):
            curve=max(.08,.96-(k/(n-1))**2)
            for l in range(3):
                a=tau*l/3.
                nrm=cos(a)*outward[:,k]+sin(a)*side[:,k]
                V.append(np.column_stack((line[:,k]+width*curve*nrm,nrm)))
        dye=np.array(rng.choice([[49,38,35],[61,46,39],[39,32,31],[51,39,34],[67,52,40]]))/255.
        for k in range(1,n):
            for sidei in range(3):
                a=start+(k-1)*3+sidei;b=start+(k-1)*3+(sidei+1)%3
                T.extend([(a,a+3,b),(b,a+3,b+3)])
                C.extend([dye*(1.-.226*k/n)]*2)
        start+=n*3
    P=np.concatenate((P,np.transpose(V,(1,0,2))),axis=1).astype('<f4')
    T=np.concatenate([h.tri,np.asarray(T)])
    return P[:-1],P[-1],T,np.repeat(np.asarray(C)[:,None,:],4,axis=1).astype('<f4')

