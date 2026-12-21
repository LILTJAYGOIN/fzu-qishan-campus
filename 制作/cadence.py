"""校园人物。由已校验的 CC0 骨架计算每个关节，再在动画相位间作时间插值。
固定脚底、踏板和手把等外部接触。+X 行进，+Y 左，+Z 上。
"""
from glb import *
from scipy.spatial.transform import Rotation
P0=OUTPUT/'步态.npz'
N=32
def length(a):return np.linalg.norm(a,axis=-1,keepdims=True)
def normalise(v):return v/np.maximum(1.e-10,length(v))
def rotation(axis,theta):
    return Rotation.from_rotvec(normalise(np.asarray(axis,dtype=float))*theta).as_matrix()
def shortest(v,w):
    v=normalise(v);w=normalise(w)
    a=np.cross(v,w)
    return rotation(a,atan2(float(length(a)[0]),float(v@w)))
class Skeleton:
    def __init__(self,name):
        self.name=name
        self.g=m=Model(name)
        self.index=m.lookup
        self.names=[n['name'] for n in m.nodes]
        doc=m.doc
        self.paths={}
        for anim in doc['animations']:
            entries=[]
            for c in anim['channels']:
                i=c['target']['node'];k=c['target']['path'];s=anim['samplers'][c['sampler']]
                t=m.read(s['input'])[:,0]
                q=m.read(s['output'])
                entries.append((i,k,t,q,s.get('interpolation','LINEAR')=='STEP'))
            self.paths[anim['name']]=(min(z[2][0] for z in entries),max(z[2][-1] for z in entries),entries)
        s=doc['skins'][0]
        self.ibm=m.read(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.joints=s['joints']
        f=doc['meshes'][0]['primitives'][0]
        a=f['attributes']
        self.tri=m.read(f['indices']).reshape(-1,3).astype(int)
        self.p=m.read(a['POSITION']).astype(np.float32)
        self.n=m.read(a['NORMAL']).astype(np.float32)
        self.ids=m.read(a['JOINTS_0']).astype(int)
        self.w=m.read(a['WEIGHTS_0']).astype(np.float32)
        self.rgb=m.tex(a,doc['materials'][0],self.tri)
        self.rest=np.einsum('ab,kbc->kac',SWAP,m.trans[:,:3,:])
        self.scale=1. if name=='casual-walker' else .942
    def sample(self,key,u):
        start,end,anim=self.paths[key]
        updates=defaultdict(dict);x=start+(end-start)*float(u)
        for i,k,t,v,step in anim:
            j=int(np.searchsorted(t,x))
            if j>=len(t) or j==0 or step:val=v[min(len(t)-1,max(0,j-1))]
            else:
                val=v[j-1]
                q=v[j]
                if k=='rotation' and val@q<0:q=-q
                val=val+(q-val)*min(1.,max(.0,(x-t[j-1])/(t[j]-t[j-1])))
            updates[i][k]=val
        return np.einsum('ab,kbc->kac',SWAP,self.g.pose(updates)[:,:3,:])
    def skin(self,T):
        trans=(T[self.joints]@self.ibm).astype(np.float32)
        R=np.einsum('jk,jkab->jab',self.w,trans[self.ids])
        p=np.einsum('ijk,ik->ij',R[:,:,:3],self.p)+R[:,:,3]
        n=np.einsum('ijk,ik->ij',R[:,:,:3],self.n)
        return p,normalise(n)
    def pos(self,T,k):return T[self.index[k],:,3]
    def branch(self,k):
        out=[self.index[k]]
        for i in out:out.extend(self.g.nodes[i].get('children',[]))
        return out
    def twist(self,T,k,Q):
        ids=self.branch(k)
        center=T[ids[0],:,3].copy()
        T[ids,:,:3]=Q@T[ids,:,:3]
        T[ids,:,3]=(T[ids,:,3]-center)@Q.T+center
    def point(self,T,a,b,q):
        p=self.pos(T,a)
        self.twist(T,a,shortest(self.pos(T,b)-p,q-p))
    def chain(self,T,names,goal,pole):
        a,b,c=names
        start=self.pos(T,a)
        l1=np.linalg.norm(self.pos(T,b)-start)
        l2=np.linalg.norm(self.pos(T,c)-self.pos(T,b))
        d=goal-start
        lim=l1+l2-.0001
        L=min(lim,np.linalg.norm(d))
        axis=normalise(d)
        v=(l1*l1+L*L-l2*l2)/(2*L)
        r=sqrt(max(.0,l1*l1-v*v))
        q=start+axis*v+r*normalise(np.array(pole)-axis*(axis@pole))
        self.point(T,a,b,q)
        self.point(T,b,c,start+axis*L)
    def shoe(self,T,side,pitch=0.):
        k='foot_'+side
        i=self.index[k]
        self.twist(T,k,rotation([0,1,0],pitch)@self.rest[i,:,:3]@T[i,:,:3].T)


    def ride(self,u,scoot=False):
        # 骑手骨盆锚在鞍座，肩带跟随俯身，双侧手脚分别约束。
        T=self.sample('idle',.09)
        s=self.scale
        phi=tau*u
        r=.93 if self.name=='casual-walker' else .874
        f=float(sin(phi))
        if scoot:r=.979
        seat=np.array([-.169,.0,.918]) if scoot else np.array([-.231*r,.008*f,1.003*r+.084+.005*cos(phi*2.)])
        T[:,:,3]+=seat-self.pos(T,'hips')
        self.twist(T,'spine',rotation([0.,1.,0.],.19 if scoot else .495+.021*f))
        self.twist(T,'neck',rotation([0.,1.,0.],-.14 if scoot else -.309))
        self.twist(T,'head',rotation([0.,0.,1.],.029*f))
        for side,sig in (('L',1.),('R',-1.)):
            if scoot:
                p=np.array([.098,.131*sig,.278])
                th=.0
            else:
                d=-1 if side=='L' else 1
                th=.183+.22*d*sin(phi-.51)
                ped=r*np.array([.17*d*cos(phi),.145*sig,.293-.17*d*sin(phi)])
                p=ped+rotation([.0,1.,.0],th)@np.array([-.087*s,0.,.081*s])
            self.chain(T,[a+'_'+side for a in ['thigh','calf','foot']],p,[1.,sig*.124,.031])
            self.shoe(T,side,th)
            w=np.array([.154,.29*sig,1.076])*r if scoot else np.array([.251,.276*sig,1.104])*r
            c=w+[-.077,.016*sig,.052]
            self.chain(T,[a+'_'+side for a in ('upperarm','forearm','hand')],c,[-.84,.48*sig,-.75])
            hand='hand_'+side
            self.point(T,hand,'middle_01_'+side,w+np.array([.017,.0,.0]))
            for finger in ('index','middle','pinky','ring'):
                self.twist(T,finger+'_01_'+side,rotation([0.,1.,.0],.73))
                self.twist(T,finger+'_02_'+side,rotation([0.,1.,.0],.79))
        return T,r
    def parts(self):
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        p,n=self.skin(self.rest)
        _,q=np.unique((p*1.e4).round().astype(int),axis=0,return_inverse=True)
        q=q.ravel()[self.tri]
        A=coo_matrix((np.ones(q.size),(q.ravel(),np.roll(q,1,1).ravel())))
        num,groups=connected_components(A,directed=False)
        return groups[q[:,0]]
    def base(self,kind,pack):
        self.cls=self.parts()
        girl=self.name=='cyclist'
        mask=np.ones(len(self.tri),bool)
        if kind in ('walk','idle') and girl:mask=self.cls!=0
        if not girl and not pack:mask=~np.isin(self.cls,[1,14,15])
        self.use=mask
        self.bag=bag(self,girl) if pack else None
        self.indices=self.tri[mask]
        self.dress=self.cls[mask]
        if self.bag:
            self.indices=np.vstack([self.indices,self.bag[2]+len(self.p)])
        self.feet=[]
        for h in [6,7]:
            q=np.unique(self.tri[self.cls==h])
            mask=np.zeros(len(self.p),bool)
            mask[q]=True
            self.feet.append(mask)
        assert all(x.sum()>10 for x in self.feet)
    def move(self,index,kind='walk'):
        u=index/N;r=1.
        if kind=='walk':T=self.sample('walk',u)
        elif kind=='idle':
            T=self.sample('look_around' if index%3==2 else 'idle',u)
            self.twist(T,'head',rotation([0.,.0,1.],.291*sin(2*pi*u)))
        else:T,r=self.ride(u,kind=='motor')
        p,n=self.skin(T)
        if kind in ('walk','idle'):
            # 行走原循环的鞋底最低点下穿路面约 2 cm。按左右脚分开修正，收回到小腿中部。
            z=p[:,2]
            dx=np.where(p[:,1]>0.,1.,-1.)
            for foot in self.feet:
                e=float(z[foot].min());side=1. if np.mean(p[foot,1])>0 else -1.
                if e<.0023:
                    z+=np.clip((.338-z)/.199,0.,1.)*(side*dx>0)*(.0023-e)
        if self.bag is not None:
            base,bn,_=self.bag
            i=self.index['chest']
            R=T[i,:,:3]@self.rest[i,:,:3].T
            B=(base-self.rest[i,:,3])@R.T+T[i,:,3]
            p=np.vstack([p,B]);n=np.vstack([n,bn@R.T])
        return np.hstack([p,n]).astype(np.float32),r
def bag(s,girl):
    # 所有拼缝随背部骨骼运动，背包由软轮廓放样。本地坐标以负 X 为背面。
    g=Scene().new('pack','p','包')
    def point(x,y,z):
        scale=.946 if girl else 1.
        return x*scale,y*scale,z*scale
    def pouch(x,y,z,w,d,h):
        previous=None
        for t,f in [(.0,.74),(.052,.94),(.21,1.0),(.673,1.),(.84,.941),(.949,.756),(1.,.327)]:
            pts=[]
            for j in range(16):
                a=2*pi*j/16
                def rnd(t):return np.sign(t)*abs(t)**.61
                p=point(x+w*f*rnd(sin(a))+.03*t,y+f*rnd(cos(a))*d,z+t*h)
                pts.append(p)
            if previous:
                for j in range(16):g.quad(previous[j-1],pts[j-1],pts[j],previous[j],'denim')
            if t==.0 or t==1.:
                center=point(x+.03*t,y,z+t*h)
                for j in range(16):g.tri(center,pts[j-1],pts[j],'denim')
            previous=pts
    pouch(-.212,0,1.008,.101,.166,.443)
    pouch(-.294,0,1.043,.045,.133,.212)
    for d in [-1,1]:
        edge=[point(x,d*y,z)for x,y,z in [(-.262,.133,1.318),(-.14,.109,1.455),(-.071,.116,1.485),(.01,.142,1.486),(.091,.146,1.421),(.113,.161,1.312),(.104,.166,1.214),(-.17,.156,1.057)]]
        for a,b in zip(edge[:-1],edge[1:]):g.beam(a,b,.044,.013,'jet')
        g.rod(point(-.294,.11*d,1.187),point(-.316,.046*d,1.24),.007,'whiteframe')
    g.rod(point(-.337,-.091,1.178),point(-.337,.091,1.178),.007,'alloy')
    g.mesh.bake()
    p,m=g.mesh.asarray()
    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    q=np.stack([np.array([0,1,2]),np.array([0,2,3])])+4*np.arange(len(p))[:,None,None]
    s=(p[:,2]!=p[:,3]).any(-1)
    return p.reshape(-1,3),normalise(n).repeat(4,axis=0),np.vstack([q[:,0],q[s,1]])
# 面色保留原纹理和明暗。男款连帽衣及女款运动衫调整为校园浅色和低饱和色。
TEES=[[218,216,207],[69,94,125],[96,124,116],[189,104,74],[162,170,177],[233,225,209],[52,60,71],[163,108,126],[116,130,154],[186,161,110],[230,229,222],[96,136,168]]
DENIM=[[32,43,60],[68,70,69],[129,131,126],[37,53,71],[141,128,106],[51,59,80],[32,41,48],[68,77,94],[73,89,116],[51,49,57],[111,116,127],[42,53,67]]
def wardrobe(s,i,kind):
    j=i%len(TEES)
    a=s.dress
    rgb=s.rgb[s.use].copy()
    r,g,b=rgb[...,0].copy(),rgb[...,1].copy(),rgb[...,2].copy()
    def color(mask,base,lightness):
        if mask.ndim==1:mask=np.broadcast_to(mask[:,None],g.shape)
        rgb[mask]=np.clip(lightness[mask,None]*np.array(base),5.,243.)
    if s.name=='casual-walker':
        color(np.isin(a,[0,1]),TEES[j],g/117.)
        color(a==2,DENIM[j],g/61.)
        color(a==4,[[31,25,21],[47,37,33],[21,21,24]][j%3],g/43.)
        if j%3==1:color((np.isin(a,[6,7])[:,None])&(g>121),[46,51,53],g/204.)
        rgb[np.isin(a,[3,5,10,11])]*=(.848+.042*(i%4))
    else:
        color((a==2)[:,None]&(b>g*1.166),TEES[j],b/157.)
        color(a==3,DENIM[j],np.clip(g/13.,.6,1.14))
        if j%2:color(a==0,[70,78,92],g/188.)
        skin=np.isin(a,[4,5,8,9,10,11])
        d=np.array([[1.56,1.78,1.936],[1.33,1.51,1.64],[1.64,1.87,2.16]])[j%3]
        rgb[skin]=np.clip(rgb[skin]*d,3,238)
        if j%2==0 and kind in ['walk','idle']:
            # 校园薄款长运动裤
            color(np.isin(a,[8,9]),DENIM[j],r/144.)
        if j%4:color(np.isin(a,[6,7]),[177,178,182],np.clip(g/25.,.211,1.25))
    if s.bag:
        n=len(s.bag[2])
        ext=np.zeros((n,3,3),np.float32)
        ext[:]=[[35,42,53],[97,72,56],[57,86,116],[173,154,126]][j%4]
        ext[s.bag[2][:,0]>=16*4*14]=[37,39,47]
        rgb=np.concatenate([rgb,ext])
    return np.clip(rgb,0,255)


class Cycle:
    def __init__(self,kind):
        from automotive import items
        self.kind=kind
        self.moto=kind=='motor'
        self.asset='motor-scooter' if self.moto else 'city-bicycle'
        self.parts=[]
        self.idx=[]
        self.mat=[]
        self.tex=[]
        self.n=0
        for nm,l,p,n,c in items(self.asset)[0]:
            if 'kickstand' in nm:continue
            l=l.split('.')[0]
            tag='surfaceRGB' if c is not None else {'disc':'pipe','mirror':'reflecting','screen':'windshield','redrefl':'red','red':'red','lamp':'winter','amber':'tangerine','anod':'jet','spoke':'grayframe','alloy':'alloy','chrome':'chrome'}.get(l,'metal')
            self.mat.extend([mat(tag)]*len(p))
            v,idx=np.unique(np.hstack((p.reshape(-1,3),n.reshape(-1,3))).round(6),axis=0,return_inverse=True)
            idx=idx.ravel().reshape(-1,3)
            self.idx.append(idx+self.n)
            self.n+=len(v)
            self.parts.append((nm,v))
            self.tex.append(c if c is not None else np.full_like(p,238))
        self.idx=np.vstack(self.idx);self.mat=np.asarray(self.mat,np.uint16)
        self.tex=np.concatenate(self.tex)
    def roll(self,t,r):
        q=[]
        spin=rotation([0,1,0],t*tau*(1 if self.moto else 2));crank=rotation([0,1,0],t*tau)
        for nm,v in self.parts:
            a=v.copy()
            if nm.startswith('wheel') or nm.startswith('cranks'):
                w=nm.startswith('wheel')
                if not w:pt=np.array([.0,.0,.282])
                elif self.moto:pt=[.664,.0,.236] if nm.startswith('wheel_F') else [-.636,.0,.236]
                else:pt=[.66,.0,.351] if nm.startswith('wheel_F') else [-.46,.0,.351]
                Q=spin if w else crank
                a[:,:3]=(v[:,:3]-pt)@Q.T+pt
                a[:,3:]=v[:,3:]@Q.T
            if nm.startswith('pedal'):
                p=np.array([.17 if nm.startswith('pedal_R') else -.17,.0,.0])
                a[:,:3]+=p@crank.T-p
            a[:,:3]*=r
            if self.moto:a[:,2]-=.003*r
            q.append(a)
        return np.vstack(q).astype('f4')
@lru_cache(None)
def rig(model):
    return Skeleton(model)
@lru_cache(None)
def vehicle(name):return Cycle(name)
def roles():
    for i in range(9):
        yield 'Student'+str(i),i,'idle',i in [0,2,3,6,8],i in [1,3,4,6]
    # 日晷交谈是双人配合的专用动作。相同衣着的其他人使用独立的等候动作。
    yield 'StudentRain1',1,'idle',False,True
    for i in (0,7):yield 'StudentStand'+str(i),i,'idle',False,False
    yield 'Walk9',4,'walk',False,False
    yield 'Walk8',3,'walk',False,True
    yield 'Walk7',5,'walk',True,False
    yield 'Walk6',4,'walk',True,False
    for i in range(6):
        yield 'Walk'+str(i),i+(6 if i<3 else -2),'walk',i in [0,3,4],i in [2,3,5]
        yield 'Ride'+str(i),i+4,'motor'if i%2==0 else 'bike',i in [3,4],i in [0,1,3,4]
def setup(sc,lane):
    from automotive import finish,finalize,remap_texture
    store={}
    for key,i,kind,pack,girl in roles():
        if kind=='idle' or kind=='walk':
            from tailor import clothe
            i0=[0,1,2,4,3,5,3,2,4][int(key[-1])] if kind=='idle' else [4,0,3,6,5,2,4,5,3,4][int(key[-1])]
            clothe(sc,lane,key,i0,store)
            continue
        s=rig('cyclist' if girl else 'casual-walker')
        s.base(kind,pack)
        dynamic=kind!='idle'
        cycle=kind in ('bike','motor')
        mov=kind+('f' if girl else 'm')+str(int(pack))
        offset=0 if dynamic else (i*7+1)%N
        if mov not in store or not dynamic:
            atlas=[]
            for j in range(N if dynamic else 1):
                frame,r=s.move(j+offset,kind)
                if cycle:
                    b=vehicle(kind)
                    idx=np.vstack([s.indices,b.idx+len(frame)])
                    frame=np.vstack((frame,b.roll(j/N,r)))
                else:idx=s.indices
                atlas.append(frame)
            if dynamic:
                stride=tau*(.233 if kind=='motor'else .702)*r if cycle else 1.301*s.scale
                store[mov]=np.array(atlas,dtype='<f2')
                store[mov+'i']=idx.astype('<u4')
                store[mov+'d']=np.array([stride],np.float32)
        if dynamic:
            frame=store[mov][0].astype('f4')
            idx=store[mov+'i']
            stride=float(store[mov+'d'][0])
        else:frame=atlas[0]
        shade=wardrobe(s,i,kind)
        f=np.full(len(shade),mat('fabricRGB'),np.uint16)
        if cycle:
            b=vehicle(kind)
            c=remap_texture(b.asset,int(key[-1])+1,b.tex)
            f=np.r_[f,b.mat]
            shade=np.concatenate((shade,c))
        title={'idle':'校园里的学生','walk':'步行','bike':'自行车','motor':'电动车'}[kind]+str(int(key[-1])+1)
        props=dict(template=True,asset=s.name)
        if not dynamic:props.update(bulk='person')
        else:props.update(style=(11 if cycle else 10),nocast=True,pose=mov,stride=stride)
        if cycle:props['carrier']=b.asset
        g=sc.new(key,lane,title,**props)
        assert len(idx)==len(shade)==len(f)
        attr=finish(g,f,frame[idx,:3],frame[idx,3:],shade)
        finalize(g,[attr])
    return store
def put(sc,sector):
    # 重用已验证的关节结果。不同版的体形与三角面拓扑共用同一个签名。
    import hashlib
    from classmates import FILES
    sc.info['garments']=FILES
    from importlib.util import find_spec
    h=hashlib.sha256()
    for path in ['cadence.py','tailor.py','talk.py','greeting.py','parasol.py','handset.py','locks.py','sleevecut.py','daypack.py','turnwalk.py','courtwalk.py','concourse.py','motion.py','classmates.py','geo.py','glb.py','automotive.py','palette.py']:
        # 只对实际装载的源码求摘要，避免分区试装时误用另一版本的角色缓存。
        h.update(Path(find_spec(path[:-3]).origin).read_bytes())
    for k in ('casual-walker','cyclist','city-bicycle','motor-scooter',*FILES):
        h.update((MODELS/(k+'.glb')).read_bytes())
    fingerprint=h.hexdigest()
    path=CACHE/'人物几何.npz'
    if P0.exists() and path.exists():
        with np.load(path) as z,np.load(P0)as u:
            if z['digest'].item()==fingerprint==u['digest'].item():
                for k,meta in json.loads(z['defs'].item()).items():
                    g=sc.new(k,sector,meta[0],**meta[1])
                    g.mesh.arr.append((z[k],z[k+'_m']))
                    g.mesh.attributes=z[k+'_a']
                    if k+'_uv' in z:g.mesh.outfit=z[k+'_uv']
                sc.info['actors']=dict(digest=fingerprint,source=P0.name,frames=N)
                return
    store=setup(sc,sector)
    data={};defs={}
    for k,*_ in roles():
        m=sc.mesh[k]
        data[k],data[k+'_m']=m.asarray()
        data[k+'_a']=m.attributes
        if hasattr(m,'outfit'):data[k+'_uv']=m.outfit
        defs[k]=[m.name,m.meta]
    np.savez(path,digest=fingerprint,defs=json.dumps(defs,ensure_ascii=False),**data)
    np.savez(P0,digest=fingerprint,**store)
    sc.info['actors']=dict(digest=fingerprint,source=P0.name,frames=N)
if __name__=='__main__':
    sc=Scene();put(sc,'角色')
    sc.note('运动包',round(P0.stat().st_size*.000001,1),'MB')
    for m in sc.mesh.values():
        p,f=m.asarray()
        print(m.key,len(f),p.min((0,1)).round(3),p.max((0,1)).round(3))

