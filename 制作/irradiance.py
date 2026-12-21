"""一次性光照体素烘焙。全场、拍摄区两级，高光反射与漫射的锥形查询共用。"""
import numpy as np, moderngl as gl
from pathlib import Path
from render import uniform,mat4,ortho,look,vec
class Volume:
    def __init__(self,r,dims,enabled=True):
        self.r=r;self.dims=tuple(dims) if enabled else (8,8,8)
        self.tx=r.ctx.texture3d(self.dims,4,dtype='f1')
        self.tx.build_mipmaps(max_level=5 if enabled else 2)
        self.tx.repeat_x=self.tx.repeat_y=self.tx.repeat_z=False
        self.enabled=enabled
        self.low=np.zeros(3);self.inv=np.ones(3);self.spacing=1.
        self.projection=np.eye(4)
    def description(self):
        return tuple(self.low)+(self.spacing,),tuple(self.inv)
class Probe:
    def __init__(self,r,mode=1):
        self.r=r;c=r.ctx;self.active=mode
        self.main=Volume(r,(960,1088,80),mode>0)
        self.close=Volume(r,(608,608,160),mode>1)
        if mode==0:return
        from render import GL
        code=lambda p:(GL/p).read_text(encoding='utf8')
        self.shader=c.program(vertex_shader=code('object.vert'),geometry_shader=code('voxel.geom'),fragment_shader=code('voxel.frag'))
        self.zero=c.compute_shader('''#version 430
        layout(local_size_x=8,local_size_y=8,local_size_z=4) in;
        layout(binding=0,r32ui) uniform writeonly uimage3D field;
        void main(){ivec3 u=ivec3(gl_GlobalInvocationID);if(all(lessThan(u,imageSize(field))))imageStore(field,u,uvec4(0));}
        ''')
        self.down=c.compute_shader('''#version 430
        layout(local_size_x=8,local_size_y=8,local_size_z=4) in;
        layout(binding=0,rgba8) uniform readonly image3D fromV;
        layout(binding=1,rgba8) uniform writeonly image3D toV;
        void main(){
         ivec3 p=ivec3(gl_GlobalInvocationID);
         if(any(greaterThanEqual(p,imageSize(toV))))return;
         vec4 sum=vec4(0.);
         for(int i=0;i<8;++i)sum+=imageLoad(fromV,p*2+ivec3(i&1,(i>>1)&1,(i>>2)&1));
         imageStore(toV,p,sum*.125);
        }
        ''')
        self.views=c.framebuffer([c.renderbuffer((2096,2096),components=1)])
        for b in r.batches:
            p=self.shader
            data=[(b.vb,'3f 3x 1u1','pos','mat'),(b.ib,'4f 4f /i','place','scl')]
            if 'encoded'in p:data[0]=(b.vb,'3f 3f1 1u1','pos','encoded','mat')
            b.vaos[p]=c.vertex_array(p,data,r.indices)
        self.fill(self.main,(0.,202.,0.),1.44,0)
        c.finish()
        r.note('indirect field',self.main.dims,c.error)
    def focus(self,center,width):
        if self.active<2:return
        # 提升孔洞、挑檐和临水面反射的分辨率，建筑高处可转入全域缓存
        spacing=min(.81,max(.315,width*.81/self.close.dims[0]))
        self.fill(self.close,center,spacing,1)
    def fill(self,vol,center,spacing,shadow):
        r=self.r;c=r.ctx
        from render import planes
        vol.spacing=spacing;sz=spacing*np.array(vol.dims)
        vol.low=vec((center[0]-.5*sz[0],center[1]-.5*sz[1],-3.))
        vol.inv=1./sz
        vol.tx.bind_to_image(0,read=True,write=True,level=0,format=0x8236)
        self.zero.run(*[int(np.ceil(i/j))for i,j in zip(vol.dims,(8,8,4))]);c.memory_barrier()
        p=self.shader
        c.disable_direct(0x3000)
        c.disable(gl.DEPTH_TEST|gl.CULL_FACE|gl.BLEND)
        self.views.use()
        r.color.use(0);r.leaves.use(1);r.shadow[shadow].depth_attachment.use(2)
        width=r.global_width if shadow==0 else r.close_width
        uniform(p,palette=0,foliage=1,shadow=2,unitSize=width/r.shadow[shadow].size[0],time=.5,
                sun=tuple(r.sun),voxMin=tuple(vol.low),voxInv=tuple(vol.inv))
        mat4(p,'sm',r.mat[shadow]);mat4(p,'mvp',np.eye(4))
        v=vol.low+sz*.5;eye=v+np.array([0,0,sz[2]*.5])
        clip=planes(ortho(sz[0],sz[1],0.,sz[2])@look(eye,v))
        for b in r.batches:
            if b.key=='Lakes':b.draw(p,clip,False)
            elif b.cast:b.draw(p,clip,True)
        c.memory_barrier()
        for j in range(1,6):
            vol.tx.bind_to_image(0,read=True,write=False,level=j-1,format=0x8058)
            vol.tx.bind_to_image(1,read=False,write=True,level=j,format=0x8058)
            self.down.run(*[int(np.ceil(max(1,i>>j)/b)) for i,b in zip(vol.dims,(8,8,4))]);c.memory_barrier()
        c.enable_direct(0x3000)
    def bind(self,p,base):
        loc0,inv0=self.main.description()
        loc1,inv1=self.close.description()
        self.main.tx.use(base);self.close.tx.use(base+1)
        uniform(p,farField=base,nearField=base+1,farCorner=loc0,nearCorner=loc1,farScale=inv0,nearScale=inv1,probeMode=self.active)

