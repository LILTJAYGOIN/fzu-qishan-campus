"""Blender 原生节点。位置以米为单位，保留实景素材文件及源参数。
仅作编辑、换材质和离线摄影的辅助预览。与 gl 目录的逐像素着色不承诺一致。
"""
import bpy
import numpy as np
from math import pi,atan2
from mathutils import Vector
from pathlib import Path
from palette import leafmap
BASE=Path(__file__).resolve().parents[1]/'工程'
def linear(x):
    return tuple((y/255./12.92 if y<10.31475 else ((y/255.+.055)/1.055)**2.4)for y in x)+(1.,)
def scalar(c):return tuple(max(.0,float(v)) for v in c)
def new(t,k,x,y,label=''):
    q=t.nodes.new(k)
    q.location=(x,y)
    if label:q.label=label
    return q
def edge(t,src,so,dst,di):
    t.links.new(src.outputs[so],dst.inputs[di])
def feed(t,socket,obj):
    if hasattr(obj,'node'):t.links.new(obj,socket)
    else:socket.default_value=obj
def multiply(t,a,b,at,fac=1.,mode='MULTIPLY'):
    mix=new(t,'ShaderNodeMixRGB',*at)
    mix.blend_type=mode
    mix.inputs[0].default_value=fac
    feed(t,mix.inputs[1],a)
    feed(t,mix.inputs[2],b)
    return mix.outputs[0]
def scaled(t,p,f,x,y):
    a=new(t,'ShaderNodeVectorMath',x,y)
    a.operation='SCALE'
    feed(t,a.inputs[0],p)
    a.inputs['Scale'].default_value=f
    return a.outputs[0]
def texture(t,img,p,x,y,box=False):
    tex=new(t,'ShaderNodeTexImage',x,y)
    tex.image=img
    if box:tex.projection='BOX';tex.projection_blend=.232
    feed(t,tex.inputs[0],p)
    return tex
def mapped(k,name):
    if k==1:return ('grey_plaster_02',4.722)
    if k==2:return ('concrete_wall_004',6.1)
    if k==5:return ('worn_asphalt' if name=='road'else 'aerial_asphalt_01',6.381)
    if k==6:return ('leafy_grass' if name in ['ground','hedges','grassdark'] else 'grass_ground',4.382)
    if k==8:
        if name in ['paver','tile','pavement','plaza']:return ('concrete_pavement',4.62)
        if name in ['mooring','retaining']:return ('concrete_moss',2.834)
        return ('concrete_floor_worn_02',3.8)
    if k==10:return ('forest_leaves_03',109.)
    if k==12:
        if name in ('topsoil','fallen','fallen2','slip','sprout','mulch'):return ('forest_leaves_03',2.56)
        return ('japanese_camphor_bark',2.327)
    if k==18:return ('rock_face',3.531)
class Paint:
    def __init__(self,meta):
        self.mat=meta['materials']
        self.garments=meta['info'].get('garments',[])
        self.index={}
        self.images={}
    def image(self,path,raw=False):
        f=BASE/path
        if f not in self.images:
            if not f.is_file():raise FileNotFoundError(f)
            im=bpy.data.images.load(str(f),check_existing=True)
            if raw:im.colorspace_settings.name='Non-Color'
            self.images[f]=im
        return self.images[f]
    def get(self,i,outfit=None):
        if (i,outfit)not in self.index:self.index[(i,outfit)]=self.material(i,outfit)
        return self.index[(i,outfit)]
    def material(self,i,outfit):
        name,r,g,b,k,rough,met=self.mat[i]
        c=linear([r,g,b])
        m=bpy.data.materials.new('%03d · '%i+(name if outfit is None else '同学 '+str(outfit+1)))
        m['ID']=i;m['材质类别']=k;m['标称色']=f'#{r:02x}{g:02x}{b:02x}'
        m.diffuse_color=c
        m.roughness=rough;m.metallic=met
        m.use_nodes=True
        t=m.node_tree
        t.nodes.clear()
        u=new(t,'ShaderNodeBsdfPrincipled',200,230,'原生预览')
        out=new(t,'ShaderNodeOutputMaterial',588,229)
        edge(t,u,0,out,0)
        u.inputs['Roughness'].default_value=rough;u.inputs['Metallic'].default_value=met
        pigment=c
        if k==9:
            uv=new(t,'ShaderNodeUVMap',-1020,120)
            tex=texture(t,self.image('叶簇'+str(leafmap(i))+'.png',True),uv.outputs[0],-797,163)
            alpha=tex.outputs['Alpha']
            edge(t,tex,'Alpha',u,'Alpha')
            m.surface_render_method='DITHERED'
            m.use_transparency_overlap=False
            rgb=new(t,'ShaderNodeSeparateColor',-466,175,'叶片明暗')
            edge(t,tex,'Color',rgb,0)
            pigment=multiply(t,tuple(x*1.78 for x in c[:3])+(1.,),rgb.outputs[0],(-219,250))
            # 叶背接透射支路，沿用相同的叶缘遮罩
            trans=new(t,'ShaderNodeBsdfTranslucent',174,-524)
            trans.inputs[0].default_value=tuple(a*b for a,b in zip(c,(1.354,1.71,1.318,1.)))
            mx=new(t,'ShaderNodeMixShader',589,12)
            strength=new(t,'ShaderNodeMath',273,-694)
            strength.operation='MULTIPLY'
            strength.inputs[1].default_value=.335
            t.links.new(alpha,strength.inputs[0])
            edge(t,strength,0,mx,0);edge(t,u,0,mx,1);edge(t,trans,0,mx,2)
            out.location=(827,165);edge(t,mx,0,out,0)
        elif k in (22,24):
            if outfit is not None:
                uv=new(t,'ShaderNodeUVMap',-762,245)
                tex=texture(t,self.image('部件/服装/'+self.garments[outfit]+'.jpg'),uv.outputs[0],-489,225)
                pigment=tex.outputs['Color']
            else:
                tex=new(t,'ShaderNodeVertexColor',-267,231)
                tex.layer_name='涂色'
                pigment=tex.outputs[0]
        elif k==7:
            u.inputs['IOR'].default_value=1.333
            u.inputs['Transmission Weight'].default_value=.214
            u.inputs['Coat Weight'].default_value=.25
            u.inputs['Coat Roughness'].default_value=.118
            coords=new(t,'ShaderNodeTexCoord',-1025,294)
            short=new(t,'ShaderNodeTexNoise',-745,268,'细波')
            short.inputs['Scale'].default_value=4.08;short.inputs['Detail'].default_value=3.4
            long=new(t,'ShaderNodeTexNoise',-747,-136,'涌浪')
            long.inputs['Scale'].default_value=.718;long.inputs['Detail'].default_value=1.68
            for node in [short,long]:edge(t,coords,'Object',node,0)
            height=multiply(t,long.outputs[0],short.outputs[0],(-440,218),.395,'ADD')
            normal=new(t,'ShaderNodeBump',-156,184)
            normal.inputs['Strength'].default_value=.362
            normal.inputs['Distance'].default_value=.037
            t.links.new(height,normal.inputs['Height']);edge(t,normal,0,u,'Normal')
        elif k in (3,16,20,21):
            u.inputs['Coat Weight'].default_value=.421
            u.inputs['Coat Roughness'].default_value=.116
            u.inputs['IOR'].default_value=1.524
            u.inputs['Transmission Weight'].default_value=.789 if k==20 else .171
        elif k==11 or name in ('warmbulb','lit','lampglass'):
            u.inputs['Emission Color'].default_value=c
            u.inputs['Emission Strength'].default_value=1.85 if k==11 else 2.691
        elif mapped(k,name):
            typ,span=mapped(k,name)
            p='表面/'+typ
            coords=new(t,'ShaderNodeTexCoord',-1362,270,'相对物体坐标 · 米')
            q=scaled(t,coords.outputs['Object'],1./span,-1141,311)
            tex=texture(t,self.image(p+'_diff_1k.jpg',True),q,-907,332,True)
            h=texture(t,self.image(p+'_rough_1k.jpg',True),q,-896,-43,True)
            relief=texture(t,self.image(p+'_nor_gl_1k.jpg',True),q,-892,-391,True)
            # 辅助法线图，使用物体空间分量作微表面高度扰动，保留斜面投影
            sep=new(t,'ShaderNodeSeparateColor',-581,-416)
            edge(t,relief,0,sep,0)
            mod=multiply(t,tex.outputs[0],(1.932,1.932,1.932,1.),(-601,297))
            pigment=multiply(t,c,mod,(-354,297),.453 if k not in (5,6) else .685)
            rm=new(t,'ShaderNodeMapRange',-338,-94)
            rm.inputs['To Min'].default_value=rough*.49;rm.inputs['To Max'].default_value=min(.997,rough*1.301)
            edge(t,h,0,rm,0);edge(t,rm,0,u,'Roughness')
            bump=new(t,'ShaderNodeBump',-104,-375,'粗糙石面或树皮')
            bump.inputs['Strength'].default_value=.348
            bump.inputs['Distance'].default_value=.009 if k not in (6,12) else .037
            edge(t,sep,0,bump,'Height')
            normal=bump.outputs[0]
            if k in (1,2,8)and name not in ('dialGranite','mooring','retaining','curb','plinth','roof','roofdark','rooflight','step'):
                uv=new(t,'ShaderNodeUVMap',-927,736)
                seams=new(t,'ShaderNodeTexBrick',-683,752,'分缝参考')
                seams.offset=.5 if k==1 else 0.
                seams.offset_frequency=2
                seams.inputs['Scale'].default_value=1.
                seams.inputs['Brick Width'].default_value=.221 if k==1 else 1.13 if k==2 else 1.361
                seams.inputs['Row Height'].default_value=.063 if k==1 else .607 if k==2 else .908
                seams.inputs['Mortar Size'].default_value=.00365 if k==1 else .0071
                seams.inputs['Mortar Smooth'].default_value=.41
                seams.inputs['Color1'].default_value=(.944,.948,.942,1.)
                seams.inputs['Color2'].default_value=(.742,.733,.7,1.)
                seams.inputs['Mortar'].default_value=(.167,.151,.152,1.)
                edge(t,uv,0,seams,0)
                pigment=multiply(t,pigment,seams.outputs[0],(-92,503),.712)
                b2=new(t,'ShaderNodeBump',-335,777)
                b2.inputs['Distance'].default_value=.009;b2.inputs['Strength'].default_value=.34
                t.links.new(normal,b2.inputs['Normal']);edge(t,seams,0,b2,'Height')
                normal=b2.outputs[0]
            t.links.new(normal,u.inputs['Normal'])
        feed(t,u.inputs['Base Color'],pigment)
        return m
    def light(self,scene,group):
        sky=bpy.data.worlds.new('雨霁 · 云层')
        scene.world=sky;sky.use_nodes=True
        t=sky.node_tree;t.nodes.clear()
        st=new(t,'ShaderNodeTexCoord',-671,0)
        rot=new(t,'ShaderNodeMapping',-451,0)
        rot.inputs['Rotation'].default_value=(.0,-.15,pi-2*pi*.7009277-atan2(.337,-.94))
        rot.inputs['Scale'].default_value=(1.,-1.,1.428)
        edge(t,st,'Generated',rot,0)
        tex=new(t,'ShaderNodeTexEnvironment',-209,0)
        tex.image=self.image(next(BASE.glob('*puresky*.hdr')))
        edge(t,rot,0,tex,0)
        bg=new(t,'ShaderNodeBackground',64,0);bg.inputs['Strength'].default_value=.584
        edge(t,tex,0,bg,0);out=new(t,'ShaderNodeOutputWorld',331,0);edge(t,bg,0,out,0)
        light=bpy.data.lights.new('傍晚日光',type='SUN')
        light.energy=3.712;light.color=(1.,.713,.447);light.angle=.0223
        sun=bpy.data.objects.new('西北偏西 · 太阳',light)
        group.objects.link(sun)
        sun.location=(-130.,230.,228.)
        sun.rotation_euler=Vector((.94,-.337,-.218)).to_track_quat('-Z','Y').to_euler()

