"""循弧入湖 · 正片色彩和片名字稿。显示域 RGB，首帧为 0。用同一组曲线贯穿全片。"""
from pathlib import Path
from functools import lru_cache
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from scipy.interpolate import PchipInterpolator
import json
cv2.setNumThreads(2)
ROOT=Path(__file__).resolve().parents[1]
FONT=ROOT/'剪辑'/'字稿'
ART=ROOT/'剪辑'/'成片'
WIDTH,HEIGHT=1920,1080
# 原始响应已经包含光学亮度、暗角和色温，留出叶影及亮云层次。
CURVE=dict(in8=[0,12,22,36,60,90,122,155,185,213,235,250,255],
           R=[0,9,17,31,57,90,125,160,190,216,237,250,254],
           G=[0,8,15,30,56,90,125,159,189,215,236,249,253],
           B=[0,8,15,29,55,89,123,157,186,213,234,248,252])
def table(curve=CURVE):
    x=curve['in8']
    v=np.stack([PchipInterpolator(x,curve[ch])(np.arange(256))for ch in 'RGB'],1)
    assert not np.any(np.diff(v,axis=0)<0)
    return np.rint(v).astype('u1').reshape((256,1,3))
LOOK=table()
def grade(rgb):return cv2.LUT(rgb,LOOK)
def cube(folder):
    # 每通道 256 个结点。在 Resolve 等软件中载入时用 full range RGB。
    folder.mkdir(parents=True,exist_ok=True)
    path=folder/'AfterRain.cube'
    txt='TITLE "After rain - Qishan"\nLUT_1D_SIZE 256\n'
    txt+=''.join('%.9f %.9f %.9f\n'%tuple(m[0]/255.)for m in LOOK)
    path.write_text(txt,'ascii')
    return path
S=4
@lru_cache(maxsize=32)
def font(brush,size,weight=520):
    path=FONT/('mashanzheng/MaShanZheng-Regular.ttf'if brush else 'notoserifsc/NotoSerifSC[wght].ttf')
    face=ImageFont.truetype(str(path),int(size*S))
    if not brush:face.set_variation_by_axes([weight])
    return face
def text(draw,text,x,y,size,ink,advance=0,brush=False,weight=520):
    face=font(brush,size,weight)
    xx=x-(len(text)-1)*(size+advance)/2
    for i,word in enumerate(text):
        if word.isspace():continue
        b=draw.textbbox((0,0),word,font=face)
        h=(b[1]+b[3])*.5
        draw.text((round(S*(xx+(size+advance)*i)-(b[0]+b[2])*.5),round(y*S-h)),word,ink,font=face)
def seal(d,x,y,top='初',bottom='夏',w=31,h=56):
    # 独立的小题款。不用学校印章、校徽或官方题字。
    z=lambda a:tuple(round(c*S) for c in a)
    d.rounded_rectangle(z((x-w/2,y-h/2,x+w/2,y+h/2)),3*S,(171,52,34,252))
    d.rounded_rectangle(z((x-w/2+2,y-h/2+2,x+w/2-2,y+h/2-2)),1.55*S,outline=(255,233,195,215),width=3)
    for t,s in zip((top,bottom),(-1,1)):text(d,t,x,y+s*h*.206,w*.675,(255,244,219,255),weight=655)
def layer(size,method,shadow=False):
    x,y,w,h=size
    canvas=Image.new('RGBA',(w*S,h*S))
    method(ImageDraw.Draw(canvas))
    img=canvas.resize((w,h),Image.Resampling.LANCZOS)
    if shadow:
        mask=img.getchannel('A')
        bg=Image.new('RGBA',(w,h),(14,20,21,0))
        blur=mask.filter(ImageFilter.GaussianBlur(4.1))
        halo=mask.filter(ImageFilter.GaussianBlur(10.1))
        bg.putalpha(Image.fromarray(np.clip(.61*np.asarray(blur)+.68*np.asarray(halo),0,238).astype('u1')))
        out=Image.new('RGBA',(w,h));out.alpha_composite(bg,(0,2));out.alpha_composite(img)
        img=out
    return x,y,img
INK=(26,47,51,255)
IVORY=(255,250,234,255)
# 单位为格。乐句的第一枚钢琴音在 28 格，收束的竖琴音在 9892 格。
def schedules(style=3):
    def signature(d):
        for i,word in enumerate('循弧入湖'):
            text(d,word,[101,232,366,497][i],[97,96,98,93][i],[112,112,119,114][i],
                 INK if style in (1,3) else IVORY,brush=True)
    def inscription(d):seal(d,589,112)
    def location(d):
        text(d,'福州大学',262,75,79,IVORY,22,False,550)
    def campus(d):
        text(d,'旗山校区  三维复原',262,147,25,IVORY,6.5,False,530)
        d.ellipse((258.7*S,144.3*S,264.1*S,149.7*S),(236,199,143,254))
    first=(652,70 if style in (1,3) else 645,630,190)
    end=(698 if style==1 else 82,692 if style==1 else 748,524,210)
    return [('循弧入湖', (22,58,125,156),layer(first,signature,style==2)),
            ('初夏',(47,68,125,156),layer(first,inscription)),
            ('福州大学',(9781,9828,9920,9953),layer(end,location,True)),
            ('旗山校区 · 三维复原',(9809,9843,9913,9945),layer(end,campus,True))]
def smooth(t):
    x=min(1,max(0,t));return x*x*(3-2*x)
def env(f,q):
    a,b,c,d=q
    return smooth((f-a)/(b-a))*smooth((d-f)/(d-c))
@lru_cache(maxsize=2)
def titles(style):
    return [(name,t,x,y,np.asarray(art,dtype='f'))for name,t,(x,y,art)in schedules(style)]
def finish(rgb,f,style=3):
    assert rgb.shape==(HEIGHT,WIDTH,3) and rgb.dtype==np.uint8
    out=grade(rgb)
    if style and (f<157 or f>9780):
        for name,t,x,y,sig in titles(style):
            alpha=env(f,t)
            if alpha<=0:continue
            area=out[y:y+sig.shape[0],x:x+sig.shape[1]]
            opacity=sig[:,:,3:4]*(alpha/255.)
            area[:]=np.clip(area+(sig[:,:,:3]-area)*opacity+.5,0,255).astype('u1')
        if f>=9928:
            out=cv2.convertScaleAbs(out,alpha=1-smooth((f-9928)/31.))
    return out
def record(out,style=3):
    cube(out)
    d=dict(curve=CURVE,gain='RGB full 8bit, monotonic PCHIP',style=style,cards=[],ending=[9928,9959])
    for i,(n,t,(x,y,img)) in enumerate(schedules(style)):
        name='%02d_%s.png'%(i+1,n)
        img.save(out/name)
        d['cards'].append(dict(title=n,alpha=t,x=x,y=y,source=name,width=img.width,height=img.height))
    (out/'片名与调色.json').write_text(json.dumps(d,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':
    import sys
    record(ART/sys.argv[1],int(sys.argv[2]))

