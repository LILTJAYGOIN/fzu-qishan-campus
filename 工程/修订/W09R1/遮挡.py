"""Blender 后台 CPU。只用本楼以外的实面阻挡。特意不计薄片、树冠、汽车和本楼遮挡，以免漏掉可见时刻。"""
import sys,json,zipfile,io,csv
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2];out=ROOT/'核验/修订/W09R1'
def tree():
    pts=[];names=[]
    with zipfile.ZipFile(ROOT/'工程/qishan.zip')as z:
        doc=json.loads(z.read('scene.json'))
        kinds=np.array([r[4]for r in doc['materials']])
        def a(name):return np.load(io.BytesIO(z.read(name+'.npy')))
        for row in doc['objects']:
            k=row['key']
            if k=='W09' or row['props'].get('kind')!='building' or row['instances']:continue
            v=a(k+'_p')
            d=np.cross(v[:,2]-v[:,0],v[:,3]-v[:,1])
            mask=(np.linalg.norm(d,axis=1)>.24)&np.isin(kinds[a(k+'_m')],[0,1,2,4,6,8,12,13,18])
            pts.append(v[mask]);names.extend([k]*int(mask.sum()))
    xyz=np.concatenate(pts,axis=0)
    print('source',len(xyz))
    return BVHTree.FromPolygons(xyz.reshape((-1,3)).tolist(),range_quads(len(xyz))),names
def range_quads(n):return [(i,i+1,i+2,i+3)for i in range(0,n*4,4)]
def test():
    ht,names=tree()
    with np.load(out/'东面候选.npz')as z:
        a=z['records'];grid=z['grid']
    seen=[];rows=[]
    coords=[Vector(tuple(p))for p in grid]
    for rec in a:
        n=int(rec[0])
        cam=Vector(tuple(rec[1:4]))
        mat=rec[4:20].reshape((4,4))
        left,top,right,bottom=rec[20:]
        q=grid@mat[:,:3].T+mat[:,3]
        uv=q[:,:2]/np.maximum(.001,q[:,3:4])*[960.,-540.]+[960.,540.]
        x,y=uv.T
        intersects=(x>left-3)&(x<right+3)&(y>-3)&(y<1083)&(q[:,3]>0)
        hit=[];cover={}
        for k in np.flatnonzero(intersects):
            ray=coords[k]-cam
            dist=ray.length
            ray.normalize()
            p,_,j,d=ht.ray_cast(cam,ray,dist-.1)
            if p is None:hit.append(k)
            else:cover[names[j]]=cover.get(names[j],0)+1
        x=x[hit];y=y[hit]
        on=(y>=top-3)&(y<bottom+3)
        orig=(x>=-3)&(x<1923)
        across=((x<=130)|(x>=1790))&on if n>=4193 else np.zeros(len(hit),bool)
        rows.append([n,int(intersects.sum()),len(hit),int(orig.sum()),int(on.sum()),int(across.sum()),round(x.min(),2)if len(x)else '',round(x.max(),2)if len(x)else '',max(cover,key=cover.get)if cover else ''])
        if hit:seen.append(n)
    with (out/'直视检查.csv').open('x',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow('帧 视锥内 无阻挡 原卷内 放映内 涉及搭接 最左 最右 主要遮挡'.split());w.writerows(rows)
    for c in (3,4,5):
        a=np.array([r[0]for r in rows if r[c]>0])
        print(c,[(int(s[0]),int(s[-1]),len(s))for s in np.split(a,np.nonzero(np.diff(a)>1)[0]+1) if len(s)][:42])
if __name__=='__main__':test()
