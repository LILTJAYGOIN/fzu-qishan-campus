"""F1 终混。CF5 乐队、CF6 雨后与车轮原分轨只读。所有新增声音由本工程生成，无需网络。"""
from 林梢 import *
from rainsound import scene,field,arrival
from flow_audio import get,put,reverb,volcurve,master,target,N,D,match,listen,filehash
import shutil
from scipy.io import wavfile
ROOT=Path(__file__).resolve().parents[2]
A=ROOT/'剪辑/声音'
# 镜头的加减速已经写入 24 格摄影。音乐与设计音不移动落点，只改变动态和空间。
music=[(0,0),(8,0),(12,-.34),(27,-.24),(58,.11),(81,.16),(102,-.19),(116,-.85),
    (126,-.34),(141,-.38),(156,0),(185,.0),(214,.14),(229,-.46),(243,-.95),
    (249,-.57),(258,-.14),(263,-.47),(276,.11),(285,-.15),(292,-.8),(300,-1.32),
    (304.6,-1.83),(311,-.93),(320,.1),(324,.38),(330,-.43),(342,-.35),(351,.08),
    (374,.13),(388,-.21),(400,.03),(408,-.12),(D,0)]
field_level=[(0,0),(8,0),(15,1.23),(28,1.51),(44,1.16),(67,-.47),(79,-.33),(101,.55),
   (112,1.52),(120,1.89),(133,.67),(141,1.78),(159,.81),(183,.84),(206,-.61),
   (226,-.26),(239,.52),(245,1.23),(249,2.13),(254,1.31),(266,1.7),(277,.51),(285,1.31),
   (292,2.1),(297,1.1),(303,1.41),(307,2.31),(318,1.65),(324,1.24),(334,1.94),
   (342,.82),(356,1.3),(369,1.08),(388,.12),(401,0),(D,0)]
def wheel(y,events):
    # 嘉锡大道右侧自由轮。沿既有自行车路径取瞬时轮速，只让停止踩踏时的短促棘爪声透出来。
    actors,path=scene()
    rng=np.random.default_rng(45286)
    a=261.72;b=264.01;anchors=np.arange(a,b+.04,.02)
    q=np.array([field(actors,path,'Ride5',6,t)for t in anchors])
    size=round((b-a)*SR)
    x=np.zeros(size);t=np.arange(size)/SR
    clock=.0
    while clock<t[-1]-.026:
        v=np.interp(a+clock,anchors,q[:,2])
        j=round(clock*SR)
        w=np.arange(round(.0189*SR))/SR
        strike=noise(w,rng,1910,9170)*np.exp(-913*w)*.57
        strike+=np.sin(2*np.pi*w*rng.uniform(2060,2163))*np.exp(-559*w)
        strike+=.39*np.sin(2*np.pi*w*4071)*np.exp(-411*w)
        x[j:j+len(w)]+=strike*rng.uniform(.52,1.16)
        clock+=(.682*np.pi/max(.96,v))/18.*rng.uniform(.97,1.031)
    d,panpos=[np.interp(t+a,anchors,v)for v in q.T[:2]]
    x=x/max(.001,float(np.max(abs(x))))
    x*=db(-47.4)*(11./d)**1.42
    arrival(y,a,fade(x,.681,.789),d,panpos)
    events.append(dict(声音='自由轮细响',区间=[a,b],路径='Ride5.6',距离范围米=[round(float(d.min()),2),round(float(d.max()),2)]))
def liquid(y,events):
    # 水幕的连续落水和锯齿状湿岸的回浪。不同簇不重复波形。
    rng=np.random.default_rng(181129);U=rng.uniform
    for start,sec,p,gain,kind in [(250.08,7.04,.18,-47.4,'校训石下沿水幕'),(286.76,5.72,-.54,-47.8,'南侧桥脚'),
           (290.2,3.286,.61,-48.2,'北侧桥脚'),(312.1,8.56,-.57,-49.,'岸线展开'),(321.3,9.71,.48,-47.4,'双桥倒影'),
           (334.6,9.7,-.41,-48.4,'南馆岸边')]:
        x=np.zeros(round(SR*sec),'f')
        z=0.
        while z<sec-.85:
            w=np.arange(round(U(.32,.84)*SR))/SR
            wave=noise(w,rng,166,527)*.318+noise(w,rng,811,3675)*.14
            wave*=np.sin(np.pi*w/w[-1]).clip(0.,1.)**1.69
            wave*=.45+.55*np.interp(w,np.linspace(0.,w[-1],21),U(.0,1.,21))
            insert(x,z,wave.astype('f'))
            for j in range(int(rng.integers(8,24))):
                freq=U(321,1391) if kind!='校训石下沿水幕' else U(570,2074)
                u=np.arange(round(SR*U(.044,.105)))/SR
                phase=np.cumsum(2*np.pi*freq*(1.+U(.061,.34)*(1.-np.exp(-u*89)))/SR)
                bubble=np.sin(phase)+.208*np.sin(2*phase)+.21*noise(u,rng,731,2811)
                bubble*=(1.-np.exp(-u*840))*np.exp(-u*U(71.,217.))
                insert(x,z+U(.07,.49),bubble*U(.16,.47))
            z+=U(.136,.377) if kind=='校训石下沿水幕' else U(.346,.814)
        t=np.arange(len(x))/SR
        vol=np.sin(t*np.pi/sec).clip(0.,1.)**1.14
        x=x*vol;x*=db(gain)/max(.0001,np.percentile(abs(x),99.999))
        # 回浪的方位变化较慢，避免湖面在左右两端突然切换。
        pos=p+.19*np.cos(t*np.pi/sec)
        x=x[:,None]*np.c_[np.cos(np.pi*(1+pos)*.25),np.sin(np.pi*(1+pos)*.25)]
        insert(y,start,x)
        events.append(dict(声音=kind,区间=[start,round(start+sec,4)],峰值=gain,方位=p))
def sources(folder):
    final=folder.name!='MX1'
    keep={8.639:-2.3,107.67:-.6,244.592:-1.4,246.409:1.3,276.009:-5.1,305.384:-.84,360.17:-3.58}if final else None
    mcurve=[(t,round(d*.45,4)) for t,d in music]if final else music
    fcurve=[(t,round(d*.56,4)) for t,d in field_level]if final else field_level
    origin=A/'CF6';k=A/'CF5'
    base=json.loads((origin/'合成来源.json').read_text('utf8'))
    import ast,hashlib
    archive=ROOT/'工程/迭代/影片AV11_CF6_M1_制作与后期.zip'
    for name,digest in base['sources'].items():
        p=ROOT/name
        if p==ROOT/'制作/rainsound.py':
            # CF6 清单的脚本摘要对应封存文件。核对新增拟音实际调用的三个函数。
            with zipfile.ZipFile(archive)as z:prior=z.read('制作/rainsound.py')
            assert hashlib.sha256(prior).hexdigest()==digest
            def scope(code):
                return {x.name:ast.dump(x)for x in ast.parse(code).body if isinstance(x,ast.FunctionDef)and x.name in ('scene','arrival','field')}
            assert len(scope(prior))==3 and scope(prior)==scope(p.read_bytes())
        else:assert filehash(p)==digest
    for name in ('连飞逐音.csv','乐句.json','近声记录.json','拟音落点.json'):
        shutil.copyfile(origin/name,folder/name)
    match(folder)
    build(folder,keep)
    focus=blk();events=[]
    if not final:wheel(focus,events)
    liquid(focus,events)
    if final:focus*=db(-1.8)
    put(folder,'近水' if final else '轮响与近水',focus)
    with (folder/'补声位置.json').open('x',encoding='utf8')as f:json.dump(events,f,ensure_ascii=False,indent=1)
    # 环境氛围和音乐各有一条缓变音量曲线，保持拨弦和钢琴的瞬态。
    outdoor=get(origin,'雨后_校园').copy()
    volcurve(outdoor,fcurve)
    detail=focus+get(folder,'树冠远近')*db(-1.94)
    outdoor+=detail
    del focus
    outdoor+=reverb(detail,.613)*.397
    del detail
    put(folder,'雨后_校园',outdoor)
    score=get(k,'雨线_乐队').copy()
    volcurve(score,mcurve)
    put(folder,'雨线_乐队',score)
    score+=outdoor
    del outdoor
    premix=fade(noise_filter(score,26,'high'),.076,.762)
    put(folder,'预混',premix)
    del premix,score
    master(folder)
    ref=[archive,origin/'合成来源.json',origin/'分轨/雨后_校园.wav',k/'分轨/雨线_乐队.wav',folder/'连飞逐音.csv',
         Path(__file__),Path(__file__).with_name('林梢.py'),ROOT/'制作/flow_audio.py',ROOT/'制作/mixdown.py',ROOT/'制作/rainsound.py',
         *sorted((folder/'分轨').glob('*.wav')),listen(folder)]
    info=dict(乐曲='雨线 · 连飞变奏',编配='六声部、135 小节、540 拍，原始乐句不变',环境='原拟音与空间声场，不含现场录音和人声旁白',
          乐队相对分贝=mcurve,环境相对分贝=fcurve,附加鸟声分贝=-1.94,分轨参考='先叠加本版雨线_乐队和雨后_校园，再做 26 Hz 高通和两端淡化。近声和树冠已包含在校园分轨内。',
          工程依赖={p.relative_to(ROOT).as_posix():filehash(p)for p in ref})
    with (folder/'合成来源.json').open('x',encoding='utf8')as f:json.dump(info,f,ensure_ascii=False,indent=1)
def main(name):
    assert name.isalnum() and not any(p.is_file()for p in (A/name).rglob('*'))
    sources(target(name))
if __name__=='__main__':main(sys.argv[1])

