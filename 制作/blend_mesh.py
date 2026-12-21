"""将离线摄影网格还原成有独立物体中心、材质、UV 和面属性的原生网格。"""
import bpy
import numpy as np
def as_float(a):return np.ascontiguousarray(a,dtype='f4').reshape(-1)
def as_int(a):return np.ascontiguousarray(a,dtype='i4').reshape(-1)
def vertexfield(data,name,v):
    field=data.attributes.new(name,'FLOAT_VECTOR','POINT')
    field.data.foreach_set('vector',as_float(v))
def pointset(name,a):
    data=bpy.data.meshes.new(name)
    data.vertices.add(len(a))
    data.vertices.foreach_set('co',as_float(a[:,:3]))
    vertexfield(data,'姿态',np.column_stack((np.zeros((len(a),2)),np.deg2rad(a[:,3]))))
    vertexfield(data,'大小',a[:,4:7])
    data.attributes.new('色种','FLOAT','POINT').data.foreach_set('value',as_float(a[:,7]))
    data.update()
    return data
def weld(p):
    # 只合并逐位相同的空间点，保留平行窗框、错层及真实缝隙。
    positions=np.ascontiguousarray(p,dtype='f4').reshape((-1,3))
    positions[positions==.0]=.0
    uid,origin,back=np.unique(positions.view('V12').reshape(-1),return_index=True,return_inverse=True)
    return positions[origin],back.reshape(-1,4).astype('i4')
def strips(p):
    u=p[:,1]-p[:,0];v=p[:,2]-p[:,0];n=np.cross(u,v)
    n/=np.maximum(1.e-9,np.linalg.norm(n,axis=1))[:,None]
    plane=np.abs(n[:,2])>.721
    b=np.column_stack((-n[:,1],n[:,0]))
    b/=np.maximum(1.e-9,np.linalg.norm(b,axis=1))[:,None]
    uv=p[:,:,:2].copy()
    uv[~plane,:,0]=(p[~plane,:,:2]*b[~plane,None,:]).sum(-1)
    uv[~plane,:,1]=p[~plane,:,2]
    return uv
def build(name,rec,get,paint,poses,stats):
    key=rec['key'];prop=rec['props']
    v=get(key+'_p').copy()
    m=get(key+'_m').astype('i4')
    uv=get(key+'_uv') if rec.get('outfit') else None
    attr=get(key+'_a') if rec.get('attributes') else None
    # 模板与动作均采用局部原点。固定建筑的物体原点放在其底面中心。
    if prop.get('template'):center=np.zeros(3,'f4')
    else:
        center=((np.asarray(rec['low'])+rec['high'])*.5).astype('f4')
        center[2]=.0
    if 'pose'in prop:
        action=prop['pose']
        p=poses[action][0,:,:3].astype('f4')
        loops=poses[action+'i'][:,[0,1,2,2]].astype('i4')
    else:p,loops=weld(v)
    # 旧格式用最后一个重叠的角表示三角面。也兼容图纸剖分时缩到一个点的边。
    valid=loops!=np.roll(loops,1,axis=1)
    n=valid.sum(axis=1)
    keep=(n>=3)&(loops[:,0]!=loops[:,2])&(loops[:,1]!=loops[:,3])
    valid[~keep]=False
    faceid=np.nonzero(keep)[0]
    corner=loops[valid]
    count=n[keep]
    assert len(faceid) and len(corner)
    mesh=bpy.data.meshes.new(name)
    mesh.vertices.add(len(p));mesh.loops.add(len(corner));mesh.polygons.add(len(faceid))
    mesh.vertices.foreach_set('co',as_float(p-center))
    mesh.loops.foreach_set('vertex_index',as_int(corner))
    start=np.cumsum(count)-count
    mesh.polygons.foreach_set('loop_start',as_int(start))
    mesh.update(calc_edges=True)
    kind=np.array([row[4]for row in paint.mat])[m]
    # 服装与斜挎包可以共享一个人物网格，包面使用另外的顶点色。
    slots=m.copy()
    if uv is not None and 'texcoords'not in prop:
        clothes=uv[:,0,2]<-.5
        slots[clothes]=256+np.rint(-uv[clothes,0,2]-1.).astype('i4')
    values,codes=np.unique(slots[keep],return_inverse=True)
    for value in values.tolist():
        material=paint.get(186,value-256)if value>=256 else paint.get(value)
        mesh.materials.append(material)
    mesh.polygons.foreach_set('material_index',as_int(codes))
    # 可回溯到源档的面号，在次级编辑时也便于筛选同类材料。
    for attribute,values0 in [('材质编号',m[keep]),('源面',faceid)]:
        mesh.attributes.new(attribute,'INT','FACE').data.foreach_set('value',as_int(values0))
    if uv is not None and prop.get('shoot_count'):
        # 按面号可拆开同一丛里的每一根叶柄及其叶片，花蕊亦随所属茎保留。
        mesh.attributes.new('莲株','INT','FACE').data.foreach_set('value',as_int(np.floor(uv[keep,0,2])))
        mesh.attributes.new('叶龄或花瓣色阶','FLOAT','FACE').data.foreach_set('value',as_float(np.mod(uv[keep,0,2],1.)))
    if len(m) and (np.isin(kind,[1,2,8,9,25,26]).any()or uv is not None):
        st=strips(v)
        if uv is not None:st[:]=uv[:,:,:2];st[:,:,1]=1.-st[:,:,1]
        if (kind==9).any():st[kind==9]=np.array([[0.,1.],[1.,1.],[1.,0.],[0.,0.]])
        layer=mesh.uv_layers.new(name='表面',do_init=False)
        layer.uv.foreach_set('vector',as_float(st[valid]))
    if attr is not None and np.isin(kind,[22,24]).any():
        rgb=attr[:,:,3:].astype('f4')/255.
        if uv is not None and prop.get('style')==16:
            mask=(uv[:,:,2]>=.0)
            rgb[mask]=uv[mask]
        out=np.ones((len(corner),4),'f4')
        out[:,:3]=np.clip(rgb[valid],.0,1.)
        layer=mesh.color_attributes.new(name='涂色',type='BYTE_COLOR',domain='CORNER')
        layer.data.foreach_set('color_srgb',as_float(out))
    smooth=np.isin(m[keep],[96,98,141,144,145,248,242,133,134,135,222,223,224,225])
    if attr is not None:smooth|=np.isin(kind[keep],[22,24])
    if smooth.any():mesh.polygons.foreach_set('use_smooth',np.ascontiguousarray(smooth))
    # 原模型有些矩形构件共用端墙。验证时剔除无面积和完全重叠的面，并记录数量。
    fixed=mesh.validate(verbose=False,clean_customdata=False)
    mesh.update()
    if attr is not None and 'pose'not in prop and not fixed:
        nv=attr[:,:,:3][valid].astype('f4')/127.5-1.
        nv/=np.maximum(1.e-8,np.linalg.norm(nv,axis=1))[:,None]
        mesh.normals_split_custom_set(nv.tolist())
    stats.append(dict(id=key,source=len(v),faces=len(mesh.polygons),points=len(mesh.vertices),
                      duplicate_or_collapsed=len(v)-len(mesh.polygons),corrected=bool(fixed)))
    return mesh,center

