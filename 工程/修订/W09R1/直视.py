"""按 CF6 全局帧号保存嘉锡楼后翼东立面的视锥候选，兼顾后段的左右补幅。"""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(ROOT/'制作'),str(ROOT/'剪辑/后期F1')]
import numpy as np
from geo import base
from fullflight import MASTER,perspective,look,TOTAL
from 宽幅 import box
from 侧幅 import SIGN
import recording as r
out=ROOT/'核验/修订/W09R1'
def model():
    assert r.digest(r.read(r.CUTS_DIR/'M1/摄影清单.json'))==SIGN
    b=base(150,750,16.53)
    land=np.array([b.p(x,y,z) for x in (67.50,68.38)for y in (9.42,25.32)for z in (-.36,20.9)])
    data=[]
    for n in range(TOTAL):
        eye,g,l=MASTER.look((n+.5)/24)
        if b.local(*eye[:2])[0]<67.45:continue
        m=perspective(l,16/9)@look(eye,g)
        v=land@m[:,:3].T+m[:,3]
        if v[:,3].max()<0:continue
        uv=v[:,:2]/np.maximum(.0001,v[:,3:4])*[960.,-540.]+[960.,540.]
        left,_,right,_=box(n)
        if uv[:,0].min()>right+18 or uv[:,0].max()<left-18 or uv[:,1].max()<-18 or uv[:,1].min()>1098:continue
        data.append((n,*eye,*m.ravel(),*box(n)))
    grid=np.array([b.p(x,y,z)for x in (67.615,68.33)for y in np.linspace(9.47,25.25,21)for z in np.linspace(.042,20.82,27)])
    with (out/'东面候选.npz').open('xb')as f:np.savez_compressed(f,records=data,grid=grid)
    print(len(data))
if __name__=='__main__':model()
