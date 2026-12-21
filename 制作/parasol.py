"""日晷南侧学生。合拢的雨伞由掌心下方的挂环提着。挂环两端和发尾随动作变化。
这件道具只给这一位使用，其他相同身形的人继续使用原先的等候动作。
"""
from geo import *
from cadence import normalise,rotation
from tailor import smooth
from talk import wait,sewing

def mesh():
    V,F,C,bag,ribbon,skin=sewing()
    def lathe(radii,color,fold=False,n=30):
        rings=[]
        a=np.linspace(0.,tau,n,endpoint=False)
        for z,r in radii:
            t=a+.864*z
            spread=.111*np.cos(8.*t)+.041*np.cos(16.*t+.31)+.021*np.sin(3.*t) if fold else 0.
            zz=.0061*np.sin(8.*t+.417)+.0021*np.cos(14.*t+.84) if fold else 0.
            rings.append(np.column_stack((r*np.cos(a)*(1.+spread),r*np.sin(a)*(1.+spread),-z+np.zeros_like(a)+zz)))
        skin(rings[::-1],color)
    # 伞柄、箍环、束带和收口各用一套独立面。色块跟随网格。
    lathe([(.0,.003),(.003,.017),(.023,.021),(.054,.023),(.073,.019),(.074,.001)],[143,103,72])
    lathe([(.002,.017),(.006,.021),(.012,.022),(.014,.018)],[72,69,63])
    lathe([(.071,.021),(.079,.023),(.086,.023),(.087,.014)],[177,178,164])
    lathe([(.08,.012),(.109,.012)],[117,129,131])
    lathe([(.091,.014),(.093,.044),(.103,.051),(.119,.048),(.134,.047),(.163,.04),(.21,.035),(.247,.033),
           (.293,.04),(.329,.042),(.369,.029),(.393,.024),(.413,.012)],[62,92,91],True,64)
    lathe([(.236,.036),(.239,.039),(.258,.039),(.261,.034)],[45,68,73],True,48)
    lathe([(.39,.026),(.408,.025),(.417,.012),(.433,.012),(.44,.003)],[60,61,62])
    for i in range(8):
        a=i*tau/8+.048
        pts=[]
        for u,r in [(.097,.055),(.155,.046),(.223,.041),(.261,.04),(.321,.049),(.392,.028)]:
            c=a-.86*u
            pts.append((r*cos(c),r*sin(c),-u))
        ribbon(pts,.0042,[114,136,129])
    bag((.037,.0,-.252),[.007,.011,.006],.0,[154,158,153])
    # 绳圈最后拼入，顶端在两手交叠处固定，中段能摆动。
    straps=len(V)
    ribbon([(.0,.0,.0),(.012,.01,.046),(.003,.026,.094),(.0,.019,.123),(-.007,-.009,.125),(-.013,-.026,.089),(-.012,-.012,.048),(.0,.0,.0)],.0078,[34,51,52])
    return np.asarray(V),np.asarray(F),np.asarray(C)/255.,straps

def grip(h):
    x,y,z=h.P.T
    return (x>.064)&(abs(y)<.051)&(z>.799)&(z<.87)
def play(h,n=64):
    vertices,idx,clr,end=mesh()
    t=np.arange(n)/n
    phase=t*tau
    base=np.array([wait(h,1,u) for u in t],'<f4')
    x,y,z=h.P.T
    # 转头的力传到发尾略滞后，鞋跟保持静止。裙后摆微风由主体原有的低频形变给出。
    lock=smooth(.241,.316,-x)*smooth(1.098,1.203,z)*(1.-smooth(1.247,1.481,z))
    spin=np.roll(base[:,z>1.524,:2].mean(1),2,0)-base[:,z>1.524,:2].mean(1)
    base[:,:,:2]+=lock[None,:,None]*(.384*spin[:,None,:]+.009*np.sin(3.*phase)[:,None,None]*np.array([.337,.98]))
    held=base[:,grip(h),:3].mean(1)
    position=held+np.array([.009,.0,-.118])
    # 由掌心横移的滞后估算绳圈偏转，不根据画面方向调整。
    lag=np.roll(held,3,axis=0)-held
    position[:,:2]+=lag[:,:2]*.216
    out=[]
    for j,u in enumerate(phase):
        ca=.147+.074*sin(u-.487)+.039*cos(3.*u)
        lean=.137*sin(u-1.127)+.061*sin(3.*u+.621)+lag[j,1]*1.734
        turn=rotation([0.,1.,.0],-ca)@rotation([1.,.0,.0],lean)@rotation([0.,.0,1.], .41*cos(u-.372))
        pts=vertices@turn.T+position[j]
        delta=held[j]-(np.array([.0,.0,.12])@turn.T+position[j])
        pts[end:]+=delta*smooth(.0,.123,vertices[end:,2])[:,None]
        normals=np.zeros_like(pts);tri=pts[idx]
        N=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        for i in range(3):np.add.at(normals,idx[:,i],N)
        out.append(np.column_stack((pts,normalise(normals))))
    return (np.concatenate([base,np.asarray(out,dtype='<f4')],1),np.vstack([h.tri,idx+len(h.P)]),clr[idx[:,[0,1,2,2]]])

