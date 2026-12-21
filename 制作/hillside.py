"""从既有的教学区地形栅格估计远山照明。只供着色，地形和红线不变。"""
from pathlib import Path
from functools import lru_cache
import numpy as np
import cv2
@lru_cache(1)
def light_field(filename,sun):
    with np.load(filename)as data:
        a=np.asarray(data['map'],np.float32)
        o=data['origin'];s=float(data['res'])
    h,w=a.shape
    z=np.maximum(0.,cv2.GaussianBlur(a,(5,5),.58)-8.81)
    dl,dx=np.gradient(z,s)
    # 向阳方向，沿光线退回到当前柱的最高截距。近处每像素一步，远处用几何序列。
    height=z-64.
    for d in np.r_[np.arange(1,16),np.geomspace(16,164,37)]:
        transform=np.array([[1.,0,d*sun[0]],[0,1.,-d*sun[1]]],np.float32)
        higher=cv2.warpAffine(z,transform,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
        height=np.maximum(height,higher-d*sun[2]*s)
    # 在原始 34 米网格上估计沟谷与脊线。不向边缘传播黑色。
    relief=(z-cv2.GaussianBlur(z,(0,0),4.35))*.019+(z-cv2.GaussianBlur(z,(0,0),1.846))*.064
    relief=np.tanh(relief)
    tex=np.asarray(np.dstack([-dx,dl,height,relief]),np.float16)
    coord=(1./(s*w),-1./(s*h),(o[0]+.5)/w,(o[1]+.5)/h)
    return tex,coord
def make(ctx,src,sun,upload):
    tex,coord=light_field(Path(src),tuple(map(float,sun)))
    texture=upload(ctx,tex,False,'f2')
    texture.repeat_x=texture.repeat_y=False
    return texture,coord

