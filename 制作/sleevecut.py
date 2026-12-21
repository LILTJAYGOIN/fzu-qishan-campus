"""把合并的袖口和外套分开。只拆含布料粘连的近景模型。源 GLB 与原有 UV 不改。
按截面的接触宽度定位腋下 U 形切线。衣身与袖子各补回一片随骨架变形的内侧面。
"""
import numpy as np
from collections import defaultdict
import mapbox_earcut as earcut
def sidecut(p,i):
    z=p[:,2]
    y0=np.interp(z,[.78,.875,.927,.982,1.11,1.21,1.38],[.189,.184,.176,.18,.181,.168,.16] if i==0 else [.194,.19,.185,.182,.18,.17,.166])
    if i==6:
        # 连肩卫衣。左侧紧邻斜跨包，裁线绕开包角。腕口以下袖子和下摆本来就分开。
        y0=np.interp(z,[.68,.767,.806,.844,.888,.935,.982,1.021,1.09,1.13,1.18,1.27],
                        [.202,.196,.197,.193,.186,.189,.177,.164,.158,.15,.143,.145])
        left=np.interp(z,[.88,.917,.956,.991,1.019,1.051,1.083],[.18,.213,.218,.218,.213,.201,.156])
        y0=np.where(p[:,1]>.0,np.maximum(y0,left),y0)
    return abs(p[:,1])-y0
def refine(p):
    """仅细分补片。连续相邻面共用新的边点，外缘与原网格逐点相合。"""
    m=len(p)
    v=np.ascontiguousarray(p[:,[0,2]],dtype='float64')
    f=earcut.triangulate_float64(v,np.array([m],np.uint32)).reshape(-1,3).astype(int)
    area=np.linalg.det(v[f[:,1:]]-v[f[:,:1]])
    assert area.min()>-1.e-12 and area.sum()>.06
    for k in range(20):
        E=np.sort(np.stack((f,np.roll(f,-1,1)),axis=2),axis=-1)
        can=(abs(E[:,:,1]-E[:,:,0])!=1)|(E[:,:,1]>=m)
        L=np.linalg.norm(v[E[:,:,1]]-v[E[:,:,0]],axis=2)*can
        longest=L.max(1)
        if longest.max()<=.029:break
        # 共享对角线在邻面一起二分。若邻面另有更长边，则延至下一轮
        ids=L.argmax(1)
        sel=E[np.arange(len(E)),ids,:]
        val,qty=np.unique(sel[longest>.029],axis=0,return_counts=True)
        edges=val[(qty==2)|((val[:,0]==0)&(val[:,1]==m-1))]
        if not len(edges):break
        begin=len(p)
        p=np.concatenate([p,p[edges].mean(1)])
        v=p[:,[0,2]]
        index={tuple(e):j+begin for j,e in enumerate(edges)}
        added=np.array([index.get(tuple(e),-1)for e in sel])
        mask=added>=0
        inp=f[mask]
        t=inp[np.arange(len(inp))[:,None],(ids[mask,None]+np.array([[0,1,2]]))%3]
        f=np.vstack([f[~mask],np.c_[t[:,0],added[mask],t[:,2]],np.c_[added[mask],t[:,1:]]])
    return p,f
def open_seam(p,n,t,uv,idx):
    key,rev=np.unique(np.rint(p*1.e5).astype(int),axis=0,return_inverse=True)
    rev=rev.ravel()
    f=rev[t];v=key*1.e-5
    d=sidecut(v,idx)
    mask=(d[f].min(1)<0)&(d[f].max(1)>0)&(v[f,2].mean(1)>.685)&(v[f,2].mean(1)<1.265)
    adj=defaultdict(set);hit={}
    def ends(x,y):return (min(x,y),max(x,y))
    for j in np.flatnonzero(mask):
        u=f[j]
        a,b=[ends(x,y)for x,y in zip(u,np.roll(u,1))if (d[x]>=0)!=(d[y]>=0)]
        adj[a].add(b);adj[b].add(a);hit[j]=a,b
    def xyz(e):
        x,y=e
        return v[x]+(v[y]-v[x])*d[x]/(d[x]-d[y])
    rest=set(adj);paths=[]
    while rest:
        e=next((k for k in sorted(rest)if len(adj[k])==1),min(rest))
        path=[e];rest.remove(e)
        while adj[path[-1]]&rest:
            path.append(min(adj[path[-1]]&rest));rest.remove(path[-1])
        if len(path)>64:paths.append(path)
    assert len(paths)==2
    pos=list(p);norm=list(n);coords=list(uv);fac=[]
    linked={};corners={}
    for path in paths:
        q=np.array(list(map(xyz,path)))
        sign=np.sign(q[:,1].mean())
        for j,a in enumerate(path):
            linked[a]=(j,q[j])
        # 补片的纹理来自同件服装内侧。腋窝边缘和两端仍保持拓扑相连。
        patch,tri=refine(q.copy())
        ids=len(patch)
        for side in [-1,1]:
            b=patch.copy()
            w=np.clip((1.275-b[:,2])/.097,.0,1.)
            da=q[-1]-q[0]
            w[np.linalg.norm(np.cross(b-q[0],da),axis=1)<1.e-9]=.0
            b[:,1]+=w*sign*side*.0066
            near=np.argmin(np.linalg.norm(p-np.array([-.039,sign*(.239 if side>0 else .151),1.175]),axis=1))
            start=len(pos)
            pos.extend(b);coords.extend([uv[near]]*ids);norm.extend([[0.,-sign*side,.0]]*ids)
            # 面朝向依据 XZ 正序的叉积为 -Y
            fac.extend(start+(tri if sign*side>0 else tri[:,[2,1,0]]))
            for i,e in enumerate(path):corners[(e,side)]=b[i]
    chosen={j for j,(a,b) in hit.items() if a in linked}
    endpts={path[0]for path in paths}|{path[-1]for path in paths}
    # 两条终止边的另一侧也插入同一顶点，避免动作时拉出细缝
    ends_at={}
    for e in endpts:
        candidates=np.flatnonzero((f==e[0]).any(1)&(f==e[1]).any(1))
        for k in candidates:
            if k not in chosen:ends_at[k]=e
    def split(x,y,sg):
        a,b=rev[x],rev[y];h=d[a]/(d[a]-d[b])
        pos.append(corners[ends(a,b),sg]);norm.append(n[x]+h*(n[y]-n[x]))
        coords.append(uv[x]+h*(uv[y]-uv[x]))
        return len(pos)-1
    ids=sorted(chosen|set(ends_at))
    for j in ids:
        if j in ends_at:
            for a in range(3):
                x,y,z=np.roll(t[j],-a)
                if ends(rev[x],rev[y])==ends_at[j]:
                    m=split(x,y,1)
                    fac.extend([(x,m,z),(m,y,z)])
                    break
        else:
            for sg in (-1,1):
                u=[]
                for x,y in zip(t[j],np.roll(t[j],-1)):
                    if d[rev[x]]*sg>=0:u.append(x)
                    if (d[rev[x]]>=0)!=(d[rev[y]]>=0):u.append(split(x,y,sg))
                for a in range(1,len(u)-1):fac.append((u[0],u[a],u[a+1]))
    keep=np.ones(len(t),bool);keep[ids]=False
    n=np.asarray(norm)
    return np.asarray(pos),n/np.maximum(1.e-8,np.linalg.norm(n,axis=1,keepdims=True)),np.vstack([t[keep],np.asarray(fac)]).astype(np.uint32),np.asarray(coords,dtype=np.float32)

