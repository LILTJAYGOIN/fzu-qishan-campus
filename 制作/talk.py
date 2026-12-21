"""交谈中的站姿。支撑脚踩稳，另一脚可提起挪步，四肢、颈、躯干分层转动。
局部坐标 +X 向前，+Y 左手方向。动作不改变世界空间的行走路径。
"""
import numpy as np
from math import sin,cos,pi,tau
from cadence import rotation,normalise
from tailor import apply,smooth
def seam(h,p):
    # 只松弛右腋下受力带，不改袖口、手指、肩点和其他衣物。共享边两端按等反力回缩。
    if not hasattr(h,'seam'):
        i,j=h.a,h.b
        v=(h.rest[i]+h.rest[j])*.5
        pick=(v[:,2]>1.024)&(v[:,2]<1.373)&(v[:,1]<-.063)
        ids,ij=np.unique(np.stack([i[pick],j[pick]]),return_inverse=True)
        ij=ij.reshape(2,-1)
        back=np.isin(h.weld,ids)
        tri=np.searchsorted(ids,h.weld[back])
        a,b=ij
        length=np.linalg.norm(h.rest[ids[a]]-h.rest[ids[b]],axis=1)
        margin=1.189*length+.0045
        h.seam=(a,b,back,tri,margin,len(ids))
    a,b,back,tri,limit,n=h.seam
    q=np.empty((n,3));q[tri]=p[back]
    for j in range(22):
        d=q[a]-q[b]
        L=np.linalg.norm(d,axis=1)
        f=L>limit
        if not np.any(f):break
        u=d[f]*((L[f]-limit[f])/L[f])[:,None]
        count=np.zeros(n)
        shift=np.zeros_like(q)
        for i,v in [(a[f],-u),(b[f],u)]:
            np.add.at(shift,i,v)
            np.add.at(count,i,1.)
        q+=.712*shift/np.maximum(1.,count[:,None])
    p[back]=q[tri]
def cuff(h,arm):
    # 交谈时右手从体侧抬到胸前。袖笼附近的短边用邻接的三角面传递形变，两层布不会跨空隙混权。
    if hasattr(h,'right_cuff'):return h.right_cuff
    from scipy.sparse import coo_matrix,diags
    x,y,z=h.rest.T
    a,b=h.a,h.b
    radius=np.maximum(.005,np.linalg.norm(h.rest[a]-h.rest[b],axis=1))
    K=coo_matrix((1./radius**1.56,(a,b)),shape=(len(x),len(x))).tocsr()
    K=K+K.T
    K=diags(1./np.maximum(.001,np.array(K.sum(1)).ravel()))@K
    start=np.zeros_like(x);start[h.weld]=arm
    v=start.copy()
    blend=smooth(1.042,1.152,z)*(1.-smooth(1.302,1.374,z))*smooth(.055,.14,-y)
    weight=blend*(.989+.009*smooth(.151,.173,-y)*(1.-smooth(.194,.26,-y)))
    for j in range(84):v=(1.-weight)*start+weight*(K@v)
    h.right_cuff=v[h.weld];return h.right_cuff
def cue(t,a,b,c,d):
    return smooth(a,b,t)*(1.-smooth(c,d,t))
def footwork(t,b):
    # 入姿和复位各一次。提跟先于脚掌平移，踩实后才向这个支点移重心。
    t=t if b else (t+.25)%1.
    start,end,again,rest=(.545,.668,.047,.164) if b else (.173,.285,.676,.794)
    def passage(a,c):
        f=(t-a)/(c-a)
        if f<=.0 or f>=1.:return .0,.0
        h=sin(pi*f)**2
        return h,h*cos(f*pi)
    m,h=passage(start,end)
    n,w=passage(again,rest)
    up=m+n
    f=smooth(start+.023,end-.021,t)-smooth(again+.021,rest-.022,t)+(1. if b else .0)
    return f,up,h-w
def show(t):
    # 亮出屏幕、转向同学，再收回。跨过循环的零点。
    return cue((t+.49)%1.,.084,.217,.532,.684)
def look(t):
    return cue((t+.282)%1.,.254,.392,.584,.742)
def settle(t,b):
    # 站立换脚时髋关节略降，提回时身体先回到脚间。肩背、书包使用同一个根节点。
    f,up,heel=footwork(t,b)
    r=t if b else (t+.25)%1.
    transfer=cue(r,.633,.778,.846,.976) if b else cue(r,.267,.374,.488,.631)
    lean=(.029-.067*transfer-.027*f if b else -.024+.069*transfer+.016*f)
    h=-.018*up-.012*transfer+.004*sin(t*2.*tau+.914)
    held=show(t) if b else look(t)
    return np.array([lean+.027*held,-.073*transfer+.022*up+(.043 if b else -.019)*held,h-.009*held])
def torso(u,b):
    t=u/tau
    if b:
        explain=cue(t,.218,.417,.62,.852)
        yaw=-.049-.201*explain+.077*sin(2.*u-1.621)
        # 说完后先听，再在对方收手时轻轻向前应答。
        listen=cue(t,.627,.779,.813,.985)
        yaw+=.135*listen
        lean=-.012+.108*explain+.094*listen+.022*sin(3.*u)
        shift=cue(t,.198,.402,.563,.778)
        tilt=.029-.103*shift+.023*cos(2.*u-.26)+.026*listen
        weight=-.047+.138*shift+.026*sin(2.*u+.623)+.022*listen
        yaw-=.114*show(t)
        lean+=.114*show(t)-.072*listen
        tilt+=.079*listen-.113*show(t)
        weight-=.056*listen
    else:
        r=(t+.25)%1.
        shift=cue(r,.207,.413,.46,.676)
        sweep=cue(r,.282,.379,.401,.564)
        answer=cue(r,.164,.281,.319,.464)
        yaw=.059+.389*sweep-.123*answer+.048*sin(u-.533)
        lean=-.013+.139*answer+.073*sweep+.022*sin(2.*u+.42)
        tilt=-.049+.146*shift+.017*cos(u+1.193)-.073*sweep
        weight=.046-.156*shift-.013*sin(2.*u+1.397)
        yaw-=.164*look(t)
        lean+=.141*look(t)
        tilt+=.066*look(t)
        weight+=.031*look(t)
    body=rotation([1.,.0,.0],tilt)@rotation([0.,.0,1.],yaw)@rotation([.0,1.,.0],lean)
    return body,weight
def change(h,variant,t):
    """A 看向同行者轻点头，B 一手说明，手势不同时起落。"""
    X,Y,Z=[1,0,0],[0,1,0],[0,0,1]
    p=h.P.copy()
    n=h.N.copy()
    b=variant==7
    u=t*tau
    # 按鞋底中心转开一只脚，足尖略微外撇。承重腿较直。
    body,slide=torso(u,b)
    H=h.scale
    x,y,z=h.P.T
    upper=h.upper
    if not b:
        side,name,pivot,elbow,arm,lower=upper[0]
        upper=[(side,name,pivot,elbow,cuff(h,arm),lower),upper[1]]
    carry=np.clip(sum(q[4]for q in upper),.0,1.)
    for sign,name,C,K,A,groups in h.legs:
        free=sign*(1 if b else -1)<0.
        yaw=((.227 if free else .086) if b else (.208 if free else .019))*sign
        step=(-.071 if free else .024) if b else (.077 if free else .008)
        toe=sign*((.018 if free else .012) if b else (.017 if free else -.012))
        k=smooth(-.019,.026,sign*y)*(1.-smooth(.297,.871,z/H))
        m=smooth(-.016,.027,sign*y)*(1.-smooth(.158,.796,z/H))
        k*=1.-carry;m*=1.-carry
        apply(p,n,k,rotation(Z,yaw),A,A+np.array([step,toe,0.]))
        if free:
            p[:,0]+=m*smooth(.129,.541,z/H)*((.062 if b else .049)+.022*sin(u+.845)+.161*abs(slide))
        p[:,1]+=m*smooth(.117,.447,z/H)*slide*.198
        if sign<0.:
            moved,up,roll=footwork(t,b)
            # 左脚维持原位。右脚发言时向前、听者向后撤小半步，脚尖略向外。
            ax=A+[step,toe,0.]
            swing=(np.array([-.131,-.052,.0]) if b else np.array([.132,-.043,.0]))*moved
            swing[2]+=.048*up
            R=rotation(Z,-.169*moved+.084*up)@rotation(Y,.269*roll)
            down=(sign*y>0.)*(1.-smooth(.065,.194,z/H))
            apply(p,n,down,R,ax,ax+swing)
            shank=(sign*y>0.)*(1.-smooth(.266,.797,z/H))-down
            p+=shank[:,None]*swing*np.array([1.,1.,.619])
            p[:,0]+=shank*.071*up*smooth(.147,.364,z/H)
            # 换脚后膝部略微弯屈。对膝盖附近的面施加平滑的前移，保留踝部的刚性。
            knee=(1.-carry)*smooth(.041,.087,-y)*smooth(.211,.472,z/H)*(1.-smooth(.523,.793,z/H))
            p[:,0]+=knee*((.021 if b else -.017)*moved+.006*sin(2.*u-.36))
            p[:,1]-=knee*(.017*moved+.013*up)
    # 肘、肩使用不同转轴，右肩放松，B 的左臂略朝内侧。
    # 两个介于 0.4 到 0.8 秒的错峰动作。8b 接 8a 时 B 收回左手，A 转头回应。
    tau_a=(t+.25)%1.
    nod=cue(tau_a,.167,.247,.261,.319)+.47*cue(tau_a,.31,.357,.377,.459)+.32*cue(tau_a,.67,.719,.761,.878)
    tap=cue(t,.203,.417,.56,.783)
    answer=cue(tau_a,.222,.347,.373,.562)
    beat=cue(tau_a,.302,.395,.402,.525)
    offer=cue(tau_a,.208,.312,.318,.397)
    lift=cue(t,.256,.403,.518,.618)+.72*cue(t,.542,.616,.684,.771)
    for side,an,top,elbow,arm,lower in upper:
        # 很小的衣物侧缝靠近身体，用原有网格传递的权重截断。
        if b and side==1:
            share=show(t)
            a=.193+1.038*tap+.366*lift+.075*sin(3.*u+.389)
            c=.052+.291*lift+.118*tap-.041*cos(2.*u-.361)
            d=-.109-.178*tap+.191*sin(2.*u+1.128)
            # 保持腕部相对掌心的刚性。递给同伴时前臂旋后，肘稍向外。
            a=a*(1.-share)+share*(.934+.048*sin(3.*u-.332))
            c=c*(1.-share)+share*(.494+.026*cos(3.*u))
            d=d*(1.-share)-.184*share
            twist=(.176+.511*tap)*(1.-share)+1.856*share
            wrist=np.array([.015,.289,.911])*H
            blade=smooth(.31,.916,arm)*(1.-smooth(.911,1.151,z/H))
            apply(p,n,blade,rotation([-.224,-.193,.958],twist),wrist,wrist)
            # 三角形肌肉内侧会和上衣共用少量点，缝合后再做衣料张力约束。
            fore=smooth(.16,.96,arm)*(1.-smooth(1.068,1.207,z/H))
            axis=np.asarray([-.048,.252,1.134])*H
            swing=rotation(Z,d)@rotation(Y,-a)@rotation(X,-.195+.09*share)
            apply(p,n,fore,swing,axis,axis)
            pivot=np.array([-.043,.201,1.396])*H
            apply(p,n,smooth(.209,.954,arm),rotation(X,.057+.125*share)@rotation(Y,-c),pivot,pivot)
        elif not b and side<0.:
            # 右手先摊向外侧再收至胸前。手腕旋转滞后于肘部，回落时身形先转回。
            fore=(1.-smooth(1.049,1.208,z/H))*smooth(.22,.812,arm)
            wrist=np.array([.04,-.222,.904])*H
            # 侧身指向屏幕的一次短动作。按 tapstudy 的掌指目标在 8b 约第 15 到 27 帧对齐。
            gesture=cue(t,.009,.109,.184,.315)
            q=np.clip((t-.1)/.0914,-.29,1.24)
            def point(a,b):return a*(1.-gesture)+b*gesture
            bend=point(.219*offer-.267*beat,.162-.131*q)
            roll=point(-.441*offer+.238*beat,1.136-.013*q)
            turn=rotation(X,bend)@rotation(Y,.279*gesture)@rotation(Z,roll)
            apply(p,n,fore*(1.-smooth(.833,.986,z/H)),turn,wrist,wrist)
            ad=point(.83*beat-.424*offer,.512+.132*q+.034*q*q)
            curl=point(-.229-1.106*answer-.438*beat+.064*sin(2.*u),-1.334+.473*q-.024*q*q)
            swing=rotation(Z,ad)@rotation(Y,curl)
            apply(p,n,fore,swing,elbow,elbow)
            ab=point(-.169*offer-.053*answer,-.061+.153*q)
            reach=point(.069-.343*answer-.053*beat+.043*sin(u-.469)-.223*look(t),-.832-.363*q+.151*q*q)
            op=rotation(X,ab)@rotation(Y,reach)
            apply(p,n,smooth(.154,.873,arm),op,top,top)
        else:
            angle=(.147+.208*cue(t,.588,.796,.863,.966)) if b else (.219+.286*beat+.174*look(t))
            apply(p,n,lower,rotation(Y,-angle-.091*tap),elbow,elbow)
            apply(p,n,arm,rotation(Y,.071+.037*cos(u+.473))@rotation(X,-.048*side),top,top)
    # 视线相向，转头时上胸先转约三分之一。只让颈部附近发生局部插值。
    peak=smooth(1.431,1.551,z/H)
    turn=(-.221+.247*tap+.163*cos(u+.18)) if b else (.141-.184*beat+.293*offer+.129*sin(2.*u-.571))
    tilt=(.039+.075*sin(2.*u+.237)+.052*lift+.243*cue(t,.68,.75,.774,.86))if b else (-.073+.273*nod-.084*offer+.062*sin(3.*u))
    if b:
        turn=turn*(1.-show(t))+show(t)*(.4865+.058*sin(u+.196))
        tilt=tilt*(1.-show(t))+show(t)*(.609+.041*sin(2.*u+.238))
    else:
        # 头部在伸手前先转向屏幕。收手后视线迟半拍回到对方脸上。
        observe=cue(t,.0,.081,.301,.438)
        turn+=.089*look(t)-.342*observe-.171*cue(t,.026,.085,.103,.153)
        tilt+=.389*look(t)+.117*cue(t,.177,.216,.234,.309)+.173*observe-.067*cue(t,.079,.121,.153,.187)
    neck=np.array([-.01,.0,1.493])*H
    apply(p,n,peak,rotation(X,(.045 if b else -.067)+.022*sin(u))@rotation(Z,turn)@rotation(Y,tilt),neck,neck)
    # 远端手掌随胸廓整体旋转。不能按静态手高把掌心绑到骨盆上。
    apply(p,n,np.maximum(carry,smooth(.683,1.024,z/H)),body,h.hip,h.hip)
    w=np.maximum(carry,smooth(.133,.91,z/H))
    p[:,1]+=slide*w
    p+=np.maximum(carry,smooth(.081,.913,z/H))[:,None]*settle(t,b)
    p[:,2]-=(.016-.136*abs(slide)+.003*sin(u+.391))*w
    p[:,0]+=(-.009+(.023*lift if b else .044*answer-.012*beat)+.006*sin(u-.138))*w
    p[:,2]+=smooth(.843,1.436,z/H)*(.0035*sin(2.*u+.587))
    if not b:
        # 过桥的斜视角下，跨步时臀部过于靠右会把头和胸都带离屏幕。
        # 支撑脚不动，先将重心移进两足之间。前臂随肩后撤，指向手机的手掌留在原来的接触区。
        share=cue(t,.033,.124,.262,.417)
        side=share*(.119+.052*smooth(.122,.26,t))
        right=upper[0][4]
        remain=1.-right*(1.-smooth(.892,1.426,z/H))
        along=np.maximum(smooth(.122,.934,z/H),carry)
        p[:,1]+=side*along*(.693+.307*smooth(.851,1.557,z/H))*remain
        p[:,0]+=.031*share*along*remain
        seam(h,p)
    return h.drape(p,n)
def demo():
    from tailor import Costume
    for i,j in ((2,7),(0,0)):
        h=Costume(i)
        low=h.P[:,2]<.064
        A=np.asarray([change(h,j,t/32) for t in range(32)])[:,:,:3]
        print(j,'双鞋 32 相全程最大位移',np.max(abs(A[:,low]-A[0,low])),'最高最低',A[:,:,2].max(),A[:,:,2].min())
        print('手部动作范围',A[:,h.upper[1][-1]>.721].min(axis=(0,1)), A[:,h.upper[1][-1]>.721].max(axis=(0,1)))
        for t in range(0,32,8):
            V=A[t][h.tri]
            a=np.linalg.norm(V-V[:,[2,0,1]],axis=-1)
            U=h.P[h.tri]
            b=np.linalg.norm(U-U[:,[2,0,1]],axis=-1)
            print('面片边长变化',np.round(np.percentile(a-b,[.02,99.,99.98,100.]),4))
if __name__=='__main__':demo()

def sewing():
    """包体与织带。分别表示弧形面板、双层压边和扣件，单位米。"""
    from scipy.interpolate import CubicSpline
    v=[];fac=[];paint=[]
    def skin(row,color):
        a=np.array(row).reshape(-1,3)
        n,k=len(row),len(row[0])
        ids=np.arange(n*k).reshape((n,k))+len(v)
        lo=ids[:-1];hi=ids[1:]
        f1=np.stack((lo,np.roll(lo,-1,1),np.roll(hi,-1,1)),-1)
        f2=np.stack((lo,np.roll(hi,-1,1),hi),-1)
        v.extend(a)
        fac.extend(np.concatenate([f1,f2]).reshape(-1,3))
        paint.extend([color]*len(a))
    def power(x,k):return np.sign(x)*abs(x)**k
    def bag(o,d,tilt,color):
        # 面料圆角，包口有弧度。近身一面略扁。
        a=np.linspace(0.,tau,32,endpoint=False)[None,:]
        b=np.linspace(-pi*.5,pi*.5,15)[:,None]
        B=power(np.cos(b),.54)
        A=power(np.sin(a),.49)*B
        q=np.stack([power(np.cos(a),.66)*B,A,np.broadcast_to(power(np.sin(b),.541),A.shape)],-1)*d
        q[:,:,0]*=1.+.059*np.sin(a*7.-b*1.3)*np.cos(b)
        q=q@rotation([1.,.0,.0],tilt).T
        skin(q+o,color)
    def ribbon(nodes,width,color,mode=0):
        p=np.asarray(nodes)
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        c=CubicSpline(s,p,bc_type='natural')
        x=np.linspace(0.,s[-1],max(11,int(140*s[-1])))
        u=normalise(c(x,1))
        if mode==0:m=normalise(np.cross([0.,1.,0.],u))
        else:m=normalise(np.cross([1.,.0,.0],u))
        z=normalise(np.cross(u,m))
        a=np.linspace(.0,tau,8,endpoint=False)
        row=c(x)[:,None,:]+width*.5*power(np.cos(a),.3)[None,:,None]*z[:,None,:]+min(.0023,.37*width)*power(np.sin(a),.46)[None,:,None]*m[:,None,:]
        skin(row,color)
    return v,fac,paint,bag,ribbon,skin
def fit_strap(h,points,loop_count,buckle_end):
    """把织带扣在肩部衣服的三角网格上。只在中立姿势求交，同一位置随后按衣面运动。"""
    # 从躯干中部向外投射。每列沿缝线的两边分别贴合，再保留 4 mm 织物厚度。
    p=np.asarray(points[:buckle_end]).reshape(-1,8,3)
    c=np.mean(p,axis=1)
    amount=smooth(1.219,1.318,c[:,2])
    ids=np.flatnonzero(amount>.0)
    rows=p[ids].copy()
    radial=c[ids]-[0.,.0,1.312]
    radial[:,0]+=.033;radial[:,1]=0.
    radial=normalise(radial)
    D=radial[:,None,:]
    origin=rows-(rows*D).sum(2,keepdims=True)*D
    middle=np.array([-.033,0.,1.312])
    origin+=((middle*D).sum(2,keepdims=True)*D)
    # 只访问前胸、锁骨和上背，不吸附头发或举起的手臂。
    tri=h.tri
    V=h.P[tri]
    idx=(V[:,:,2].max(1)>1.14)&(V[:,:,2].min(1)<1.545)&(V[:,:,1].max(1)>-.151)&(V[:,:,1].min(1)<.18)
    tri=tri[idx]
    a,b,d=np.moveaxis(h.P[tri],1,0)
    lo=np.min(h.P[tri][:,:,1],1)
    hi=np.max(h.P[tri][:,:,1],1)
    binds=[]
    for q,u in zip(origin,radial):
        ids0=np.flatnonzero((q[:,1].max()>=lo)&(q[:,1].min()<=hi))
        f=a[ids0];vx=b[ids0]-f;vy=d[ids0]-f
        n=np.cross(vx,vy)
        det=n@u
        det=np.where(abs(det)>.0000000001,det,1.e-8)
        T=((f-q[:,None,:])*n).sum(-1)/det
        along=q[:,None,:]-f+T[:,:,None]*u
        a1=(np.cross(along,vy)@u)/det
        a2=(np.cross(vx,along)@u)/det
        valid=(a1>=-.00001)&(a2>=-.00001)&(a1+a2<=1.00001)&(T>.049)&(T<.264)
        if not valid.any(-1).all():raise ValueError(('肩侧脱离衣物',q[~valid.any(-1)]))
        face=np.argmin(np.where(valid,T,1e3),axis=-1)
        r=np.arange(len(face))
        w1,w2=a1[r,face],a2[r,face]
        binds.append((tri[ids0[face]],np.stack([1.-w1-w2,w1,w2],1)))
    tris=np.stack([b[0]for b in binds])
    weight=np.stack([b[1]for b in binds])
    # 条带横断面。最内一侧离衣面约一毫米，金属扣位于织带外。
    ref=np.sum((rows-c[ids,None,:])*D,axis=-1)
    thick=np.clip(ref,-.0024,.0024)+.00333+np.where(ids[:,None]*8>=loop_count,.0056,.0)
    def follow(P,frame,M):
        cloth=np.sum(frame[tris,:3]*weight[:,:,:,None],2)
        result=cloth+(D@M.T)*thick[:,:,None]
        target=P[:buckle_end].reshape(-1,8,3)
        target[ids]+=amount[ids,None,None]*(result-target[ids])
    return follow

def satchel(h,j,frames):
    """斜挎包，按衣肩及胸背差值跟随身体。只在有清晰背视的交谈者使用。"""
    v,fac,paint,bag,ribbon,skin=sewing()
    strap=[(-.176,.026,1.269),(-.161,.071,1.369),(-.128,.125,1.448),(-.061,.138,1.491),(.018,.132,1.478),(.086,.097,1.434),(.136,.044,1.355),(.159,-.022,1.291),(.132,-.119,1.187),(.085,-.164,1.135),(-.012,-.18,1.082),(-.063,-.153,1.059),(-.122,-.111,1.073)]
    ribbon(strap,.042,[42,47,53])
    strap_end=len(v)
    # 皮带扣、主仓、外仓、拉链、反光条、拉头
    ribbon([(.128,.057,1.382),(.139,.045,1.359),(.151,.027,1.336)],.048,[96,91,84])
    follow=fit_strap(h,v,strap_end,len(v))
    bag([-.164,-.044,1.179],[.061,.146,.091],.54,[43,49,55])
    bag([-.213,-.046,1.163],[.027,.122,.061],.51,[58,63,65])
    ribbon([(-.192,-.195,1.151),(-.221,-.13,1.201),(-.22,-.046,1.245),(-.214,.014,1.274),(-.202,.055,1.307)],.006,[116,111,98],1)
    ribbon([(-.237,-.16,1.137),(-.244,-.106,1.164),(-.245,-.061,1.191),(-.242,.026,1.234)],.006,[27,31,37],1)
    ribbon([(-.245,-.012,1.138),(-.247,-.004,1.143),(-.247,.014,1.153)],.015,[173,171,165],1)
    ribbon([(-.222,.025,1.281),(-.235,.016,1.26),(-.246,.014,1.237)],.008,[156,141,113],1)
    v=np.asarray(v)
    face=np.asarray(fac)
    paint=np.asarray(paint)/255.
    def normals(v):
        f=v[face]
        n=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0])
        # 按原点邻近环表面一致法线处理
        out=np.zeros_like(v)
        for a in range(3):np.add.at(out,face[:,a],n)
        return normalise(out)
    # 变形后的织带也要重算布面法线。
    # 身体和包的变换均有少量横移。用相同肩部矩阵，皮带贴在衬衣外面。
    result=[]
    for k in range(len(frames)):
        t=k/len(frames);u=t*tau
        body,weight=torso(u,True)
        pts=(v-h.hip)@body.T+h.hip
        pts[:,1]+=weight
        pts+=smooth(.081,.913,v[:,2]/h.scale)[:,None]*settle(t,True)
        lift=cue(t,.256,.403,.518,.618)+.72*cue(t,.542,.616,.684,.771)
        pts[:,0]+=-.009+.023*lift+.006*sin(u-.138)
        pts[:,2]+=-(.016-.136*abs(weight)+.003*sin(u+.391))+smooth(.843,1.436,v[:,2]/h.scale)*(.0035*sin(2.*u+.587))
        follow(pts,frames[k],body)
        result.append(np.column_stack((pts,normals(pts))))
    frames=np.concatenate([frames,np.asarray(result,np.float32)],1)
    index=np.concatenate((h.tri,len(h.P)+face))
    from handset import attach
    return attach(h,frames,index,paint[face[:,[0,1,2,2]]])


def wait(h,i,t):
    """视线、停步后的重心变化和手部小动作。原来合拢的双手一起移动。"""
    p=h.P.copy();n=h.N.copy()
    f=h.scale;x,y,z=p.T
    zh=z/f
    u=t*tau
    if i==1:
        # 用真实肩颈中心转向，视线先到，再由肩和胯带动。原网格双手在裙前交叠。
        w=(t+.25)%1.
        glance=cue(w,.198,.329,.404,.604)
        follow=cue(w,.231,.396,.449,.681)
        adjust=cue(w,.503,.621,.689,.827)
        yaw=.095-.469*follow+.112*adjust
        turn=-.137-.807*glance+.279*cue(w,.401,.548,.598,.731)+.043*cos(2.*u-.717)
        tilt=.171-.156*glance-.051*follow+.036*sin(3.*u)
        shift=.047-.101*follow+.024*sin(u-.36)-.061*adjust
        fore=smooth(.012,.066,x)*(1.-smooth(1.002,1.247,zh))*smooth(.769,.873,zh)
        side=smooth(.117,.193,abs(y))*smooth(-.173,-.067,x)*(1.-smooth(1.009,1.31,zh))*smooth(.779,.999,zh)
        both=np.maximum(fore,side)
        elbow=np.array([-.037,.0,1.102])*f
        apply(p,n,both,rotation([.0,1.,.0],-.046-.348*(1.-follow)-.256*adjust),elbow,elbow)
        skirt=smooth(.172,.243,zh)*(1.-smooth(.248,.737,zh))
        p[:,1]+=skirt*(.027*sin(2.*u+.341)+.014*np.sin(19.*x+u))
        p[:,0]+=skirt*(.026*cos(u-.229)-.021*glance+.012*np.cos(22.*y+3.*u+.147))
    else:
        glance=cue((t+.167*i)%1.,.078,.233,.502,.684)
        yaw=.16*sin(i*1.783)+.141*cos(u)
        turn=.174*cos(i*2.217)-.409*glance+.11*cos(2.*u+1.7*i)
        tilt=-.066+.157*sin(1.731*i)+.189*glance+.071*cos(3.*u)
        shift=.043*sin(u+1.43*i)
        if h.i not in [5]:
            for side,an,top,elbow,arm,lower in h.upper:
                angle=.138+.119*sin(u+.483*side)+(.53 if side<0 and i in (2,3,8) else .21)*glance
                apply(p,n,lower,rotation([0,1.,0],-angle),elbow,elbow)
                apply(p,n,arm,rotation([0,1.,0],.16*cos(u+side+.7))@rotation([1,0,0],.082*side),top,top)
    H=np.array([-.149 if i==1 else .0,.0,1.468])*f
    hip=h.hip+np.array([-.129 if i==1 else .0,.0,.0])
    head=smooth(1.367 if i==1 else 1.41,1.566,zh)
    if i==1:head=np.maximum(head,smooth(-.187,-.265,x)*smooth(1.106,1.498,zh)*.649)
    apply(p,n,head,rotation([0,0,1],turn)@rotation([0,1,0],tilt),H,H)
    apply(p,n,smooth(.571,1.16,zh),rotation([0,0,1],yaw)@rotation([1,0,0],-.62*shift)@rotation([0,1,0],.056*sin(u+.89)),hip,hip)
    p[:,1]+=smooth(.119,.907,zh)*shift
    p[:,2]+=smooth(.414,1.416,zh)*(.0054*sin(2.*u+.447)-.005)
    return h.drape(p,n)

def separate(sc):
    from baseplan import JAX
    # 按真实落点选取这两位。保持其他 34 个位置、身高、朝向和活动起始相位。
    for j in ('0','7'):
        actor=sc.mesh['Student'+j]
        other=sc.mesh['StudentStand'+j]
        here=[]
        for p in actor.inst:
            x,y=JAX.local(*p[:2])
            if (x-11.43)**2+(y-3.18)**2<1.45:here.append(p)
            else:other.inst.append(p)
        assert len(here)==1
        actor.inst=here
    all_s=sc.mesh['Student1']
    rain=sc.mesh['StudentRain1']
    pick=[p for p in all_s.inst if np.linalg.norm(np.array(JAX.local(*p[:2]))-[4.681,-13.937])<.021]
    assert len(pick)==1
    rain.inst=pick
    all_s.inst=[p for p in all_s.inst if p is not pick[0]]

