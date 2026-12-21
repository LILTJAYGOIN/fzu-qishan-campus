"""离线米制三维渲染器。OpenGL 4.3，分区阴影、反射机位、时域分层采样。"""
import numpy as np,moderngl as gl, cv2, json, time,io,zipfile,subprocess,os,sys,math,random
from pathlib import Path
from math import sin,cos,pi,tan,radians,atan2,degrees
ROOT=Path(__file__).resolve().parents[1]
GL=ROOT/'制作/gl';OUT=ROOT/'核验/样片'
SHAPE=ROOT/'工程'
cv2.setNumThreads(3)
def save(path,im):
    path=Path(path);path.parent.mkdir(exist_ok=True,parents=True)
    params=[cv2.IMWRITE_JPEG_QUALITY,96] if path.suffix.lower()=='.jpg' else [cv2.IMWRITE_PNG_COMPRESSION,2]
    cv2.imencode(path.suffix,cv2.cvtColor(im,cv2.COLOR_RGB2BGR),params)[1].tofile(path)
def vec(a):return np.asarray(a,dtype=np.float64)
def unit(a):return a/np.linalg.norm(a)
def look(eye,target,up=(0,0,1)):
    z=unit(vec(eye)-vec(target))
    x=np.cross(up,z)
    if np.linalg.norm(x)<1e-6:x=vec([1,0,0])
    x=unit(x);y=np.cross(z,x)
    m=np.eye(4);m[:3,:3]=np.stack((x,y,z))
    m[:3,3]=-m[:3,:3]@eye
    return m
def ortho(w,h,n,f):
    a=np.diag([2/w,2/h,2/(n-f),1]);a[2,3]=(f+n)/(n-f);return a
def perspective(lens,aspect,n=1.12,f=17420.):
    x=lens/18
    return vec([[x,0,0,0],[0,x*aspect,0,0],[0,0,-(f+n)/(f-n),-2*f*n/(f-n)],[0,0,-1,0]])
def mat4(p,key,value):
    if key in p:p[key].write(np.ascontiguousarray(value.T,'f').tobytes())
def uniform(p,**kw):
    for k,v in kw.items():
        if k in p:p[k].value=v
def f32(a):return np.ascontiguousarray(a,np.float32)
def texture(ctx,size,n=4,fmt='f2',nearest=False,rep=False):
    t=ctx.texture(size,n,dtype=fmt);t.repeat_x=t.repeat_y=rep
    t.filter=(gl.NEAREST,gl.NEAREST) if nearest else (gl.LINEAR,gl.LINEAR)
    return t
def noisegen():
    rng=np.random.default_rng(654)
    def smooth(n):
        a=rng.random((n,n),dtype=np.float32)
        if n==1024:return a
        b=np.pad(a,2,'wrap')
        x=2048//n
        return cv2.resize(b,(1024+2*x,)*2,interpolation=cv2.INTER_CUBIC)[x:-x,x:-x]
    a=smooth(256);b=smooth(512)
    c=smooth(1024)
    d=sum(v*(smooth(2**(i+3))-.5) for i,v in enumerate((.32,.25,.17,.135,.092,.074,.045,.034)))+.5
    return np.uint8(np.clip(np.dstack((a,b,c,d))*255,0,255))
def upload(ctx,t,mip=True,dtype='f1'):
    h,w,c=t.shape
    tx=ctx.texture((w,h),c,np.ascontiguousarray(t).tobytes(),alignment=1,dtype=dtype)
    if mip:tx.build_mipmaps()
    return tx
def vao_vertex(p,m,style,attr=None):
    # mesh stores N quads with duplicate last vertex for triangles
    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    n/=np.maximum(1e-9,np.sqrt((n*n).sum(axis=1)))[:,None]
    q=np.empty((len(p),4,4),np.float32)
    q[:,:,:3]=p
    r=q.view('u1').reshape(len(p),4,16)
    n=np.repeat(n[:,None,:],4,axis=1)
    if np.any(m==248):
        from finishes import smooth
        smooth(p,m,n,m==248)
    if np.any(m==242):
        from finishes import stone_normals
        stone_normals(p,m,n)
    if len(p)>90000 and m[0]==96 and np.all(m==96):
        # 同一背景网格内的公共点插值法线，接通首尾环。消除倾角引起的跨面亮暗跳变。
        from finishes import sky_normals
        sky_normals(p,n)
    if style==4:
        from finishes import smooth
        smooth(p,m,n,np.isin(m,[98,141,144,145]))
    if style in (1,2,3):
        from finishes import smooth
        smooth(p,m,n)
    r[:,:,12:15]=np.clip(np.rint(n*127.5+127.5),0,255).astype('u1')
    if attr is not None:r[:,:,12:15]=attr[:,:,:3]
    r[:,:,15]=m[:,None]
    return q
def planes(matrix):
    rows=np.array([matrix[3]+t*matrix[i] for i in range(3) for t in (-1,1)])
    return rows/np.linalg.norm(rows[:,:3],axis=1)[:,None]
class Batch:
    def __init__(self,r,key,arr,m,inst=None,style=0,anim=None,cast=True,attr=None,outfit=None):
        self.obj_id=1+len(r.batches)
        self.r=r;self.key=key;self.style=style;self.anim=anim or [];self.cast=cast;self.used=True
        self.origin=inst is not None
        self.transparent=not self.origin and r.glazing.add(key,arr,m==r.glass_pane)
        self.verts=len(arr)
        if inst is None:inst=np.float32([[0,0,0,0,1,1,1,.1]])
        self.acting=r.skeletons.get(key,None)
        self.offsets=inst[:,7].copy() if self.acting else None
        self.inst=inst.copy()
        self.inst[:,3]*=np.pi/180
        # 道路的镜面裁剪在 z=0.17 m。整批荷叶摆动后仍低于该平面，提前跳过。其余视角保留。
        self.belowRoad=bool(style==4 and self.origin and np.all(self.inst[:,6]>0.) and
            np.max(self.inst[:,2]+self.inst[:,6]*float(np.max(arr[:,:,2])))+.36<.17)
        self.count=len(inst)
        self.vb=r.ctx.buffer(vao_vertex(arr,m,style,attr).tobytes())
        self.paint=r.ctx.buffer(np.ascontiguousarray(attr[:,:,3:]).tobytes())if attr is not None else None
        self.outfit=outfit is not None
        if self.outfit:
            if self.paint:self.paint.release()
            self.paint=r.ctx.buffer(np.ascontiguousarray(outfit).tobytes())
        self.ib=r.ctx.buffer(self.inst.tobytes(),dynamic=self.origin)
        if self.origin:
            self.c=self.inst[:,:3].copy()
            self.rad=np.linalg.norm(np.max(np.abs(arr),axis=(0,1)))*self.inst[:,4:7].max(axis=1)
        else:
            lo,hi=arr.min(axis=(0,1)),arr.max(axis=(0,1))
            self.c=((lo+hi)*.5)[None,:]
            self.rad=np.array([np.linalg.norm(hi-lo)*.5])
        self.vaos={}
        for prog in [r.obj,r.zprog]:
            data=[(self.vb,'3f 3f1 1u1','pos','encoded','mat'),(self.ib,'4f 4f /i','place','scl')]
            if 'encoded' not in prog:data[0]=(self.vb,'3f 3x 1u1','pos','mat')
            if self.paint and 'finish' in prog:data.append((self.paint,'3f' if self.outfit else '3f1','finish'))
            self.vaos[prog]=r.ctx.vertex_array(prog,data,r.indices,skip_errors=True)
        self.update_clock=-999.
    def advance(self,t):
        if abs(t-self.update_clock)<.0001:return
        for i,params in self.anim:
            self.inst[i,:4]=self.r.curves.pose(params,t)
            if self.acting:
                # 整数低 6 位是衣着，接着 6 位是等待比重。小数始终为骨架步相。
                stop=round(self.r.curves.standby(params,t)*63.) if self.style==10 else 0
                self.inst[i,7]=float(stop*64+1+int(self.offsets[i]*173.)%61)+self.r.curves.phase(params,t,float(self.inst[i,4]),self.acting[1],float(self.offsets[i]))
        self.c=self.inst[:,:3]
        self.update_clock=t
        if self.count<=5:self.ib.write(self.inst.tobytes())
    def draw(self,prog,clip,shadow=False):
        if not self.used or (shadow and not self.cast):return
        if self.anim and not shadow:self.advance(self.r.current)
        if self.style in (13,14,15,20):
            if shadow or self.r.orthographic:return
            maxd={13:149.,14:209.,15:93.,20:53.}[self.style]
            close=((self.c-self.r.campos)**2).sum(axis=1)<(maxd+self.rad)**2
            if not np.any(close):return
        visible=~(self.c@clip[:,:3].T+clip[:,3]<-self.rad[:,None]-.34).any(axis=1)
        if self.style in (13,14,15,20):visible&=close
        count=int(visible.sum())
        if not count:return
        if self.origin and self.count>5:
            self.ib.write(self.inst[visible].tobytes())
        else:count=self.count
        if self.acting:self.acting[0].bind_to_storage_buffer(6)
        uniform(prog,style=self.style,batchId=self.obj_id,separateGlass=int(self.transparent and self.r.separate),period=self.acting[1] if self.style==16 else 1.)
        self.vaos[prog].render(gl.TRIANGLES,vertices=self.verts*6,instances=count)
class Target:
    def __init__(self,r,sz):
        c=r.ctx;self.sz=sz
        self.color=texture(c,sz,4,'f1',True)
        self.norm=texture(c,sz,4,'f1',True)
        self.z=c.depth_texture(sz);self.z.filter=gl.NEAREST,gl.NEAREST;self.z.compare_func=''
        self.param=texture(c,sz,2,'f2',True)
        self.labels=texture(c,sz,2,'f1',True)
        self.g=c.framebuffer((self.color,self.norm,self.param,self.labels),self.z)
        self.hdr=texture(c,sz)
        self.frame=c.framebuffer([self.hdr])
class Renderer:
    def __init__(self,scene='qishan',size=(1920,1080),shsize=6144,near=4096,reflect=.65,ao=14,include=None,exposure=.83,haze=1.,dome=0,street=.53,probes=2,planar=4):
        self.t0=time.perf_counter()
        self.ctx=c=gl.create_standalone_context(require=430)
        self.note(c.info['GL_RENDERER'],size)
        c.enable_direct(0x3000) # GL_CLIP_DISTANCE0
        self.w,self.h=size;self.sz=size;self.ao=ao;self.exposure=exposure;self.haze=haze
        self.lake=-1.25;self.seen=False;self.orthographic=False;self.campos=vec((0.,0.,0.));self.iteration=0
        def code(path):
            import re
            return re.sub(r'#include "(.+?)"',lambda m:code(m[1]),(GL/path).read_text(encoding='utf-8-sig'))
        def program(v,f):
            return c.program(vertex_shader=code(v+'.vert'),fragment_shader=code(f+'.frag'))
        self.obj=program('object','object');self.zprog=program('object','shadow')
        self.light=program('full','light');self.post=program('full','post');self.add=program('full','add')
        self.quad={p:c.vertex_array(p,[]) for p in (self.light,self.post,self.add)}
        self.t=Target(self,size);self.reflect=bool(reflect)
        self.ref=Target(self,(max(8,int(self.w*reflect)),max(8,int(self.h*reflect))))
        self.street=bool(reflect and street)
        self.road=Target(self,(max(8,int(self.w*street)),max(8,int(self.h*street)))) if self.street else self.ref
        from finishes import arrays
        self.albedo,self.normals,self.soil=arrays(c)
        with np.load(SHAPE/'水域.npz')as z:self.hydro=upload(c,z['tex'])
        self.hydro.repeat_x=self.hydro.repeat_y=False
        self.out=c.framebuffer([texture(c,size,3,'f1')]);self.total=c.framebuffer([texture(c,size,4,'f4')])
        self.idle=texture(c,(8,8))
        self.sun=unit(vec([-.94,.337,.218]))
        from hillside import make as mountain_light
        self.ridges,self.demST=mountain_light(c,ROOT/'制作/data/terrain.npz',self.sun,upload)
        self.noise=upload(c,noisegen())
        files=[cv2.imdecode(np.fromfile(SHAPE/f'叶簇{i}.png','u1'),-1)[:,:,[2,1,0,3]] for i in range(20)]
        self.leaves=c.texture_array((512,512,len(files)),4,np.ascontiguousarray(files).tobytes(),alignment=1)
        self.leaves.repeat_x=False;self.leaves.repeat_y=False;self.leaves.build_mipmaps()
        self.leaves.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
        hdr=next(SHAPE.glob('*puresky*.hdr'))
        # Only the upper hemisphere is referenced. Keep wrap around the azimuth seam.
        sky=cv2.imdecode(np.fromfile(hdr,'u1'),cv2.IMREAD_UNCHANGED)[:,:,::-1].astype(np.float16)
        self.sky=upload(c,sky,True,'f2');self.sky.repeat_y=False
        self.batches=[];self.shadow=[];self.mat=[]
        self.global_width=2010.;self.close_width=0.
        for m in (shsize,max(64,near),min(4096,shsize)):
            t=c.depth_texture((m,m));t.repeat_x=t.repeat_y=False;t.compare_func='<=';t.filter=(gl.LINEAR,gl.LINEAR)
            self.shadow.append(c.framebuffer([],t));self.mat.append(np.eye(4))
        self.shadow[2].depth_attachment.compare_func=''
        self.rawShadow=c.sampler(texture=self.shadow[1].depth_attachment,repeat_x=False,repeat_y=False,filter=(gl.NEAREST,gl.NEAREST),compare_func='?')
        self.near=near
        from clearglass import Glass
        self.glazing=Glass(self,program)
        self.separate=False
        self.load(scene,include)
        self.glazing.bake()
        self.note('geometry loaded')
        self.bake(0,[0,210,3],self.global_width)
        self.bake(2,[0,210,50],1850.)
        self.dome=int(dome)
        self.visibility()
        from irradiance import Probe
        self.probe=Probe(self,probes if near else 0)
        from reflection import Facet
        self.facets=Facet(self,planar)
        from contact import Contacts
        self.contacts=Contacts(self)
        self.ctx.finish();self.note('shadows baked',self.ctx.error)
    def note(self,*args):print('%.2fs'%(time.perf_counter()-self.t0),*args,flush=True)
    def load(self,scene,include):
        with zipfile.ZipFile(SHAPE/(scene+'.zip')) as z:
            self.doc=json.loads(z.read('scene.json'))
            from motion import Paths
            self.curves=Paths(self.doc['info'].get('motion',{}))
            recs=self.doc['objects'];mt=self.doc['materials']
            self.halls=[]
            for spec in recs:
                if include and not include(spec['key']):continue
                rec=spec['props']
                for row in rec.get('hall_lighting',()):
                    self.halls.append([*row[:-1],-row[-1] if rec.get('lobby_qg') else row[-1]])
            self.hall_view=None
            from hydrophytes import generate
            self.stemfield,self.nstems=generate(self.ctx,z,self.doc,{o['key'] for o in recs if not include or include(o['key'])})
            uniform(self.light,stemCount=self.nstems)
            self.skeletons={}
            garments=self.doc['info'].get('garments')
            if garments:
                from classmates import model
                surfaces=np.stack([cv2.resize(model(k)[-1],(1024,1024),interpolation=cv2.INTER_AREA) for k in garments])
                self.garments=self.ctx.texture_array((1024,1024,len(garments)),3,surfaces.tobytes(),alignment=1)
                self.garments.build_mipmaps()
                self.garments.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
            else:self.garments=self.leaves
            self.dummy=self.ctx.buffer(bytes(16));self.dummy.bind_to_storage_buffer(6)
            cfg=self.doc['info'].get('actors')
            if cfg:
                lut={}
                with np.load(SHAPE/cfg['source']) as a:
                    assert a['digest'].item()==cfg['digest'],'运动资源与本场景不一致'
                    for it in recs:
                        props=it['props'];k=it['key']
                        if 'pose' not in props or (include and not include(k)):continue
                        key=props['pose']
                        if key not in lut:
                            atlas=a[key]
                            index=a[key+'i'][:,[0,1,2,2]]
                            assert atlas.shape[-1]==6 and atlas.dtype==np.float16 and len(index)==it['count']
                            wait=key+'s'
                            data=atlas.tobytes()
                            if wait in a:data+=a[wait].tobytes()
                            head=np.uint32([4+index.size,atlas.shape[1],atlas.shape[0],int(wait in a)])
                            lut[key]=self.ctx.buffer(head.tobytes()+index.tobytes()+data)
                        self.skeletons[k]=lut[key],props['stride']
            self.glass_index=next(i for i,m in enumerate(mt) if m[0]=='cityglass')
            self.glass_pane=next(i for i,m in enumerate(mt) if m[0]=='balustrade')
            assert len(mt)<=255
            a=np.zeros((2,256,4),np.float32)
            from palette import leafmap
            for i,(name,R,G,B,k,rm,mtl) in enumerate(mt):
                a[0,i]=R/255,G/255,B/255,k
                a[1,i,:2]=rm,mtl
                a[1,i,2:]=(leafmap(i),1.) if k==9 else (0.,0.)
            self.color=upload(self.ctx,a,False,'f4')
            from porchlight import field
            self.porchAO=field(self.ctx,z,self.near and self.ao and (not include or include('N01')))
            def get(k):return np.load(io.BytesIO(z.read(k+'.npy')),allow_pickle=False)
            n=max(r['count'] for r in recs)
            self.indices=self.ctx.buffer((np.arange(n,dtype='u4')[:,None]*4+np.array([[0,1,2,0,2,3]],np.uint32)).tobytes())
            for r in recs:
                k=r['key'];opt=r['props']
                if include and not include(k):continue
                if opt.get('template') and r['instances']==0:continue
                inst=get(k+'_i') if r['instances'] else None
                self.batches.append(Batch(self,k,get(k+'_p'),get(k+'_m'),inst,20 if opt.get('plant')=='herb' else opt.get('style',0),r.get('anim'),not opt.get('nocast',False),get(k+'_a') if r.get('attributes') else None,get(k+'_uv') if r.get('outfit') else None))
        self.note(len(self.batches),'batches',sum(b.verts*b.count for b in self.batches),'quads incl instances')
    def draw(self,vp,eye,t,shadow=False,cut=-999,cutPlane=None):
        self.current=t
        c=self.ctx;p=self.zprog if shadow else self.obj
        c.enable(gl.DEPTH_TEST);c.disable(gl.CULL_FACE|gl.BLEND)
        c.depth_func='<'
        self.color.use(0);self.leaves.use(1);self.garments.use(2);uniform(p,foliage=1,garment=2)
        uniform(p,eye=tuple(eye),time=t,cutPlane=(cutPlane if cutPlane is not None else (0.,0.,1.,-float(cut))),palette=0,subsample=self.iteration,realEye=tuple(self.campos))
        mat4(p,'mvp',vp)
        clip=planes(vp)
        if cutPlane is None and cut==.17:
            for b in self.batches:
                if not b.belowRoad:b.draw(p,clip,shadow)
        else:
            for b in self.batches:b.draw(p,clip,shadow)
        c.disable(gl.DEPTH_TEST)
    def bake(self,index,center,width=355.):
        if index==1:
            if hasattr(self,"facets"):self.facets.needed=True
            self.close_width=width if self.near else 0.
            if not self.near:return
        center=vec(center)
        d=self.sun if index!=2 else vec((0,0,1))
        radius=3100 if index!=2 else 800
        eye=center+d*radius
        self.mat[index]=ortho(width,width,0,2*radius)@look(eye,center)
        f=self.shadow[index];f.use();f.clear(depth=1.)
        self.draw(self.mat[index],eye,.5,True)
        if index==1 and hasattr(self,'probe'):self.probe.focus(center,width)
        if index==1 and hasattr(self,'contacts'):self.contacts.focus(center,width)
    def visibility(self):
        # 九个低频天光方向，几何场景静态部分一次烘焙。相机移动不滑动。
        N=max(self.dome,4)
        c=self.ctx
        self.vaoSky=c.texture_array((N,N,9 if self.dome else 1),1,dtype='f4')
        self.vaoSky.repeat_x=False;self.vaoSky.repeat_y=False
        self.vaoSky.filter=gl.LINEAR,gl.LINEAR
        self.light['domeSize'].value=self.dome
        if not self.dome:return
        loc=vec((0.,161.,7.))
        tx=c.depth_texture((N,N))
        fb=c.framebuffer([],tx)
        maps=[]
        for i in range(9):
            a=2*pi*(i%6)/6+.231 if i<6 else (i-6)*2*pi/3+.791
            b=radians(29.33 if i<6 else 63.77)
            d=vec([cos(a)*cos(b),sin(a)*cos(b),sin(b)])
            eye=loc+2125.*d
            mat=ortho(1830.,1830.,0,4250)@look(eye,loc)
            maps.append(mat.T)
            fb.use();fb.clear(depth=1.)
            self.draw(mat,eye,.0,True)
            img=fb.read(attachment=-1,components=1,dtype='f4')
            self.vaoSky.write(img,(0,0,i,N,N,1))
        self.light['skyMat'].write(f32(maps).tobytes())
        fb.release();tx.release()
    def shade(self,target,vp,eye,t,mirror,sample,px,ortho,cutPlane=None):
        target.g.use();target.g.clear(0.,0.,0.,0.,depth=1.)
        glass=self.glazing.enabled and target is self.t and not ortho and not mirror
        self.separate=glass
        self.draw(vp,eye,t,cut=(.17 if target is self.road and self.street else self.lake+.0025 if mirror else -990),cutPlane=cutPlane)
        self.separate=False
        target.frame.use()
        p=self.light
        inputs=dict(surfaceUV=target.param,scanColor=self.albedo,scanNormal=self.normals,soil=self.soil,gloss=self.idle if mirror else self.road.hdr,skyVis=self.vaoSky,col=target.color,normalTex=target.norm,depth=target.z,palette=self.color,sky=self.sky,noiseTex=self.noise,refl=self.idle if mirror else self.ref.hdr,
            sh0=self.shadow[0].depth_attachment,sh1=self.shadow[1].depth_attachment,heightTex=self.shadow[2].depth_attachment)
        for i,(k,tex) in enumerate(inputs.items()):
            if k in p:tex.use(i);p[k].value=i
        self.probe.bind(p,len(inputs))
        self.facets.bind(p,len(inputs)+2,mirror)
        self.contacts.bind(p)
        self.stemfield.bind_to_storage_buffer(5)
        self.hydro.use(22)
        (self.idle if mirror else self.ref.z).use(19)
        uniform(p,basin=22,refDepth=19)
        if not mirror:
            # 大范围连飞时，镜面子快门和主曝光按米制交点重投影。普通逐样本路径保持同步。
            mat4(p,'waterVP',getattr(self,'waterProjection',vp))
            if hasattr(self,'streetProjection'):mat4(p,'streetVP',self.streetProjection)
        self.porchAO.use(27)
        self.ridges.use(28);uniform(p,demLight=28,demST=self.demST)
        uniform(p,porchField=27)
        # 同一帧的镜面和多次曝光复用门厅参数。视点变化时才重选局部门厅。
        hall_view=tuple(eye[:2])
        if self.hall_view!=hall_view and 'hallCount' in p:
            self.hall_view=hall_view
            def distance2(a):return (a[0]-hall_view[0])**2+(a[1]-hall_view[1])**2
            table=sorted((a for a in self.halls if distance2(a)<135.*135.),key=distance2)[:12]
            p['hallCount'].value=len(table)
            if table:
                buf=np.zeros((12,8),'f4')
                buf[:len(table)]=table
                p['hallData'].write(buf.tobytes())
        self.rawShadow.use(23)
        uniform(p,cityIndex=self.glass_index,shadowDepth=23)
        localVP=np.linalg.inv(vp)
        localVP[:3]-=np.outer(eye,localVP[3])
        mat4(p,'inverseVP',localVP)
        mat4(p,'sm0',self.mat[0]);mat4(p,'sm1',self.mat[1])
        uniform(p,eye=tuple(eye),sun=tuple(self.sun),time=t,texel=(1./target.sz[0],1./target.sz[1]),viewparam=(px,1.),mirrorPass=int(mirror),occlusion=self.ao,samples=sample,isOrtho=int(ortho),
          config=(self.exposure,self.haze,self.global_width,self.close_width),lakeZ=self.lake)
        self.quad[p].render(gl.TRIANGLES,vertices=3)
        self.rawShadow.clear(23)
        if glass:self.glazing.compose(vp,eye,px)
    def ids(self):
        return np.frombuffer(self.t.labels.read(alignment=1),np.uint16).reshape(self.h,self.w)[::-1]
    def depths(self):
        z=np.frombuffer(self.t.z.read(alignment=1),np.float32).reshape(self.h,self.w)[::-1]
        return (1.12*17420.)/(17420.-z*(17420.-1.12))
    def frame(self,cam,t=0,spp=1,grain=1.7,mirror=None,central_road=False):
        c=self.ctx;self.total.use();self.total.clear()
        mirror=self.reflect if mirror is None else mirror
        shutter=(.304 if getattr(cam,"id",None) in ("1a","1b","2a") else .46)/24.
        central=cam(t) if callable(cam) else cam
        self.contacts.move(t,central[0],central[1])
        if mirror:self.facets.shoot(cam,t)
        elif self.facets.planes:self.facets.planes=[];self.facets.needed=True
        if mirror and self.street and central_road and central[2]>0:
            # 只供低成本预演。湿路另算一次快门中心反射，解决低空时湖面与路面高程不同引起的倒影错位。
            e,g,f=central[:3];e=vec(e)
            self.campos=e;self.orthographic=False;self.iteration=0
            flip=np.diag([1.,1.,-1.,1.]);flip[2,3]=-.028
            roadvp=perspective(f,self.w/self.h)@look(e,g)@flip
            self.shade(self.road,roadvp,(flip@np.r_[e,1.])[:3],t,True,0,36./(f*(self.road.sz[0]+.01)),False)
            self.road.hdr.build_mipmaps(max_level=5)
        for i in range(spp):
            sub,xp,yp=sequence(spp)[i]
            sample=cam(t+sub*shutter) if callable(cam) else cam
            eye,target,lens=sample[:3];eye=vec(eye);target=vec(target)
            orth=lens<0;aspect=self.w/self.h
            self.campos=eye;self.orthographic=orth;self.iteration=i
            if orth:
                proj=ortho(-lens,-lens/aspect,.5,7800)
                px=-lens/self.w
            else:
                proj=perspective(lens,aspect)
                px=36/lens/self.w
            vp=proj@look(eye,target)
            if spp>1:
                vp[0]+=vp[3]*(2*xp/self.w)
                vp[1]+=vp[3]*(2*yp/self.h)
            if mirror and not orth:
                R=np.diag([1.,1.,-1.,1.]);R[2,3]=2*self.lake
                self.shade(self.ref,vp@R,(R@np.r_[eye,1.])[:3],t+sub*shutter,True,i,px/((self.ref.sz[0]+.01)/self.w),False)
                self.ref.hdr.build_mipmaps(max_level=5)
                if self.street and not central_road:
                    R[2,3]=-.028
                    self.shade(self.road,vp@R,(R@np.r_[eye,1.])[:3],t+sub*shutter,True,i,px/((self.road.sz[0]+.01)/self.w),False)
                    self.road.hdr.build_mipmaps(max_level=5)
            self.shade(self.t,vp,eye,t+sub*shutter,False,i,px,orth)
            self.total.use();c.enable(gl.BLEND);c.blend_func=gl.ONE,gl.ONE
            self.t.hdr.use(0);uniform(self.add,src=0,exposure=self.exposure)
            self.quad[self.add].render(gl.TRIANGLES,vertices=3)
            c.disable(gl.BLEND)
        self.out.use()
        src=self.total.color_attachments[0];src.build_mipmaps(max_level=6)
        src.use(0)
        uniform(self.post,img=0,time=t,exposure=self.exposure,gain=1./spp,grain=grain,texel=(1./self.w,1./self.h))
        self.quad[self.post].render(gl.TRIANGLES,vertices=3)
        return np.frombuffer(self.out.read(components=3,alignment=1),np.uint8).reshape((self.h,self.w,3))[::-1]
def van(n):
    v=0.;k=.5
    while n:
        v+=(n%2)*k;n>>=1;k*=.5
    return v

from functools import lru_cache
@lru_cache(None)
def sequence(n):
    # 以同一组低差异点分配镜头内的像面和快门。三个维度分层，快门不沿像素斜走
    if n==1:return [(0.,0.,0.)]
    if n==2:return [(-.25,.25,-.25),(.25,-.25,.25)]
    # 少量样本直接排布。截取首四个 Sobol 点会把 xy 压在同一条对角线上。
    # 采用周期像面上的分散点，每个维度分层，快门取各层中心。高采样仍用原序列。
    small={
        3:((0,2,1),(1,0,2)),4:((0,3,1,2),(1,2,3,0)),
        5:((0,4,1,3,2),(1,3,4,0,2)),6:((0,5,3,2,4,1),(4,1,3,0,5,2)),
        8:((4,0,7,1,6,5,3,2),(2,6,1,3,4,7,5,0))}
    if n in small:
        return [tuple((j+.5)/n-.5 for j in p) for p in zip(range(n),*small[n])]
    from scipy.stats import qmc
    gen=qmc.Sobol(d=3,seed=1687,scramble=True)
    x=gen.random_base2(int(math.ceil(math.log2(n))))[:n]
    order=x.argsort(axis=0).argsort(axis=0)
    v=(order+.5)/float(n)-.5
    # 只在多重采样时使用。方形像素的面积积分卷积亚像素光学弥散，快门维度不变。
    if n>=16:
        from scipy.special import ndtr
        sigma=.173
        def prim(x):return x*ndtr(x/sigma)+sigma*np.exp(-.5*(x/sigma)**2)/np.sqrt(2.*np.pi)
        x=np.linspace(-1.418,1.418,4097)
        cdf=prim(x+.5)-prim(x-.5)
        v[:,1:]=np.interp(v[:,1:]+.5,cdf,x)
    return [tuple(a) for a in v]
