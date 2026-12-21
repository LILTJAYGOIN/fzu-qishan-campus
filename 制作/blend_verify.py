"""在另一个 Blender 后台进程只读复查。按图纸坐标、相机、实例、着装、步相分别检查。"""
import bpy,sys,json,hashlib,zipfile,io
from pathlib import Path
from collections import Counter
from math import pi
import numpy as np
from mathutils import Vector
arguments=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
basefolder=Path(__file__).resolve().parents[1]
srcfolder=(basefolder/arguments[2]).resolve() if len(arguments)>2 else Path(__file__).resolve().parent
if not srcfolder.is_relative_to(basefolder) or not (srcfolder/'cameras.py').is_file():raise ValueError(srcfolder)
sys.path.insert(0,str(srcfolder))
from cameras import CUTS,Shots,TOTAL,FPS
from motion import Paths
root=Path(__file__).resolve().parents[1]
engineer=root/'工程'
def array(attr,k,w):
    v=np.empty((len(attr),w),'f4')
    attr.foreach_get(k,v.reshape(-1))
    return v
def verify(file,source):
    s=bpy.context.scene
    assert bpy.app.background and s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1.
    assert (s.frame_start,s.frame_end,s.render.fps,s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1,TOTAL,24,1920,1080,100)
    summary=dict(file=file.name,reader=bpy.app.version_string,units='m',start=1,end=TOTAL,fps=FPS,objects=len(bpy.data.objects),collections=len(bpy.data.collections))
    issues=[]
    def must(cond,info):
        if not cond:issues.append(str(info))
    images=[]
    for i in bpy.data.images:
        if i.source!='FILE':continue
        f=Path(bpy.path.abspath(i.filepath)).resolve()
        must(f.is_file()and f.is_relative_to(engineer) and i.filepath.startswith('//'),('贴图',f))
        images.append(i.filepath)
    summary.update(images=len(images),relative=sorted(images))
    summary['materials']=len(set(a.name for a in bpy.data.materials if 'ID'in a))
    meta=engineer/source
    sha=hashlib.sha256(meta.read_bytes()).hexdigest()
    must(sha==s['哈希'],'场景源校验不符')
    summary['sha']=sha
    with zipfile.ZipFile(meta)as z:
        def get(n):return np.load(io.BytesIO(z.read(n+'.npy')),allow_pickle=False)
        doc=json.loads(z.read('scene.json'))
        items={r['key']:r for r in doc['objects']}
        info=doc['info']
        paths=Paths(info['motion'])
        index={o['编号']:o for o in bpy.data.objects if o.type=='MESH'and '编号'in o and len(o.data.polygons) and '放置号'not in o}
        layers={o['编号']:o for o in bpy.data.objects if o.type=='MESH' and '编号'in o and not len(o.data.polygons)}
        actors={(o['编号'],o['放置号']):o for o in bpy.data.objects if '放置号'in o}
        singles={k:v for k,v in index.items() if not items[k]['props'].get('template')}
        expected=set(items) if '测试'not in file.stem else set(index)
        must(set(index)==expected,('未建',sorted(expected-set(index))))
        selected=sorted(index)
        summary.update(model_groups=len(index),fixed=len(singles),placements=len(layers),actors=len(actors),
                       independent_buildings=len([k for k in singles if items[k]['props'].get('kind')=='building']))
        diff=[];pointcounts=0;deviation=0.;model_error=[]
        load={k:get(k+'_i').astype(float) for k in selected if items[k]['instances']}
        for k in selected:
            it=items[k]
            ob=index[k]
            p=array(ob.data.vertices,'co',3)
            low=p.min(axis=0)+np.array(ob.location)
            high=p.max(axis=0)+np.array(ob.location)
            diff.append((round(float(np.max(abs(np.r_[low-it['low'],high-it['high']]))),6),k))
            must(diff[-1][0]<.002,('坐标',k,diff[-1][0]))
            must(len(ob.data.materials)>0,('材质',k))
            if k not in load:continue
            r=load[k]
            if it['props'].get('pose'):
                must(all((k,j)in actors for j in range(len(r))),('运动实例',k))
                continue
            if k not in layers:issues.append(('布置',k));continue
            a=layers[k]
            n=len(a.data.vertices)
            pointcounts+=n
            must(n==len(r),('点数',k))
            if n!=len(r):continue
            loc=array(a.data.vertices,'co',3)
            angles=array(a.data.attributes['姿态'].data,'vector',3)[:,2]
            scale=array(a.data.attributes['大小'].data,'vector',3)
            err=max(abs(loc-r[:,:3]).max(),abs(np.deg2rad(r[:,3])-angles).max(),abs(r[:,4:7]-scale).max())
            deviation=max(deviation,float(err))
            must(err<.0001,('变换',k,err))
            must(a.modifiers[0].properties.inputs['Socket_2']['value']==ob,('原型',k))
        dg=bpy.context.evaluated_depsgraph_get()
        count=Counter()
        for x in dg.object_instances:
            if x.is_instance and '编号'in x.object:count[x.object['编号']]+=1
        for k,a in layers.items():must(count[k]==(0 if a['轻量显示'] else len(load[k])),('视窗',k,count[k],len(load[k])))
        summary.update(geometry_bounds_max_m=max(diff),instance_points=pointcounts,instance_value_max=deviation,live_instances=sum(count.values()))
        marks=[];M=0.;N=0.;L=0.
        main=s.camera
        single=main.get('镜号')=='连续主线'
        cameras=sum(o.type=='CAMERA'for o in s.objects)
        if single:
            from cameras import MASTER
            must(cameras==1 and main['起帧']==1 and main['尾帧']==TOTAL,'连续摄影机数量或范围')
            must(info['continuousCast']['flight_frames']==TOTAL,'摄影机与出场时序不同')
            # 读取磁盘重开的动画曲线，每个采样都与摄影源比照。
            frames=range(1,TOTAL+1)
            samples=np.array([MASTER((f-.5)/FPS)for f in frames])
            errors={}
            for owner,path,axis,ref in [
                (main,'location',0,samples[:,0]),(main,'location',1,samples[:,1]),(main,'location',2,samples[:,2]),
                (main,'rotation_euler',0,samples[:,4]+pi/2),(main,'rotation_euler',2,samples[:,3]-pi/2),
                (main.data,'lens',0,samples[:,5]),(main.data,'dof.focus_distance',0,samples[:,6])]:
                action=owner.animation_data.action
                fc=next(c for layer in action.layers for strip in layer.strips for bag in strip.channelbags
                        for c in bag.fcurves if c.data_path==path and c.array_index==axis)
                measured=np.fromiter((fc.evaluate(f)for f in frames),float,count=TOTAL)
                err=float(np.max(abs(measured-ref)))
                errors[path+str(axis)]=err
                must(err<(.000002 if path=='rotation_euler'else .000085),('曲线',path,axis,err))
            summary.update(sampled_frames=TOTAL,channel_errors=errors,marker_switches=sum(m.camera!=None for m in s.timeline_markers))
        for marker in sorted(s.timeline_markers,key=lambda m:m.frame):
            if single:
                camera=main;k=marker.name.split()[0];shot=CUTS[k]
                must(shot.start+1==marker.frame and marker.camera is None,('定位点与相机',k))
            else:
                camera=marker.camera;k=camera['镜号'];shot=CUTS[k]
                must(shot.start+1==marker.frame and shot.end==camera['尾帧'],('出入帧',k))
            mid=shot.start+shot.length//2+1
            s.frame_set(mid)
            must(s.camera==camera,('机位切换',k))
            eye,at,lens=shot(shot.seconds(shot.length//2))
            ray=(Vector(at)-Vector(eye)).normalized()
            m=float((Vector(eye)-camera.location).length)
            n=float(((camera.matrix_world.to_quaternion()@Vector((0.,0.,-1.)))-ray).length)
            d=abs(lens-camera.data.lens)
            must(m<.0005 and n<.0001 and d<.0001,('相机',k,m,n,d))
            M=max(m,M);N=max(n,N);L=max(d,L)
            marks.append((k,mid,round(m,7),round(n,8),round(d,7)))
        if '测试'not in file.stem:must(len(marks)==len(Shots),'时间线定位点数量')
        summary.update(cameras=cameras,markers=len(marks),position_m=M,aim_vector=N,lens_mm=L,checking=marks)
        actionchecks=[]
        poses=engineer/(arguments[1]if len(arguments)>1 else info['actors']['source'])
        summary['motion_source']=str(poses.relative_to(engineer))
        with np.load(poses)as zact:
            assert zact['digest'].item()==info['actors']['digest']
            body={}
            for key,ob in actors.items():
                name=items[key[0]]['props']['pose']
                if name not in body:body[name]=zact[name]
                if name+'s'in zact and name+'s'not in body:body[name+'s']=zact[name+'s']
            for tick in [1,CUTS['5b'].start+49,CUTS['8b'].start+23,CUTS['8f'].start+41,TOTAL]:
                s.frame_set(tick);dg=bpy.context.evaluated_depsgraph_get()
                seconds=(tick-.5)/FPS
                for (k,j),ob in actors.items():
                    props=items[k]['props'];a=load[k][j];seed=float(a[7]);action=props['pose'];d=props['stride']
                    wait=0.
                    if props['style']==16:
                        pose=np.r_[a[:3],a[3]*pi/180.]
                        phase=(seed+seconds/d)%1.
                    else:
                        anim=dict(items[k]['anim'])[j]
                        pose=paths.pose(anim,seconds)
                        phase=paths.phase(anim,seconds,float(a[4]),d,seed)
                        if props['style']==10:wait=paths.standby(anim,seconds)
                    base=body[action];prec=len(base)*phase
                    idx=int(prec);f=prec-idx
                    test=np.arange(0,base.shape[1],498)
                    predicted=base[idx,test,:3].astype(float)*(1.-f)+base[(idx+1)%len(base),test,:3]*f
                    if wait>.0:predicted=predicted*(1.-wait)+body[action+'s'][test,:3]*wait
                    e=ob.evaluated_get(dg)
                    pp=np.array([e.data.vertices[int(n)].co[:]for n in test])
                    vert=float(np.max(np.linalg.norm(pp-predicted,axis=1)))
                    place=float(np.linalg.norm(np.array(pose[:3])-np.asarray(e.location)))
                    yaw=abs((e.rotation_euler[2]-pose[3]+pi)%(2*pi)-pi)
                    actionchecks.append((vert,place,yaw,k,j,tick))
                    must(vert<.009 and place<.005 and yaw<.003,('人物',k,j,tick,'形体/位置/转角',round(vert,6),round(place,6),round(yaw,6)))
        warnings=[(ob.name,m.message)for ob in s.objects for q in ob.modifiers if q.type=='NODES' for m in q.node_warnings]
        must(not warnings,('节点',warnings[:4]))
        summary.update(tested_actor_frames=len(actionchecks),max_local_vertex_m=max(actionchecks,default=(0,))[0],
              max_translation_m=max([a[1] for a in actionchecks]or[0.]),max_yaw_rad=max([a[2]for a in actionchecks]or[0.]),
              worst=sorted(actionchecks,reverse=True)[:5],issues=issues)
    f=root/'核验/工程'/(file.stem+('-历史重开.json' if len(arguments)>1 else '-重开.json'))
    f.write_text(json.dumps(summary,ensure_ascii=False,indent=1),'utf8')
    print({k:v for k,v in summary.items() if k not in ['relative','checking','worst','issues']})
    print('问题',len(issues),issues[:6])
    if issues:raise RuntimeError(f'检查失败 {f}')
if __name__=='__main__':
    verify(Path(bpy.data.filepath),sys.argv[sys.argv.index('--')+1] if '--'in sys.argv else bpy.context.scene['共用网格'])

