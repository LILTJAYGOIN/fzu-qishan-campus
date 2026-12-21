"""生成和读取两人近景的亮度层。每帧定位用原镜头的三个快门时刻。"""
from pathlib import Path
import numpy as np,sys,json,csv
import os
QA=Path(__file__).resolve().parents[2]/'核验/宽银幕/人物'
LAYER=QA/'日晷F1.npz'
def load():
    from recording import sha,read
    desc=read(LAYER.with_suffix('.json'))
    assert sha(LAYER)==desc['原始层摘要']
    with np.load(LAYER)as m:
        lo,hi=map(int,m['interval'])
        assert lo==desc['首帧']and hi==desc['终帧不含']
        xy=m['xy']
        tab={i:(m['f'+str(i)],tuple(map(int,xy[i-lo])))for i in range(lo,hi)}
    return tab,desc
def build():
    from 日晷近景 import setup,delta,c,SIGN
    assert not LAYER.exists() and not LAYER.with_suffix('.json').exists()
    folder,manifest,rows,token=c.catalog('M1',False)
    assert token==SIGN
    lo,hi=6916,7072
    ds=setup()
    coords=[];tab=[];channels={}
    for i in range(lo,hi):
        (x,y),v=delta(ds,i,3,3,.98)
        assert x>=0 and x+v.shape[1]<=1920 and y>=0 and y+v.shape[0]<=1080
        keep=v[v!=0]
        coords.append([x,y]);channels['f'+str(i)]=v
        stats=[len(keep),*np.round([keep.mean(),np.abs(keep).mean(),keep.std(),keep.min(),keep.max()],4)]if len(keep)else [0]*6
        tab.append([i,x,y,*stats])
        if not i%12:print(*tab[-1],flush=True)
    with LAYER.open('xb')as f:np.savez_compressed(f,xy=np.array(coords,'i2'),interval=np.array([lo,hi],'i4'),**channels)
    with LAYER.with_suffix('.csv').open('x',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow('帧 左 上 变化像素 平均调幅 平均绝对调幅 标准差 最低 最高'.split());w.writerows(tab)
    a=np.array(tab)
    meta=dict(首帧=lo,终帧不含=hi,原始层摘要=c.sha(LAYER),基准=token,单帧最多像素=int(a[:,3].max()),
       总量=int(a[:,3].sum()),加权平均绝对差=round(float(np.average(a[:,5],weights=a[:,3])),4),光栅倍率=3,时间取样=3,权重=.98,
       位置='日晷前两名同学。遮挡按原三角网，画面周围保持原样。')
    with LAYER.with_suffix('.json').open('x',encoding='utf8')as f:json.dump(meta,f,ensure_ascii=False,indent=1)
    print(meta,flush=True)
def watch():
    from 日晷近景 import c,SIGN,apply,fl,cv2,hashlib
    from PIL import Image,ImageFont,ImageDraw
    import 映色
    映色.install()
    table,meta=load()
    folder,manifest,rows,token=c.catalog('M1',False)
    assert token==SIGN==meta['基准']
    row=next(row for row in rows if row['first']==6969)
    assert c.finishroll(folder,row,token,True)
    path,log=c.locations(folder,row)
    comp=QA/'双人对照.mp4'
    bg=Image.new('RGB',(1920,1080),(18,26,31))
    pen=ImageDraw.Draw(bg)
    for j,name in enumerate(('A   /   ORIGINAL','B   /   LOCAL LIGHT')):
        pen.text((69+960*j,52),name,font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',28),fill=(218,219,209))
    feed,cmd=c.encoder(comp,12,threads=3)
    n=0;prev=None;adj=[]
    try:
        with c.reader(path)as s:
            for q in c.read(log)['timings']:
                m=c.frame(s)
                i=q['frame']
                if i>=7080:continue
                assert hashlib.md5(m).hexdigest()==q['md5']
                assert i==6969+n
                pair=[m,apply(m,i,*table[i]) if i in table else m]
                board=np.array(bg)
                y=724
                compact=[]
                for j,rgb in enumerate(pair):
                    cut=fl.grade(rgb[648:1080,984:1624])
                    compact.append(cv2.cvtColor(cut,cv2.COLOR_RGB2GRAY).astype('f'))
                    # 上图为同一固定画框的 1.5 倍放大，下面约等于正片宽银幕取景大小。
                    board[114:678,56+j*960:904+j*960]=cv2.resize(cut[56:432,0:565],(848,564),interpolation=cv2.INTER_LANCZOS4)
                    board[y:y+324,240+j*960:720+j*960]=cv2.resize(cut,(480,324),interpolation=cv2.INTER_LANCZOS4)
                now=np.stack(compact)
                if prev is not None:
                    diff=np.abs(now-prev)
                    mask=(now[0]!=now[1])|(prev[0]!=prev[1])
                    if mask.any():adj.append([i,*[float(x[mask].mean())for x in diff]])
                prev=now
                feed.stdin.write(board.data);n+=1
            c.done(s)
    finally:
        feed.stdin.close()
        assert feed.wait()==0
    assert n==111
    a=np.asarray(adj);d=a[:,2]-a[:,1]
    check=c.match(comp,n)
    data=dict(片段=check,首帧=6969,后界=7080,帧数=n,相邻帧变化量平均值=np.round(a[:,1:].mean(axis=0),3).tolist(),变化差中位和百分之九十五=np.percentile(d,[50,95]).round(4).tolist(),
             变化差最高帧=int(a[np.argmax(d),0]),变化差最大值=round(float(d.max()),4),说明='左为原片，右为差值层。下方三分之四缩放接近放映画面，上方放大检查。仅统计相邻两格有调整的像素。')
    with comp.with_suffix('.json').open('x',encoding='utf8')as f:json.dump(data,f,ensure_ascii=False,indent=1)
    print(data,flush=True)
if __name__=='__main__':
    for arg in sys.argv[1:]:{'build':build,'watch':watch}[arg]()

