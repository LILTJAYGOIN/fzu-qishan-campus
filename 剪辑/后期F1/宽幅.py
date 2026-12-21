"""《循弧入湖》2.39∶1 放映窗口。保持 24 格的时间线和 16∶9 原片，字卡在放映画幅内最后排印。"""
import sys,functools
from pathlib import Path
from 侧幅 import ROOT,Q,R,read,EXT,SIDE,OVER,WIDTH,cv2,np,pack
import finishlook as fl
from PIL import Image
from scipy.ndimage import gaussian_filter1d
N=9960
BARS=138
ACTIVE=1080-BARS*2
assert ACTIVE==804
T0=4192; T1=4830
WIDE=1064
NAME='W1'
def smoother(z):
    z=np.clip(z,0.,1.)
    return z*z*z*(10.+z*(-15.+6.*z))
def track():
    # 跟随上升与俯拍调整上下留量。横向对称，始终保持原消失点的水平位置。
    anchors=np.array([
        (0,19),(135,19),(210,60),(330,121),(511,146),(640,168),(920,169),
        (1068,162),(1162,185),(1269,259),(1368,186),(1500,134),
        (1730,123),(1911,105),(2060,117),(2220,138),(2360,148),
        (2490,128),(2580,76),(2710,81),(2835,139),(3060,116),
        (3220,90),(3384,134),(3550,139),(3710,169),(3840,185),
        (3880,207),(4040,276),(4250,276),(4510,276),(4625,270),(4820,141),(9960,141)])
    f=np.arange(N)
    base=gaussian_filter1d(np.interp(f,*anchors.T),37,mode='nearest',truncate=4.5)
    # 杨鸿耀楼随上升从左下退出，最后一个完整题名仍在窗口内。
    u=smoother((f-1072)/194)*(1.-smoother((f-1267)/163))
    base=base*(1.-u)+276.*u
    v=smoother((f-T0)/(T1-T0))
    h=ACTIVE+(WIDE-ACTIVE)*v
    # 展开时保留高塔屋檐和底部楼名。东门收正后直至驶离图书馆，放映窗的尺度和位置均锁定。
    top=base*(1.-v)+16.*v*(1.-smoother((f-4548)/276)+smoother((f-5556)/116))
    top=np.clip(top,0.,1080.-h)
    assert np.all(top>=0.) and np.all(top+h<=1080.) and h.max()*1920/ACTIVE<=WIDTH
    assert np.ptp(top[5673:8448])<1.e-8 and np.ptp(h[5673:8448])<1.e-8
    return top,h
Y,H=track()
def box(i):
    m=(H[i]/ACTIVE-1.)*960.
    return (-m,Y[i],1920.+m,Y[i]+H[i])
def projected(i,uv):
    return (uv-[960,Y[i]])*(ACTIVE/H[i])+[960,BARS]
def window(i):
    return i>T0
def checkcrop(i,height=1080):
    s=height/1080
    return tuple(round(k*s,4)for k in box(i))
def sides(strip):
    l,r=np.split(strip,2,axis=1)
    return [cv2.resize(k,(EXT+OVER,1080),interpolation=cv2.INTER_LANCZOS4)for k in (l,r)]
# 接缝放在共同可见的区域内。端头两侧保留 8 像素完全来自同一层，防止边界采样复用。
fade=np.rint(4096*smoother((np.arange(OVER)+.5-8)/(OVER-16))).astype('i4')[None,:,None]
def overlap(a,b):return ((a*(4096-fade)+b*fade+2048)>>12).astype('u1')
def stitch(rgb,strip,spread=320.):
    left,right=sides(strip)
    dest=np.empty((1080,WIDTH,3),'u1')
    dest[:,:EXT]=left[:,:EXT];dest[:,-EXT:]=right[:,-EXT:]
    dest[:,EXT:-EXT]=rgb
    dest[:,EXT:EXT+OVER]=overlap(left[:,EXT:],rgb[:,:OVER])
    dest[:,-EXT-OVER:-EXT]=overlap(rgb[:,-OVER:],right[:,:OVER])
    # 外延在起点不足一个像素，逐渐增加搭接带贡献，避免第一张辅助画面突现。
    if spread<40.:
        a=float(smoother(spread/40.))
        dest[:,EXT:EXT+OVER]=cv2.addWeighted(dest[:,EXT:EXT+OVER],a,rgb[:,:OVER],1.-a,0.)
        dest[:,-EXT-OVER:-EXT]=cv2.addWeighted(dest[:,-EXT-OVER:-EXT],a,rgb[:,-OVER:],1.-a,0.)
    return dest
def area(im,b):
    return np.asarray(Image.fromarray(im).resize((1920,ACTIVE),Image.Resampling.LANCZOS,box=tuple(map(float,b))))
def matte(rgb,i,side=None):
    b=np.asarray(box(i),float)
    if window(i):
        if side is None:side=read(R/NAME,i)
        src=stitch(rgb,side,-b[0])
        b[::2]+=EXT
    else:src=rgb
    out=np.zeros_like(rgb)
    out[BARS:1080-BARS]=area(src,b)
    return out
original=fl.schedules
def placement(style=3):
    cards=original(style)
    if style==3:
        return [(n,t,(x if j<2 else 213,167 if j<2 else 701,img))for j,(n,t,(x,y,img))in enumerate(cards)]
    return cards
def install():
    fl.schedules=placement
    fl.titles.cache_clear()
def finish(rgb,i,style=3,side=None):
    if not style:return fl.grade(rgb)
    assert style==3
    out=fl.finish(matte(rgb,i,side),i,style)
    assert not np.any(out[:BARS])and not np.any(out[-BARS:])
    return out
def spec():
    return dict(画布=[1920,1080],上下黑边=BARS,有效画幅=[1920,ACTIVE],横纵比=round(1920/ACTIVE,6),
               侧幅=NAME,展开开始=T0,展开完成=T1,直推定框=[5673,8448],原片='M1',中心='对称',字稿版本=3)

