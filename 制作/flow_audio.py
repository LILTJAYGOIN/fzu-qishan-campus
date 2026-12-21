"""《雨线》连飞预演的声音草稿。全长和混响按摄影主线取样，用双声道表现方位与距离。
这是按场景创作的拟音与配乐，不含现场录音，也没有片名或收尾字幕。
"""
import subprocess,sys,math,hashlib,json
from pathlib import Path
import numpy as np
import scipy.signal as sg
import chamber as v
from flow_score import N,D,SR,MASTER,parts,sec,CUTS,TOTAL,FPS,target,blk,put,get,cueinfo
from mixdown import meter,limit,volcurve
from chamber import db,pan,insert,fade,noise_filter,wav
import undersound as fx
def reverb(samples,tail):
    # 早反射加三个频带的漫反射，重叠相加卷积。长片也不需要一次做全长频域变换。
    rng=np.random.default_rng(52193)
    wet=blk()
    n=round(SR*(tail*1.28))
    r=np.zeros((n,2),'f')
    t=np.arange(n,dtype='f')/SR
    for d,g,p in ((.0225,.068,-.41),(.0313,.106,.338),(.0435,.132,-.64),(.0487,.087,.191),
                   (.0678,.097,.126),(.0765,.070,-.562),(.0877,.048,-.73),(.0923,.075,-.02)):
        r[round(d*SR)]+=g*pan(p)
    r=noise_filter(r,6321.)
    for j in range(2):
        for band,duration,strength in (((107,685),tail*1.13,.155),((685,3083),tail*.828,.101),((3083,6982),tail*.609,.051)):
            a=noise_filter(rng.standard_normal(n,dtype='f'),band,'bandpass')
            a*=np.exp(-6.9078*t/duration)*np.clip((t-.044)/.047,0.,1.)
            r[:,j]+=a*(strength/np.linalg.norm(a))
    r=noise_filter(r,104,'high')
    for j in range(2):
        x=.756*samples[:,j]+.244*samples[:,1-j]
        wet[:,j]=sg.oaconvolve(x,r[:,j])[:N]
    return wet
def atmosphere(folder):
    fx.r=np.random.default_rng(1208764)
    U=fx.U=fx.r.uniform
    y=blk()
    notes=[]
    # 头尾和雨水落点。近处声源只在临水或低空进入。环绕、越桥和屋檐前后的气流由机位确定。
    anchors=[(0.,1.03),(4.8,1.34),(sec('2a'),.78),(sec('2f'),.81),(sec('3a'),.44),(sec('3b'),.43),
        (sec('4a'),.62),(sec('4c'),1.06),(sec('5a'),.91),(sec('5b'),1.06),(sec('5c')+1.,1.21),(sec('5e'),.641),
        (sec('6g'),.64),(sec('6e'),.552),(sec('7b'),.76),(sec('7c'),.94),(sec('7c')+8.,1.154),
        (sec('7d')+9.,1.208),(sec('8a'),.692),(sec('8b'),.618),(sec('dial'),.587),
        (sec('8g')+6.,1.053),(sec('8c'),.74),(sec('8d'),1.026),(sec('8e')+2.,1.19),(sec('9a')+4.,.81),
        (sec('9b'),.826),(sec('9c'),.471),(sec('9d'),.386),(D,.73)]
    knots=np.arange(TOTAL)/FPS
    path=np.array([MASTER(t)for t in knots])
    velocity=np.gradient(path,axis=0)*FPS
    speed=np.linalg.norm(velocity[:,:3],axis=1)
    turn=velocity[:,3]
    for panval in (-.767,.136,.797):
        for start in np.arange(-3.01,D,4.875):
            length=U(6.661,9.847)
            t=fx.tm(length)
            bed=fx.swell(t+start,anchors)*fx.swell(t,[(0.,0.),(1.89,1.),(length-1.965,1.),(length,0.)])
            v0=np.interp((start+3.31),knots,speed)
            p=panval-.336*np.interp((start+2.717),knots,turn)
            a=fx.wind1(length,U(83,148),U(270,536))*db(U(-59,-53))+fx.wind1(length,460,U(1117,2970))*db(U(-69,-61))
            a*=.78+.042*v0
            b=fx.wind1(length,749,U(3138,9300))*db(U(-70,-58))
            b*=np.interp(t,np.linspace(0.,length,33),U(.12,1.,33))
            b*=np.square(np.sin(t*U(.625,2.23)))
            insert(y,start,(bed*(a+b))[:,None]*pan(p))
    # 枝叶靠近镜头时的摩擦声。没有按镜头编号添加剪接音。
    for key,dt,dur,pos,gain in [('1a',.64,2.18,.31,-53),('1b',1.78,3.27,-.45,-54),('2c',1.845,2.61,-.61,-56),
            ('5b',4.47,1.799,.42,-55),('7c',6.577,3.461,-.43,-54),('7d',9.8,3.16,.43,-53),
            ('8g',8.4,3.58,-.46,-55),('8e',1.8,3.11,-.31,-53)]:
        t=fx.tm(dur)
        x=fx.wind1(dur,221,871)*.726+fx.wind1(dur,1585,6737)*.341
        x*=np.power(np.sin(t*np.pi/dur).clip(0.,1.),2.4)
        insert(y,sec(key)+dt,x[:,None]*pan(pos)*db(gain))
    put(folder,'林间风',fade(y,1.31,2.93))
    del y
    y=blk()
    # 水幕、卧龙桥、日晷与湖上倒影。缓流部分只置于湖岸，远离时降低高频。
    for key,dt,end,tail,gain,kind in [
        ('4b',2.,'4d',4.91,-56.,'湖'),('7b',15.571,'7c',4.731,-51.,'水幕'),
        ('7d',2.1,'8b',2.05,-54.,'双桥'),('8g',6.12,'8e',7.68,-53.7,'倒影'),('9a',3.4,'9b',6.3,-58.,'湖')]:
        a=sec(key)+dt;b=sec(end)+tail;l=b-a
        notes.append([round(a,3),round(b,3),kind,gain])
        t=fx.tm(l)
        for j,p in enumerate([-.641,.573]):
            x=fx.wind1(l,277,1736)*.81+fx.wind1(l,1823,7884)*.39+fx.wind1(l,94,292)*.46
            envelope=np.interp(t,np.linspace(.0,l,round(l*2.81)),U(.39,.913,round(l*2.81)))
            if kind=='水幕':
                envelope*=np.exp(-.41*(t-2.94)**2)*1.07+.246
                x+=fx.wind1(l,2944,9254)*.37
            if kind=='双桥':envelope*=.73+.893*np.exp(-.296*(t-(sec('8a')+2.95-a))**2)
            insert(y,a,fade(x*envelope,.956,1.296)[:,None]*pan(p)*db(gain))
        if kind=='水幕':continue
        x0=a+1.
        while x0<b-1.45:
            l=U(.58,1.45);t=fx.tm(l)
            spray=fx.wind1(l,426,2165)*.742+fx.wind1(l,1880,6180)*.39
            spray*=np.square(np.sin(np.pi*t/l))*np.exp(-3.17*t)
            vol=gain+U(4.4,11.7)
            p=U(-.81,.826)
            insert(y,x0,spray[:,None]*pan(p)*db(vol))
            for i in range(fx.r.integers(5,16)):
                insert(y,x0+U(.09,.644)*l,fx.drop(.096,U(610,2288),.168)[:,None]*pan(p)*db(vol+U(-12,-4)))
            x0+=U(.458,1.627)
    put(folder,'水幕与湖岸',y)
    del y
    y=blk()
    for key,dt,pos,vol,f,c in [('1a',.154,-.29,-29,961,.071),('1a',.431,-.34,-34,1356,.22),('1a',.846,.52,-36,3145,.31),
       ('1a',2.122,.07,-34.,1888,.56),('1a',4.676,-.65,-36,982,.47),('2b',.42,.21,-34.,1255,.83),
       ('2c',2.619,.31,-37,2122,.54),('4b',4.25,.33,-37,1352,.23),('4c',1.608,.53,-31.,1435,.14),('4c',1.754,.52,-36.,2452,.21),
       ('5b',5.393,-.68,-36,965,.757),('7b',16.91,.47,-36,1887,.27),('7c',1.172,-.64,-34,1045,.14),('7c',8.712,.56,-35,1859,.58),
       ('7d',12.721,-.47,-34,1487,.23),('8a',2.692,.12,-31.,1235,.11),('8b',.621,.31,-34,983,.14),('dial',.176,-.51,-31,1762,.36),
       ('8c',1.27,-.53,-29.3,912,.11),('8c',1.983,.11,-32,1299,.187),('8c',2.13,.15,-37.3,2186,.04),
       ('8d',2.786,.39,-34,1598,.12),('8e',4.227,.54,-32.5,1310,.16),('9a',12.177,-.32,-36.,1863,.21),
       ('9d',D-sec('9d')-1.018,.25,-33.,1187,.131)]:
        a=sec(key)+dt
        fx.sparse(y,a,fx.drop(U(.109,.174),f,c),pos,vol)
        notes.append([round(a,3),round(a+.17,3),'雨滴',vol])
    for key,dt,length,n in [('1a',0,10,49),('2b',1.,10.,21),('4c',-4.,11.,16),('5b',1.,3.6,9),('7b',6.6,12.,23),('7c',4.3,21.,28),('7d',6.,14.,27),('8c',-3.35,22.,46)]:
        for _ in range(n):fx.sparse(y,sec(key)+dt+U(0,length),fx.drop(.137,U(792,3922),U(.318,.973)),U(-.82,.81),U(-55.7,-39.8))
    ring=sec('1a')+3.684
    fx.bell(y,ring);notes.append([ring,ring+1.64,'两下车铃',-29.5])
    put(folder,'余滴与车铃',fade(y,.063,.496))
    (folder/'拟音落点.json').write_text(json.dumps(dict(说明='场景化设计音，主要声源。风声和环境碎滴按方位、邻水程度及移动速度变化。',列=['起秒','止秒','意象','标称增益'],记录=sorted(notes)),ensure_ascii=False,indent=1),'utf8')
weight=dict(K=1.,H=1.52,B=-2.47,F=-.37,V=-4.06,P=2.34)
send=dict(K=.843,H=.871,B=.532,F=1.02,V=.702,P=.849)
def curve(y,points):
    anchors=[(t if isinstance(t,(float,int))else sec(t),v)for t,v in points]
    assert np.all(np.diff([t for t,_ in anchors])>0),anchors
    return volcurve(y,anchors)
def orchestra(folder):
    dry=blk()
    mix=blk()
    for k,n in parts.items():
        y=get(folder,n)*db(weight[k])
        if k in ('V','B'):
            curve(y,[(0,-4.24),(4.56,-4.),(7.19,-.41),('2a',0.),('6d',-.08),('6f',-.62),('7b',-.48),('7d',.24),
               ('8a',-.62),('dial',-1.62),('8g',-.81),('8e',-.42),('9a',0.),(D,0.)])
        if k=='K':
            curve(y,[(0,.81),(4.1,.2),('1b',0),('6f',-.47),('7b',.48),('7d',0),('dial',1.),('8g',-.24),('9a',0),(D,0)])
        dry+=y
        mix+=y*send[k]
        del y
    wet=reverb(mix,2.046)*.919
    del mix
    put(folder,'堂音',fade(wet,.072,1.442))
    dry+=wet
    del wet
    # 过桥至日晷，逐渐将注意力交给水。馆角一段不叠弦乐重音。
    dry=noise_filter(dry,31,'high')
    curve(dry,[(0,-2.31),(2.13,-.936),(7.8,0.),('2a',.1),('2e',.38),('3a',0.),('3c',-.47),
        ('4a',-.71),('4b',-1.05),('4d',-.34),('5b',-.03),('6a',0),('6d',-.43),('6f',-.29),('7a',-.69),
        ('7b',-.77),(sec('7b')+16.,-.33),('7c',.29),('7d',.16),(sec('8a')-2.21,-.43),('8a',-.68),
        ('8b',-1.51),(sec('dial')-1.89,-2.17),('dial',-2.78),(sec('dial')+2.173,-3.91),('8g',-1.43),('8c',-1.24),
        ('8d',-1.37),('8e',-.472),('9a',.27),('9b',0.),('9d',-.455),(D-8.213,-.18),(D-3.87,-1.26),(D-1.31,-4.36),(D,-36.)])
    put(folder,'雨线_乐队',dry)
def premix(folder):
    y=get(folder,'余滴与车铃')*db(.83)
    y+=get(folder,'林间风')*db(-1.99)
    y+=get(folder,'水幕与湖岸')*db(2.43)
    y+=reverb(y,.793)*.538
    put(folder,'雨后_校园',fade(y,.058,.686))
    y+=get(folder,'雨线_乐队')
    put(folder,'预混',fade(noise_filter(y,26,'high'),.076,.762))
def filehash(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def listen(folder):
    return folder/'雨线_连飞变奏.wav'
def master(folder,loudness=-16.):
    src=folder/'分轨/预混.wav'
    before=meter(src)
    gain=loudness-before['i']
    a=get(folder,'预混')*db(gain)
    clipped=limit(a,.789,.523)
    peak=float(np.abs(a).max())
    assert a.shape==(N,2)and peak<=.799
    track=listen(folder)
    wav.write(track,SR,a)
    after=meter(track)
    info=dict(title='雨线 · 连飞变奏',fps=FPS,rate=SR,frames=TOTAL,duration=D,samples=N,hash=filehash(track),
        channels=2,peak=peak,original=before,calibration=gain,result=after,knee=clipped,limited_percent=round(clipped/N*100.,5),
        stems=parts,level_dB=weight,send=send,knots=cueinfo(),power2s=[round(float(10*np.log10(np.mean(ch*ch)+1e-12)),3)for ch in np.array_split(a,round(D/2))])
    track.with_suffix('.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),'utf8')
    print('试听',info['result'],'限制占比',info['limited_percent'],'%',flush=True)
    assert abs(after['i']-loudness)<.24 and after['tp']< -1.26 and info['limited_percent']<.75
def match(folder):
    data=json.loads((folder/'乐句.json').read_text('utf8'))
    assert data['frames']==TOTAL and data['samples']==N and data['fps']==FPS and data['cues']==cueinfo()
def main():
    mode,tag,*args=sys.argv[1:]
    folder=target(tag)
    match(folder)
    if mode in ('scene','all'):atmosphere(folder)
    if mode in ('music','all'):orchestra(folder)
    if mode in ('mix','all','music'):
        premix(folder)
        master(folder)
    if mode=='mux':mux(folder,*args)
    assert mode in ('all','music','scene','mix','mux')

def packetdigest(path):
    # 摘要只计算视频数据包内容，容器时间轴单列。
    return subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:v:0','-c','copy','-f','hash','-']).decode('utf8').strip()
def mux(folder,source,output,first='0',length=None,title='循弧入湖 · 连续航线试听预演',rate='256k',credit=''):
    source=Path(source).resolve()
    output=Path(output).resolve()
    assert source.is_file() and source!=output and output.suffix=='.mp4'
    track=listen(folder)
    w=json.loads(track.with_suffix('.json').read_bytes())
    assert w['hash']==filehash(track)and w['knots']==cueinfo()
    first=int(first)
    length=TOTAL-first if length is None else int(length)
    assert 0<=first and 0<length<=TOTAL-first
    begin=first*(SR//FPS);end=(first+length)*(SR//FPS)
    curve=f'atrim=start_sample={begin}:end_sample={end},asetpts=PTS-STARTPTS'
    if first:curve+=',afade=t=in:ss=0:ns=1440'
    if end<N:curve+=f',afade=t=out:ss={end-begin-2784}:ns=2784'
    # 输出相同帧的数据包，不转码视频。容器时标取采样率以免末帧对齐误差。
    output.parent.mkdir(parents=True,exist_ok=True)
    if not output.exists():
        subprocess.run(['ffmpeg','-v','error','-nostdin','-i',str(source),'-i',str(track),'-map','0:v:0','-map','1:a:0','-map_metadata','-1',
             '-c:v','copy','-af',curve,'-c:a','aac','-b:a',rate,'-ar',str(SR),'-ac','2','-movie_timescale',str(SR),
             '-video_track_timescale','24000','-movflags','+faststart','-metadata','title='+title,*(['-metadata','comment='+credit]if credit else []),'-n',str(output)],check=True)
    desc=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,nb_frames,start_pts,duration_ts,time_base,r_frame_rate,width,height,channels,sample_rate','-of','json',str(output)]))['streams']
    vi,au=desc
    assert vi['codec_type']=='video' and vi['start_pts']==0 and vi['r_frame_rate']==str(FPS)+'/1'
    assert int(vi['nb_frames'])==length and vi['time_base']=='1/24000' and vi['duration_ts']==length*(24000//FPS),vi
    assert au['codec_type']=='audio' and au['start_pts']==0 and au['time_base']==f'1/{SR}' and au['duration_ts']==end-begin,au
    report=dict(first=first,end=first+length,samples=[begin,end],audio=track.name,audio_hash=w['hash'],source=source.name,
       packets=packetdigest(source),identical=packetdigest(source)==packetdigest(output),movie_hash=filehash(output),streams=desc,curve=curve)
    assert report['identical']
    pts=np.asarray(json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts,dts','-of','json',str(output)]))['packets'])
    assert np.array_equal(np.sort([p['pts']for p in pts]),np.arange(length)*(24000//FPS))
    assert np.all(np.diff([p['dts']for p in pts])==24000//FPS)
    ref=wav.read(track,mmap=True)[1][begin:end]
    pcm=subprocess.check_output(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(output),'-map','0:a:0','-f','f32le','-'])
    test=np.frombuffer(pcm,'<f4').reshape(-1,2)
    assert len(ref)<=len(test)<len(ref)+1024
    report['padding']=len(test)-len(ref)
    match=[]
    for pos in np.linspace(SR//3,len(ref)-SR//3-1,7).astype(int):
        i=slice(pos-SR//4,pos+SR//4)
        a=ref[i].mean(axis=1)
        b=test[i].mean(axis=1)
        corr=sg.correlate(b,a,mode='full',method='fft')
        drift=int(np.argmax(corr)+1-len(b))
        agree=float(np.dot(a,b)/np.sqrt(np.dot(a,a)*np.dot(b,b)))
        match.append([round(pos/SR,3),drift,round(agree,5)])
        assert abs(drift)<=1 and agree>=.91,(pos,drift,agree)
    report['correlation_atSeconds_samples_value']=match
    report['measurement']=meter(output)
    print(output.name,report['streams'],match,report['measurement'],flush=True)
    assert report['measurement']['tp']<-1.
    output.with_suffix('.audio.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')

if __name__=='__main__':main()
