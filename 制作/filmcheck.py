"""用编码后的视频复验 PTS、逐帧运动和局部亮度跳变。以可复核的候选位置辅助肉眼看，不将运动残差当作闪烁率。"""
from pathlib import Path
import json,csv,subprocess,sys,hashlib
import numpy as np
import cv2
cv2.setNumThreads(4)
ROOT=Path(__file__).resolve().parents[1]
def tracking(name,path=None,n=None):
    if path is None:
        path=ROOT/'验收/样片'/(name+'.mp4')
        manifest=json.loads(path.with_suffix('.json').read_text('utf8'))
        summary=manifest['decode']
        n=manifest['count']
        assert n==int(summary['nb_read_frames'])
        assert (summary['width'],summary['height'])==(1920,1080)
    else:
        summary=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',str(path)]))['streams'][0]
        assert int(summary['nb_frames'])==n and name.isalnum()
    width,height=summary['width'],summary['height']
    assert (width,height)in ((1920,1080),(1280,720))and summary['r_frame_rate']=='24/1'
    target=ROOT/'核验/连续帧'/name
    target.mkdir(exist_ok=True,parents=True)
    pts=json.loads(subprocess.check_output(['ffprobe','-v','error','-threads','3','-select_streams','v','-show_frames','-show_entries','frame=best_effort_timestamp_time','-of','json',str(path)]))
    clock=np.array([float(q['best_effort_timestamp_time']) for q in pts['frames']])
    assert len(clock)==n
    # 0、1、2 帧，根据中间帧反向、正向光流取邻帧值。去掉遮挡和低相关区域。
    W,H=960,540
    grid=np.stack(np.meshgrid(np.arange(W),np.arange(H)),2).astype(np.float32)
    valid=(grid[:,:,0]>=7)&(grid[:,:,0]<W-7)&(grid[:,:,1]>=7)&(grid[:,:,1]<H-7)
    def warp(field,d):
        return cv2.remap(field,grid+d,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    def pair(A,B):
        def solve(A,B):
            return dis.calc(A,B,None)
        f=solve(A,B)
        b=solve(B,A)
        def agree(f,b):
            d=f+warp(b,f)
            return valid&((d*d).sum(axis=2)<.822)
        return f,b,agree(f,b),agree(b,f)
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
    dis.setFinestScale(1)
    rows=[];prev=None;old=None;oldpair=None;sums=[]
    def decode():
        with subprocess.Popen(['ffmpeg','-v','error','-nostdin','-threads','3','-filter_threads','2','-i',str(path),'-an','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'],stdout=subprocess.PIPE)as p:
            while True:
                raw=p.stdout.read(width*height)
                if not raw:break
                sums.append(hashlib.blake2s(raw,digest_size=12).hexdigest())
                yield cv2.resize(np.frombuffer(raw,'u1').reshape(height,width),(W,H),interpolation=cv2.INTER_AREA)
            if p.wait():raise IOError(path)
    for i,cur in enumerate(decode()):
        if i and i%1000==0:print(name,i,n,flush=True)
        if i>0:now=pair(prev,cur)
        if i>1:
            f,b=now[0],oldpair[1]
            ok=now[2]&oldpair[3]
            a=warp(old,b).astype(np.float32)
            c=warp(cur,f).astype(np.float32)
            changes=abs(prev-(a+c)*.5)
            mov=np.hypot(*f.transpose(2,0,1))*2
            a0=changes[ok]
            mm=mov[ok]
            assert len(mm)>3000,i
            val=np.where(ok,changes,0.)
            # 分格约 80 × 72 原像素，保留残差最大的格及其中心
            scores=val.reshape(15,36,24,40).mean(axis=(1,3))
            y,x=np.unravel_index(scores.argmax(),scores.shape)
            row=[i-1,round(float(prev.mean()),4),round(float(np.mean(ok)),4),*np.round(np.percentile(mm,[50,90,99]),3).tolist(),round(float(a0.mean()),3),round(float(np.percentile(a0,99)),3),round(float((a0>10.).mean()*100),3),40+80*int(x),36+72*int(y),round(float(scores.max()),3)]
            rows.append(row)
        old,prev=prev,cur
        if i>0:oldpair=now
    assert len(sums)==n
    P=np.array(rows)
    out=dict(filename=path.name,frames=n,fps=24,source_size=[width,height],units='原片解码，960 × 540 双向估计，坐标和运动折算为 1920 × 1080 像素。残差用于定位复看片段。',duplicate_luma=n-len(set(sums)),pts_max_error_sec=round(float(np.max(np.abs(clock-np.arange(n)/24))),7),
        flow_median_px_per_frame=round(float(np.median(P[:,3])),2),flow_p90_frame_median=round(float(np.median(P[:,4])),2),
        mean_midpoint_abs_error=round(float(P[:,6].mean()),3),worst_global=sorted(rows,key=lambda a:-a[6])[:3],
        worst_cell=sorted(rows,key=lambda a:-a[-1])[:4],max_mean_luma_step=round(float(abs(np.diff(P[:,1])).max()),4))
    (target/'复验.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
    with (target/'逐帧.csv').open('w',encoding='utf-8-sig',newline='')as stream:
        w=csv.writer(stream)
        w.writerow(['中间帧(从0计)','亮度均值','光流有效占比','运动中位数px','运动90分位px','运动99分位px','双向亮度残差均值','双向亮度残差99分位','残差超10占比%','高残差区中心X','高残差区中心Y','该区残差均值'])
        w.writerows(rows)
    print(name,n,out['duplicate_luma'],out['pts_max_error_sec'],out['flow_median_px_per_frame'],out['mean_midpoint_abs_error'],out['worst_cell'][0],flush=True)
if __name__=='__main__':
    if sys.argv[1:2]==['--route']:
        path,tag,n=sys.argv[2:]
        tracking(tag,ROOT/path,int(n))
    else:
        for item in sys.argv[1:]:tracking(item)

