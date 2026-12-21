"""雨停后的林梢。全部为原创新合成，非录音，不作鸟种鉴定。
选择实际榕树与樟树的树冠位置，依据耳距、相对速度和方位投射到双声道。
"""
from pathlib import Path
import sys,json,math,zipfile
import numpy as np,scipy.signal as sig
from scipy.io import wavfile
from scipy.interpolate import PchipInterpolator
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'制作'))
from rainsound import MASTER,arrival,blk,SR,db,noise_filter,put,fade
from chamber import pan,insert
def trees():
    pos=[];ids=[]
    with zipfile.ZipFile(ROOT/'工程/qishan.zip') as z:
        for file in z.namelist():
            if not file.endswith('_i.npy')or '_end' in file:continue
            k=file[:-6]
            if not k.startswith(('Avenue','camphor','banyan')):continue
            I=np.load(z.open(file))
            z0=np.max(np.load(z.open(k+'_p.npy'))[:,:,2])
            for j,m in enumerate(I):
                pos.append([m[0],m[1],m[2]+.777*z0*m[6]])
                ids.append((k,j))
    return np.asarray(pos,float),ids
def choose(pool,t,side,distance):
    pos,ids=pool
    x,y,z,angle,*_=MASTER(t)
    q=pos-[x,y,z];r=np.linalg.norm(q,axis=1)
    pan=(q[:,0]*np.sin(angle)-q[:,1]*np.cos(angle))/r
    depth=(q[:,0]*np.cos(angle)+q[:,1]*np.sin(angle))/r
    j=int(np.argmin(np.abs(r-distance)+9.6*np.abs(side-pan)+6.32*np.abs(.6-depth)))
    return ids[j],pos[j]
def location(p,t):
    x,y,z,angle,*_=MASTER(t)
    d=p-[x,y,z];r=np.linalg.norm(d)
    return r,(d[0]*np.sin(angle)-d[1]*np.cos(angle))/r
def noise(t,rng,f0,f1):
    n=noise_filter(rng.normal(size=len(t)).astype('f'),(f0,f1),'bandpass')
    return n/max(.0001,np.std(n))
# 每一项为起点、时长、相对振幅与基频弧线。留出气口，允许同一次鸣叫的两支声道交错。
calls={
 '碎啼':[(.0,.081,.63,[3420,4190,5208,4860,3405,2840]),(.146,.065,.91,[3611,4031,4850,3710,2248]),
        (.235,.119,1.,[3281,3850,3556,3691,4528,3828,2160]),(.506,.077,.69,[4301,5061,4967,3801,3292])],
 '林答':[(.0,.132,.87,[2544,2838,3142,3426,3256,2450,2146]),(.193,.095,.78,[2356,2774,3181,2611,1891]),
        (.294,.049,.33,[3449,3757,2763,2488]),(.347,.182,1.,[2092,2588,2519,2834,3112,3207,2750,2092])],
 '岸上':[(.0,.053,.45,[2690,3402,4074,3615]),(.075,.079,.92,[3240,3960,4580,3131,2665]),(.204,.071,.81,[2820,3937,4020,3582,3010]),
        (.418,.095,.96,[2511,3278,3620,2829,2284]),(.531,.059,.54,[3270,3408,3083,2601]),
        (.673,.155,.88,[1982,2374,2834,2982,2441,1780])],
 '掠枝':[(.033,.069,1.,[5131,5671,5391,3500,4320,3659]),(.139,.053,.87,[4738,5589,4474,3615])]}
def chirp(style,pitch,rng):
    U=rng.uniform;speed=U(.89,1.135)
    line=np.zeros(round(1.16*SR))
    for a,length,vol,hz in calls[style]:
        t=np.arange(round(SR*length*speed*U(.91,1.09)))/SR
        x=t/t[-1]
        f=PchipInterpolator(np.linspace(0.,1.,len(hz)),np.array(hz)*U(.97,1.031,len(hz)))(x)
        osc=2*np.pi*np.cumsum(U(31,63)*(1.+.48*x+.31*np.sin(9.*x)))/SR
        f=f*pitch*(1.+U(.006,.032)*np.sin(osc)+.012*noise(t,rng,61,181))
        phi=2*np.pi*np.cumsum(f)/SR
        snd=np.sin(phi)+.214*np.sin(phi*2+.73)+.037*np.sin(phi*3)
        snd+=.21*np.sin(1.093*phi+2.*np.sin(1.21*osc))*np.sin(4*np.pi*x)**2
        snd+=.108*noise(t,rng,1837,6153)+.065*noise(t,rng,4130,8630)
        env=np.sin(np.pi*x).clip(0.,1.)**U(.64,1.48)
        env*=.87+.133*np.sin(osc)+.127*np.sin(osc*.47+.13)
        env*=np.interp(x,np.linspace(0.,1.,8),U(.74,1.,8))
        j=round((a*speed+U(.0,.01))*SR)
        line[j:j+len(t)]+=snd*vol*env
    return line/max(np.max(np.abs(line)),1.e-9)
SPOTS=[
 # 秒、声型、移调、左右、拟距、相对峰值
 (8.639,'碎啼',.903,.69,18,-39.8),(28.037,'林答',1.063,-.43,24,-41.3),
 (107.67,'掠枝',.96,.7,29,-39.8),(114.871,'岸上',.944,-.58,24,-37.1),
 (117.182,'掠枝',.89,.68,35,-43.2),(140.861,'碎啼',1.017,.56,20,-39.8),
 (244.592,'林答',1.073,-.74,27,-38.2),(246.409,'掠枝',.829,.67,35,-42.8),
 (264.88,'碎啼',.919,.5,14,-38.2),(276.009,'掠枝',.894,-.47,20,-38.6),
 (298.780,'林答',.947,-.51,21,-40.7),(305.384,'掠枝',.872,.55,23,-42.1),
 (318.17,'岸上',.878,-.72,29,-37.5),(341.936,'林答',1.019,.64,29,-38.3),
 (360.17,'碎啼',.842,.51,32,-39.6)]
def build(folder,keep=None):
    rng=np.random.default_rng(1739121);pool=trees();events=[];family=blk()
    for at,style,ratio,side,goal,peak in SPOTS:
        ids,where=choose(pool,at+.213,side,goal)
        audio=chirp(style,ratio,rng)
        if keep is not None:
            # 保持已试听的声型与气口。静音和钢琴、木管重音重合的部分。
            if at not in keep:
                rng.uniform(.81,1.21,4)
                continue
            peak+=keep[at]
            if at==246.409:
                # 校名石后第二声落在左侧较远的另一棵榕树上。
                loc=pool[1].index(('banyan5',58))
                ids,where=pool[1][loc],pool[0][loc]
        grid=np.arange(0.,1.181,.01)
        q=np.array([location(where,at+dt) for dt in grid])
        d,panpos=[np.interp(np.arange(len(audio))/SR,grid,c)for c in q.T]
        mean=float(d.mean())
        air=noise_filter(audio,min(13290,313692/max(31,mean)))
        out=air*db(peak)*np.clip((goal/d)**1.07,.21,1.21)
        arrival(family,at,out,d,panpos)
        # 第一声在几何到时之后，远侧反射较暗、较窄，无突然的声道切换。
        for lag,gain,pos in [(.027,.143,-.32),(.071,.094,.51),(.128,.066,-.17),(.171,.034,.82)]:
            q=lag*rng.uniform(.81,1.21)
            single=noise_filter(out,5177.-13533.*q)
            insert(family,at+q+mean/343.,(single*gain)[:,None]*pan(pos))
        events.append(dict(起始=at,声型=style,树木=ids,世界坐标=np.round(where,3).tolist(),平均距离米=round(mean,2),
           平均左右=round(float(panpos.mean()),3),平均延时毫秒=round(mean/.343,2),峰值=peak))
        print(at,style,ids,round(mean,2),round(float(panpos.mean()),2),flush=True)
    put(folder,'树冠远近',family)
    with (folder/'树冠声位.json').open('x',encoding='utf-8')as f:json.dump(events,f,ensure_ascii=False,indent=1)
if __name__=='__main__':
    folder=ROOT/'剪辑/声音'/sys.argv[1]
    assert sys.argv[1].isalnum()
    (folder/'分轨').mkdir(parents=True,exist_ok=False)
    build(folder)
