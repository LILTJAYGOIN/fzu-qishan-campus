"""雨线 · 校园拟音。航向随摄影表，三次气声只取角速度较明显的段落。"""
from chamber import *
from cameras import CUTS,FPS
import sys,os,json,subprocess
r=np.random.default_rng(1208764)
U=r.uniform

def air(tool=None):
    rows=[]
    for k,first,last,dB in [('1b',31,119,-19.2),('2f',37,141,-17.7),('5b',36,108,-22.1)]:
        shot=CUTS[k]
        assert 0<=first<last<=shot.length
        dirs=[]
        for i in range(first,last+1):
            a,b,_=shot(shot.seconds(i))
            v=np.subtract(b,a)
            dirs.append(v/np.linalg.norm(v))
        vel=np.linalg.norm(np.diff(dirs,axis=0),axis=1)
        # 平滑放下两端，速度本身不归零。运动越快，气声越集中。
        t=(np.arange(len(vel))+.5)/len(vel)
        vel=vel*(np.sin(np.pi*t)**1.37)
        p=np.array(dirs)
        turn=np.unwrap(np.arctan2(p[:,1],p[:,0]))
        rows.append(dict(action='whoosh',label=shot.title,at_sec=(shot.start+first)/FPS,duration_sec=len(t)/FPS,
                    velocity_curve=np.round(vel/vel.max(),5).tolist(),direction='ltr' if turn[-1]>turn[0]else 'rtl',
                    pan_extent=.31,gain_db=dB))
    sheet=BASE/'转头.json'
    sheet.write_text(json.dumps(dict(duration_sec=SECONDS,seed=9106,actions=rows),ensure_ascii=False,indent=1),'utf8')
    if tool:
        subprocess.run([sys.executable,tool,str(sheet),'--out',str(BUS/'穿林.wav'),'--cues',str(BASE/'穿林落点.json')],check=True)
    assert load('穿林').dtype==np.int16
def tm(n):
    return np.arange(int(n*SR),dtype='f')/SR
def wind1(length,f1,f2,order=2):
    a=r.standard_normal(int(SR*length),dtype='f')
    a=noise_filter(a,[f1,f2],'bandpass',order)
    return a/np.sqrt((a*a).mean())
def swell(t,points):
    return np.interp(t,*zip(*points)).astype('f')
def sparse(y,sec,src,pos,gain,dist=1):
    v=src[:,None]*pan(pos)*db(gain)
    insert(y,sec,v)
    for d,g in [(.029,-13.7),(.083,-18.5),(.114,-21.5)]:
        t=sec+U(.85,1.18)*d*dist
        insert(y,t,noise_filter(v[:,::-1],U(3200,6500))*db(g))
def drop(length,freq,cold=0.):
    # 第一声是撞击和破裂，随后是许多不同尺度的飞沫。只给水面留一点气腔上滑。
    t=tm(length)
    wet=math.exp(-5.4*cold)
    a=wind1(length,480,9960)*np.exp(-t*U(182,392))
    tiny=wind1(length,1800,11360)*np.exp(-t*U(54,118))
    mid=wind1(length,freq*.79,1.31*freq,1)*np.exp(-t*U(81,176))
    pitch=freq*(1+(1-np.exp(-t*145))*U(.052,.197))
    phase=(np.cumsum(pitch,dtype='d')*(2*np.pi/SR)).astype('f')
    bits=np.zeros_like(t)
    for j in range(r.integers(5,20)):
        d=U(.0018,.089)
        env=np.exp(-np.abs(t-d)*U(372,1714))
        bits+=env*U(.18,.53)*math.exp(-d*18.6)
    b=.181*a+.081*tiny+.126*mid+wet*.47*np.sin(phase)*np.exp(-t*U(95,178))+.31*bits*wind1(length,1108,9925)
    return fade(b,.00072,.011)
def bell(y,sec):
    # 两次敲击，钟罩双峰模态、拨杆回弹。
    for j,(dt,pos,vol) in enumerate([(0,-.46,-29.5),(.157,-.33,-34.5)]):
        t=tm(1.49)
        x=wind1(1.49,461,8400)*.143*np.exp(-225*t)
        for f,amp,tau in [(1679,.36,.274),(1683,.38,.194),(3114,.151,.211),(3250,.207,.148),(4657,.142,.104),(7073,.043,.067),(8343,.019,.049)]:
            phase=U(-3,3)+2*np.pi*(f*(1.0016-.0018*j)*t-2.72*t*t)
            x+=amp*np.sin(phase)*np.exp(-t/tau)
        sparse(y,sec+dt,fade(x,.0013,.163),pos,vol,1.18)
def ambient():
    drip=track()
    for sec,p,amp,f,leaf in [(0.12,-.32,-29,979,.08),(.326,-.35,-32,1520,.24),(.742,.58,-35,3135,.29),(1.963,.01,-36,1915,.6),
             (4.674,-.64,-36,972,.55),(23.185,.27,-33,1295,.67),(26.76,.13,-31,1668,.62),(26.851,.17,-38,3618,.52),
             (37.51,-.55,-33,861,.39),(68.23,.23,-31,1805,.06),(74.391,-.22,-31,1121,.11),
             (90.749,-.34,-32,2139,.54),(113.35,-.21,-35,1446,.59),(157.895,.3,-33,2262,.48),
             (159.61,.11,-34,1558,.38),(169.71,-.46,-28,919,.18),(170.51,.15,-30,1294,.2),
             (170.618,.18,-34,2236,.06),(172.15,.37,-35,1162,.23),(178.432,-.38,-33,1551,.05),(215.04,.31,-34,1218,.08)]:
        x=drop(U(.097,.178),f,leaf)
        if sec in (.12,169.71,215.04):
            q=tm(.103)[:len(x)]
            tt=np.minimum(1.,q/.0094)
            phi=(np.cumsum(f*(.88+tt*.544),dtype='d')*(2*np.pi/SR)).astype('f')
            x[:len(q)]=x[:len(q)]*.53+fade(.4*np.sin(phi)*np.exp(-q*81),.00117,.01)
            x[:len(q)]+=.095*wind1(.103,473,1480)[:len(q)]*np.exp(-q*66)
        sparse(drip,sec,x,p,amp)
    for s,e,n in [(0,9,46),(16.4,27.8,16),(70.6,74.34,12),(90.13,93.566,5),(142.2,145.8,17),(155.9,161.6,31),(169.4,191.5,59),(209,215,11)]:
        for _ in range(n):
            sec=U(s,e)
            f=U(850,3910)
            sparse(drip,sec,drop(.131,f,U(.27,.98)),U(-.8,.8),U(-56,-39))
    bell(drip,3.684)
    save('余滴与车铃',fade(drip,.076,.512))
    del drip
    y=track()
    bed=[(0,1),(4.9,1.25),(14,.83),(30,.6),(45,.41),(62,.89),(72,1.03),(84,.76),(97,.52),(111,.94),(125,.43),(148,.68),(156,1.04),(166,.65),(170.3,1.31),(188,.63),(198,.94),(210,.34),(216,1)]
    # 七秒一段，重叠并做非等周期的起伏。避免直接复制音频。
    for side in (-.79,.15,.77):
        for sec in np.arange(-3.,SECONDS,4.821):
            dur=U(6.8,9.8)
            t=tm(dur)
            level=swell(t+sec,bed)*swell(t,[(0,0),(1.81,1),(dur-2.47,1),(dur,0)])
            a=wind1(dur,U(70,146),U(300,486))*db(U(-61,-54))+wind1(dur,486,U(1200,3113))*db(U(-70,-62))
            b=wind1(dur,742,U(3800,9500))*db(U(-70,-57))
            b*=np.interp(t,np.linspace(0,dur,26),U(.13,1,26))
            b*=np.square(np.sin(t*U(.61,2.173)))
            insert(y,sec,(level*(a+b))[:,None]*pan(side))
    save('林下风',fade(y,1.24,2.68))
    del y
    y=track()
    for s,e,amp in [(65.9,79.8,-56),(141.8,146.4,-51),(149.9,161.3,-54),(167.7,192.6,-53),(192.1,202.3,-58)]:
        dur=e-s
        for j,p in enumerate([-.58,.66]):
            t=tm(dur)
            a=wind1(dur,273,1713)*.81+wind1(dur,1860,8264)*.48+wind1(dur,97,284)*.39
            a*=np.interp(t,np.linspace(0,dur,round(dur*2.8)),U(.42,.89,round(dur*2.8)))
            insert(y,s,fade(a,.92,1.234)[:,None]*pan(p)*db(amp))
        if s==141.8:continue
        tm0=s+1.
        while tm0<e-1.73:
            length=U(.6,1.44)
            t=tm(length)
            h=wind1(length,466,2187)*.74+wind1(length,1800,6141)*.42
            h*=np.square(np.maximum(np.sin(t/length*np.pi),0))*np.exp(-3.27*t)
            vol=amp+U(3.8,11.5)
            pos=U(-.84,.85)
            insert(y,tm0,h[:,None]*pan(pos)*db(vol))
            for i in range(r.integers(6,18)):
                a=drop(.084,U(680,2499),.13)
                insert(y,tm0+U(.1,.71)*length,a[:,None]*pan(pos)*db(vol+U(-11,-4)))
            tm0+=U(.437,1.458)
    save('岸线与水幕',y)
if __name__=='__main__':
    if '--air' in sys.argv:air(sys.argv[sys.argv.index('--air')+1])
    if '--ambient'in sys.argv:ambient()
