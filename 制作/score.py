"""《雨线》原创预演谱。1 拍 18 帧，4/4，每小节 3 秒。文字谱与逐音 CSV 相互核查。"""
from chamber import *
from collections import defaultdict
import sys,json,random,re

# 低音、和弦骨架、远弦声部。分数和弦保留低音行进。
harmony={
'D':'D2 A2 F#3 A3 D4 E4 F#4 A4',
'D1':'F#2 A2 D3 A3 D4 E4 F#4 A4',
'D2':'A2 D3 F#3 A3 D4 E4 F#4 A4',
'D9':'D2 A2 E3 F#3 A3 D4 E4 F#4',
'G':'G2 D3 G3 A3 B3 D4 F#4 A4',
'G1':'B2 D3 G3 A3 B3 D4 F#4 G4',
'G6':'G2 D3 E3 G3 B3 D4 E4 G4',
'G9':'G2 D3 A3 B3 D4 F#4 A4 B4',
'A':'A2 E3 A3 C#4 E4 F#4 A4 C#5',
'As':'A2 E3 A3 B3 D4 E4 G4 A4',
'A1':'C#3 E3 A3 C#4 E4 F#4 A4 B4',
'A7':'A2 C#3 G3 A3 C#4 E4 G4 A4',
'Bm':'B2 F#3 A3 B3 D4 F#4 A4 C#5',
'Bm1':'D3 F#3 A3 B3 D4 F#4 A4 B4',
'Bml':'B2 D3 F#3 A3 B3 D4 F#4 B4',
'Fm':'F#2 C#3 F#3 A3 C#4 E4 F#4 A4',
'F1':'A2 C#3 F#3 A3 C#4 E4 F#4 A4',
'Em':'E2 B2 E3 G3 B3 D4 F#4 G4',
'Em1':'G2 B2 E3 G3 B3 D4 E4 F#4',
'E':'E2 B2 E3 G#3 B3 D4 E4 G#4',
'C':'C3 E3 G3 A3 C4 D4 E4 G4',
'Bb':'Bb2 D3 F3 G3 Bb3 D4 F4 G4',
'Gm':'Bb2 D3 G3 A3 Bb3 D4 E4 G4',
'Ds':'D2 A2 D3 A3 D4 G4 A4 D5',
'DE':'D2 A2 E3 F#3 A3 B3 E4 F#4'}
chart=[
 # 1–4 留白。近处檐水，远处钢琴
 'D9 D9 G D2',
 # 5–15 西廊的脚踏声
 'Bm G D1 As Em G1 D A1 Bml G As',
 # 16–21 右回望
 'D G D1 G9 Em As',
 # 22–27.5 益清湖静一拍
 'Bm Fm G D1 Em As',
 # 28–35 北面楼群
 'Bml G D A1 Em Fm G As',
 # 36–45 晋江楼，四小节的步幅逐渐拉开
 'G A Bm Fm G1 D2 Em E As A',
 # 46–52 东门桥，主题升一个八度
 'D A1 Bml G D1 Em As',
 # 53–64 收到独奏，穿桥和日晷，思勤湖
 'G6 G6 D9 D9 Em1 D1 G9 Bml G Gm D2 As',
 # 65–72 回跑道
 'D G Bm Fm G Gm D9 DE']
chords=' '.join(chart).split()
assert len(chords)==72
voicing=[[midi(x)for x in harmony[c].split()]for c in chords]
def at(b):return (b-1)*4
def event_rng(k,b,seed):
    return random.Random(f'FZU/{k}/{b}/{seed}')
events=[]
def play(k,beat,n,dur,offset=0,accent=0,role='旋律',delay=0,panadd=0):
    if isinstance(n,str):n=midi(n)
    assert 28<=n<=91,(beat,n)
    rng=event_rng(k,beat,str(n)+role)
    # 小句内的呼吸点。总节拍与画面切点不漂移
    shift=.016*math.sin(beat*.7854)-.018*math.sin(beat*.37)+rng.uniform(-.012,.012)
    sec=beat*BEAT+delay+shift
    pan0={'K':-.088+(n-62)*.008,'H':.361,'P':-.128,'B':.235,'F':-.165,'V':-.394}[k]
    u=pan0+panadd+rng.uniform(-.03,.03)
    gain={'K':-23.8,'H':-28,'F':-26.5,'B':-29.8,'P':-30.2,'V':-32.6}[k]
    level=gain+offset+accent+rng.uniform(-.95,.85)
    layer='v2' if k=='K' and level> -27.1 else 'v1'
    events.append(dict(k=k,beat=beat,note=n,sec=round(sec,6),dur=round(BEAT*dur,6),db=round(level,3),
        pos=round(u,3),expr=round(rng.uniform(.36,.85),2),layer=layer,role=role))
def phrase(k,b,offset,line,gain=0,role='旋律'):
    # 音名/拍值/力度变化/发声比例，空拍为短线，句末留出换气
    t=at(b)+offset
    for syllable in line.split():
        n,d,*etc=syllable.split('/')
        d=float(d)
        if n!='-':
            amp=float(etc[0])if etc else 0
            gate=float(etc[1])if len(etc)>1 else (.877 if k=='F'else .958 if k=='V'else 1.14)
            play(k,t,n,d*gate,gain,amp,role)
        t+=d
def theme():
    # 文源路，第一句末尾把应答让给脚踏车铃
    phrase('K',1,1.52,'A4/.5/-2 E5/1.51 F#5/.49/-2 D5/2.4/-1 -/.6 A4/.5/-2 F#4/.5/-3 B4/1.5 A4/.5/-2 F#4/1.5/-3 E4/.5/-2 D4/2/-4',-3.1)
    phrase('H',3,2.46,'D5/.5/1 F#5/.5 A5/1.45/-1 E5/1.15/-2',-2)
    phrase('K',5,0,'F#4/1.5 A4/.5/-1 B4/1.5 D5/.5/-1 A4/1 G4/.5/-2 F#4/.5/-2 E4/.5/-3 D4/1.5/-1',-1.24)
    phrase('K',7,.4,'A4/.55/-1 E5/1.44 F#5/.505 D5/1.1/-1 -/.49 B4/.48 C#5/1.52/-1 A4/1.02/-2',.15)
    phrase('F',9,.54,'B4/.48 D5/1.47 E5/.52/-2 F#5/1.25/-1 E5/.71/1 D5/2.6/-1',-.6)
    phrase('K',9,1.5,'E4/.5/-1 G4/1.5/-1 A4/.5 B4/1.5/-2 A4/.5 G4/1.3/-2',-4.3,'应答')
    phrase('K',11,0,'F#4/.5 A4/.5 D5/1.5 E5/.5/-1 F#5/1.5 E5/.5/-2 C#5/.5/-1 B4/.5 A4/1.51/-2 E4/.49/-3',-.9)
    phrase('K',13,0,'B4/2.5 D5/.5/-1 F#5/.5 A5/.5/-1 G5/1.49 F#5/.51 D5/1 B4/.5/-2 A4/2.01 -/.49 E5/.52/1 F#5/.51/-1 A5/.47/-1',-.06)
    # 回望教学弧，笛声展开
    phrase('F',16,0,'F#5/2.36 E5/.51 D5/.63/-1 A4/.48/-2 B4/2.45/1 D5/.54 E5/.53 F#5/1.35/1 -/.28 A5/.49 F#5/1.54 E5/.45/-2 D5/3.18',1.25)
    phrase('K',16,1,'A4/1 E5/.5 F#5/.5 D5/1.5/-1 -/1.5 D4/.5/-1 G4/.5 A4/1 B4/1/-2 A4/1.5 F#4/.5 E4/.5 B4/1.55/-1 D5/1.5',-3.62,'应答')
    phrase('K',20,0,'G4/.45/-1 B4/.55/-2 F#5/2 E5/.5 D5/.5/-1 E5/2.46 A4/1.35/-2',-.91)
    phrase('F',20,.46,'B4/1.43 D5/.57 E5/1.32/-1 C#5/2.73/-1',-1.1)
    # 土建、益清湖
    phrase('V',22,0,'D5/2.7/.3 F#5/1 E5/2.2/-1 C#5/1.48/-1 B4/2.79/0 A4/.82 F#4/2.8/-1',1.6)
    phrase('K',22,.54,'B3/.46 F#4/2 A4/.5 D5/.5 E5/1.5 C#5/.5/-3 A4/1/-1 F#4/1 B4/2.5/-1 E5/.5 D5/1.5/-2 A4/.5 F#4/1/-2 D4/1.5/-2',-1.8)
    phrase('H',24,.55,'G4/.45 D5/.5 E5/.5 B5/1 A5/.5/-1 F#5/2.05/-2',-1.6)
    phrase('K',26,0,'B3/.5 E4/.5 G4/1.5 D5/.5 F#5/.49 E5/.51 D5/1.4/-2 -/.6 A4/.5 C#5/.5 E5/.5 F#5/.5',-.7)
    # 工程院落，由拨奏带出另一种步速
    phrase('K',28,0,'D5/1.5 A4/.5 B4/.5/-1 D5/.5 F#5/.5/-1 E5/.5/-2 D5/1 B4/.5/-1 A4/.5 G4/1.45/-2 B4/.55',-.61)
    phrase('K',30,0,'A4/.5 D5/.5 E5/.5 F#5/1.5 A5/.5/-1 D6/.5/-2 C#6/1.5/0 A5/.5 E5/1.5/-1 C#5/.5/-2',-.58)
    phrase('F',28,.5,'F#5/2.71/-1 D5/.84/-2 B4/1.92 A4/1.44/-2',-2.8,'逆行')
    phrase('F',32,.5,'B4/.5 D5/1 E5/1.5 G5/.5 A5/1.5/.5 F#5/.5 E5/1 D5/.5/-1 C#5/.5 D5/1 B4/.5 E5/1.5 D5/.5 B4/.5 A4/1.51 E5/1.41',1.)
    phrase('K',32,0,'G4/1.5 D5/.5 B4/1.5/-1 G4/.5 A4/1.5 C#5/.5 A4/1.5 F#4/.5 B4/2 D5/.5 E5/.5 G5/.5 A5/.5 E5/2.55/-1',-2.6,'逆行')
    # 回旋抬头，穿越塔楼
    phrase('V',36,0,'D5/2.5 E5/.5 F#5/1 E5/2 A4/.5 B4/1.5 F#5/2.4 E5/.5 D5/1.05 C#5/2.26/-1 A4/1.44/-1',2.75)
    phrase('K',36,1,'G4/.5 B4/1.5 D5/.5 G5/.5 A5/1.5 E5/.5 C#5/1 B4/.5 A4/.5 B4/1.5 D5/.5 E5/.5 F#5/1.5 A5/2.5 E5/.5 C#5/.5 A4/.5',.55)
    phrase('F',40,0,'B4/.5 D5/.5 E5/.5 F#5/1.5 G5/.5 A5/1.5/1 F#5/.5 D5/1.3/-1 -/.54 E5/1.47/1 G5/.47 F#5/.53 E5/1 B4/1.72/-1',1.2)
    phrase('K',40,0,'G4/.5 A4/.5 B4/1.5 D5/1.5 F#5/1.5 E5/.5 D5/1 A4/.5 D5/.5 E5/1.5 B4/1 G4/.5 B4/.5 D5/.5 B4/1.5 E5/.5 G#5/1 F#5/.5 E5/.5',-.56)
    phrase('V',42,.16,'B4/3.64 B4/1.43 E5/2.5/1 D5/2.85 E5/.88 C#5/3.54',1.91)
    phrase('K',44,0,'D5/1 A4/.5 E5/1.5 G5/.5 F#5/.5 E5/1.47 A5/.53 B5/.5 A5/.5 E5/1',.84)
    # 东门回望
    phrase('K',46,0,'D6/2.46 A5/.54 E5/.5 F#5/.5 E5/1.5 C#5/.5/-1 A4/.5 C#5/.5 E5/.5 F#5/.5 B5/2 A5/.5 F#5/.5 E5/.5 D5/.5 D5/1.53 B4/.47 G4/.5 B4/.5 D5/1',1.)
    phrase('F',46,.51,'A4/.47 E5/1.46 F#5/.49 D5/1.63 E5/.48 A5/1.94/-1 -/.53 F#5/1.41 D5/.53 E5/.51 F#5/1.03 D5/1.5 B4/.5 A4/1.56/-1',1.)
    phrase('K',50,0,'F#5/1.47 D5/.53 A4/1 F#4/.5 E4/.5 G4/1 B4/.5 E5/1.5 D5/1 B4/1 A4/2/-1 E4/.66/-3',-.62)
    phrase('V',50,0,'A4/2.9 D5/1 B4/1.42 G4/1.32 B4/1.21 A4/3.4/-2',1.6)
    # 湖边，留下两小节给水声，旋律只露出一个尾音
    phrase('H',53,.54,'D5/.52/-3 B4/2.52/-1',-3.36)
    phrase('K',54,2.48,'A4/.5/-2 B4/.5 D5/.5 F#5/2.5 E5/.5 D5/1.21 -/.89 A4/1.86/-2',-5.32)
    phrase('H',56,2.52,'D4/.5 E4/.5 F#4/.5 G4/1 B4/.5 D5/2.2/-1',-4.6)
    phrase('K',57,.42,'B4/1.47 A4/.53 G4/1.17/-2 A4/.41 F#4/1.5 D4/.5 A4/2 B4/1.5 D5/.5 G5/1.5 F#5/.5 D5/2.5/-1',-4.3)
    phrase('F',59,1.52,'A4/1.37 B4/.55 D5/1.49 E5/.49 F#5/1.58 D5/.49 B4/2.75/-1 -/.57 Bb4/2.42/-2 A4/1.58/-2',-4.16)
    phrase('K',61,1.43,'G4/.52 B4/1 D5/1 E5/1 D5/.5 Bb4/2.43 A4/1.5 F#4/.5 E4/1.5 D4/.5 E4/1.5 A4/.5 C#5/1.5 E5/.5',-3.29)
    # 回跑道，开篇动机变为完整乐句，最后一声保留六度
    phrase('K',65,0,'F#5/1.5 E5/.5 D5/1.5 A4/.5 B4/1.5 D5/.5 A5/1.5 G5/.5 F#5/2.5 E5/.5 D5/.5 B4/.5 A4/1.5 F#4/.5 C#5/1.5 A4/.5',-.42)
    phrase('F',65,.5,'A4/.5 E5/1.46 F#5/.54 D5/1.47 B4/1.52 G4/1.46/-2 -/.66 D5/2.84 C#5/1.3 A4/2.53/-2',-.42)
    phrase('K',69,.46,'B4/1.51 D5/.51 A5/1.5 G5/.5 F5/1.5 D5/.5 Bb4/.5 A4/1.01 D5/2.97/-1 E5/.52/-1 F#5/2.21/-2',-1.6)
    phrase('V',69,0,'D5/3.78 Bb4/2.24 A4/1.67 F#4/4.4/-2',-2.9)
    phrase('H',71,.05,'D4/.42 F#4/.45 A4/.41 D5/.66 E5/.51 A5/2.8/-2',-3.26)
def climate(b):
    return float(np.interp(b,[1,4,8,16,21,24,27,31,35,40,44,46,48,51,53,56,60,63,65,67,69,71,72],
                           [-8,-3,-2,.7,-1,-1.9,-1,0,.71,1.2,2.2,2.9,1.6,.19,-9,-7,-4,-2.9,.62,0,-.81,-4,-9]))
def orbit():
    # 低音与内声尽量留住同音，跨小节延弓。开头和临水时让出空间。
    for k,lower,upper,seat,db0 in [('B',36,49,.24,.56),('V',56,66,-.31,-3.5),('V',62,73,-.12,-4.88)]:
        n0=None;last=None
        for b,t in enumerate(voicing,1):
            if b<3 or b in ([4,53,54,55,56,72] if k=='B'else [5,7,8,11,13,52,53,54,55,56,57,58,59,72]):
                n0=None;continue
            if k=='B':
                note=t[0]
                if b in (3,9,18,21,32,41,42,44,49,67) and note>=45:note-=12
                if b in (3,7):note+=12
            else:
                # 窄音域串联三度、五度和九度
                home=61 if lower==56 else 68
                order=[1,2,3,4,5] if lower==56 else [3,4,5,6,2,1]
                pool={t[j]%12:order.index(j)for j in order}
                options=[i for i in range(lower,upper+1)if i%12 in pool]
                note=min(options,key=lambda a: abs(a-(home if last is None else last))+.373*abs(a-home)+.471*pool[a%12]+(.31 if a==last else .0))
                if b in (21,35,44,52,64):note=57 if lower==56 else 69
            tim=at(b)
            if n0==note and events[-1]['dur']<3.3 and b not in (16,21,28,36,40,44,46,64,65,71):
                events[-1]['dur']+=3.0
            else:
                late=0 if k=='B'else [.02,.366,.156,.082][(b+lower)%4]
                play(k,tim+late,note,3.98-late,climate(b)+db0,0,'低音' if k=='B'else '内声'+str(lower),
                     .017 if k=='B'else -.036,seat-(.235 if k=='B'else -.394))
            last=n0=note
    # 对位，句尾有下行运动。留出与木管交错的空位。
    for b,off,line,gain in [(6,2.41,'D3/.54 E3/1 F#3/1.6 E3/.5 D3/1.41',-1.2),(14,1.42,'B2/1.56 D3/.48 E3/1.5 A3/1.86',-.4),
          (22,2.49,'F#3/1.41 E3/1.91 C#3/1.37 B2/2.45',.13),
          (32,2.49,'G3/1.5 A3/1.92 C#4/1.43 B3/2.71 A3/2.46',1.7),
          (36,.04,'D3/1.5 E3/.5 F#3/1.52 G3/.501 A3/2.73 E3/.85 D3/2.4 C#3/1.3 F#3/3.1',1.1),
          (44,1.52,'A3/1.83 B3/.6 C#4/2 A3/1.38 D3/3.2',1.84),
          (62,1.53,'G3/1.98 A3/1.49 F#3/.74 D3/1.71 E3/2.14',-1.5),
          (67,1.51,'B3/2.07 F#3/1.35 E3/.65 D3/1.376 G3/2.47 A3/1.4 Bb3/2.38 A3/1.52 F#3/3.42',.4)]:
        phrase('B',b,off,line,gain,'低声应答')
def broken():
    # 左手在需要的地方留到踏板内，右侧竖琴走不同节奏
    forms=[
        [(0,0,3.25),(.51,1,2.12),(1.,2,2.38),(2.5,3,1.21)],
        [(0,0,3.44),(.517,1,2.66),(1.5,3,1.87),(2.,4,1.64),(3.46,2,.55)],
        [(0,0,3.44),(1.,1,1.66),(1.043,3,1.63),(2.511,2,1.06)],
        [(0,0,2.97),(.534,2,1.93),(1.511,3,1.48),(2.496,2,1.48),(2.546,4,1.24)],
        [(0,0,3.5),(.041,2,3.45),(1.52,3,1.54),(3.13,2,.86)],
        [(.074,0,2.85),(.103,1,2.31),(.141,3,2.415)]]
    for b,t in enumerate(voicing,1):
        env=climate(b)
        if b not in (1,2,4,53,54,56,72):
            j=(b*7+b//4)%5
            if b in [3,24,25,52,55,57,60,62,71]:j=5
            for p,i,d in forms[j]:
                k='K' if b not in (3,9,10,17,20,24,28,31,36,38,41,44,48,51,57,60) or i==0 and b>=16 else 'H'
                play(k,at(b)+p,t[i],d,env-5.53+(-1.8 if k=='K'and i>1 else .0),.0 if i else 1.66,'分解')
        if b in (2,4,53,54,56,72):
            if b==53:continue
            for p,i,amp in [(0,0,-6.3),(.611,2,-7.7),(1.54,3,-8)]:
                if i==3 and b in (54,56,72):continue
                play('K'if b!=56 else 'H',at(b)+p,t[i],3.04 if b!=72 else 1.53,env+amp,0,'分解')
        if b==1:
            play('K',.675,50,3.24,-9.42,role='分解')
            play('K',.777,57,2.97,-8.12,role='分解')
            continue
        if b in (5,6,7,9,10,11,12,13,14,15,17,18,19,20,26,27,*range(28,44),46,47,48,49,50,65,66,67):
            beats=[[(.484,1), (2.035,2),(2.51,1)],[(.53,1),(1.53,2),(3.11,1)],
                   [(.023,1),(1.52,1),(2.48,3),(3.49,1)],[(.526,1),(2.53,1)]][(b+b//5)%4]
            for j,(p,i) in enumerate(beats):play('P',at(b)+p,t[i],.538,env-.75,-1.69 if j==2 else 0,'脚步')
        if b in (8,12,14,15,16,17,19,21,23,26,27,*range(29,53),58,60,63,64,65,66,67,68,70):
            tale=[[(.53,3),(1.541,4),(2.02,5),(2.52,6),(3.48,4)],[(1.514,2),(2.03,3),(3.01,4)],
                  [(.51,4),(1.52,5),(3.02,3),(3.53,4)],[(.51,4),(1.,5),(1.47,6),(2.5,5),(3.486,3)]][(b+3*(b//3))%4]
            for j,(p,i) in enumerate(tale):
                if b in (15,21,27,44,45,64):p=2.+.25*j;i=j+2
                note=t[i]+(12 if b in (16,19,21,36,40,43,45,46,48,64,67) else 0)
                play('H',at(b)+p,note,1.65-.129*j,env-5.47+(1.7 if b>35 and b<50 else 0),-1.2*(j%2),'水纹')
def orchestration():
    events.clear()
    theme();orbit();broken()
    events.sort(key=lambda r:(r['beat'],r['k'],r['note']))
    # 同声部、同音同拍只保留较强者，避免采样一致时的相位干涉。
    kept={}
    for e in events:
        key=e['k'],e['note'],round(e['beat']*6)
        if key not in kept or kept[key]['db']<e['db']:kept[key]=e
    return list(kept.values())
parts={'K':'钢琴','H':'竖琴','B':'大提琴','F':'长笛','P':'中提琴拨奏','V':'小提琴群'}
def record(include):
    notes=orchestration()
    print(len(notes),'notes')
    report=[]
    for k,tag in parts.items():
        if include and k not in include:continue
        y=track()
        for e in notes:
            if e['k']!=k:continue
            x,f,attack=voice(k,e['note'],e['dur'],e['db'],e['pos'],e['layer'],e['expr'])
            sec=e['sec']-attack
            insert(y,sec,x)
            report.append((e['sec'],round(e['beat']*18,3),tag,e['role'],e['note'],e['dur'],e['db'],e['pos'],f,round(len(x)/SR,5)))
        save(tag,fade(y,.014,1.51))
    if not include:
        with (BASE/'逐音.csv').open('w',encoding='utf-8-sig',newline='')as f:
            w=csv.writer(f)
            w.writerow(['目标秒','拍点帧0起','乐器','声部','MIDI音高','时值秒','力度dB','声像','单音','含混响前放音秒'])
            w.writerows(sorted(report))
if __name__=='__main__':record(sys.argv[1:])
