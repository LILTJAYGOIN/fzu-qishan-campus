"""实体透明窗板。沿相机深度从远到近，使用已照明的场景与主立面反射。
只收集无实例的真实单片玻璃面。标识、深度检验、反射取景沿用原通道。
"""
import numpy as np
import moderngl as gl
from render import uniform,mat4
class Glass:
    def __init__(self,r,program):
        self.r=r
        self.parts=[]
        self.shader=program('window','window')
        self.vao=None
        self.enabled=True
    def add(self,key,faces,mask):
        p=faces[mask].astype('f8')
        if not len(p):return False
        n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        norm=np.linalg.norm(n,axis=1)
        p=p[norm>.000001]
        n=n[norm>.000001]/norm[norm>.000001,None]
        if not len(p):return False
        b=np.zeros((len(p),4,10),'f4')
        b[:,:,:3]=p;b[:,:,3:6]=n[:,None,:]
        b[:,:,6:8]=[[0.,0.],[1.,0.],[1.,1.],[0.,1.]]
        c=p.mean(axis=1)
        role=np.where((c[:,2]>12.)&(key=='N01'),1.,2. if key=='J01' else 3. if key=='T04Roof' else 4. if key=='N02' else .0)
        b[:,:,8]=(np.sin(c@np.array([10.413,47.721,113.655]))*9741.89%1.)[:,None]
        b[:,:,9]=role[:,None]
        self.parts.append(b)
        return True
    def bake(self):
        if not self.parts:return
        b=np.concatenate(self.parts)
        self.parts.clear()
        self.center=b[:,:,:3].mean(1)
        c=self.r.ctx
        self.ib=c.buffer(reserve=len(b)*6*4,dynamic=True)
        self.vb=c.buffer(b.tobytes())
        self.vao=c.vertex_array(self.shader,[(self.vb,'3f 3f 2f 1f 1f','coord','faceN','st','variance','role')],self.ib)
        self.target=c.framebuffer([self.r.t.hdr],self.r.t.z)
        self.target.depth_mask=False
        self.r.note('透明单片',len(b))
    def compose(self,vp,eye,px):
        if self.vao is None:return
        r=self.r;p=self.shader;c=r.ctx
        # 主通道保留不透明深度。这里仅测试深度，不改后面室内的可见性。
        order=np.argsort(-(self.center@vp[3,:3]),kind='stable').astype('u4')
        self.ib.write((order[:,None]*4+np.array([0,1,2,0,2,3],'u4')).tobytes())
        self.target.use()
        c.enable(gl.BLEND|gl.DEPTH_TEST)
        c.depth_func='<'
        c.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
        r.sky.use(0);r.noise.use(1)
        uniform(p,sky=0,noiseTex=1,eye=tuple(eye),sun=tuple(r.sun),viewparam=(px,1.),haze=r.haze,mirrorPass=0,isOrtho=0)
        mat4(p,'vp',vp)
        r.probe.bind(p,2)
        r.facets.bind(p,4,False)
        if r.facets.planes:
            for k in ('planeClip','planeEq'):
                p[k].write(r.facets.camera[k])
        self.vao.render(gl.TRIANGLES,vertices=len(order)*6)
        c.disable(gl.BLEND|gl.DEPTH_TEST)
        r.t.frame.use()
