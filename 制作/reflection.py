"""主立面反射。在单个镜头内预选固定玻璃平面，逐帧对称拍摄。
非主面与大角度偏离的画面仍由辐射体素覆盖。全程使用同一个场景与实际镜头。
"""
import os
from render import np,gl,unit,vec,f32,look,perspective,uniform
NMAX=5
class Facet:
    def __init__(self,r,limit=4):
        self.r=r;self.needed=True
        self.limit=min(limit,NMAX) if r.reflect and r.near else 0
        ctx=r.ctx
        w,h=r.ref.sz if self.limit else (4,4)
        self.tex=ctx.texture_array((w,h,max(1,self.limit)),4,dtype='f2')
        self.tex.repeat_x=self.tex.repeat_y=False
        self.tex.build_mipmaps(max_level=5 if self.limit else 1)
        self.planes=[]
        self.copyShader=ctx.compute_shader('''#version 430
          layout(local_size_x=16,local_size_y=16)in;
          layout(binding=0,rgba16f) uniform writeonly image2DArray results;
          uniform sampler2D src;
          uniform int layer;
          void main(){
            ivec2 p=ivec2(gl_GlobalInvocationID.xy);
            if(any(greaterThanEqual(p,textureSize(src,0))))return;
            vec3 rgb=texelFetch(src,p,0).rgb;
            imageStore(results,ivec3(p,layer),vec4(clamp(rgb,vec3(.0),vec3(7.)),1.));
          }
        ''')
        self.W=w;self.H=h
    def sample(self,cam,t):
        r=self.r
        eye,target,lens=cam[:3]
        eye=vec(eye)
        vp=perspective(lens,r.w/r.h)@look(eye,target)
        target=r.road if r.street else r.ref
        target.g.use()
        target.g.clear(0.,0.,0.,0.,depth=1.)
        r.campos=eye;r.orthographic=False
        r.draw(vp,eye,t)
        w,h=target.sz
        step=max(1,round(w/341))
        arr=np.frombuffer(target.color.read(alignment=1),np.uint8).reshape(h,w,4)[::step,::step,:]
        use=arr[:,:,3]
        mask=((use==24)|((use>=27)&(use<=39)))|(use==254)|(use==127)|(use==128)|(use==int(r.glass_index))
        y,x=np.nonzero(mask)
        if not len(x):return np.empty((0,6))
        x=x*step;y=y*step
        sample=np.frombuffer(target.norm.read(alignment=1),np.uint8).reshape(h,w,4)[y,x,:3]/127.5-1
        nr=sample/np.linalg.norm(sample,axis=1,keepdims=True)
        z=np.frombuffer(target.z.read(alignment=1),np.float32).reshape(h,w)[y,x].astype(float)
        q=np.array([(x+.5)/w*2.-1,(y+.5)/h*2.-1,z*2.-1,np.ones_like(x)])
        p=np.linalg.inv(vp)@q;p=(p[:3]/p[3]).T
        far=np.linalg.norm(p-vec(eye),axis=1)
        use=np.abs(nr[:,2])<.072
        use&=far<286.
        nr=nr[use];p=p[use];far=far[use]
        if not len(nr):return np.empty((0,6))
        nr[:,2]=0
        nr=nr/np.linalg.norm(nr,axis=1,keepdims=True)
        cost=(-nr*(p-vec(eye))).sum(1)/far
        val=(.27+.73*np.clip(cost*1.1,0.,1.))*(1.-.76*np.clip((far-80.)/206.,0.,1.))
        count=(h//step)*(w//step)
        return np.stack([np.arctan2(nr[:,1],nr[:,0]),p[:,0],p[:,1],val/count,far,cost],axis=1)
    def choose(self,cam,t):
        self.needed=False
        self.planes=[]
        if not self.limit:return
        if hasattr(cam,'at'):
            dat=np.concatenate([self.sample(cam.at(v),cam.t0+v*cam.dur) for v in (.028,.317,.58,.785,.97)])
            dat[:,3]*=.2
        else:dat=self.sample(cam(t)if callable(cam)else cam,t)
        # 透射玻璃单独合成，采样不透明颜色时没有门扇。室内近景按门厅记录加入可见门平面。
        centre=cam.at(.5)if hasattr(cam,'at')else cam(t)if callable(cam)else cam
        eye,goal=map(vec,centre[:2])
        for hx,hy,hz,w,c,s,h,depth in self.r.halls:
            if depth>=0:continue
            n=vec((s,-c,0.))
            root=vec((hx,hy,hz+1.46))+n*.208
            delta=eye-root
            d=float(np.linalg.norm(delta))
            if d>39. or d<.01 or np.dot(n,delta)<.36:continue
            if np.dot(unit(goal-eye),-delta/d)<.092:continue
            self.planes.append((*n,-float(np.dot(root,n))))
            if len(self.planes)>=self.limit:return
        if len(dat)<5:return
        az,x,y,score,dist,cost=dat.T
        ortho=np.round(az*200.).astype(int)
        options=[]
        for a in np.unique(ortho):
            selected=ortho==a
            if score[selected].sum()<.000832:continue
            th=np.mean(az[selected])
            c,s=np.cos(th),np.sin(th)
            vals=(x*c+y*s)[selected]
            weights=score[selected]
            groups=np.floor(vals/.54).astype(int)
            for g in np.unique(groups):
                mask=(groups>=g-1)&(groups<=g+1)
                v=weights[mask].sum()
                if v<.00071:continue
                d=np.average(vals[mask],weights=weights[mask])
                others=np.abs(vals-d)<.89
                v=weights[others].sum();d=np.average(vals[others],weights=weights[others])
                options.append((v,(c,s,0,-d)))
        for importance,plane in sorted(options,reverse=True):
            if importance<.00131 or len(self.planes)>=self.limit:break
            if any(np.dot(plane[:3],q[:3])>.9993 and abs(plane[3]-q[3])<1.28 for q in self.planes):continue
            self.planes.append(plane)
        if self.planes and os.environ.get('FZU_PLANES',''):r=self.r;r.note('反射',np.round(self.planes,3))
    def bind(self,prog,idx,mirror=False):
        self.tex.use(idx);uniform(prog,panes=idx,nPlanes=0 if mirror else len(self.planes))
    def shoot(self,cam,t):
        r=self.r
        eye,aim,lens=(cam(t) if callable(cam) else cam)[:3]
        if lens<0:
            self.planes=[];return
        if self.needed:self.choose(cam,t)
        if not self.planes:return
        eye=vec(eye)
        r.campos=eye;r.orthographic=False;r.iteration=0
        base=perspective(lens*.907,r.w/r.h)@look(eye,aim)
        mats=np.zeros((NMAX,4,4),dtype='f')
        norms=np.zeros((NMAX,4),dtype='f')
        for j,plane in enumerate(self.planes):
            n=vec(plane[:3]);delta=plane[3]
            mat=np.eye(4);mat[:3,:3]-=2.*n[:,None]*n[None,:]
            mat[:3,3]=-2.*n*delta
            vp=base@mat;refeye=(mat@np.r_[eye,1.])[:3]
            mats[j]=vp.T
            norms[j]=plane
            cutPlane=(*n,delta-.92)
            r.shade(r.ref,vp,refeye,t,True,0,36/(self.W*lens*.907),False,cutPlane=cutPlane)
            r.ref.hdr.use(0)
            uniform(self.copyShader,src=0,layer=j)
            self.tex.bind_to_image(0,read=False,write=True)
            self.copyShader.run((self.W+15)//16,(self.H+15)//16,1)
            r.ctx.memory_barrier()
        self.tex.build_mipmaps(max_level=5)
        self.camera={'planeEq':norms.tobytes(),'planeClip':mats.tobytes()}
        r.light['planeEq'].write(self.camera['planeEq'])
        r.light['planeClip'].write(self.camera['planeClip'])

