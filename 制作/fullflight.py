"""《循弧入湖》单机长镜头。原尺寸逐帧曝光，多子快门，固定光空间栅格。
工作帧全局从零开始。单帧可独立恢复，不取前帧颜色。清晰玻璃连续加权，水波逐次解算。
"""
from render import (Renderer,np,gl,perspective,look,vec,unit,ortho,uniform,mat4,sequence,save,ROOT,GL,SHAPE)
from continuous_proxy import (MASTER,CUTS,Shots,FPS,TOTAL,at_frame,sha,dependencies,healthy,stat,warm,contact_plate,probe,times)
from pathlib import Path
import sys,os,json,time,math,hashlib,subprocess
import cv2
cv2.setNumThreads(2)
# 只允许针对实际连续轨道的全景镜面与近景。连续段不烘焙分镜。
FORMAT=(1920,1080)
SIZE=6144
LIT=457.728
PITCH=LIT/SIZE
SKY=2304
REF=.796
WET=.548
SHUTTER=.46
GRAIN=1.33
MARK=3.75
def signature():
    d=dependencies()
    d['制作/fullflight.py']=sha(Path(__file__))
    return d
def encode(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf8')
def digest(data):return hashlib.sha256(encode(data)).hexdigest()
def jsonout(f,data):
    f.parent.mkdir(parents=True,exist_ok=True)
    tmp=f.with_suffix(f.suffix+'.part')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
    tmp.replace(f)
def place(s):
    if type(s)==int or s.isdecimal():return int(s)
    k,i=s.split('.');f=int(i)
    assert 0<=f<CUTS[k].length
    return CUTS[k].start+f
def label(f):
    s=at_frame(f);return '%s_%03d'%(s.id,f-s.start)
class Interval:
    def __init__(self,i):
        self.t0=max(0.,(i-.58)*MARK)
        self.dur=min(TOTAL/FPS,(i+.58)*MARK)-self.t0
    def at(self,u):
        return MASTER.look(max(0.,min((TOTAL-.5)/FPS,self.t0+u*self.dur)))
class Photography(Renderer):
    def __init__(self,probes=2,scene='qishan'):
        warm()
        super().__init__(scene,FORMAT,6144,SIZE,REF,20,dome=SKY,street=WET,probes=probes,planar=4)
        assert self.doc['info']['continuousCast']['flight_frames']==TOTAL
        self.bake(1,[62.,58.,17.],LIT)
        contact_plate(self)
        self.paneTable={}
        self.baseLight=ortho(LIT,LIT,0,6200.)@look(self.sun*3100.,vec([0.,0.,0.]))
        self.ctx.finish()
        self.note('1080p 连续摄影就绪',healthy(self,True))
    def lightmap(self,cam):
        # 太阳投影始终同向，光轴深度范围也固定。两横向分量仅平移整纹素。单独移动窗口边界。
        eye,goal=map(vec,cam[:2])
        u=unit(goal-eye)
        center=eye+u*max(32.,min(126.,eye[2]*.683+43.))
        center[2]=min(39.,max(10.,center[2]))
        m=self.baseLight.copy()
        m[:2,3]=-np.rint((m[:2,:3]@center)*(.5*SIZE))*(2./SIZE)
        self.mat[1]=m;shadow=self.shadow[1]
        shadow.use();shadow.clear(depth=1.)
        self.campos=eye;self.iteration=0;self.orthographic=False
        self.draw(m,self.sun*3100.,.5,True)
    def panes(self,t):
        # 四个反射缓冲供前后两次选面的真实对称机位共用。余下窗由体素间接光补足。
        k=math.floor(t/MARK);v=t/MARK-k
        v=v*v*v*(10.+v*(-15.+6.*v))
        selected=[];amount=[]
        old=self.facets
        for i,w in ((k,1.-v),(k+1,v)):
            if w<.00001:continue
            if i not in self.paneTable:
                section=Interval(i)
                self.iteration=0
                old.choose(section,t)
                self.paneTable[i]=[tuple(float(a) for a in q) for q in old.planes[:2]]
            for plane in self.paneTable[i]:
                if plane in selected:amount[selected.index(plane)]+=w
                else:selected.append(plane);amount.append(w)
        assert len(selected)<=4
        old.planes=selected;old.needed=False
        for p in (self.light,self.glazing.shader):
            uniform(p,travelling=1,paneWeight=tuple(amount+[.0]*(4-len(amount))))
        old.shoot(MASTER.look,t)
        self.lastPlanes=(selected,amount)
    def image(self,f,spp,water,road):
        assert 0<=f<TOTAL and 1<=road<=spp and 1<=water<=spp
        t=(f+.5)/FPS
        c=self.ctx
        self.total.use();self.total.clear()
        central=MASTER.look(t)
        self.lightmap(central)
        self.contacts.move(t,central[0],central[1])
        self.panes(t)
        uniform(self.light,lockProjection=1)
        # 有限快门分成时间连续的子区间。每区间重拍反射，相邻像面样本按世界交点查对应反射相机。
        # 水岸、波纹、逆光和路面材质仍按每个像面样本分别解算。
        def camera(ti):
            eye,goal,lens=MASTER.look(ti);eye=vec(eye)
            vp=perspective(lens,self.w/self.h)@look(eye,goal)
            return vp,eye,36./(lens*self.w)
        def renderReflection(i,count,target,z):
            j=i*count//spp
            lo=(j*spp+count-1)//count
            if i!=lo:return None
            hi=((j+1)*spp+count-1)//count
            tt=t+((lo+hi)*.5/spp-.5)*SHUTTER/FPS
            m,eye,px=camera(tt)
            self.campos=eye;self.orthographic=False;self.iteration=i
            flip=np.diag([1.,1.,-1.,1.]);flip[2,3]=z*2.
            self.shade(target,m@flip,(flip@np.r_[eye,1.])[:3],tt,True,i,px*self.w/target.sz[0],False)
            target.hdr.build_mipmaps(max_level=5)
            return m
        for i,(sub,xp,yp) in enumerate(sorted(sequence(spp))):
            ti=t+sub*SHUTTER/FPS
            m,eye,px=camera(ti)
            m[0]+=m[3]*(2.*xp/self.w);m[1]+=m[3]*(2.*yp/self.h)
            w=renderReflection(i,water,self.ref,self.lake)
            if w is not None:self.waterProjection=w
            r=renderReflection(i,road,self.road,-.014)
            if r is not None:self.streetProjection=r
            self.campos=eye;self.orthographic=False;self.iteration=i
            self.shade(self.t,m,eye,ti,False,i,px,False)
            self.total.use();c.enable(gl.BLEND);c.blend_func=gl.ONE,gl.ONE
            self.t.hdr.use(0);uniform(self.add,src=0,exposure=self.exposure)
            self.quad[self.add].render(gl.TRIANGLES,vertices=3);c.disable(gl.BLEND)
        self.out.use();src=self.total.color_attachments[0];src.build_mipmaps(max_level=6)
        src.use(0)
        uniform(self.post,img=0,time=t,exposure=self.exposure,gain=1./spp,grain=GRAIN,texel=(1./self.w,1./self.h))
        self.quad[self.post].render(gl.TRIANGLES,vertices=3)
        result=np.frombuffer(self.out.read(components=3,alignment=1),np.uint8).reshape(self.h,self.w,3)[::-1].copy()
        healthy(self)
        return result

def compare(tag,probes,methods,*positions):
    """按测得的相对误差、时间和显存比较连续快门的预算。最后一组作对照。"""
    root=ROOT/'核验/实拍测试'/tag
    if (root/'拍摄.json').exists():raise FileExistsError(root)
    jobs=[list(map(int,v.split('-')))for v in methods.split(',')]
    scene=signature();r=Photography(int(probes))
    rec=dict(输入=digest(scene),光照层=int(probes),设定=jobs,硬件=r.ctx.info['GL_RENDERER'],数据=[])
    for pos in positions:
        f=place(pos);name=label(f)
        sizes=[];rgb=[]
        for spp,water,wet in jobs:
            ts=time.perf_counter()
            im=r.image(f,spp,water,wet)
            dt=time.perf_counter()-ts
            out=root/(name+'_%d-%d-%d.png'%(spp,water,wet))
            save(out,im);rgb.append(im)
            gpu=healthy(r,True)
            row=dict(帧=f,名称=name,文件=out.name,采样=[spp,water,wet],耗时=round(dt,3),设备=gpu,反射层=len(r.lastPlanes[0]),
                亮度=round(float(im.mean()),3),饱和百分比=round(float(np.mean(im.max(2)==255))*100.,4))
            sizes.append(row)
            r.note(pos,row)
        for row,im in zip(sizes,rgb):
            e=abs(im.astype(np.int16)-rgb[-1])
            row.update(MAE=round(float(e.mean()),4),P99=round(float(np.percentile(e,99)),3),
                      误差大于8百分比=round(float(np.mean(e>8))*100.,4))
        rec['数据'].extend(sizes)
        jsonout(root/'拍摄.json',rec)
    assert signature()==scene
    jsonout(root/'依赖.json',scene)
    jsonout(root/'反射点.json',r.paneTable)
if __name__=='__main__':
    assert sys.argv[1]=='compare'
    compare(*sys.argv[2:])

