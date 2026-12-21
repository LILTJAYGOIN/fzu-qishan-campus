"""《雨线》配乐、设计音与预演试听。保持 24 帧对 48000 Hz 的整比。
声音对照稿不含最终片头片尾。预演复用原始视频流，不做逐帧转码。
"""
from chamber import *
from score import parts
import json, sys, re, subprocess, hashlib
SEED=4472
weight={'K':1.2,'H':1.,'P':1.4,'B':-3.,'F':-.21,'V':-3.8}
sends={'K':.87,'H':.93,'P':.864,'B':.59,'F':1.13,'V':.76}
def volcurve(y,points):
    setup=[(round(sec*SR),db(d)) for sec,d in points]
    assert setup[0][0]==0 and setup[-1][0]==len(y)
    for (a,g),(b,h) in zip(setup,setup[1:]):
        u=(np.arange(b-a,dtype='f')+.5)/(b-a)
        y[a:b]*=(g+(h-g)*(.5-.5*np.cos(u*np.pi)))[:,None]
    return y
def hall(send,tail=1.93):
    rng=np.random.default_rng(SEED)
    early=track()
    taps=[(.0237,.07,-.4),(.0316,.109,.27),(.0433,.127,-.56),(.0501,.097,.39),
          (.0679,.089,.09),(.0735,.058,.68),(.0863,.069,-.71),(.0937,.064,-.18)]
    ir=np.zeros((round(SR*(tail*1.12)),2),dtype='f')
    t=np.arange(len(ir),dtype='f')/SR
    for d,g,p in taps:
        ir[round(SR*d)]+=g*pan(p)
    ir=noise_filter(ir,6300)
    for side in range(2):
        for width,dur,gain in [((113,713),tail*1.13,.139),((713,3050),tail*.846,.085),((3050,7540),tail*.597,.036)]:
            a=noise_filter(rng.normal(size=len(ir)).astype('f'),width,'bandpass')
            a*=np.exp(-6.9078*t/dur)*np.clip((t-.048)/.041,0.,1.)
            ir[:,side]+=a*(gain/np.linalg.norm(a))
    ir=noise_filter(ir,112,'high')
    for j in range(2):
        a=send[:,j]*.7+send[:,1-j]*.3
        early[:,j]=sg.oaconvolve(a,ir[:,j])[:len(a)]
    return early
def concert():
    dry=track();send=track()
    for k,n in parts.items():
        stem=load(n)*db(weight[k])
        if k in ('B','V'):
            volcurve(stem,[(0,-5.),(4.45,-4.46),(6.2,-.84),(9.,0),(SECONDS,0)])
        dry+=stem
        send+=stem*sends[k]
    wet=hall(send)*.93
    del send
    save('堂音',fade(wet,.04,1.34))
    dry+=wet
    dry=noise_filter(dry,31,'high')
    # 拱桥让出声音空间，湖畔渐回。
    save('雨线_乐队',volcurve(dry,[(0,-2.1),(2.3,-.95),(7.6,0),(44.23,0),(45.14,.25),(51,0),(63,0),
        (69,-1.),(75.3,-1.23),(82.53,.0),(106.4,0),(122.54,-.29),(125.6,.16),(151.31,0),(156.07,-2.4),
        (157.62,-4.67),(160.27,-2.85),(166.4,-1.8),(169.6,-2.78),(173.2,-2.32),(180.,0),(192.,.0),
        (208.,0),(213.15,-1.25),(215.32,-6.1),(216.,-41.)]))
def meter(path):
    cmd=['ffmpeg','-nostdin','-hide_banner','-i',str(path),'-vn','-af','loudnorm=I=-16:LRA=15:TP=-1.4:print_format=json','-f','null','-']
    s=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True).stderr.decode('utf8','replace')
    d=json.loads(s[s.rindex('{'):s.rindex('}')+1])
    return {k[6:]:float(v)for k,v in d.items()if k.startswith('input_')}
def limit(x,ceiling=.84,knee=.52):
    # 对短峰做连续软限制，联动两声道
    a=np.max(np.abs(x),axis=1)
    m=a>knee
    peak=a[m]
    x[m]*=((knee+np.tanh((peak-knee)/(ceiling-knee))*(ceiling-knee))/peak)[:,None]
    return m.sum().item()
def mix():
    y=load('余滴与车铃')*db(1.32)
    y+=load('林下风')*db(-1.74)
    y+=load('岸线与水幕')*db(1.86)
    y+=noise_filter(load('穿林').astype('f')*(db(-14.53)/32768),2351)
    y+=hall(y,tail=.71)*.53
    save('雨后_校园',fade(y,.041,.87))
    y+=load('雨线_乐队')
    y=noise_filter(y,29,'high')
    save('预混',fade(y,.042,.734))
def master(name,target=-16.):
    src=BUS/'预混.wav'
    out=BASE/(name+'.wav')
    before=meter(src)
    level=target-before['i']
    print('预混',before,'增益',level)
    a=load('预混')*db(level)
    clipped=limit(a)
    rate=clipped/len(a)*100
    assert a.shape==(SECONDS*SR,2) and np.max(abs(a))<.88
    wav.write(out,SR,a)
    after=meter(out)
    data=dict(name=name,rate=SR,length=len(a),fps=24,samples_per_frame=SR//24,frames=SECONDS*24,tracks=list(parts.values()),
        instruments_dB=weight,send=sends,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),before=before,gain=level,
        soft_limited_count=clipped,soft_limited_percent=round(rate,5),measured=after,
        level_3s=[round(10*np.log10(np.mean(ch**2)).item(),3) for ch in np.array_split(a,72)])
    print('试听',after,'限制占比',rate,'%')
    out.with_suffix('.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
    assert abs(after['i']-target)<.26 and after['tp']< -1.25
if __name__=='__main__':
    if '--hall'in sys.argv:concert()
    if '--mix'in sys.argv:mix()
    if '--wav'in sys.argv:master(sys.argv[sys.argv.index('--wav')+1])

