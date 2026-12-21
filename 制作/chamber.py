"""雨后 · 声部采样与表情。48 kHz 浮点立体声，C4=MIDI 60。"""
from pathlib import Path
from functools import lru_cache
from fractions import Fraction
import numpy as np, math, warnings, csv
from scipy.io import wavfile as wav
from scipy import signal as sg
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'剪辑/声音'
SAMPLES=BASE/'单音'
SR=48000
BEAT=.75
SECONDS=216
BUS=BASE/'分轨'
BUS.mkdir(exist_ok=True)
warnings.simplefilter('ignore',wav.WavFileWarning)

def midi(n):
    return 12*(int(n[-1])+1)+'C D EF G A B'.index(n[0])+('#'in n)-('b'in n)
def db(d):
    return 10**(d*.05)
def noise_filter(x,f,kind='low',order=2):
    return sg.sosfilt(sg.butter(order,f,btype=kind,fs=SR,output='sos').astype('f'),x,axis=0)
def track():
    return np.zeros((SR*SECONDS,2),dtype='f')
def pan(u):
    a=(u+1)*math.pi*.25
    return np.array([math.cos(a),math.sin(a)],dtype='f')
def insert(t,sec,y):
    start=round(sec*SR);end=min(len(t),start+len(y))
    lo=max(0,start)
    if end>lo:t[lo:end]+=y[lo-start:end-start]
def fade(y,a,b):
    for x,r in [(y,a),(y[::-1],b)]:
        n=min(len(y),int(r*SR))
        if n<=0:continue
        u=(.5-.5*np.cos(np.arange(n,dtype='f')*(np.pi/n)))
        x[:n]*=u if y.ndim==1 else u[:,None]
    return y
def save(name,y):
    assert np.isfinite(y).all()
    print(name, 'pk %.3f rms %.4f'%(np.abs(y).max(),np.sqrt(np.mean(y*y))))
    wav.write(BUS/(name+'.wav'),SR,y.astype(np.float32,copy=False))
def load(name):
    r,y=wav.read(BUS/(name+'.wav'),mmap=True)
    assert r==SR and y.shape==(SECONDS*SR,2)
    return y

registry={}
for f in sorted(SAMPLES.glob('*.wav')):
    k,n,v=f.stem.split('_')
    # 按音高实测确定各库的八度编号
    registry.setdefault(k,[]).append((midi(n)+(0 if k=='H'else 12),v,f))
@lru_cache(20)
def source(k,f):
    r,y=wav.read(f)
    y=y.astype(np.float32)/(2**(y.dtype.itemsize*8-1))
    if y.ndim==1:y=np.stack((y,y),axis=-1)
    n=r//200
    levels=np.sqrt(np.mean(y[:n*(len(y)//n)].reshape(-1,2*n)**2,axis=-1))
    sustained=k in 'VBF'
    thresh={'F':.09,'V':.16,'B':.18,'K':.06,'H':.08,'P':.10}[k]
    st=int(np.flatnonzero(levels>levels.max()*thresh)[0])
    norm=np.percentile(levels[:min(st+300,len(levels))],77 if sustained else 98)
    x=y[max(0,st-(14 if sustained else 4))*n:][:int(7.65*r)].copy()
    return r,x/max(norm,levels.max()*.37)
def ratio(r,diff):
    return Fraction(SR/r*2**(-diff/12)).limit_denominator(270)
@lru_cache(64)
def prepared(k,n,v):
    note=min((a for a in registry[k]if k!='K' or a[1]==v),key=lambda a:abs(a[0]-n))
    root,_,f=note
    r,x=source(k,f)
    frac=ratio(r,n-root)
    v=sg.resample_poly(x[:int(r*(7 if k in 'BFV'else 5.1))],frac.numerator,frac.denominator,axis=0)
    hpf={'K':42,'H':70,'P':82,'B':43,'F':218,'V':154}[k]
    v=noise_filter(v,hpf,'high')
    # 轻收空间宽度，原录音的两侧声道仍各自保留
    width={'K':.79,'H':.62,'B':.74,'V':.84,'F':.38,'P':.65}[k]
    v=v*width+v.mean(axis=1,keepdims=True)*(1-width)
    return noise_filter(v,{'K':12400,'B':7200,'F':9200,'V':7810,'P':9200,'H':9300}[k]),f.name

def voice(k,n,duration,level,pos,layer,expression):
    synth,filename=prepared(k,n,layer)
    sustained=k in 'VBF'
    atk={'K':.0021,'H':.0028,'P':.004,'V':.29,'B':.18,'F':.072}[k]
    tail={'K':.56,'H':.82,'P':.29,'V':.41,'B':.39,'F':.147}[k]
    s=synth[:round((duration+tail)*SR)].copy()
    dur=len(s)/SR
    a=min(dur*.28,atk)
    b=min(dur*.44,tail+(.21 if sustained else 0))
    fade(s,a,b)
    s*=db(level)*pan(pos)
    if sustained:
        u=np.arange(len(s),dtype='f')/len(s)
        swell=np.sin(np.pi*u)**1.6
        s*=(1+(swell-.6)*expression)[:,None]
    # 长弓预留起奏时间，跨过钢琴击弦点
    return s,filename,{'V':.215,'B':.17,'F':.067,'P':.014,'H':.009,'K':.007}[k]
