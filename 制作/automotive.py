"""停放车辆。CC0 资产和哈希见工程/部件/来源.json。
固定不同车型和上色，车衣、车窗、侧镜、轮胎分开着色。按真实轮位生成接触阴影。
"""
from glb import *
CARS=('family-sedan','hatchback','suv','family-sedan','hatchback','estate-car','family-minivan')
BIKES=('motor-scooter','motor-scooter','motor-scooter','delivery-scooter','city-bicycle','step-through-shopping-bicycle','motor-scooter','city-bicycle')
TONE=np.array([[201,45,33],[225,220,209],[38,45,51],[202,139,32],[213,170,41],[85,157,178],[68,94,116],[64,133,194]],np.float32)
@lru_cache(None)
def items(k):
    model=Model(k)
    parts=list(model.parts())
    wheels=[(model.trans[i,:3,3]@SWAP.T)for nm,i in model.lookup.items()if nm in ['wheel_F','wheel_R','wheel_FL','wheel_RL','wheel_FR','wheel_RR']]
    return parts,wheels
def finish(g,f,p,n,rgb=None):
    # 不索引的三角面用重复末点表示，法线、附色同序
    mesh=g.mesh
    i=[0,1,2,2];a=np.asarray(p[:,i],np.float32);n=n[:,i]
    out=np.full((len(a),4,6),255,np.uint8)
    out[:,:,:3]=np.clip(np.rint(n*127.5+127.5),0,255)
    if rgb is not None:out[:,:,3:]=np.clip(np.rint(rgb[:,i]),0,255)
    m=np.asarray(f,np.uint16)if not isinstance(f,str) else np.full(len(a),mat(f),np.uint16)
    mesh.arr.append((a,m))
    return out
def finalize(g,attrs):
    g.mesh.bake()
    a=np.concatenate(attrs,axis=0)
    v,m=g.mesh.asarray()
    if len(v)>len(a):
        p=v[len(a):];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        n/=np.maximum(1.e-9,np.linalg.norm(n,axis=1,keepdims=True))
        out=np.full((len(n),4,6),255,np.uint8)
        out[:,:,:3]=np.clip(np.rint(n[:,None,:]*127.5+127.5),0,255)
        a=np.concatenate([a,out])
    g.mesh.attributes=a
def plate(g,x,h,d,i):
    s=g.at(x,0,d*90.,h)
    s.block(0,.0,0,.456,.044,.157,'ink')
    s.block(0,-.029,.008,.443,.019,.14,'deepblue' if i not in [2,4] else 'mint')
    # 不使用真实车号。远拍只读得出浅色笔划。
    for j in range(7):
        x=(j-3)*.056
        for k in range(3):
            z=.036+k*.026
            s.panel(x-.012,x+.013,-.042,z,z+.012,'white')
        s.panel(x-.014,x-.006,-.042,.039,.086,'white')
def remap_texture(k,i,t):
    ta=t.astype(np.float32)
    r,g,b=ta.T
    if k=='city-bicycle':sel=(g>1.31*r)&(g>1.05*b)&(g>36);l=g.T/84
    elif k=='step-through-shopping-bicycle':sel=(b>1.17*r)&(b>1.034*g)&(b>59);l=b.T/143
    else:sel=(r>1.38*g)&(r>1.35*b)&(r>58);l=r.T/167
    col=TONE[i]
    ta=np.where(sel.T[:,:,None],np.clip(l[:,:,None]*col,14,238),ta)
    return ta
def populate(g,k,i,car=False,close=False):
    from parking import coachwork,luggage,cabin,stance
    parts,wh=items(k)
    attr=[]
    bottom=min(p[:,:,2].min()for _,_,p,n,c in parts)
    long=max(p[:,:,0].max()for _,_,p,n,c in parts)
    short=min(p[:,:,0].min()for _,_,p,n,c in parts)
    center=(long+short)/2
    sc=1. if not car else min(1.,4.899/(long-short))
    tf=np.eye(3)
    if k=='step-through-shopping-bicycle':
        tf=rot([0,0,-sqrt(.5),sqrt(.5)])
        center=0;wh=[np.array([0,.568,.315]),np.array([0,-.569,.315])]
    def change(p):return (p@tf.T-[center,0.,bottom])*sc
    steer=[-.121,.205,-.236,.0,.0,.0,.139,.0][i] if close and k=='motor-scooter' else 0.
    Q=rot([0.,0.,sin(steer*.5),cos(steer*.5)])
    neck=np.array([.432,.0,.58])
    def deflect(p):return (p-neck)@Q.T+neck
    g.mesh.meta.update(asset=k,asset_scale=sc,wheels=[change(deflect(p) if steer and p[0]>.0 else p).round(4).tolist()for p in wh])
    s='car'+str(i+1)
    for name,m,p,n,c in parts:
        if not close and 'kickstand'in name:continue
        if steer and name.startswith(('fork','wheel_F')):
            p=deflect(p)
            n=n@Q.T
        if close:
            p,n,c=coachwork(k,i,name,m,p,n,c)
            if not len(p):continue
        if c is not None:
            c=remap_texture(k,i,c)
            m1='surfaceRGB'
        else:
            a=m.split('.')[0].removesuffix('_body')
            m1={'paint':s,'tire':'tread','rubber':'tread','lamp_housing':'metal','lamp_red':'red','light_rear':'garnet','lamp_amber':'orange',
               'lens_red':'red','trim_matte':'jet','trim_gloss':'black','leather':'jet','light_front':'silver','panel_gap':'black','backlight':'windshield','chrome':'chrome',
               'rim_machined':'chrome','rim_paint':'metal','caliper':'iron','mirror_glass':'reflecting','interior':'ink','glass':'windshield','mirror':'reflecting',
               'alloy':'alloy','amber':'orange','disc':'pipe','lamp':'ac','spoke':'grayframe','anod':'jet','reflect':'winter','red':'red','redrefl':'red','screen':'windshield','glass_privacy':'windshield'}.get(a,'steel')
            if car and name.startswith(('interior','steer','seat')):
                m1=('coffee' if i in [1,3] else 'ink')if a in ('leather','seat_fabric','dash_soft')else 'jet'
        attr.append(finish(g,m1,change(p),n@tf.T,c))
    if car:
        cabin(g,i,k,sc)
        for sig,kx in [(1,long),(-1,short)]:
            dx=.007 if k!='family-sedan' or sig>0 else -.052
            plate(g,(kx-center)*sc+sig*dx,.412*sc if sig>0 else .602*sc,sig,i)
    elif close and k=='motor-scooter' and i in (0,2):
        luggage(g,i)
    elif close and k!='motor-scooter':
        g.rod((-.173,.056,.272),(-.227,.212,.014),.019,'metal')
        g.block(-.231,.213,.009,.104,.058,.026,'jet')
    finalize(g,attr)
    if close:stance(g,i,[-.044,-.071,-.097,-.028,-.102,-.056,-.042,-.079][i])
def vehicles(sc,zone):
    for i,k in enumerate(CARS):
        g=sc.new('Car'+str(i),zone,'停放机动车 · '+k+' · '+str(i+1),template=True,bulk='car',style=17)
        populate(g,k,i,True)
    for i,k in enumerate(BIKES):
        g=sc.new('Bike'+str(i),zone,'非机动车 · '+k+' · '+str(i+1),template=True,bulk='bike')
        populate(g,k,i,False,True)
def furniture(sc,zone):
    for k,key,title in [('park-bench','Bench','木条靠背长椅'),('street-gully-grate','Grate','铸铁路侧雨箅子')]:
        g=sc.new(key,zone,title,template=True,bulk='bench' if key=='Bench' else 'grate',asset=k)
        attrs=[]
        for name,m,p,n,c in items(k)[0]:
            rotM=np.array([[0.,1.,0.],[-1.,0.,0.],[0.,0.,1.]])
            attrs.append(finish(g,'surfaceRGB' if c is not None else 'metal',p@rotM.T,n@rotM.T,c))
        finalize(g,attrs)
if __name__=='__main__':
    sc=Scene();vehicles(sc,'t');furniture(sc,'t')
    for k,m in sc.mesh.items():
        v,f=m.asarray()
        print(k,len(v),v[:,:,2].min(),m.attributes.shape)

