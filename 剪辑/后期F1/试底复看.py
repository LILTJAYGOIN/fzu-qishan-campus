"""宽银幕试底。输出原尺寸构图、搭接处测量与定位总表。对没有完成中心卷的帧单列说明。"""
from 宽幅 import *
import subprocess,hashlib,json,csv,math,os
import conform as c
from PIL import ImageDraw,ImageFont
from 侧幅 import SIGN,file
def source(n,folder,rows):
    row=next((r for r in rows if r['first']<=n<r['end']),None)
    if row is None:return None
    path,log=c.locations(folder,row)
    j=n-row['first']
    d=c.read(log);q=d['timings'][j]
    assert q['frame']==n and d['token']==SIGN
    cmd=['ffmpeg','-v','error','-xerror','-nostdin','-ss','%.9f'%(j/24),'-threads','3','-i',str(path),
         '-map','0:v','-frames:v','1','-threads','2','-pix_fmt','rgb24','-f','rawvideo','-']
    b=subprocess.check_output(cmd)
    assert hashlib.md5(b).hexdigest()==q['md5']
    return np.frombuffer(b,np.uint8).reshape((1080,1920,3))
def joint(rgb,strip):
    left,right=sides(strip)
    # 减小采样栅格差别的影响。用 8×8 块平均量度光色，另报未平滑的像素差。
    out=[]
    for a,b in ((rgb[:,:OVER],left[:,EXT:]),(rgb[:,-OVER:],right[:,:OVER])):
        s=np.s_[8:1072,8:-8]
        mae=float(cv2.absdiff(a[s],b[s]).mean())
        delta=cv2.resize(a[s],(14,133),interpolation=cv2.INTER_AREA).astype('i2')-cv2.resize(b[s],(14,133),interpolation=cv2.INTER_AREA)
        out+=[round(x,4)for x in (mae,float(np.abs(delta).mean()),float(np.percentile(np.abs(delta),99)),float(delta.mean()))]
    return out
def proof(tag,name=NAME,firsts=True):
    install()
    import 映色
    映色.install()
    p=Q/name/'试底'
    d=Q/tag;d.mkdir(parents=True,exist_ok=False)
    folder,manifest,rows,token=c.catalog('M1',False)
    assert token==SIGN
    nums=(list(map(int,('0','60','119','133','1130','1765','3374'))) if firsts else [])+sorted(int(q.stem)for q in p.glob('*.png'))
    summary=[]
    font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',16)
    W=400;H=200;cols=3;page=18
    for j,n in enumerate(nums):
        if j%page==0:
            canvas=Image.new('RGB',(W*cols,H*math.ceil(min(page,len(nums)-j)/cols)),(16,22,27))
        rgb=source(n,folder,rows)
        layer='M1'
        a=None;joints=[]
        if window(n):
            a=read(R/name,n);layer='M1 + '+name
            if rgb is None:
                img=cv2.imdecode(np.fromfile(p/('%05d.png'%n),np.uint8),cv2.IMREAD_COLOR)
                rgb=cv2.cvtColor(cv2.resize(img[:,240:-240],(1920,1080),interpolation=cv2.INTER_LANCZOS4),cv2.COLOR_BGR2RGB)
                layer=name+' test'
            else:joints=joint(rgb,a)
        v=finish(rgb,n,3,a)
        out=d/('%05d.png'%n)
        im=Image.fromarray(v)
        im.save(out,compress_level=2)
        u=j%page
        x=u%cols*W;y=u//cols*H
        canvas.paste(im.crop((0,BARS,1920,1080-BARS)).resize((W-2,167),Image.Resampling.LANCZOS),(x,y))
        ImageDraw.Draw(canvas).text((x+6,y+171),'%05d    %02d:%05.2f   %s'%(n,n//1440,n/24%60,layer),font=font,fill=(192,224,223))
        if j%page==page-1 or j==len(nums)-1:
            canvas.save(d/('试映%d.jpg'%(j//page+1)),quality=95,subsampling=0)
        summary.append([n,layer,c.sha(out),*joints])
        print(n,layer,joints,flush=True)
    with (d/'搭接.csv').open('x',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(['画格','中心来源','画面摘要']+[k+v for k in ('左','右')for v in ('像素均差','区块均差','区块P99','平均偏移')]);w.writerows(summary)
    paired=np.array([r[3:]for r in summary if len(r)>3])
    print(len(paired),len(summary),'mean',np.mean(paired,axis=0).round(3),'max',np.max(np.abs(paired),axis=0).round(3))
if __name__=='__main__':proof(*sys.argv[1:])
