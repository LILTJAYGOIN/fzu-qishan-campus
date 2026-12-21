"""在空白后台进程生成可编辑场景，拒绝覆盖已有工程。命令见docs/BUILD.md。"""
import sys,json,io,zipfile,time,gc,hashlib,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
import numpy as np
from mathutils import Vector
from blend_mesh import build,pointset
from blend_material import Paint,BASE
from blend_motion import instancer,points,clip,play,cameras,FPS,TOTAL,Paths,table
ROOT=BASE.parent
def group(parent,title,hidden=False):
    col=bpy.data.collections.new(title)
    parent.children.link(col)
    if hidden:
        col.hide_render=True;col.hide_viewport=True
    return col
def label(rec):
    return rec['key']+' · '+rec['name']
def annotate(ob,rec):
    ob['编号']=rec['key'];ob['片区']=rec['zone']
    ob['原始面数']=rec['count'];ob['放置数']=rec['instances']
    for k,t in [('src','依据'),('ht','尺度'),('detail','形体级别'),('check','待核内容'),('asset','部件'),('kind','类别'),('plant','植物类型')]:
        if k in rec['props']:ob[t]=str(rec['props'][k])
def status(t0,*args):print('%.1fs'%(time.perf_counter()-t0),*args,flush=True)
def main(file,only,stem='qishan'):
    assert bpy.app.background and not bpy.data.filepath,'只在独立空白进程运行'
    if not file.is_relative_to(BASE.resolve()):raise ValueError(file)
    if file.exists():raise FileExistsError(file)
    file.parent.mkdir(parents=True,exist_ok=True)
    t0=time.perf_counter()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name='福大旗山 · 公开'
    scene.unit_settings.system='METRIC'
    scene.unit_settings.scale_length=1.;scene.unit_settings.length_unit='METERS'
    scene.render.fps=FPS;scene.render.fps_base=1.
    scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath='//机位核对/'
    scene.render.engine='CYCLES'
    scene.cycles.samples=32;scene.cycles.use_denoising=True;scene.cycles.max_bounces=5
    scene.cycles.transparent_max_bounces=14
    scene.cycles.device='CPU'
    scene.frame_start=1;scene.frame_end=TOTAL
    scene['全局尺度']='1 BU = 1 m · +X 东，+Y 北，+Z 上。地面设计高程为相对标高。'
    scene['平面变换']='u = 430 + x * .739665    v = 790 - y * .739665'
    scene['资料路径']='../README.md'
    scene['使用状态']='R4 公开编辑版，非测绘数据。'
    scene['共用网格']=stem+'.zip'
    scene['哈希']=hashlib.sha256((BASE/(stem+'.zip')).read_bytes()).hexdigest()
    camera=group(scene.collection,'00 航线与日光')
    prototypes=group(scene.collection,'90 可复用部件',True)
    motion=group(scene.collection,'91 动作源点',True)
    zones={}
    gn=instancer()
    stats=[]
    with zipfile.ZipFile(BASE/(stem+'.zip')) as z:
        doc=json.loads(z.read('scene.json'))
        assert doc['units']=='m'
        info=doc['info']
        scene['相对水位']=float(info['water_z'])
        paint=Paint(doc)
        paint.light(scene,camera)
        obj=doc['objects']
        if only:obj=[a for a in obj if a['key'] in only]
        for name in sorted(set(q['zone']for q in obj)):
            zones[name]=group(scene.collection,name)
        with np.load(BASE/info['actors']['source'])as poses:
            assert poses['digest'].item()==info['actors']['digest']
            paths=Paths(info['motion'])
            keys={}
            def get(name):return np.load(io.BytesIO(z.read(name+'.npy')),allow_pickle=False)
            for num,r in enumerate(obj):
                k=r['key'];title=label(r)
                col=zones[r['zone']]
                if num%25==0 or only:
                    status(t0,'对象',num+1,'/',len(obj),k,r['count'])
                mesh,mid=build(title,r,get,paint,poses,stats)
                ob=bpy.data.objects.new(title,mesh)
                ob.location=mid
                props=r['props']
                annotate(ob,r)
                if not props.get('template'):
                    col.objects.link(ob)
                    continue
                prototypes.objects.link(ob)
                if not r['instances']:continue
                arr=get(k+'_i').astype(float)
                if 'pose'in props:
                    action=props['pose']
                    if action not in keys:keys[action]=clip(title,poses,action,ob,motion)
                    anim=dict(r['anim'])
                    for j,row in enumerate(arr):
                        actor=bpy.data.objects.new(k+'.'+str(j).zfill(3)+' · '+r['name'],mesh)
                        col.objects.link(actor)
                        actor.location=row[:3];actor.rotation_euler[2]=np.deg2rad(row[3]);actor.scale=row[4:7]
                        actor['编号']=k;actor['放置号']=j
                        play(actor,anim.get(j),row,props,paths,keys[action])
                    continue
                data=pointset(k+' · 点位',arr)
                part=bpy.data.objects.new(title+' · 放置',data);col.objects.link(part)
                annotate(part,r)
                small=(props.get('style')in [13,14,15])
                points(part,ob,gn,small)
                part['轻量显示']=small
        status(t0,'模型就绪',len(stats),'分区',len(zones),'材质',len(paint.index),'引用',len(paint.images))
        cams=cameras(scene,camera,['1a','5b','8a','8b','8f'] if only else None)
        j=table()['8a'].start+50
        scene.frame_set(j)
        seen=scene.camera
        assert seen and seen['镜号']=='连续主线' and len(cams)==1
        for area in (ar for win in bpy.data.screens for ar in win.areas if ar.type=='VIEW_3D'):
            space=area.spaces.active
            space.clip_start=.481;space.clip_end=17000.
            space.shading.type='SOLID';space.shading.color_type='MATERIAL'
            space.shading.light='STUDIO';space.shading.show_cavity=True
            space.overlay.show_overlays=False
            space.region_3d.view_distance=76.
            space.region_3d.view_location=Vector((54.,24.,13.))
            space.region_3d.view_perspective='CAMERA'
            space.region_3d.view_camera_zoom=10.
        for v in paint.images.values():
            v.filepath='//'+Path(os.path.relpath(v.filepath,file.parent)).as_posix()
        text=bpy.data.texts.new('00 · 打开工程请先读')
        text.write("""循弧入湖　福州大学旗山校区　公开编辑版

本文件供原生编辑、改材质、查镜位和检查尺度。相机视图建议先看编号 8a，按小键盘 0 切换。开启叠加层后可选物体。
集合按地点或用途划分。原型和动作点表在 90 与 91。控制器 X 曲线控制动作相位，Y 控制等待比例。编辑放置对象的点可移动树木或车辆。近地散布默认在视图只保留点位。可取消修改器里的轻量开关。
修改建筑可按材质槽、面属性或连通部分选取。自定义属性保留编号、出处和待核项。不要更改全局原点和换算比例。
全程共用一台摄影机，时间线标记用于查找地点。位置、俯仰、偏航、焦距、参考对焦距离均为可编辑曲线。可在 制作/controls.py 调整经过各建筑的地点和时长。Blender 第 1 帧对应正片第 0 帧。
原生节点为可编辑预览。正式色彩、薄叶反射、微风、湖面波动、窗内细节和雨痕由同目录外的 制作/gl 与 render.py 解释。
请保留工程目录下的相对纹理路径。不要直接覆盖程序化主档。另存的手工修改不会自动写回生成器。
""")
        status(t0,'保存',file.name)
        bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,check_existing=False,relative_remap=False)
        data=dict(file=file.name,sha=scene['哈希'],source=stem,version=bpy.app.version_string,objects=len(bpy.data.objects),cameras=len(cams),frame=scene.frame_current,
                  frames=TOTAL,materials=len(paint.index),images=len(paint.images),size=file.stat().st_size,
                  geometry=stats,elapsed_s=round(time.perf_counter()-t0,2))
        log=ROOT/'核验/工程'
        log.mkdir(exist_ok=True,parents=True)
        (log/(file.stem+'-生成.json')).write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
        status(t0,'写入',len(stats),'组',sum(m['faces']for m in stats),'面','MB',round(data['size']/1.e6,2))
if __name__=='__main__':
    argv=sys.argv[sys.argv.index('--')+1:]
    main((BASE/(argv[0]+'.blend')).resolve(),set(argv[1:]))

