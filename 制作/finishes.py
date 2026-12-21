"""米制贴图数组，RGB 为相对平均反照率、A 为粗糙度。法线单独两通道。"""
from pathlib import Path
import cv2,numpy as np
from palette import material_table
ROOT=Path(__file__).resolve().parents[1];scene=ROOT/'工程'
maps=['worn_asphalt','aerial_asphalt_01','concrete_floor_worn_02','concrete_pavement','concrete_wall_004','grey_plaster_02','grass_ground','leafy_grass','japanese_camphor_bark','forest_leaves_03','concrete_moss','white_plaster_02','grass_path_3','rock_face','rock_boulder_cracked','lichen_rock']
def load(i,k,scene=scene):
    name=scene/'表面'/(maps[i]+'_'+k+'_1k.jpg')
    c=cv2.imdecode(np.fromfile(name,'u1'),1 if k!='rough' else 0)
    return c[::-1,:,::-1] if k!='rough' else c[::-1,:]
def arrays(ctx):
    # 场景网格、湿度表和纹理必须取自同一版工程。隔离试片也沿用渲染器的 SHAPE。
    from render import SHAPE as scene
    # 同一层使用规范化颜色，保留不同楼栋本来的色板
    albedo=ctx.texture_array((1024,1024,len(maps)),4,dtype='f1')
    normal=ctx.texture_array((1024,1024,len(maps)),2,dtype='f1')
    for i in range(len(maps)):
        img=load(i,'diff',scene)
        nr=load(i,'nor_gl',scene)
        rough=load(i,'rough',scene)
        avg=img[::4,::4].mean((0,1))
        vals=np.uint8(np.clip(np.float32(img)*(128./avg.astype('f')),0.,255.))
        albedo.write(np.dstack((vals,rough)).tobytes(),(0,0,i,1024,1024,1))
        normal.write(nr[:,:,:2].tobytes(),(0,0,i,1024,1024,1))
    albedo.build_mipmaps();normal.build_mipmaps()
    file=scene/'湿度分布.npz'
    if file.exists():mask=np.load(file)['tex']
    else:mask=np.zeros((16,16,4),'u1')
    s=ctx.texture((mask.shape[1],mask.shape[0]),4,mask.tobytes(),dtype='f1')
    s.build_mipmaps();s.repeat_x=False;s.repeat_y=False
    return albedo,normal,s
def smooth(v,m,n,selected=None):
    # 只汇合选定材质上的放样环，不使建筑的棱角变圆
    ids=np.flatnonzero(((m>=133)&(m<136))|((m>=222)&(m<226)) if selected is None else selected)
    if len(ids)<4:return
    p=v[ids].reshape(-1,3)
    xyz,j=np.unique(p,axis=0,return_inverse=True)
    j=j.reshape(-1)
    norms=np.zeros((len(xyz),3),'f')
    np.add.at(norms,j,n[ids].reshape(-1,3))
    norms/=np.maximum(np.linalg.norm(norms,axis=1,keepdims=True),1e-7)
    n[ids]=norms[j].reshape(-1,4,3)


def sky_normals(p,n):
    size=1988
    if len(p)%size:return
    X=p.reshape((-1,size,4,3))
    q=np.concatenate((X[:,:,1,:],X[-1:,:,2,:]))
    a=np.roll(q,-1,axis=1)-np.roll(q,1,axis=1)
    b=np.gradient(q,axis=0)
    w=np.cross(a,b)
    w/=np.maximum(np.linalg.norm(w,axis=2,keepdims=True),1.e-9)
    from scipy.ndimage import gaussian_filter
    w=gaussian_filter(w,(.52,.954,.0),mode=('nearest','wrap','nearest'))
    w/=np.maximum(np.linalg.norm(w,axis=2,keepdims=True),1.e-9)
    y=n.reshape(X.shape)
    y[:,:,1]=w[:-1]
    y[:,:,2]=w[1:]
    y[:,:,0]=np.roll(w[:-1],1,axis=1)
    y[:,:,3]=np.roll(w[1:],1,axis=1)


def stone_normals(p,m,n):
    # 光照跨越字面的细分网。内壁和石面不共享法线。
    for surface,weight in [(241,.531),(242,.984)]:
        face=np.flatnonzero(m==surface)
        if not len(face):continue
        P=p[face]
        v=n[face]
        normal=np.array([.956915,.290368,.0],dtype='f')
        v=np.where((v@normal)[...,None]<0,-v,v)
        ids=np.unique(np.round(P.reshape(-1,3),4),axis=0,return_inverse=True)[1].ravel()
        mean=np.zeros((ids.max()+1,3),'f')
        np.add.at(mean,ids,v.reshape(-1,3))
        mean/=np.maximum(1.e-9,np.linalg.norm(mean,axis=1,keepdims=True))
        du=mean[ids].reshape(len(face),4,3)
        dot=(v*du).sum(axis=2,keepdims=True)
        if surface==242:
            w=np.clip((du@normal)[...,None],0.,1.)
            du=du*.346+normal*.654
        w=np.clip((dot-.62)*4.,.0,1.)*weight
        v=v*(1.-w)+w*du
        n[face]=v/np.maximum(1.e-8,np.linalg.norm(v,axis=2,keepdims=True))

