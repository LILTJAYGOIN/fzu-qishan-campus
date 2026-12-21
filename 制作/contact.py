"""镜头范围内的小尺度接触与行人投影。
薄物体在粗体素中会漏掉。将车底、轮位、灯座等投影到固定世界坐标。活动人车另作一次真实深度测试。
"""
from render import np,gl,vec,uniform,mat4,planes,look,ortho
class Contacts:
    def __init__(self,r):
        self.r=r;c=r.ctx
        self.N=N=3072 if r.near else 4
        self.tx=c.texture((N,N),1,dtype='f1')
        self.tx.repeat_x=self.tx.repeat_y=False
        self.moving=[b for b in r.batches if b.anim or b.style==16]
        self.geo={a['key']:a['props'] for a in r.doc['objects']}
        from footfall import Footprints
        self.steps=Footprints(c,r.near,self.moving,self.geo)
        self.sh=c.depth_texture((2048,2048)if r.near else (4,4))
        self.sh.repeat_x=self.sh.repeat_y=False
        self.sh.compare_func='<='
        self.fb=c.framebuffer([],self.sh)
        self.fb.use();self.fb.clear()
        # 近地人体需要更密的深度样本。低角度太阳把旧图一个纹素拉成了约半米。
        self.closeN=3072 if r.near else 4
        self.near=c.depth_texture((self.closeN,)*2)
        self.near.repeat_x=self.near.repeat_y=False
        self.near.compare_func='<='
        self.raw=c.sampler(texture=self.near,repeat_x=False,repeat_y=False,filter=(gl.NEAREST,gl.NEAREST),compare_func='?')
        self.zclose=c.framebuffer([],self.near)
        self.zclose.use();self.zclose.clear()
        self.local=np.eye(4)
        self.focus((0,0),0)
    def focus(self,center,width):
        self.ok=False
        if not width:return
        size=min(720.,max(202.,width*1.056))
        self.ok=True
        self.pos=(center[0],center[1],1./size,size/self.N)
        S=self.N/size
        img=np.zeros((self.N,self.N),np.uint8)
        def spot(x,y,c,s,w,h,amount,d=.1,box=False):
            r=max(2,int((w+h+d*2.2)*S+1))
            u=(x-center[0])*S+self.N*.5-.5
            v=(y-center[1])*S+self.N*.5-.5
            l=max(0,int(u)-r);a=min(self.N,int(u)+r+1)
            t=max(0,int(v)-r);b=min(self.N,int(v)+r+1)
            if a<=l or b<=t:return
            dx=(np.arange(l,a)[None,:]-u)/S
            dy=(np.arange(t,b)[:,None]-v)/S
            uu=dx*c+dy*s;vv=-dx*s+dy*c
            if box:
                dist=np.hypot(np.maximum(0,np.abs(uu)-w),np.maximum(0,np.abs(vv)-h))
                fade=dist**2/d**2
            else:fade=(uu/(w+.14/S))**2+(vv/(h+.14/S))**2
            base=img[t:b,l:a]
            values=np.minimum(255,np.exp(-fade)*amount*255).astype(np.uint8)
            np.maximum(base,values,out=base)
        for batch in self.r.batches:
            k=batch.key;meta=self.geo[k]
            if not batch.origin or batch.anim or batch.style==16:continue
            bulk=meta.get('bulk')
            kind=meta.get('plant')
            if bulk not in ('car','bike','bench','person') and not (k in ('Lantern','Walklight','Bench','Litterbin','Crossing','Bollard','Palm') or kind not in (None,'terminal','shrub','forest')):continue
            valid=(np.max(abs(batch.inst[:,:2]-np.asarray(center)[:2]),axis=1)<size*.5+3.)&(abs(batch.inst[:,2])<.27)
            for x,y,z,r,sx,sy,sz,seed in batch.inst[valid].astype(float):
                c=np.cos(r);s=np.sin(r)
                if bulk in ('car','bike'):
                    car=bulk=='car'
                    if car:spot(x,y,c,s,1.901*sx,.817*sy,.819,.424,True)
                    else:spot(x,y,c,s,.622*sx,.241*sy,.413)
                    for u,v,w in meta.get('wheels',[]):
                        spot(x+c*u*sx-s*v*sy,y+s*u*sx+c*v*sy,c,s,.217 if car else .145,.188 if car else .081,.984 if car else .842)
                elif bulk=='person':
                    spot(x,y,c,s,.301,.231,.784)
                elif k=='Bench':
                    spot(x,y,c,s,.792,.203,.492,.296,True)
                elif k=='Litterbin':
                    spot(x,y,c,s,.498,.193,.632,.146,True)
                elif kind=='herb':
                    # 低矮草茎在地面只截获约一成天光。不能用乔木根部的遮蔽半径。
                    spot(x,y,c,s,.129*sx,.093*sy,.097,.14)
                elif kind:
                    spot(x,y,c,s,.56*sx,.53*sy,.613,.18)
                else:
                    spot(x,y,c,s,.304,.289,.576)
        self.tx.write(img.tobytes(),alignment=1)
        self.tx.build_mipmaps(max_level=6)
    def move(self,t,eye=None,target=None):
        if not self.ok:return
        r=self.r;c=r.ctx;p=r.zprog
        if eye is None:self.foot=self.pos
        else:
            # 脚底贴地用 3.125 cm 网格，中心对齐世界坐标，步道落点不随镜头滑动。
            # 场地在镜头前方，低斜拍的鞋底可能在机位 45 米之外。保持采样间距，
            # 在水平轴方向前移覆盖中心，近景的鞋仍落在高精度区。
            U=vec(eye)
            if target is not None:
                d=vec(target)-U
                d=d/max(1.e-7,np.linalg.norm(d))
                U=U+d*min(24.6,15.94+max(.0,U[2])*.934)
            self.foot=(round(U[0]*32)/32.,round(U[1]*32)/32.,1./64.,64./self.steps.N)
        self.steps.update(t,self.foot)
        self.fb.use();self.fb.clear(depth=1.)
        c.enable(gl.DEPTH_TEST);c.disable(gl.CULL_FACE|gl.BLEND)
        c.depth_func='<'
        r.current=t
        r.color.use(0);r.leaves.use(1)
        uniform(p,time=t,cutPlane=(0.,0.,1.,990.),palette=0,foliage=1)
        mat4(p,'mvp',r.mat[1])
        clip=planes(r.mat[1])
        for b in self.moving:b.draw(p,clip,False)
        self.zclose.use();self.zclose.clear(depth=1.)
        pivot=vec([self.foot[0],self.foot[1],.0])
        self.local=ortho(66.,66.,0.,248.)@look(pivot+r.sun*124.,pivot)
        # 固定光平面上的网格位置。镜头动时，投影范围只平移整纹素。
        self.local[:2,3]=np.rint(self.local[:2,3]*(self.closeN*.5))*2./self.closeN
        mat4(p,'mvp',self.local)
        clip=planes(self.local)
        for b in self.moving:b.draw(p,clip,False)
        c.disable(gl.DEPTH_TEST)
    def bind(self,p):
        self.tx.use(20);self.sh.use(21);self.steps.hd.use(24)
        self.near.use(25);self.raw.use(26)
        mat4(p,'actorVP',self.local)
        uniform(p,localShadow=25,localDepth=26)
        uniform(p,stepsMap=24,trackOcclusion=20,actorShadow=21,footPos=self.foot if self.ok and hasattr(self,'foot')else (.0,.0,.0,.0),contactPos=self.pos if self.ok else (0.,0.,0.,0.))

