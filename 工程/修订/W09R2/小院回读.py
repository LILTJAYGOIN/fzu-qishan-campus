"""独立核对嘉锡楼实墙，在发行文件中确认原有窗扇和外机所在区域使用了修订图像。
用合成前后两次摄影按原时刻计算像素差。只在墙体及邻窗投影内区分旧版、新版，避开其他地物。
"""
from 院落合片 import fix,ROOT,QA,sha,save,c,w,NEAR,md,install,合片,np,hashlib
from 实墙 import axis
from 北翼测光 import project
from 净片点检 import read
from 试底复看 import source
import cv2,sys
PICKS=[859,885,914,946,984,1008,1031,1055,1072,2144,2152,2220,2310,2349]
def local_mask(i,wide):
    xyz=np.array([axis.p(x,y,z)for x in (67.49,68.48)for y in (8.83,26.17)for z in (-.37,21.12)])
    pix=project(i,xyz)
    if wide:pix=w.projected(i,pix)
    ok=np.zeros((1080,1920),'u1')
    cv2.fillConvexPoly(ok,cv2.convexHull(np.rint(pix).astype('i4')),1)
    if wide:ok[:138]=ok[-138:]=0
    return ok.astype('bool')
def capture(near):
    key=install(near)
    合片.prepare('北翼面光','F2','check')
    folder,_,rows,k=c.catalog('M1')
    assert k==fix.BASE
    if near:
        files=[(ROOT/'验收/连拍'/(NEAR+'.mp4'),True,810)]
    else:
        files=[(c.names('M1','F2','画面')[3],True,0),(c.names('M1','F2','净片')[2],False,0)]
    output=dict(补摄=key,方法='按全局帧与原卷校时。回读 BT.709 画面，求实墙附近新旧图像至少一个通道相差 18 级的像素。报告这些像素的 RGB 平均绝对差。未达 80 个像素的时刻，静帧只列数值。',文件={})
    for path,wide,offset in files:
        samples=[]
        for i in PICKS:
            if near and i>=1134:continue
            prev=source(i,folder,rows)
            old=w.finish(prev,i,3 if wide else 0)
            new=c.finish(prev,i,3 if wide else 0)
            visible=local_mask(i,wide)
            z=(cv2.absdiff(old,new).max(axis=2)>=18)&visible
            n=int(z.sum())
            actual=read(path,i-offset,True)
            a=float(cv2.absdiff(actual,old)[z].mean()) if n else None
            b=float(cv2.absdiff(actual,new)[z].mean()) if n else None
            rec=dict(帧=i,像素=n,距旧版=round(a,4)if n else None,距修订版=round(b,4)if n else None,投影区域面积=int(visible.sum()))
            if n>=80:assert b<a*.6,rec
            samples.append(rec)
        selected=[s for s in samples if s['像素']>=80]
        assert 914 in [s['帧']for s in selected]
        summary=dict(摘要=sha(path),核查时刻=len(samples),明显变化时刻=len(selected),取样=samples)
        output['文件'][c.rel(path)]=summary
        print(path.name,len(selected),[s for s in selected if s['帧']==914],flush=True)
    p=QA/('后翼片段回读.json'if near else '正片与净片实墙回读.json')
    if p.exists():assert c.read(p)==output
    else:save(p,output)
if __name__=='__main__':capture('近景'in sys.argv)
