"""在相同构图、相同调色下看 R3S 与 R4。发行回读从实际成片和净片解码。"""
from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont
import cv2,numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'R3'))
from 湖岸 import ROOT,MODEL,QA,sha,read,save
from 园路摄影 import film,c,sv,w,render3,取用,BASE,source
from 净片点检 import read as decode
positions=[(2804,566,467,'黄廷方楼北侧停车排'),(2855,929,674,'水亭引桥与林下步道'),(2874,975,804,'弧堤接回圆厅'),(3574,924,638,'紫金楼东翼玻璃')]
def board(data,dst,final=False):
    C=690;H=320;pad=24;W=2*C+pad*3
    im=Image.new('RGB',(W,(H+74)*len(data)+191),'#102024')
    def font(size):return ImageFont.truetype(str(ROOT/'剪辑/字稿/notoserifsc/NotoSerifSC[wght].ttf'),size)
    d=ImageDraw.Draw(im)
    d.text((pad,21),'益清湖与紫金楼　　/　　复查',font=font(35),fill='#ecdaba')
    d.text((W-pad,33),'F2    24 fps' if final else 'R4    24 fps',font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',24),anchor='rt',fill='#97c6c4')
    for x,title in ((pad,'前次样片取景'),(C+pad*2,'正片解码' if final else '本次取景')):
        d.text((x,88),title,font=font(22),fill='#93c3bf' if x==pad else '#e9c47f')
    y=142
    for n,x,t,desc in positions:
        left=int(np.clip(x-C//2,0,1920-C));top=int(np.clip(t-H//2,138,942-H))
        for j,f in enumerate(data[n]):
            im.paste(Image.fromarray(f[top:top+H,left:left+C]),(pad+(C+pad)*j,y))
        d.text((pad,y+H+10),desc,font=font(23),fill='#ede0ca')
        d.text((W-pad,y+H+14),f'{n//1440:02d}:{n/24%60:06.3f}   /   {n:04d}',font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',23),anchor='rt',fill='#9bc5c1')
        y+=H+74
    d.text((pad,y-1),'局部截取，按原尺寸显示。片中时刻与拍摄帧号一一对应。',font=font(20),fill='#b1c8c4')
    with dst.open('xb')as fp:im.save(fp,format='PNG',compress_level=3)
def proof(p,mode='试拍'):
    trial=mode=='试拍'
    if trial:
        out=QA/'宽银幕试拍';out.mkdir(exist_ok=True)
        targets=sorted(set([i for i,*_ in positions]+[2769,2820,2907]))
    else:
        targets=[2769,2770,2793,2800,2804,2816,2820,2835,2849,2855,2866,2874,2880,2894,2907,2914,3471,3509,3516,3542,3574,3591,3605,3630,3645]
    folder,_,seq,k=c.catalog('M1');assert k==BASE
    p.apply();p.install(mode!='交片')
    p.合片.prepare('北翼面光','F2','check')
    data={};report={}
    for style in ([3,0]if mode=='交片'else [3]):
        dest=ROOT/'验收/连拍'/f'{p.NEAR}.mp4' if mode=='片段' else (c.names('M1','F2','画面')[3] if style else c.names('M1','F2','净片')[2])
        measures=[]
        for i in targets:
            raw=source(i,folder,seq)
            earlier=render3.restore(raw,i) if 取用.use(i) else p.previous(raw,i)
            old=w.finish(earlier,i,style)
            revised=p.raw_restore(raw,i)
            current=c.finish(raw,i,style)
            assert np.array_equal(current,w.finish(p.东窗.trim(revised,i),i,style))
            changed=cv2.absdiff(old,current).max(axis=2)>=16
            count=int(changed.sum())
            if trial:
                path=out/f'{i}.png'
                if path.exists():assert np.array_equal(current,np.asarray(Image.open(path)))
                else:
                    with path.open('xb')as fp:Image.fromarray(current).save(fp,'PNG',compress_level=3)
                decoded=current
            else:decoded=decode(dest,i-(p.A if mode=='片段'else 0),True)
            if style and i in {j for j,*_ in positions}:data[i]=(old,decoded)
            prev=round(float(cv2.absdiff(old,decoded)[changed].mean()),4) if count else None
            now=round(float(cv2.absdiff(current,decoded)[changed].mean()),4) if count else None
            measures.append(dict(帧=i,变化像素=count,与前次距离=prev,与本次距离=now))
            if count>=200:
                assert now<.69*prev,(i,count,prev,now)
            if trial or i in data:print(mode,style,i,count,prev,now,flush=True)
        if not trial:
            assert all(any(x['帧']==i and x['变化像素']>=200 for x in measures)for i,_,_,_ in positions)
            report[c.rel(dest)]=dict(哈希=sha(dest),帧=measures)
    name={'试拍':'试拍对照','片段':'F2连拍园路','交片':'成片园路'}[mode]
    board(data,QA/(name+'.png'),not trial and mode=='交片')
    save(QA/(name+'.json'),dict(网格=sha(MODEL),方式='固定原拍摄帧，按 R3S 和 R4 分别还原成像。以任一通道相差至少 16 级的原尺寸像素比对解码结果。试拍对照为编码前底片，另两项为发行文件。',媒体=report if not trial else measures))
if __name__=='__main__':
    import 合成
    proof(合成,*sys.argv[1:])
