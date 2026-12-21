"""《雨线》连飞变奏。按连续摄影重新写谱，速度由各段间的呼吸控制，影片不追乐点。
4/4。旋律、分解、低音和音色交接各自记谱。每帧 2000 样本，使用既有许可单音。
"""
import csv,sys,json,random,math,hashlib
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
import chamber as v
from score import parts,harmony
from skyway import MASTER,FPS,TOTAL,CUTS
SR=v.SR
assert SR%FPS==0
N=TOTAL*(SR//FPS)
D=N/SR
def target(tag):
    assert tag.isalnum()
    p=v.BASE/tag
    (p/'分轨').mkdir(exist_ok=True,parents=True)
    return p
def sec(mark):
    if mark=='dial':
        from baseplan import JAX
        from scipy.optimize import brentq
        return brentq(lambda t:JAX.local(*MASTER(t)[:2])[0],CUTS['8f'].t0,CUTS['8g'].t0)
    return CUTS[mark].t0
# 入口记号、段名、和声低音、配器重心、动态。分组不等于剪接。
SECTIONS=[
('1a','雨留在叶子上','D9 D9 G6 D1 As','dew',-3.4),
('2a','一排排窗','Bm G D1 As Em G1 D A1 Bml G Em As','walk',-1.1),
('2f','午后白墙','G9 A Bml Fm G','open',-.5),
('3a','身后的弧线','D G D1 G9 Em As Bm G6 A','breathe',.31),
('4a','隔岸','D9 G6 D1 As Bm Fm G D1 Em Gm D2','pool',-1.8),
('5a','红砖旁','Bm Fm G A Bml G D A1 Em Fm G As Em G A7','step',-.72),
('6a','往东的树隙','Bm Fm G D1 Em G1 A Bml G6 D2 As','cross',-.34),
('6d','留在空中的光','G A Bm Fm G1 D2 Em E As A As','rise',.79),
('7b','校名石','D A1 Bm G6 Em1 As','stone',-1.85),
('7c','望向钟楼','D D1 G9 Em Bm Fm','axis',-.38),
('7d','渐近','G D1 Em G1 As','lift',.74),
('8a','双桥开','D9 G6 D1 As','bridge',-.45),
('dial','留白','G6 D9','rest',-3.65),
('8g','岛外见桥','D9 Em1 G9 Bml A G6 Gm','glass',-1.64),
('8d','落日沉入湖边','D2 Bml G9 Em1 Gm D2 As','mirror',-1.35),
('9a','弧廊','G6 D1 Em As Bm G D2 A','home',-.49),
('9c','最后的弯道','Bm Fm G','track',-.67),
('9d','又见来时路','D G Bm Fm G Gm D9 DE','farewell',-1.21)]
units=np.array([len(h.split())for m,n,h,k,g in SECTIONS])
borders=np.r_[0,np.cumsum(units)]*4
times=np.r_[[sec(s[0])for s in SECTIONS],D]
pulse=PchipInterpolator(borders,times,extrapolate=True)
T=lambda beat:float(pulse(beat))
chords=[x for _,_,s,_,_ in SECTIONS for x in s.split()]
chordNotes=[np.array([v.midi(n)for n in harmony[c].split()])for c in chords]
def span(section):
    i=next(i for i,x in enumerate(SECTIONS)if x[0]==section)
    return borders[i],borders[i+1],SECTIONS[i][4]
def blk():return np.zeros((N,2),'f')
def put(folder,name,a):
    assert np.isfinite(a).all()and a.shape==(N,2)
    path=folder/'分轨'/(name+'.wav')
    v.wav.write(path,SR,a.astype('f',copy=False))
    print(name,'pk',round(float(abs(a).max()),4),'rms',round(float(np.sqrt(np.mean(a*a))),5),flush=True)
def get(folder,name):
    rate,a=v.wav.read(folder/'分轨'/(name+'.wav'),mmap=True)
    assert a.shape==(N,2)and rate==SR
    return a
def play(k,beat,n,beats,gain,role,delay=.0,panadd=0.):
    if isinstance(n,str):n=v.midi(n)
    n=int(n)
    rng=random.Random('雨线/CF/'+str(beat)+str(n)+role+k)
    lag=.017*math.sin(beat*.476)+.009*math.sin(beat*.613+.344)+rng.uniform(-.012,.015)
    time=T(beat)+delay+lag
    length=max(.084,T(beat+beats)-T(beat))
    amp=dict(K=-23.86,F=-26.39,V=-31.51,H=-27.47,P=-30.1,B=-29.82)[k]
    db=amp+gain+rng.uniform(-.75,.78)
    a=dict(K=-.052+(n-63)*.0072,F=-.233,V=-.369,H=.361,P=-.137,B=.197)[k]+panadd+rng.uniform(-.028,.028)
    layer='v2' if k=='K'and db>-26.42 else 'v1'
    assert 29<=n<=90 and time>=-.15 and time<D-.6,(n,time,k,role)
    notes.append(dict(k=k,beat=round(float(beat),5),note=n,sec=round(time,6),dur=round(length,6),
         db=round(db,3),pos=round(a,4),layer=layer,expr=round(rng.uniform(.303,.87),3),role=role))
def line(key,k,bar,offset,seq,gain=0,role='旋律',pan=.0):
    # 以小节或分拍落笔，- 为休止。可单独写一个音的力度和发声比例。
    lo,hi,level=span(key)
    b=lo+4*(bar-1)+offset
    for token in seq.split():
        name,length,*extras=token.split('/')
        d=float(length)
        if name!='-':
            amp=float(extras[0])if extras else 0.
            gate=float(extras[1])if len(extras)>1 else {'F':.884,'K':1.173,'B':.968,'P':.814,'H':1.14,'V':.977}[k]
            play(k,b,name,d*gate,level+gain+amp,role,panadd=pan)
        b+=d
    if b>hi+.24:raise ValueError((key,k,bar,b-hi))
def melody():
    m=line
    # 雨停。第五度起跳后，前半问句落回主音，车铃穿过休止。
    m('1a','K',1,1.54,'A4/.5/-2 E5/1.5 F#5/.5/-2 D5/2.4/-1 -/.6 A4/.5/-2 F#4/.5/-3 B4/1.5 A4/.5/-2 F#4/1.5/-2 E4/.5/-2 D4/2/-2')
    m('1a','H',4,1.42,'D5/.58 E5/.5 F#5/1.5 E5/1/-2 A4/2/-3',-1.)
    m('2a','K',1,.0,'F#4/1.5 A4/.5/-1 B4/1.5 D5/.5/-1 A4/1 G4/.5/-2 F#4/.5/-2 E4/.5/-3 D4/1.5/-1')
    m('2a','K',3,.39,'A4/.61/-1 E5/1.42 F#5/.5 D5/1.08/-1 -/.46 B4/.54 C#5/1.46/-1 A4/1.08/-2')
    m('2a','F',5,.54,'B4/.46 D5/1.47 E5/.52/-2 F#5/1.25/-1 E5/.71/1 D5/2.6/-1')
    m('2a','K',5,1.46,'E4/.54/-1 G4/1.5/-1 A4/.5 B4/1.5/-2 A4/.5 G4/1.3/-2',-3.6,'应答')
    m('2a','K',7,0,'F#4/.5 A4/.5 D5/1.5 E5/.5/-1 F#5/1.5 E5/.5/-2 C#5/.5/-1 B4/.5 A4/1.51/-2 E4/.49/-3')
    m('2a','K',9,0,'B4/2.5 D5/.5/-1 F#5/.5 A5/.5/-1 G5/1.49 F#5/.51 D5/1 B4/.5/-2 A4/2.01 -/.49 E5/.52 F#5/.51/-1 A5/.47/-1')
    m('2a','H',12,.33,'G5/.67 D5/1 C#5/1.5',-1.9)
    # 白楼向后让出弯道。长弓延迟半拍，最后一小节以倚音接长笛。
    m('2f','V',1,.5,'B4/2.5 D5/1 E5/2.5 C#5/1.5 D5/3.4 -/.6 C#5/2 A4/1.5 B4/3',1.73)
    m('2f','K',2,2.5,'E4/.5 A4/.5 B4/.5 D5/2.5 B4/1.5 A4/.5 C#5/.5 E5/1 D5/1 F#5/.5 E5/.5 D5/.5 B4/2',-1.07)
    m('3a','F',1,0,'F#5/2.36 E5/.51 D5/.63/-1 A4/.48/-2 B4/2.45 D5/.54 E5/.53 F#5/1.35 -/.28 A5/.49 F#5/1.54 E5/.45/-2 D5/3.18',1.31)
    m('3a','K',1,1,'A4/1 E5/.5 F#5/.5 D5/1.5/-1 -/1.5 D4/.5/-1 G4/.5 A4/1 B4/1/-2 A4/1.5 F#4/.5 E4/.5 B4/1.55/-1 D5/1.5',-3.82,'应答')
    m('3a','K',5,0,'G4/.45/-1 B4/.55/-2 F#5/2 E5/.5 D5/.5/-1 E5/2.46 A4/1.35/-2')
    m('3a','F',5,.5,'B4/1.45 D5/.55 E5/1.33 C#5/2.7/-1 -/1 F#5/2.1 D5/.9 B4/2.6',-1.3)
    m('3a','H',8,0,'G4/.5 B4/.5 D5/.5 F#5/.5 A5/1.5 E5/1 D5/1.5 C#5/1.5',-.84)
    # 益清湖。下行两次，第三次不答。
    m('4a','K',1,.11,'E5/.43 F#5/1.46 D5/2 B4/1.52 A4/.46 G4/1 E4/1 F#4/2.5',.3)
    m('4a','F',3,1.46,'A4/.54 D5/1.53 E5/.47 C#5/1.52 B4/.48 A4/1.8',-1.7)
    m('4a','V',5,0,'D5/2.7 F#5/1 E5/2.2/-1 C#5/1.48/-1 B4/2.79 A4/.82 F#4/2.8/-1',1.3)
    m('4a','K',5,.54,'B3/.46 F#4/2 A4/.5 D5/.5 E5/1.5 C#5/.5/-3 A4/1/-1 F#4/1 B4/2.5/-1 E5/.5 D5/1.5/-2 A4/.5 F#4/1/-2 D4/1.5/-2',-1.64,'近声')
    m('4a','H',7,.55,'G4/.45 D5/.5 E5/.5 B5/1 A5/.5/-1 F#5/2.05/-2',-1.86)
    m('4a','K',9,1.5,'B4/1.5 D5/1 E5/2 D5/1 Bb4/.5 A4/.5 F#4/2.6',-1.81)
    # 北段换拨弦，伴奏留出一拍，在红字进画后让旋律落地。
    m('5a','K',1,.5,'B3/.5 D4/1 F#4/.5 A4/1.5 -/.5 C#5/.5 A4/.5 F#4/1.5 E4/.5 F#4/.5 G4/2')
    m('5a','P',2,3.52,'E4/.48 G4/.5 B4/.5 D5/1 B4/1 A4/.5 G4/.5',.76,'轮奏')
    m('5a','K',4,.0,'E4/.5 A4/1 B4/.5 C#5/1.5 A4/.5 D5/1.5 A4/.5 B4/.5/-1 D5/.5 F#5/.5/-1 E5/.5/-2 D5/1 B4/.5/-1 A4/.5 G4/1.45/-2 B4/.55')
    m('5a','F',4,3.75,'A4/.25 F#5/2.31/-1 D5/1.18 B4/1.83 A4/1.2',-2.21,'逆行')
    m('5a','K',7,.0,'A4/.5 D5/.5 E5/.5 F#5/1.5 A5/.5/-1 D6/.5/-2 C#6/1.5 A5/.5 E5/1.5/-1 C#5/.5/-2',-.4)
    m('5a','F',9,.5,'B4/.5 D5/1 E5/1.5 G5/.5 A5/1.5 F#5/.5 E5/1 D5/.5/-1 C#5/.5 D5/1 B4/.5 E5/1.5 D5/.5 B4/.5 A4/1.51 E5/1.41',.94)
    m('5a','K',9,.0,'G4/1.5 D5/.5 B4/1.5/-1 G4/.5 A4/1.5 C#5/.5 A4/1.5 F#4/.5 B4/2 D5/.5 E5/.5 G5/.5 A5/.5 E5/2.55/-1',-2.5,'逆行')
    m('5a','P',13,.5,'G4/.5 B4/1 D5/.5 B4/.5 E5/1.5 D5/.5 G4/.5 B4/.5 A4/1 G4/.5 E4/.5',.5,'轮奏')
    m('5a','K',14,.0,'B4/2 D5/1 B4/1 G4/.5 E4/.5 C#4/2',-1.45)
    m('6a','H',1,1.5,'B3/.5 F#4/.5 A4/.5 D5/1 F#5/1 E5/.5 C#5/.5 A4/1.5',-.35)
    m('6a','K',2,2.52,'C#4/.48 A4/.49 E5/.51 D5/2.5 E5/.5 G5/.5 B5/.5 A5/1.5 F#5/1 D5/.5 F#4/1')
    m('6a','F',5,.0,'B4/2 D5/1 E5/1 B4/2.5 D5/.5 E5/1 F#5/1 E5/.5 C#5/2 A4/.44',-1.54)
    m('6a','K',5,1,'B3/.5 E4/.5 G4/1 A4/.5 B4/1.5 G4/1 A4/.5 B4/.5 C#5/2.5',-2.54,'应答')
    m('6a','V',8,.0,'D5/2.5 C#5/.5 D5/1 E5/2.5 B4/1.5 A4/2 F#4/1 A4/1 B4/2 E5/1.82',1.26)
    m('6a','K',10,1.5,'E4/.5 F#4/.5 A4/.5 D5/1 E5/2 F#5/1 E5/.5',-.68)
    # 塔尖、空中庭院、裙房。主题以长弓唱，用竖琴写塔外的回声。
    m('6d','V',1,.0,'D5/2.5 E5/.5 F#5/1 E5/2 A4/.5 B4/1.5 F#5/2.4 E5/.5 D5/1.05 C#5/2.26/-1 A4/1.44/-1',2.56)
    m('6d','K',1,1.46,'B4/.54 D5/.5 G5/1.5 E5/2.5 C#5/.5 A4/1 B4/.5 F#4/1.5 B3/.5 D4/.5 F#4/2',-1.83,'应答')
    m('6d','H',3,2.54,'B4/.46 D5/.5 F#5/.5 A5/1.43 E5/.57 C#5/1.5',-1.15)
    m('6d','F',5,0,'B4/1.5 D5/.5 E5/1 F#5/1 E5/.5 F#5/2.5 D5/1 G5/2.34 F#5/.66 E5/1 G#5/2.5 B5/.5 A5/.5 G#5/.5',.66)
    m('6d','V',6,1.46,'A4/1.54 D5/1 E5/1 B4/.5 D5/1.5 B4/1 E5/3.54 A5/3.5 F#5/.5 E5/3 C#5/.5 B4/.5 A4/1.5 E4/1.5',1.39)
    m('6d','K',8,2,'G#4/1 B4/.5 D5/.5 E5/2.5 D5/.5 C#5/1 E5/1 A5/1 B5/.5 C#6/.5 A5/1.5 E5/1.5 D5/.5 B4/.5 A4/1',-.51)
    # 回望后让塔楼退出。给读石刻留出半句空拍。
    m('7b','K',1,.0,'F#4/2.5 A4/.5 E5/1 C#5/1.45 B4/.55 A4/1.5 -/.5 B4/2.5 A4/.5 F#4/1 E4/2.26',-.4)
    m('7b','H',5,.66,'B3/.34 D4/1 G4/.5 B4/2 E5/1.45 D5/.55 B4/1 A4/.5',-.47)
    # 轴向推进，声像保持。固定单音上方换和声，不跟花带间距切拍。
    m('7c','K',1,.54,'A4/.46 E5/1.5 F#5/.5 D5/2.5 A4/.5 B4/.5 D5/1 F#5/.5 G5/1.5 F#5/.5 D5/.5 B4/.5 A4/1 B4/2 E5/.5 F#5/1')
    m('7c','F',3,1.46,'D5/.54 A5/1.39 G5/.61 F#5/1.46 E5/1.49 B4/1.05 D5/2.47 C#5/.53 B4/1 A4/1.54 C#5/.46 E5/1.53',.68)
    m('7c','V',5,.5,'B4/3 D5/.5 C#5/3.93',1.69)
    m('7d','K',1,0,'B4/1.5 D5/.5 E5/.5 G5/1 F#5/.5 A5/2 F#5/1.5 D5/.5 E5/1.5 F#5/.5 G5/1 B5/.5 G5/.5 A5/1 F#5/2 E5/.5 D5/.5 E5/3.21',.2)
    m('7d','V',1,1.,'D5/2.5 B4/.5 F#5/2.5 E5/.5 D5/1 B4/2.5 G4/.5 B4/1 D5/3.66 E5/2 B4/1.6',2.1)
    m('7d','H',4,0.,'B4/.5 D5/.5 F#5/.5 G5/.5 B5/2 A5/2 E5/1.4',-1.37)
    # 穿桥时收起持续的分解型，盘面前留下一次泛音和水声。
    m('8a','F',1,.0,'F#5/2.52 E5/.48 D5/1 B4/2.6 A4/.5 F#4/1.61',-.07)
    m('8a','K',1,.48,'D5/2 A4/1.57 E4/.47 B4/1.52 G4/.45 E4/2.02 F#4/2.3 A4/.5 E5/3.21',-1.51)
    m('8a','H',4,1.5,'A4/.5 E5/.52 A5/1.48',-2.18)
    m('dial','K',1,.0,'B4/2.29 -/.71 E5/.5 F#5/.5 D5/2.65',-1.9)
    # 放松，沿南馆退出。留半小节不落低音。
    m('8g','H',1,2.,'D4/.5 F#4/.5 A4/1 B4/2 G4/.5 E4/1.44',-.46)
    m('8g','K',2,.5,'G4/.5 B4/1 E5/1.5 F#5/.5 D5/2 E5/.5 G5/1 F#5/.5 D5/2.5 B4/.5 A4/1 C#5/2 B4/.5 A4/1.5')
    m('8g','V',4,.52,'B4/2.49 F#4/1 A4/3.57 -/.43 B4/2 E5/1.5 D5/.5 Bb4/2.32 A4/.6 G4/.8',.41)
    m('8g','K',6,.5,'B4/1.5 D5/1 E5/1 D5/1.49 Bb4/.51 G4/1.7',-1.44)
    m('8d','K',1,.0,'F#4/1 A4/1.5 E5/.5 F#5/1 D5/2.5 B4/.5 A4/1 B4/1.5 G4/.5 A4/1 B4/1 E5/2.37 D5/.61 B4/1')
    m('8d','F',3,.53,'B4/.47 D5/1.53 F#5/.47 E5/1 B4/1 D5/2.5 Bb4/.5 A4/1.52 G4/.48 F#4/2 A4/1.5 B4/.5 E5/2.79',-.63)
    m('8d','H',6,2.5,'A3/.5 D4/.5 F#4/.5 A4/1 E5/1 D5/1 A4/.74',-1.45)
    # 回程变奏。保留 D 大调的起句，在操场上空转一次借用小下属。
    m('9a','K',1,0.,'D5/1.5 E5/.5 G5/.5 B5/1.5 A5/2 F#5/1 D5/1 E5/.5 D5/.5 B4/1 G4/1 D5/.5 E5/.5 C#5/2.5 B4/.5 A4/1')
    m('9a','F',3,1.,'G4/1 B4/.5 D5/1.5 E5/1.5 F#5/.5 E5/1 C#5/1 D5/3 B4/1 A4/1 G4/1 E4/1.5',-.63)
    m('9a','K',5,.5,'F#4/.5 A4/.5 B4/.5 D5/1.5 B4/.5 G4/1 B4/1 D5/.5 G5/.5 F#5/1 E5/1.5/-1 D5/.5 A4/1 B4/1 C#5/2 A4/.99',-1.11)
    m('9c','V',1,.0,'D5/3.5 C#5/.5 A4/2 F#4/1.5 A4/.5 B4/3.18',2.25)
    m('9c','K',2,1.5,'E4/.5 F#4/1 C#5/1 D5/2.44 B4/.56 G4/.96',-1.26)
    m('9d','F',1,.33,'A4/.67 E5/1.5 F#5/.5 D5/2.5 A4/.5 B4/1 E5/2.5 F#5/.5 D5/1 C#5/1.51 B4/.49 A4/1.93',-.03)
    m('9d','K',1,1.0,'F#4/1 E4/.5 D4/1.5 B3/2.5 G4/.5 B4/1 D5/2 F#4/1.5 E4/.5 C#4/2 A3/1.5',-1.73)
    m('9d','V',4,2.5,'C#5/1.5 B4/3.5 A4/.5 G4/3.1 F#4/3.7',.44)
    m('9d','K',5,.02,'B4/2 D5/1 E5/1 D5/1.44 A4/.56 G4/1 A4/1 E5/2.53 F#5/.47 D5/3.32',-1.4)
    m('9d','H',7,1.5,'F#4/.5 A4/1 E5/1 D5/2',-2.31)
notes=[]
def texture():
    # 每段的低音换弓、弱拍拨奏和钢琴左手分别处理。模板只限定可用拍点，配器留白跟着主题。
    soft={'dew','mirror','pool','rest','bridge','glass','stone'}
    active={'step','cross','walk','home'}
    long={'open','rise','track','breathe','lift','farewell'}
    for i,(key,name,harm,style,energy) in enumerate(SECTIONS):
        start=int(borders[i]//4)
        n=units[i]
        for j in range(n):
            bar=start+j;beat=bar*4
            vo=chordNotes[bar]
            rng=random.Random(20133+bar*86)
            def note(k,when,idx,duration,level,transpose=0,role='分解',pan=0.):
                pitch=int(vo[idx])+transpose
                if k=='B':
                    while pitch<36:pitch+=12
                    while pitch>51:pitch-=12
                if k in ('V','P','H'):
                    low=53 if k=='V'else 48 if k=='P'else 38
                    while pitch<low:pitch+=12
                if k=='K'and pitch<32:pitch+=12
                play(k,beat+when,pitch,duration,level+energy,role,panadd=pan)
            first=j==0;end=j==n-1;peak=style in long
            if style=='rest' or (style=='dew'and j<2):
                if j==1 and style=='rest':note('K',.0,0,3.43,-6.,role='回响')
                continue
            if style=='farewell' and j>=6:
                note('K',0.,0,4.8 if not end else 2.17,-3.24,role='归音')
                note('K',.032,1,4.1 if not end else 2.17,-4.66,role='归音')
                note('H',.5,2,3.5,-4.6,role='归音')
                if not end:note('B',.0,0,4.4,-2.6,role='余音')
                continue
            if (style not in soft or j%2==0 or style=='mirror')and not (style=='bridge'and j>=1):
                dur=(3.87 if peak else 2.39 if style in active else 3.17)+rng.uniform(-.08,.07)
                if not(first and style=='glass'):note('B',.036,0,dur,.73 if peak else -.9,role='行进')
                if style in active and j%4 in (1,3):note('B',2.72,1,.96,-2.72,role='行进')
            # 高声部的五度与延留音，经过桥面时完全放开。
            if peak or (style in {'cross','axis','home'}and j%3!=0):
                sustain=4.07 if peak else 3.41
                for off,degree,db0 in [(0.,2,-3.12),(.084,3,-4.7)]:
                    x=vo[degree]+(12 if vo[degree]<49 else 0)
                    if x<54:x+=12
                    play('V',beat+off,x,sustain,db0+energy+(1.36 if style in {'rise','breathe','lift'} else .41),'和弦弓',panadd=.107*(1+degree%2))
            # 竖琴在远处接钢琴，主题进入时让位。嘉锡大道进入双桥前慢慢解散音型。
            base='H'if (style in {'walk','pool','stone','track','glass','home'} and j%4 in (1,3)) or style in {'cross','lift'} else 'K'
            if style=='dew':pats=[(.54,0,2.83), (1.35,2,2.19),(2.884,3,1.45)]
            elif style=='bridge':pats=[(0.,0,3.86),(1.5,2,1.81)]if j<2 else [(.49,1,2.6)]
            elif style in soft:
                pats=[(.0,0,3.24),(1.51,1,1.962),(2.47,3,1.71)]if j%2==0 else [(.0,0,2.8),(.72,2,2.13),(1.5,3,1.61),(3.012,2,1.2)]
                if (style=='glass' and first) or (style=='stone' and j==3):pats=pats[-1:]
            elif style in {'rise','lift','axis','breathe'}:
                pats=[(.0,0,2.9),(.51,1,2.12),(1.03,2,2.19),(1.53,3,1.65),(2.06,4,1.63),(3.01,3,.82),(3.47,2,.94)]
                if end or j%3==1:pats=pats[:-2]
            elif style in active:
                pats=[(.0,0,2.71),(1.01,2,1.39),(1.5,3,1.17),(2.46,1,1.21),(3.49,2,.918)] if j%2==0 else [(.0,0,2.9),(.53,1,1.8),(1.47,2,1.5),(2.02,4,1.42),(3.06,3,.864)]
                if j%4==3:pats=pats[:-1]
            else:
                pats=[(.0,0,3.45),(.57,1,2.51),(1.,2,2.01),(2.47,3,1.69),(3.52,2,1.61)]
                if end:pats=pats[:3]
            for u,idx,d in pats:
                note(base,u,idx,d,(-2.671 if idx<1 else -5.45)+rng.uniform(-1.,1.)+(.8 if peak and base=='H'else 0.))
            if style in active and not(first or end)and j%5!=3:
                seq=[(.57,2),(1.99,3),(3.0,2)] if bar%2==0 else [(1.03,1),(1.48,2),(2.51,3)]
                for u,idx in seq:note('P',u,idx,.47,-1.64,role='轻拨')
            if (style in {'walk','step','axis','rise','breathe','lift','home','cross'}and j%3==2 and not end):
                for k in range(3):note('H',2.49+.498*k,k+3,.925,-3.+k*.23,role='上声')
            if peak and not end and style!='farewell':
                for j0 in (1,3):note('K',2.04+.041*j0,j0,1.68,-5.37,role='下声')
def compose():
    notes.clear();melody();texture()
    uniq={}
    for row in sorted(notes,key=lambda w:w['sec']):
        key=(row['k'],row['note'],round(row['beat']*3.))
        old=uniq.get(key)
        if old is None or row['db']>old['db']:uniq[key]=row
    keep=sorted(uniq.values(),key=lambda e:e['sec'])
    assert keep and all(0<e['sec']<D for e in keep)
    return keep
def cueinfo():
    return [dict(mark=k,title=n,at=T(borders[i]),bar=int(borders[i]//4)+1,bars=int(units[i]),chords=h)
      for i,(k,n,h,_,_)in enumerate(SECTIONS)]
def score(tag,include=()):
    events=compose()
    folder=target(tag)
    print('总帧数',TOTAL,'样本',N,'小节',len(chords),'音符',len(events),flush=True)
    report=[]
    for k,title in parts.items():
        if include and k not in include:continue
        y=blk()
        for e in events:
            if e['k']!=k:continue
            a,sample,atk=v.voice(k,e['note'],e['dur'],e['db'],e['pos'],e['layer'],e['expr'])
            v.insert(y,e['sec']-atk,a)
            report.append([e['sec'],round(e['sec']*FPS,4),round(e['beat']/4.+1,4),title,e['role'],e['note'],e['dur'],e['db'],e['pos'],sample])
        put(folder,title,v.fade(y,.021,1.582))
        del y
    if not include:
        with (folder/'连飞逐音.csv').open('w',encoding='utf-8-sig',newline='')as f:
            w=csv.writer(f)
            w.writerow('起音秒 对应帧 小节 声部 用途 MIDI音高 时值秒 电平dB 声像 单音'.split())
            w.writerows(sorted(report))
        (folder/'乐句.json').write_text(json.dumps(dict(title='雨线 · 连飞变奏',frames=TOTAL,samples=N,fps=FPS,rate=SR,beats=int(borders[-1]),cues=cueinfo()),ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':score(sys.argv[1],sys.argv[2:])

