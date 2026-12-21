"""1080p 样段检查。一次只验一个镜头内的一段。直接取相机各帧中心时刻。"""
from render import Renderer,save,ROOT,GL,SHAPE
from cameras import CUTS,FPS
from bench import stat
import time,subprocess,json,sys,hashlib,os
from pathlib import Path
import numpy as np
def identity():
    def sha(file):return hashlib.sha256(file.read_bytes()).hexdigest()
    files=[SHAPE/n for n in ('qishan.zip','步态.npz','湿度分布.npz','水域.npz')]+sorted(GL.glob('*.*'))+[GL.parent/(n+'.py') for n in ('render','finishes','palette','clearglass','motion','contact','footfall','reflection','irradiance','hydrophytes','cameras','camera_ref','controls','skyway','flightcast','lift','camera_arc','reel','porchlight','hillside')]+[GL.parent/'data/terrain.npz']
    return {f.relative_to(ROOT).as_posix():sha(f)for f in files if f.is_file()}
def writer(path,w,h,fps,crf=11,preset='fast',format='yuv420p'):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():raise FileExistsError(path)
    return subprocess.Popen(['ffmpeg','-v','error','-nostdin','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-framerate',str(fps),'-i','pipe:0','-vf',f'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format={format}','-c:v','libx264','-crf',str(crf),'-threads','5','-preset',preset,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart','-g',str(fps*2),'-n',str(path)],stdin=subprocess.PIPE)
def probe(path,n):
    j=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate,codec_name,pix_fmt,color_space,color_range,duration,nb_read_frames','-of','json',str(path)]))['streams'][0]
    if int(j['nb_read_frames'])!=n:raise ValueError((path,j,n))
    return j
def warm():
    free,c,u=stat()
    if 0<free<1670 or c>84:raise RuntimeError(('GPU status MB/°C/%',free,c,u))
def build():
    warm()
    return Renderer('qishan',(1920,1080),6144,4096,.755,18,dome=2560,street=.525,probes=2,planar=4)
def clip(name,k,start,count,spp,dst='工作台/走片'):
    s=CUTS[k]
    assert 0<=start<s.length and 0<count<=144 and start+count<=s.length
    path=ROOT/dst/(name+'.mp4')
    if path.exists():raise FileExistsError(path)
    t=time.perf_counter();rec=dict(scene=identity(),shot=s.config(),first=start,count=count,spp=spp,prior=stat(),timings=[])
    r=build()
    r.bake(1,s.center,s.width);r.ctx.finish()
    rec.update(prepare=time.perf_counter()-t,allocated=stat())
    p=writer(path,1920,1080,FPS)
    try:
        for i in range(count):
            t0=time.perf_counter()
            ti=s.seconds(i+start)
            rgb=r.frame(s,ti,spp)
            p.stdin.write(np.ascontiguousarray(rgb).data)
            error=r.ctx.error
            if error!='GL_NO_ERROR':raise RuntimeError(error)
            row=dict(frame=i+start,time=round(ti,6),render=round(time.perf_counter()-t0,3),value=round(float(rgb.mean()),2))
            if i%8==0 or i==count-1:
                row['gpu']=g=stat()
                r.note(k,i,count,row)
                if 85<=g[1]:time.sleep(5.)
                if 88<=g[1]:raise RuntimeError(('overheat',g))
            rec['timings'].append(row)
            if i in (0,count//2,count-1):save(path.with_name(name+f'_{start+i:03d}.png'),rgb)
            if i%8==0:path.with_suffix('.json').write_text(json.dumps(rec,ensure_ascii=False,indent=1),'utf8')
    finally:
        p.stdin.close()
        status=p.wait()
    if status:raise RuntimeError(status)
    rec['decode']=probe(path,count)
    rec['total']=time.perf_counter()-t
    path.with_suffix('.json').write_text(json.dumps(rec,ensure_ascii=False,indent=1),'utf8')
    r.note(path,rec['decode'])
if __name__=='__main__':clip(sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]),*sys.argv[6:])
