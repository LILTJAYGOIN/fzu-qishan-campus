"""用水域轮廓和入水构件生成岸距、风区、遮蔽和桥脚距离。镜头之间共用一个世界坐标场。"""
from geo import *
import cv2
def fields(sc=None,st=None):
    from baseplan import waters,graph
    lakes=waters()
    N=2560
    O=np.array([0.,205.],np.float32)
    ratio=N/1536.
    def xy0(t):return np.rint((t-O)*ratio+N/2-.5).astype(np.int32)
    mask=np.zeros((N,N),'u1')
    pond=mask.copy()
    for k,area in lakes.items():
        for p in polygons(area):
            pts=[xy0(np.asarray(r.coords))for r in rings(p)]
            cv2.fillPoly(mask,pts,255)
            cv2.fillPoly(pond,pts,{'益清湖':204,'图书馆北湾':116,'思勤湖':68,'致知湖':128,'奋楫湖':153}.get(k,217))
    from yiqing import pools
    for p in polygons(pools()[1]):
        cv2.fillPoly(pond,[xy0(np.asarray(p.exterior.coords))],251)
    # 周围岸线的距离。关注与地表相连的墙面和桥位，跳过沉水植物及碎石。
    solid=mask.copy()*0
    targets=['Pk05','Br01','Br02','Br03','E01','E02','E03','L01','L02','L03','L04','Pk01','SU1','S08','J02']
    def mesh():
        if sc is not None:
            for k in targets:
                if k in sc.mesh:
                    o=sc.mesh[k]
                    if o.faces or o.arr:yield o.asarray()[0]
        else:
            with zipfile.ZipFile(OUTPUT/'qishan.zip')as z:
                for k in targets:
                    f=k+'_p.npy'
                    if f in z.namelist():yield np.load(io.BytesIO(z.read(f)))
    for v in mesh():
        crossings=v[(v[:,:,2].min(1)<-1.19)&(v[:,:,2].max(1)>-1.18)]
        for tri in crossings:
            if np.max(np.ptp(tri[:,:2],axis=0))<16:
                cv2.polylines(solid,[xy0(tri[:,:2])],True,255,1)
    def dfield(src):return cv2.distanceTransform(src,cv2.DIST_L2,5)/ratio
    D=dfield(mask)
    P=dfield(255-solid)
    # 偏东南风沿三个相邻方位累积有效吹程。林缘对来风有遮蔽。
    C=np.zeros_like(D)
    for i,(dx,dy,weight)in enumerate([(.854,-.52,.571),(.573,-.819,.209),(.982,-.191,.22)]):
        buffer=mask.copy()
        buffer[solid>0]=0
        for d,w in [(2,.08),(5,.1),(9,.135),(16,.157),(25,.19),(39,.143),(58,.12),(89,.075)]:
            shift=np.roll(mask,(-round(dy*d*ratio),-round(dx*d*ratio)),(0,1))
            buffer=cv2.min(buffer,shift)
            C+=(weight*w/255.)*buffer
    C=cv2.GaussianBlur(C,(0,0),2.26*ratio)
    # 距离的平方根保证岸边分辨率。存为无符号定点数。
    ch=lambda d:np.clip(np.sqrt(d/48.),0.,1.)
    field=np.uint8(np.clip(np.dstack([ch(D)*255.,ch(P)*255.,255.*C,cv2.dilate(pond,np.ones((9,9),'u1'))]),0,255))
    np.savez_compressed(OUTPUT/'水域.npz',tex=field)
    if sc is not None:sc.info['watershed']={'N':N,'center':O.tolist(),'width':1536.}
    return field
if __name__=='__main__':print(fields().shape)
