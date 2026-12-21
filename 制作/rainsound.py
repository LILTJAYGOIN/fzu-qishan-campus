"""在《雨线》连续配器上复录新机位环境。额外拟音用实际行进速度、足底入地时间和声源方向计算。
先运行 solecheck.py 和相应的版本号。原配器取自 CF5。用 --tag 指定同机位的分轨目录。
"""
from flow_audio import (atmosphere,master,match,filehash,listen,blk,db,noise_filter,fade,reverb,
    target,get,put,sec,N,SR,D,TOTAL,FPS,MASTER,CUTS)
from pathlib import Path
from motion import Paths
import numpy as np
import sys,csv,ctypes,shutil,math,io,json,zipfile,skyway
ROOT=Path(__file__).resolve().parents[1]
ORIGIN=target('CF5')
def prepare(folder):
    for n in ['连飞逐音.csv','乐句.json']:
        if not (folder/n).exists():shutil.copy2(ORIGIN/n,folder/n)
        assert filehash(ORIGIN/n)==filehash(folder/n)
    match(folder);match(ORIGIN)
    if not (folder/'拟音落点.json').exists():atmosphere(folder)
def scene():
    with zipfile.ZipFile(ROOT/'工程/qishan.zip')as z:
        info=json.loads(z.read('scene.json'))
        actors={q['key']:q for q in info['objects']if q['anim']}
    return actors,Paths(info['info']['motion'])
def field(actor,path,rider,slot,t):
    anim=next(a for i,a in actor[rider]['anim']if i==slot)
    ax,ay,az=path.pose(anim,t)[:3]
    x,y,z,r,*_=MASTER(t)
    delta=np.array([ax-x,ay-y,az+.16-z])
    dist=np.linalg.norm(delta)
    pan=(delta[0]*np.sin(r)-delta[1]*np.cos(r))/dist
    vel=4.*(path.progress(anim,t+.125)-path.progress(anim,t-.125))
    return [dist,pan,vel]
def arrival(buf,at,snd,distance,position):
    # 小校场中两耳的到时差和强度差，按 48 kHz 采样点取整。
    u=np.clip(position,-1.,1.)
    for j in [0,1]:
        shift=np.rint(SR*(at+distance/343.+(.5-j)*.00054*u)).astype('i8')
        g=(np.cos if j==0 else np.sin)(np.pi*(1.+.82*u)/4.)
        wave=snd*g
        if np.ndim(shift)==0:
            buf[shift:shift+len(snd),j]+=wave
        else:
            t=np.arange(len(snd))+shift
            buf[t[0]:t[-1]+1,j]+=np.interp(np.arange(t[0],t[-1]+1),t,wave).astype('f')
def add(folder,version='AV11'):
    assert version.isalnum()
    actors,route=scene()
    rng=np.random.default_rng(329517)
    U=rng.uniform
    line=blk()
    marks=[]
    def noise(t,lo,hi):
        s=noise_filter(noise_filter(rng.standard_normal(len(t),dtype='f'),lo,'high'),hi)
        return s/np.std(s)
    def unit(x):return x/max(float(abs(x).max()),1.e-8)
    # 行道树下和石坪上的两辆车。轮胎底噪叠加稀疏水粒，车轮轻响随轮速放慢。
    for slot,start,end,radius,level in ((7,3.61,8.83,18.,-57.5),(6,259.41,266.62,11.6,-49.5)):
        anim=next(a for j,a in actors['Ride5']['anim']if j==slot)
        assert actors['Ride5']['props']['carrier']=='city-bicycle'
        anchors=np.arange(start,end+.024,.02)
        t=np.arange(round((end-start)*SR))/SR
        x=np.array([field(actors,route,'Ride5',slot,a)for a in anchors])
        d,p,speed=[np.interp(start+t,anchors,v)for v in x.T]
        q=.0715*np.cumsum(speed)*(2*np.pi*7./SR)
        snd=(.726+.109*np.cos(q*1.08))*(noise(t,295,1168)+noise(t,1109,4196)*.674)
        snd+=.379*noise(t,4750,7204)
        span=0.
        while span<t[-1]-.06:
            idx=round(span*SR)
            dur=U(.007,.021);u=np.arange(round(dur*SR))/SR
            phase=U(-np.pi,np.pi)
            click=(noise(u,926,5830)*.73+np.sin(u*U(2800,3500)*6.283+phase)*.246)*np.exp(-u*U(220,543))
            snd[idx:idx+len(u)]+=click*U(1.,6.)
            span+=float(U(.93,1.07)*2.112/(max(speed[idx],1.)*19.))
        for _ in range(88):
            idx=int(U(.03,t[-1]-.04)*SR)
            u=np.arange(728)/SR
            snd[idx:idx+728]+=noise(u,1107,5896)*np.exp(-u*U(122.,525.))*U(.41,4.82)
        snd*=db(level)*(radius/d)**1.72*np.clip(speed/1.89,0.,1.2)
        arrival(line,start,fade(snd,1.511,1.36),d,p)
        a=np.argmin(d)
        marks.append(dict(kind='石面车轮',actor='Ride5',slot=slot,path=anim[0],start=start,end=end,
              nearest=round(start+t[a],4),metres=round(float(d[a]),4),pan=round(float(p[a]),4)))
    # 日晷前过路者。找到每脚从抬起到鞋底进入接触区的时刻，不猜固定节拍。
    source=ROOT/f'核验/全域/{version}/鞋底和铺面.csv'
    expected=json.loads((source.parent/'清单核对.json').read_bytes())['hash']
    assert expected==filehash(ROOT/'工程/qishan.zip')
    with source.open(encoding='utf-8-sig')as stream:
        rows=[r for r in csv.DictReader(stream)if r['网格']=='Walk6']
    assert len(rows)==sum(CUTS[s].length for s in ('8a','8b','8f'))
    for before,now in zip(rows,rows[1:]):
        for side in ('左脚mm','右脚mm'):
            if not (float(before[side])>=7. and float(now[side])<7.):continue
            f=CUTS[now['镜头']].start+int(now['帧'])
            a=(f+.5)/FPS
            if not 292.45<a<297.32:continue
            d,p,v=field(actors,route,'Walk6',0,a)
            u=np.arange(round(U(.196,.271)*SR))/SR
            tap=noise(u,83,431)*np.exp(-u*U(30.,54.))
            tap+=.446*noise(u,440,1778)*np.exp(-u*U(55.,101.))
            roll=np.maximum(0.,u-U(.024,.044))
            tap+=np.minimum(1.,roll/.006)*np.exp(-roll*21.)*(.257*noise(u,311,987)+.292*noise(u,1443,5031))
            tap*=np.minimum(1.,u/.0019)
            pulse=unit(tap)*db(U(-34.,-32.2))*min(1.,(5.7/d)**1.82)
            pulse*=min(1.,(297.4-a)/.91,(a-292.3)/1.3)
            arrival(line,a,pulse,d,p)
            marks.append(dict(kind='湿石脚步',actor='Walk6',slot=0,side=side[:1],frame=f,second=round(a,4),
                metres=round(float(d),3),pan=round(float(p),3),speed=round(float(v),3)))
    put(folder,'路面近声',line)
    (folder/'近声记录.json').write_text(json.dumps(dict(source=version,frames=TOTAL,events=marks,
        sole=filehash(source),camera=filehash(ROOT/'制作/controls.py'),mount=filehash(Path(skyway.__file__)),scene=filehash(ROOT/'工程/qishan.zip')),
        ensure_ascii=False,indent=1),'utf8')
def mix(folder,level=0.):
    music=get(ORIGIN,'雨线_乐队')
    y=get(folder,'余滴与车铃')*db(.83)
    y+=get(folder,'林间风')*db(-1.99)
    y+=get(folder,'水幕与湖岸')*db(2.43)
    y+=get(folder,'路面近声')*db(level)
    y+=reverb(y,.793)*.538
    put(folder,'雨后_校园',fade(y,.058,.686))
    y+=music
    put(folder,'预混',fade(noise_filter(y,26,'high'),.076,.762))
    master(folder)
    refs=dict(music='CF5/分轨/雨线_乐队.wav',notes='CF5/连飞逐音.csv',scene=folder.name+'/分轨/雨后_校园.wav',dry_gain_dB=level,
        sources={str(p.relative_to(ROOT)):filehash(p)for p in [ORIGIN/'连飞逐音.csv',ORIGIN/'分轨/雨线_乐队.wav',
             ROOT/'制作/rainsound.py',*(folder/'分轨').glob('*.wav'),listen(folder)]})
    (folder/'合成来源.json').write_text(json.dumps(refs,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':
    if sys.platform=='win32':ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
    folder=target(sys.argv[sys.argv.index('--tag')+1] if '--tag' in sys.argv else 'CF6')
    if folder==ORIGIN:raise ValueError('请保留原配器目录')
    prepare(folder)
    if 'mix'not in sys.argv:add(folder,sys.argv[sys.argv.index('--model')+1] if '--model' in sys.argv else 'AV11')
    if 'near'not in sys.argv:mix(folder)

