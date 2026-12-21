"""跟随同一块墙检查各时刻亮度。只读原 AV11 网格、相机和已输出的视频。"""
from pathlib import Path
import io,sys,zipfile,csv
base=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(base/'制作'))
from fullflight import MASTER,look,perspective,ROOT,FPS,SHUTTER,sequence
from PIL import Image,ImageFont,ImageDraw
import numpy as np,cv2
cv2.setNumThreads(2)
out=ROOT/'核验/续渲/接拍20261219/北翼'
def readgeo():
    with zipfile.ZipFile(ROOT/'工程/qishan.zip')as z:
        pts=np.load(io.BytesIO(z.read('J02_p.npy')))
        ids=np.load(io.BytesIO(z.read('J02_m.npy')))
    assert len(pts)==59530 and ids[29526]==42 and ids[29550]==17
    return pts[29526].astype('f8'),pts[29550].astype('f8')
steel,panel=readgeo()
def project(frame,p=steel):
    eye,g,lens=MASTER.look((frame+.5)/FPS)
    proj=perspective(lens,16/9)@look(eye,g)
    v=p@proj[:,:3].T+proj[:,3]
    return v[:,:2]/v[:,3:4]*[960.,-540.]+[960.,540.]
def mask(p,top,shape):
    h,w=shape
    m=np.zeros((h,w),'u1');pts=np.rint((p-top-.5)*32).astype('i')
    cv2.fillConvexPoly(m,pts,255,shift=5)
    return m
def readvideo(path,offset,marks):
    cap=cv2.VideoCapture(str(path),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
    assert cap.isOpened() and cap.get(5)==24
    for v in marks:
        i=v-offset
        if int(cap.get(1))+44<i:cap.set(1,i)
        while int(cap.get(1))<=i:assert cap.grab()
        ok,im=cap.retrieve()
        assert ok and int(cap.get(1))==i+1
        yield v,im
    cap.release()
def measure(title,src,start,sample):
    out.mkdir(exist_ok=True,parents=True)
    n=len(sample);cols=min(n,6);w,h=190,144
    pic=Image.new('RGB',(cols*w,((n+cols-1)//cols)*(h+19)),(15,27,31))
    draw=ImageDraw.Draw(pic)
    ft=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',14)
    data=[]
    for j,(f,rgb) in enumerate(readvideo(src,start,sample)):
        size=np.array(rgb.shape[:2][::-1]);k=rgb.shape[1]/1920
        p=project(f)*k
        dims=np.rint(np.array([w,h])*k).astype(int)
        x,y=np.maximum(0,np.minimum(size-dims,np.rint(p.mean(0)-dims*.5).astype(int)))
        patch=rgb[y:y+dims[1],x:x+dims[0]]
        g=cv2.cvtColor(patch,cv2.COLOR_BGR2GRAY)
        m=mask(p,(x,y),g.shape)
        sel=cv2.erode(m,np.ones((5,5),'u1'))>0
        luma=g[sel]
        vals=[round(float(a),2) for a in (luma.mean(),luma.std(),np.median(luma))]if len(luma)else [0.,0.,0.]
        pos=(j%cols*w,j//cols*(h+19))
        pic.paste(Image.fromarray(patch[:,:,::-1]).resize((w-1,h)),pos)
        draw.text((pos[0]+3,pos[1]+h),f'{f}    {vals[0]:.0f} / {vals[1]:.1f}',fill='#e9d4a6',font=ft)
        data.append([f,*vals,int(len(luma))])
    pic.save(out/(title+'.jpg'),quality=96,subsampling=0)
    with (out/(title+'.csv')).open('x',encoding='utf-8-sig',newline='')as fw:
        writer=csv.writer(fw)
        writer.writerow(['全局帧','区域均值','区域标准差','区域中位数','内部像素数'])
        writer.writerows(data)
if __name__=='__main__':
    measure('连续预演',ROOT/'验收/航线/全航线_试听_AV11.mp4',0,[4220,4300,4360,4584,4650,4690,*range(4700,5240,15)])
