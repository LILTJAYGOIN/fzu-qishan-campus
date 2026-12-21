"""低成本预演的相邻帧采样。相同深度、相同物体、无动画、未被遮挡处才取上一帧。
每个时间点单独绘制。只用于检查运动，不参与 1080p 样片、静帧与表演验证。
"""
from render import np,gl,texture,uniform,mat4,perspective,look,GL
class Accum:
    def __init__(self,r,amount=.645):
        self.r=r
        c=r.ctx
        self.mix=amount
        self.buffer=[]
        for i in range(2):
            b=c.framebuffer([texture(c,r.sz,4,'f2'),texture(c,r.sz,2,'f1',True)])
            self.buffer.append(b)
            b.use();b.clear()
        allowed=np.zeros((len(r.batches)+1,),np.uint8)
        for b in r.batches:
            # 场景实例和材质都能否决历史。移动人物、手势与骑行者禁用。
            dynamic=b.anim or b.acting or b.style in (4,10,11,16,17)
            if not dynamic:allowed[b.obj_id]=255
        self.factor=c.texture((len(allowed),1),1,allowed.tobytes(),alignment=1)
        self.p=c.program(vertex_shader=(GL/'full.vert').read_text('utf8'),fragment_shader=(GL/'stability.frag').read_text('utf8'))
        self.quad=c.vertex_array(self.p,[])
        self.vp=None;self.n=0;self.prev=None
        self.fields=['nowColor','nowZ','material','entity','previous','previousId','allowance','kindTable']
    def finish(self,cam,t):
        r=self.r;c=r.ctx;p=self.p
        eye,focus,lens=cam(t)
        vp=perspective(lens,r.w/r.h)@look(eye,focus)
        use=self.vp is not None and abs(t-self.prev-1./24)<1.e-6
        transform=self.vp@np.linalg.inv(vp) if use else np.eye(4)
        dst=self.buffer[self.n];src=self.buffer[1-self.n]
        dst.use();c.disable(gl.DEPTH_TEST|gl.BLEND)
        for i,tex in enumerate([r.out.color_attachments[0],r.t.z,r.t.color,r.t.labels,*src.color_attachments,self.factor,r.color]):tex.use(i)
        uniform(p,**{k:i for i,k in enumerate(self.fields)},maxReuse=self.mix if use else .0)
        mat4(p,'reproj',transform)
        self.quad.render(gl.TRIANGLES,vertices=3)
        self.prev=t;self.vp=vp;self.n=1-self.n
        return np.frombuffer(dst.read(components=3,alignment=1,dtype='f1'),np.uint8).reshape(r.h,r.w,3)[::-1]

