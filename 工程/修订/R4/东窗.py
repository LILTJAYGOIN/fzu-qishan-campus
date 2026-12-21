"""跟随三扇有效外开窗压低过亮天光。取 R3 网格四角和 CF6 投影。只用于后期，不进底片。"""
import sys,zipfile,cv2,numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
from 湖岸 import MODEL,arr,QA,sha
from functools import lru_cache
IDS=[81584,81708,81287]
PROJ=ROOT/'核验/修订/R3/视野.npz'
LOW=3464;HI=3656
@lru_cache(None)
def project():
    with zipfile.ZipFile(MODEL)as z:
        p=arr(z,'N01_p')[IDS]
        assert np.allclose(np.ptp(p[:,:,2],axis=1),1.582,atol=.002)
    with np.load(PROJ)as z:
        rows=z['rows'][LOW-1:HI+1]
    assert np.allclose(rows[:,0],np.arange(LOW-1,HI+1))
    m=rows[:,4:20].reshape(-1,4,4)
    q=np.einsum('icd,kjd->ikjc',m[:,:,:3],p)+m[:,None,None,:,3]
    assert np.min(q[:,:,:,3])>0
    uv=q[:,:,:,:2]/q[:,:,:,3:]*[960.,-540.]+[959.5,539.5]
    assert uv[0,:,:,0].min()>1928 and uv[-1,:,:,0].max()<-8
    return uv.astype('f4')
def trim(im,i,strength=.40,log=None):
    if not LOW<=i<HI:return im
    q=project()
    idx=i-LOW+1
    out=im
    for j,key in enumerate(IDS):
        shape=q[idx,j]
        motion=(q[idx+1,j]-q[idx-1,j])*.5
        e=shape[None,:,:]+np.linspace(-.215,.215,9)[:,None,None]*motion[None,:,:]
        x,y,w,h=cv2.boundingRect(np.float32(e.reshape(-1,2)))
        l,t=max(0,x-4),max(0,y-4)
        r,b=min(im.shape[1],x+w+4),min(im.shape[0],y+h+4)
        if l>=r or t>=b:continue
        coverage=np.zeros((b-t,r-l),'f4');tmp=np.empty_like(coverage,dtype='u1')
        for v in e:
            tmp.fill(0)
            cv2.fillConvexPoly(tmp,np.rint((v-[l,t])*32).astype('i4'),255,cv2.LINE_AA,5)
            coverage+=tmp
        a=cv2.GaussianBlur(coverage/(len(e)*255.),(5,5),.84)
        roi=im[t:b,l:r]
        color=roi.astype('f4')
        lum=(color@np.array([.2126,.7152,.0722],'f4'))[:,:,None]
        # 在运动模糊的混合像素里保留框、窗下墙及暖色反射。
        mix=np.clip((lum-53.)/46.,0.,1.)
        use=(mix*mix*(3.-2.*mix))*np.clip((color[:,:,2:3]-color[:,:,:1]+16.)/20.,0.,1.)
        grad=a[:,:,None]*use
        levels=np.maximum(lum-29.,0.)
        fixed=color-grad*(strength*levels+strength*1.44*(color-lum))
        corrected=np.clip(np.rint(fixed),0.,255.).astype('u1')
        if out is im:out=im.copy()
        out[t:b,l:r]=corrected
        if log is not None:
            changed=np.max(cv2.absdiff(corrected,roi),axis=2)
            mask=a>.80
            log.append([int(i),int(key),int((changed>=5).sum()),int(changed.max()),
                round(float(lum[mask].mean()),2)if mask.any()else None,round(float((corrected.astype('f4')@np.array([.2126,.7152,.0722],'f4'))[mask].mean()),2)if mask.any()else None])
    return out
def info():
    return dict(程序=sha(Path(__file__)),投影=sha(PROJ),面号=IDS,范围=[LOW,HI],说明='仅在紫金楼东翼外开窗朝向摄影机时，对三扇窗内过亮的冷色天空反射做局部收光。按快门时间积分，保留窗框及暖色反光。')

