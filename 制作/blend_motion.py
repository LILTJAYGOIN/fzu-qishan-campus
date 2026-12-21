"""Blender 时间线和几何节点。一步一圈，绑定实际弧长，动作数据在工程内，不依赖运行时脚本。"""
from math import pi
from pathlib import Path
import numpy as np
import bpy
from cameras import Shots,TOTAL,FPS,MASTER
from blend_material import new,edge
from motion import Paths
def curve(owner,key,index,frames,data,group=''):
    d=owner.animation_data_create()
    if d.action is None:
        d.action=bpy.data.actions.new('运动 · '+owner.name)
    c=d.action.fcurve_ensure_for_datablock(owner,key,index=index,group_name=group)
    pts=c.keyframe_points
    pts.add(len(frames))
    pts.foreach_set('co',np.column_stack((frames,data)).astype('f4').reshape(-1))
    linear=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
    pts.foreach_set('interpolation',np.full(len(pts),linear,'i4'))
    c.update()
def cameras(scene,col,only=None):
    d=bpy.data.cameras.new('旗山 · 36 mm 片幅')
    d.sensor_fit='HORIZONTAL';d.sensor_width=36;d.clip_start=1.12;d.clip_end=17420.
    d.display_size=.865;d.passepartout_alpha=1.
    ob=bpy.data.objects.new('循弧入湖 · 连续主线',d)
    col.objects.link(ob)
    ob.rotation_mode='XYZ';ob['镜号']='连续主线';ob['起帧']=1;ob['尾帧']=TOTAL
    ob['轨迹']='制作/controls.py · 统一米制坐标。时标不切相机。'
    ob['入镜对象']=' '.join(dict.fromkeys(k for s in Shots for k in s.watch))
    F=np.arange(-5,TOTAL+7)
    q=np.asarray([MASTER((i-.5)/FPS) for i in F])
    for j in range(3):curve(ob,'location',j,F,q[:,j],'位置')
    curve(ob,'rotation_euler',0,F,q[:,4]+pi/2,'云台')
    curve(ob,'rotation_euler',2,F,q[:,3]-pi/2,'云台')
    curve(d,'lens',0,F,q[:,5],'焦距')
    curve(d,'dof.focus_distance',0,F,q[:,6],'合焦参考')
    for s in Shots:
        if not only or s.id in only:scene.timeline_markers.new(s.id+' · '+s.title,frame=s.start+1)
    scene.camera=ob
    return [ob]
def table():
    return {s.id:s for s in Shots}
def group(name):
    t=bpy.data.node_groups.new(name,'GeometryNodeTree')
    t.interface.new_socket(name='几何体',in_out='INPUT',socket_type='NodeSocketGeometry')
    t.interface.new_socket(name='几何体',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    src=new(t,'NodeGroupInput',-1152,0)
    dst=new(t,'NodeGroupOutput',851,0)
    return t,src,dst
def pin(t,node,pin,val):
    if hasattr(val,'node'):t.links.new(val,node.inputs[pin])
    else:node.inputs[pin].default_value=val
def calc(t,op,a,b,x,y):
    node=new(t,'ShaderNodeMath',x,y)
    node.operation=op
    pin(t,node,0,a)
    if b is not None:pin(t,node,1,b)
    return node.outputs[0]
def instancer():
    """一套点分布。按点修改旋转、比例，或直接在编辑模式移动点。"""
    t,src,dst=group('旗山 · 按点放置')
    part=t.interface.new_socket(name='原型',in_out='INPUT',socket_type='NodeSocketObject')
    light=t.interface.new_socket(name='仅在视图显示点位',in_out='INPUT',socket_type='NodeSocketBool')
    src.location=(-591,181)
    ob=new(t,'GeometryNodeObjectInfo',-275,6,'共享原型')
    edge(t,src,1,ob,'Object')
    ob.inputs['As Instance'].default_value=True
    draw=new(t,'GeometryNodeInstanceOnPoints',136,238)
    edge(t,src,0,draw,'Points');edge(t,ob,'Geometry',draw,'Instance')
    for i,(key,slot)in enumerate([('姿态','Rotation'),('大小','Scale')]):
        a=new(t,'GeometryNodeInputNamedAttribute',-263,-231-181*i,key)
        a.data_type='FLOAT_VECTOR'
        a.inputs['Name'].default_value=key
        if i==0:
            q=new(t,'FunctionNodeEulerToRotation',-29,-149,'弧度')
            edge(t,a,'Attribute',q,0);edge(t,q,0,draw,slot)
        else:edge(t,a,'Attribute',draw,slot)
    v=new(t,'GeometryNodeIsViewport',-52,494)
    w=new(t,'FunctionNodeBooleanMath',149,509);w.operation='AND'
    edge(t,src,2,w,0);edge(t,v,0,w,1)
    sw=new(t,'GeometryNodeSwitch',509,255,'视图简化')
    sw.input_type='GEOMETRY'
    edge(t,w,0,sw,'Switch');edge(t,draw,0,sw,'False')
    edge(t,src,0,sw,'True');edge(t,sw,0,dst,0)
    dst.location=(806,258)
    return t,part.identifier,light.identifier
def points(ob,prototype,gn,light):
    t,key,show=gn
    mod=ob.modifiers.new('布置 · 编辑点位','NODES')
    mod.node_group=t
    mod.properties.inputs[key]['value']=prototype
    mod.properties.inputs[show]['value']=bool(light)
def mix(t,x,y,f,a,b):
    q=new(t,'ShaderNodeMix',x,y)
    q.data_type='VECTOR'
    for idx,value in [(0,f),(4,a),(5,b)]:pin(t,q,idx,value)
    return q.outputs[1]
def clip(name,store,action,base,link):
    """每个人可独立调整动画快慢，不同实例共享同一套局部坐标表。近景交谈用 96 个姿态，化院行走 160 个姿态，紫金楼转向用 288 个姿态，常规动作沿用 32 个姿态。"""
    atlas=store[action]
    n,len0=atlas.shape[:2]
    P=atlas[:,:,:3].astype('f4')
    wait=action+'s'in store
    if wait:P=np.concatenate([P,store[action+'s'][None,:,:3]],axis=0)
    assert len(base.data.vertices)==len0
    data=bpy.data.meshes.new(action+' · 坐标表')
    data.vertices.add(len0*len(P))
    data.vertices.foreach_set('co',np.ascontiguousarray(P).ravel())
    data.update()
    table=bpy.data.objects.new(name+' · 动作点表',data)
    table['样本']=n;table['每相顶点']=len0
    table.hide_render=True;table.display_type='BOUNDS'
    link.objects.link(table)
    t,src,dst=group(name+' · 动作')
    # 姿态曲线存放在独立控制器的变换通道。依赖图会在换帧之前将其传给所有实例。
    handle=t.interface.new_socket(name='步相控制器',in_out='INPUT',socket_type='NodeSocketObject')
    src.location=(-2367,273)
    drive=new(t,'GeometryNodeObjectInfo',-2121,154,'步相控制器')
    separate=new(t,'ShaderNodeSeparateXYZ',-1863,181,'X 累计步相，Y 等待')
    edge(t,src,1,drive,'Object');edge(t,drive,'Location',separate,0)
    ob=new(t,'GeometryNodeObjectInfo',-974,801,'坐标表')
    ob.inputs['Object'].default_value=table
    pos=new(t,'GeometryNodeInputPosition',-698,553)
    idn=new(t,'GeometryNodeInputIndex',-902,-399,'网格原始序号')
    frac=calc(t,'FRACT',separate.outputs[0],None,-1594,0)
    f=calc(t,'MULTIPLY',frac,n,-1393,0)
    b=calc(t,'FLOOR',f,None,-1207,-147)
    a=calc(t,'FRACT',f,None,-1207,99)
    other=calc(t,'ADD',b,1.,-1193,-334)
    nextf=calc(t,'MODULO',other,n,-990,-253)
    def sample(row,y):
        offset=calc(t,'MULTIPLY',row,len0,-699,y)
        idx=calc(t,'ADD',offset,idn.outputs[0],-517,y)
        sm=new(t,'GeometryNodeSampleIndex',-337,y+57)
        sm.data_type='FLOAT_VECTOR';sm.domain='POINT'
        edge(t,ob,'Geometry',sm,'Geometry');edge(t,pos,0,sm,'Value')
        pin(t,sm,'Index',idx)
        return sm.outputs['Value']
    q1=sample(b,224);q2=sample(nextf,-83)
    value=mix(t,-59,271,a,q1,q2)
    if wait:
        standing=sample(n,-384)
        value=mix(t,187,155,separate.outputs[1],value,standing)
    final=new(t,'GeometryNodeSetPosition',534,371,'动画变形')
    edge(t,src,0,final,'Geometry')
    pin(t,final,'Position',value);edge(t,final,0,dst,0)
    dst.location=(791,371)
    return t,handle.identifier,link,wait
def reduce_curves(x,tol):
    # 只去掉真正处在两点连线上的冗余位置。最大误差由各通道的 tol 控制。
    stack=[(0,len(x)-1)];picked={0,len(x)-1}
    q=x/np.asarray(tol)
    while stack:
        i,j=stack.pop()
        if j-i<2:continue
        u=np.arange(i+1,j)[:,None]
        err=np.max(abs((u-i)*(q[j]-q[i])/(j-i)+q[i]-q[i+1:j]),axis=1)
        idx=np.argmax(err)
        if err[idx]<=1.:continue
        k=i+1+int(idx)
        picked.add(k);stack.extend([(i,k),(k,j)])
    return np.array(sorted(picked))
def play(ob,anim,row,props,paths,gn):
    n=props['style'];t,key,link,wait=gn
    mod=ob.modifiers.new('步相 · 与轨迹同步','NODES');mod.node_group=t
    control=bpy.data.objects.new('相位 · '+ob.name,None)
    control['曲线']='X 累积步相，Y 等待。单位为步态周期，非平面位置。'
    control.empty_display_size=.031
    link.objects.link(control)
    mod.properties.inputs[key]['value']=control
    seed=float(row[7]);stride=float(props['stride'])
    ob['动作']=props['pose'];ob['初相']=seed;ob['尺度']=float(row[4]);ob['步长或周期']=stride
    if n==16:
        frames=np.array([1,TOTAL])
        curve(control,'location',0,frames,seed+(frames-.5)/FPS/stride,'交谈')
        return
    assert anim is not None
    ob['路径']=anim[0]
    ts=(np.arange(TOTAL)+.5)/FPS
    if len(anim)>4:
        name,v,o,dy,a,b,r=anim
        begin=(a-r-o)/v;end=(b+r-o)/v
        if begin>=ts[-1]or end<=ts[0]:sel=np.array([0,TOTAL-1])
        else:
            keep=np.flatnonzero((ts>=begin-.12)&(ts<=end+.12))
            sel=np.unique(np.r_[0,keep,TOTAL-1])
    else:sel=np.arange(TOTAL)
    out=np.array([(*paths.pose(anim,u),paths.progress(anim,u)/(float(row[4])*stride)+seed,paths.standby(anim,u)) for u in ts[sel]])
    out[:,3]=np.unwrap(out[:,3])
    # 非活动区间前后只留常值关键帧。各区间分别按真实帧间距化简。
    if len(sel)<TOTAL:
        t0=max(0,int(sel[1])-1);t1=int(sel[-2])+1
        if len(sel)==2:m=np.array([0,1])
        else:
            i0=0 if t0==0 else 1
            j0=len(sel)if t1>=TOTAL-1 else len(sel)-1
            m=np.unique(np.r_[0,i0+reduce_curves(out[i0:j0],(.001,.001,.001,.0018,.00043,.002)),len(sel)-1])
    else:m=reduce_curves(out,(.001,.001,.001,.0018,.00043,.002))
    frames=1+sel[m]
    for j in range(3):curve(ob,'location',j,frames,out[m,j],'轨迹')
    curve(ob,'rotation_euler',2,frames,out[m,3],'沿线朝向')
    curve(control,'location',0,frames,out[m,4],'步相')
    if wait:curve(control,'location',1,frames,out[m,5],'等待')

