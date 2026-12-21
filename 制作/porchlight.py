"""在门廊实物平面上积分上半球可见率。只使用三维面，不依赖拍摄机位。
下层和上层各一通道，计算结果可随时从工程文件重新生成。墙顶、远处遮挡由全景天光计算。
"""
from pathlib import Path
import math,io,hashlib
import numpy as np
import cv2
O=(-16.592710459,519.676702750)
B=np.array([[.959805291975,-.280666708921],[.280666708921,.959805291975]])
XY=(-13.,-4.38)
S=64
W,H=1120,576
def sliced(q,lo,hi):
    """下边界以上、上边界以下的多边形。避免把楼板侧壁整体铺到地面。"""
    z=q[:,:,2]
    mask=(z.max(axis=1)>lo)&(z.min(axis=1)<hi)&(q[:,:,0].max(1)>-14.2)&(q[:,:,0].min(1)<5.5)&(q[:,:,1].max(1)>-5.5)&(q[:,:,1].min(1)<6.)
    q=q[mask]
    z=q[:,:,2]
    inside=(z.min(axis=1)>=lo)&(z.max(axis=1)<=hi)
    raw=q[inside].astype(np.float32)
    fused=[]
    for poly in q[~inside]:
        for zc,sign in ((lo,1.),(hi,-1.)):
            sub=[]
            if not len(poly):break
            last=poly[-1];below=sign*(last[2]-zc)<0
            for p in poly:
                nxt=sign*(p[2]-zc)<0
                if below!=nxt:sub.append(last+(p-last)*((zc-last[2])/(p[2]-last[2])))
                if not nxt:sub.append(p)
                last=p;below=nxt
            poly=sub
        if len(poly)>=3:
            if len(poly)==4:fused.append(poly)
            else:
                for j in range(1,len(poly)-1):fused.append([poly[0],poly[j],poly[j+1],poly[j+1]])
    return np.concatenate((raw,np.asarray(fused,dtype='f4').reshape(-1,4,3)),0)
def probe(p,z0,n):
    # 余弦分布。三角形投影方向与入射光相反，所有可见表面共享同一组低差异方向。
    q=sliced(p,z0+.0185,z0+1.41)
    v=(q[:,:,:2]-np.float32(XY))*S-.5
    dz=(q[:,:,2:3]-z0)*S
    blocked=np.zeros((H,W),'f4');mask=np.zeros((H,W),'u1')
    for j in range(n):
        a=(j+.5)/n;h=math.sqrt(a/(1.-a));angle=j*2.3999632297+.536
        d=np.float32([h*math.cos(angle),h*math.sin(angle)])
        pix=np.rint((v-d*dz)*16).astype('i4')
        mask.fill(0)
        for face in pix:cv2.fillConvexPoly(mask,face,1,shift=4)
        blocked+=mask
    return cv2.GaussianBlur(blocked/n,(5,5),.91)
def exposure(z,n=96):
    raw=z.read('N01_p.npy')
    items=z.read('N01_m.npy')
    code=hashlib.sha256(raw+items+Path(__file__).read_bytes()+str(n).encode()).hexdigest()[:16]
    save=Path(__file__).resolve().parents[1]/'工作台'/('廊下可见度_'+code+'.png')
    if save.exists():
        img=cv2.imdecode(np.fromfile(save,'u1'),1)
        if img is not None and img.shape==(H,W,3):return np.ascontiguousarray(img[:,:,:2])
    p=np.load(io.BytesIO(raw))
    m=np.load(io.BytesIO(items))
    p=p[~np.isin(m,[254,130,244])]
    p[:,:,:2]=(p[:,:,:2]-O)@B
    a=probe(p,4.407,n)
    b=probe(p,8.153,n)
    img=np.rint(255.*np.dstack((a,b,.4*a+.4*b))).astype('u1')
    save.parent.mkdir(exist_ok=True,parents=True)
    cv2.imencode('.png',img)[1].tofile(save)
    return np.ascontiguousarray(img[:,:,:2])
def field(ctx,z,enabled):
    a=exposure(z) if enabled and 'N01_p.npy' in z.namelist() else np.zeros((8,8,2),'u1')
    tx=ctx.texture(a.shape[1::-1],2,a.tobytes(),alignment=1)
    tx.repeat_x=tx.repeat_y=False
    tx.build_mipmaps()
    return tx
if __name__=='__main__':
    import sys,time,zipfile
    t=time.perf_counter()
    with zipfile.ZipFile(sys.argv[1])as z:
        index=exposure(z)
        print(time.perf_counter()-t,np.percentile(index,[0,25,50,90,100]))
        img=cv2.resize(255-np.vstack((index[::-1,:,1],index[::-1,:,0])),(780,802),interpolation=cv2.INTER_AREA)
        cv2.imencode('.png',img)[1].tofile(Path(sys.argv[1]).parent/'门厅遮光.png')
