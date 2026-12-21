"""解码正片时，每个定位段留一幅画面，按飞行顺序分四张排印。"""
from 宽幅 import ROOT,cv2,np,N,BARS,Image
import conform as c
import csv,datetime
from PIL import ImageDraw,ImageFont
class Sequence:
    def __init__(self):
        self.stops=[(0,9,'沿街西望','文源路   /   西侧学院'),(9,21,'顺着教学弧','公共教学楼   /   益清湖   /   北侧院楼'),
                    (21,32,'从塔楼到中轴','东侧学院   /   晋江楼   /   嘉锡大道'),(32,43,'回到水上','卧龙桥   /   思勤湖   /   田径场')]
        self.indices=[71,262,427,550,719,861,950,1130,1386,1801,1960,2152,2392,2575,2844,2982,3202,3387,3581,3860,4037,4192,
                      4450,4560,4760,4940,5109,5248,5600,5957,6362,6842,7030,7085,7290,7480,7805,8023,8277,8600,8984,9253,9846]
        assert len(self.indices)==len(c.Shots)==43 and all(c.at_frame(i).id==s.id for s,i in zip(c.Shots,self.indices))
        self.wanted=set(self.indices)
        self.images={}
    def take(self,image,i):
        if i not in self.wanted:return
        assert image.shape==(1080,1920,3) and i not in self.images
        self.images[i]=Image.fromarray(image[BARS:-BARS]).resize((578,242),Image.Resampling.LANCZOS)
    def save(self,dest,tag='航线定帧'):
        assert set(self.images)==self.wanted
        out=dest/tag;out.mkdir(exist_ok=False)
        cream='#f2e8ce';mute='#b7cac5';aqua='#7acabe';gold='#ecc28e'
        def font(n,s=560):
            f=ImageFont.truetype(str(ROOT/'剪辑/字稿/notoserifsc/NotoSerifSC[wght].ttf'),n)
            f.set_variation_by_axes([s])
            return f
        def digits(n):return ImageFont.truetype('C:/Windows/Fonts/consola.ttf',n)
        name=font(22);sub=font(21,470);main=font(46);note=font(19,480)
        tally=digits(22);head=digits(26)
        notes=[]
        for q,(start,end,title,regional) in enumerate(self.stops):
            height=165+315*((end-start+2)//3)+69
            card=Image.new('RGB',(1920,height),'#101f23')
            d=ImageDraw.Draw(card)
            d.text((67,38),title,font=main,fill=cream)
            d.text((69,108),regional,font=sub,fill=mute)
            d.text((1849,45),'循弧入湖   /   旗山校区',anchor='rt',font=sub,fill=cream)
            d.text((1849,108),f'{dest.name}   /   0{q+1} — 04',font=head,fill=gold,anchor='rt')
            for j in range(start,end):
                a=c.Shots[j];idx=self.indices[j]
                x=69+(j-start)%3*602;y=165+(j-start)//3*315
                card.paste(self.images[idx],(x,y))
                tm='%02d:%02d+%02d'%(idx//1440,idx//24%60,idx%24)
                d.text((x+1,y+258),a.id,font=tally,fill=aqua,anchor='lt')
                d.text((x+46,y+255),a.title,font=name,fill=cream,anchor='lt')
                d.text((x+578,y+258),tm,font=tally,fill=gold,anchor='rt')
                assert d.textlength(a.title,font=name)<398
                notes.append([j+1,a.part,a.id,a.title,a.start,a.start+a.length,idx,tm,round(idx/24,7)])
            d.line((69,height-64,1849,height-64),fill='#40585c')
            d.text((69,height-45),'时间为分、秒与帧号。每秒 24 帧，首帧从零计。',fill=mute,font=note,anchor='lt')
            d.text((1849,height-45),'正片逐段取样     1920 × 804',fill=mute,font=note,anchor='rt')
            with (out/('%02d_%s.jpg'%(q+1,title))).open('xb')as f:card.save(f,'JPEG',quality=95,subsampling=0)
        with (out/'定位表.csv').open('x',encoding='utf-8-sig',newline='')as f:
            w=csv.writer(f);w.writerow('序号 大段 编号 地标 起点帧 终点不含 定帧 分秒加帧 秒数'.split());w.writerows(notes)

