"""在后台只读重开 AV11 R4，按保存下来的面、材质槽与几何节点实例复查。"""
from pathlib import Path
from math import sin,cos,radians
import bpy,numpy as np,zipfile,hashlib,io,json
HOME=Path(__file__).resolve().parents[3]
QA=HOME/'核验/修订/R4'
SPOT=QA/'编辑立面回查.json'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def get(seq,k,n=1,dt='i4'):
    a=np.empty(n*len(seq),dt)
    seq.foreach_get(k,a)
    return a if n==1 else a.reshape(-1,n)
def world(v,m):
    T=np.array(m,'d')
    return v@T[:3,:3].T+T[:3,3]
def local(p):
    # geo.base(150,750,16.53)，无须从 Blender 引入摄影环境的 GIS 包。
    a=radians(16.53);c=cos(a);s=sin(a)
    w=100/73.9665
    u=p[...,0]+280*w;v=p[...,1]-40*w
    return np.stack((u*c+v*s,v*c-u*s,p[...,2]),axis=-1)
def inspect():
    blend=Path(bpy.data.filepath)
    assert bpy.app.background and blend.samefile(HOME/'工程/循弧入湖_工作版_AV11_R4.blend')
    source=HOME/'工程/qishan_R4.zip'
    known=json.loads((QA/'嘉锡楼实墙回查.json').read_bytes())
    assert sha(source)==bpy.context.scene['哈希']==known['交付']['包摘要']
    objects={o.get('编号'):o for o in bpy.context.scene.objects if o.type=='MESH'and len(o.data.polygons)>0 and '放置号'not in o}
    devices=['ExtAC'+str(i)for i in range(6)]
    local_geom={}; rec={};count=0
    with zipfile.ZipFile(source) as z:
        def arr(name):return np.load(io.BytesIO(z.read(name+'.npy')),allow_pickle=False)
        for key in ['W09','W10','N01','C03']+devices:
            obj=objects[key];mesh=obj.data
            # 导入后四边形可能合并同点、退化为三边。按每个角点检查原属于哪一个面。
            faces=get(mesh.attributes['源面'].data,'value')
            starts=get(mesh.polygons,'loop_start')
            lengths=np.diff(np.r_[starts,len(mesh.loops)])
            assert (lengths>=3).all()and len(faces)==len(set(faces.tolist()))
            matid=np.array([m['ID']for m in mesh.materials])[get(mesh.polygons,'material_index')]
            assert np.array_equal(matid,arr(key+'_m')[faces]) and np.array_equal(matid,get(mesh.attributes['材质编号'].data,'value'))
            p=arr(key+'_p').astype('d')
            raw=get(mesh.vertices,'co',3,'f4')
            pts=world(raw,obj.matrix_world)
            corners=pts[get(mesh.loops,'vertex_index')]
            valid=(p[faces]!=np.roll(p[faces],1,axis=1)).any(2)
            assert np.array_equal(valid.sum(axis=1),lengths),key
            err=float(np.abs(p[faces][valid]-corners).max())
            assert err<.00008,(key,err)
            rec[key]={'对象':obj.name,'面数':len(faces),'角点数':len(corners),'最大坐标差米':err,'材质差异':0}
            if key=='W09':
                loc=local(corners)
                lo=np.minimum.reduceat(loc,starts,axis=0);hi=np.maximum.reduceat(loc,starts,axis=0)
                tested=(hi[:,0]>67.659)&(lo[:,0]<68.45)&(hi[:,1]>11.123)&(lo[:,1]<23.911)&(lo[:,2]<20.54)&(hi[:,2]>.46)
                count=int(tested.sum())
                assert count==0,count
            if key in devices:local_geom[key]=raw
            print(key,len(faces),err,flush=True)
    rows=[]
    deps=bpy.context.evaluated_depsgraph_get()
    for instance in deps.object_instances:
        if not instance.is_instance:continue
        key=instance.object.get('编号')
        if key not in devices:continue
        mat=instance.matrix_world
        x,y,h=local(np.asarray(mat.translation,dtype='d'))
        if abs(x-67.643)>.1 or not 4.85<y<29.83:continue
        edge=local(world(local_geom[key],mat))[:,1]
        l=float(edge.min());r=float(edge.max())
        rows.append([key,round(l,5),round(r,5),round(float(h),5),round(max(11.122-r,l-23.912),5)])
    rows.sort()
    expected=sorted(known['交付']['沿墙设备'])
    assert len(rows)==len(expected)==7,(rows,expected)
    assert [p[0] for p in rows]==[p[0]for p in expected]
    peak=max(abs(a-b)for x,y in zip(rows,expected)for a,b in zip(x[1:],y[1:]))
    gap=min(x[-1]for x in rows)
    assert peak<.00010 and gap>.2,(peak,gap)
    doc=dict(编辑版=blend.name,摘要=sha(blend),程序=sha(Path(__file__)),Blender=bpy.app.version_string,
        摄影网格=bpy.context.scene['哈希'],依据='读取 Blender 面角点与实际材质槽，按源面号与摄影网格逐个对照。读取依赖图已生成的机组实例。检查盒沿用嘉锡楼实墙回查。坐标单位为米。',
        对象核对=rec,实墙外突面=count,设备列=known['设备列'],沿墙设备=rows,最小设备余量米=gap,设备边缘相对摄影网格最大差米=round(peak,6))
    if SPOT.exists():assert doc==json.loads(SPOT.read_bytes())
    else:
        with SPOT.open('x',encoding='utf-8') as f:json.dump(doc,f,ensure_ascii=False,indent=1)
    print('编辑立面',len(rec),count,len(rows),gap,peak,flush=True)
if __name__=='__main__':inspect()
