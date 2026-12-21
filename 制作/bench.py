"""全画幅渲染吞吐、驻留显存和温度实测。输出无损帧留给各专业复核。"""
from render import Renderer,save
from geo import *
from cameras import *
import subprocess
def stat():
    try:
        return [float(x)for x in subprocess.check_output(['nvidia-smi','--query-gpu=memory.free,temperature.gpu,utilization.gpu','--format=csv,noheader,nounits'],text=True).splitlines()[0].split(',')]
    except Exception:return [-1]*3
def test(dst,spp,keys,samples=1):
    dir=CACHE/dst;dir.mkdir(exist_ok=True,parents=True)
    t=time.perf_counter()
    gpu=stat();print('available MB, C, %',gpu)
    r=Renderer('qishan',(1920,1080),6144,4096,.755,18,dome=2560,street=.525,probes=2,planar=4)
    ret={'prior':gpu,'allocated':stat(),'init':time.perf_counter()-t,'timings':[]}
    for k in keys:
        s=CUTS[k];t=time.perf_counter()
        r.bake(1,s.center,s.width)
        r.ctx.finish()
        bake=time.perf_counter()-t
        for i in range(samples):
            f=s.length//2+i
            t=time.perf_counter()
            pic=r.frame(s,s.seconds(f),spp)
            elapsed=time.perf_counter()-t
            save(dir/f'{k}_{i:02d}.png',pic)
            obs=dict(shot=k,frame=f,spp=spp,bake=round(bake,3),render=round(elapsed,3),gl=r.ctx.error,status=stat(),planes=len(r.facets.planes))
            ret['timings'].append(obs)
            print(obs,flush=True)
            (dir/'test.json').write_text(json.dumps(ret,indent=1,ensure_ascii=False),'utf8')
if __name__=='__main__':test(sys.argv[1],int(sys.argv[2]),sys.argv[4:],int(sys.argv[3]))
