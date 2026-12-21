"""思勤湖独立短片。保持整段同步直推，按原始机位重读全幅与侧幅。"""
import sys,hashlib,json,subprocess as sp
from pathlib import Path
from 宽幅 import ROOT,fl,np,cv2,Image,install
import 合片,映色
import chamber as instr,flow_audio as audio
from scipy.signal import correlate
c=合片.c
s=instr.SR
first,end=5832,7992
length=end-first
folder=ROOT/'核验/宽银幕/思勤湖短片'
folder.mkdir(exist_ok=True)
picture=folder/'临水.mp4'
movie=ROOT/'影片/思勤湖_90秒.mp4'
track=folder/'临水.wav'
def save(p,d):
    with (folder/p).open('x',encoding='utf8')as f:json.dump(d,f,ensure_ascii=False,indent=1)
def score():
    def section(path):
        rate,t=instr.wav.read(path,mmap=True)
        assert rate==s and t.shape==(415*s,2) and t.dtype==np.float32
        return t[first*2000:end*2000].copy()
    assert not track.exists()
    previous=folder/'预混.wav'
    assert not previous.exists()
    orchard=ROOT/'剪辑/声音/F1/分轨/雨线_乐队.wav'
    bank=ROOT/'剪辑/声音/F1B/分轨/雨后_校园.wav'
    orch=section(orchard)
    air=section(bank)
    # 109 小节结束，110 小节钢琴落在升 F。延续乐队的低音和余响，
    # 用较低的 D 和竖琴泛起的 D 补成收束，不带出下一小节的旋律。
    instr.fade(orch,1.23,3.02)
    orch[int(88.775*s):]=0
    instr.fade(orch[:int(88.775*s)],0,1.22)
    instr.fade(air,.52,1.08)
    tail=orch[-s*5:]
    add=np.zeros_like(tail)
    send=np.zeros_like(tail)
    events=[]
    for t,k,n,hold,db,pan in [
        (86.876,'K',38,2.36,-28.33,-.231),
        (86.917,'H',62,1.86,-34.05,.33),
        (87.679,'K',74,1.66,-28.65,.044),
        (87.696,'H',74,1.487,-33.48,.356)]:
        x,sample,lead=instr.voice(k,n,hold,db+audio.weight[k],pan,'v1',0.)
        instr.insert(add,t-lead-85,x)
        instr.insert(send,t-lead-85,x*audio.send[k])
        events.append(dict(起音秒=t,音源=sample,音源摘要=c.sha(instr.SAMPLES/sample),音高=n,时值=hold,力度=db,声像=pan))
    # 采用相同的反射参数，只对片尾五秒计算混响。
    old=audio.blk,audio.N
    try:
        audio.blk=lambda:np.zeros_like(add)
        audio.N=len(add)
        add+=audio.reverb(send,2.046)*.919
    finally:audio.blk,audio.N=old
    tail+=instr.fade(instr.noise_filter(add,31,'high'),0,1.285)
    y=instr.fade(instr.noise_filter(orch+air,26,'high'),.036,.275)
    instr.wav.write(previous,s,y)
    base=audio.meter(previous)
    gain=-16.-base['i']
    y*=instr.db(gain)
    peak=audio.limit(y,.789,.523)
    instr.wav.write(track,s,y)
    measure=audio.meter(track)
    assert abs(measure['i']+16)<.26 and measure['tp']< -1.26 and peak/len(y)<.0075
    info=dict(原分轨={c.rel(x):c.sha(x)for x in (orchard,bank)},首秒=first/24,结束不含=end/24,新增音符=events,
        预混=base,综合增益=gain,采样=len(y),限制占比=peak/len(y),测量=measure,摘要=c.sha(track))
    save('尾奏.json',info)
    print(measure,peak/len(y))
def decorate(im,n):
    if n<19:return cv2.convertScaleAbs(im,alpha=fl.smooth(n/19.))
    if n<2017:return im
    for (_,_,x,y,sig),q in zip(fl.titles(3)[2:],[(2017,2053,2121,2151),(2035,2064,2116,2147)]):
        a=fl.env(n,q)
        if a<=0:continue
        x=122
        part=im[y:y+sig.shape[0],x:x+sig.shape[1]]
        part[:]=np.clip(part+(sig[:,:,:3]-part)*(sig[:,:,3:]*(a/255.))+.5,0,255).astype('u1')
    if n>=2123:im=cv2.convertScaleAbs(im,alpha=fl.smooth((length-1-n)/36.))
    return im
def assemble(test=False):
    folder0,p,rows,sign=c.catalog('M1',False)
    layers=合片.prepare('北翼面光','F1','check')
    start=first+2066 if test else first
    stop=start+1 if test else end
    sources=[r for r in rows if r['first']<stop and r['end']>start]
    assert sources[0]['first']<=start and sources[-1]['end']>=stop and all(a['end']==b['first']for a,b in zip(sources,sources[1:]))
    if not test:writer,cmd=c.encoder(picture,13,threads=4)
    n=start
    code=hashlib.sha256()
    try:
        for row in sources:
            assert c.finishroll(folder0,row,sign,True)
            path,meta=c.locations(folder0,row)
            with c.reader(path)as src:
                for j,item in enumerate(c.read(meta)['timings']):
                    rgb=c.frame(src)
                    i=row['first']+j
                    assert item['frame']==i and hashlib.md5(rgb).hexdigest()==item['md5']
                    if not start<=i<stop:continue
                    assert n==i
                    full=decorate(c.finish(rgb,i,3),i-first)
                    if test:
                        with (folder/'题款预览.png').open('xb')as f:Image.fromarray(full).save(f,format='PNG')
                    else:
                        code.update(hashlib.md5(full).digest())
                        writer.stdin.write(full.data)
                    n+=1
                c.done(src)
            print('湖面',n,'/',stop,flush=True)
    finally:
        if not test:
            writer.stdin.close()
            assert writer.wait()==0
    assert n==stop
    if not test:
        save('画面.json',dict(基准=sign,画面=c.match(picture,length),总帧=length,首帧=first,结束不含=end,局部修正=layers,
            调色帧摘要=code.hexdigest(),来源=[c.rel(c.locations(folder0,row)[0])for row in sources]))
def mux():
    assert c.read(folder/'画面.json')['画面']['sha256']==c.sha(picture)
    assert c.read(folder/'尾奏.json')['摘要']==c.sha(track)
    sp.run(['ffmpeg','-nostdin','-v','error','-n','-i',str(picture),'-i',str(track),'-map','0:v:0','-map','1:a:0','-map_metadata','-1',
        '-c:v','copy','-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-movie_timescale','48000','-video_track_timescale','24000',
        '-movflags','+faststart','-metadata','title=思勤湖 | 福州大学旗山校区','-metadata','comment=循弧入湖 · 三维校园短篇 | 原创配乐 雨线 · 临水',str(movie)],check=True)
def audit():
    check=c.match(movie,length)
    assert audio.packetdigest(picture)==audio.packetdigest(movie)
    meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(movie)]))
    v,a=meta['streams']
    assert a['codec_name']=='aac' and a['channels']==2 and a['sample_rate']=='48000'
    for ch in (v,a):assert float(ch['start_time'])==0 and float(ch['duration'])==90
    rate,src=instr.wav.read(track,mmap=True)
    data=sp.check_output(['ffmpeg','-v','error','-xerror','-i',str(movie),'-vn','-f','f32le','-'])
    x=np.frombuffer(data,dtype='<f4').reshape(-1,2)
    assert 0<=len(x)-len(src)<1024
    rows=[]
    for j in range(90):
        p=j*s+s//2
        for k in (0,1):
            xx=x[p-12000:p+12000,k]
            yy=src[p-12000:p+12000,k]
            coeff=correlate(xx,yy,'full')/(np.linalg.norm(xx)*np.linalg.norm(yy))
            off=np.argmax(coeff).item()-len(xx)+1
            rows.append((off,float(coeff.max())))
    offsets=max(abs(i[0])for i in rows);corr=min(i[1]for i in rows)
    measure=audio.meter(movie)
    assert offsets==0 and corr>.95 and measure['tp']< -1.
    save('短片验收.json',dict(成片=check,片长=90,音频=a['codec_name'],声道=a['channels'],采样率=rate,尾部填充=len(x)-len(src),
        采样=len(src),对齐点=len(rows),最大偏移=offsets,最低相关=corr,测量=measure))
    print('短片复验',len(rows),offsets,corr,measure,flush=True)
if __name__=='__main__':
    for arg in sys.argv[1:]:
        {'score':score,'title':lambda:assemble(True),'film':assemble,'mux':mux,'audit':audit}[arg]()
