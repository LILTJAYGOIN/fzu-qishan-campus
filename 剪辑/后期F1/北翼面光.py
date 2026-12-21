"""晋江楼北翼。用同一墙面的下沿和两端量色，抑制共面内板在白墙上出现的色斑。"""
from 北翼校色 import *
from scipy.ndimage import gaussian_filter1d
def palette(data):
    # 对齐世界坐标。把窗列以外的墙面作为同帧白平衡和明度标尺。
    foot=[]
    for i,M,box,W,H,rgb,target,raw,left,top,around in data:
        x,y,_,_=box
        check=np.dstack(np.meshgrid(np.linspace(.0,1.,U),np.linspace(1.055,1.229,14)))
        loc=cv2.perspectiveTransform(np.float32(check*[U,V]-.5),M)+np.float32([x-left,y-top])
        assert np.all(loc>=0) and np.all(loc<np.array(around.shape[1::-1])-1)
        foot.append(cv2.remap(around,loc,None,cv2.INTER_LINEAR))
    g=np.array(foot,'f')
    columns=np.median(g,axis=1)
    colors=gaussian_filter1d(median_filter(columns,size=(7,1,1),mode='nearest'),1.25,axis=0)
    return colors
def balance(s,med,edge,foot):
    i,M,box,W,H,rgb,*_=s
    x,y,a,b=box
    yy,xx=np.indices((b-y,a-x),dtype='f')
    uv=cv2.perspectiveTransform(np.dstack([xx,yy]),np.linalg.inv(M))+.5
    u,v=uv[:,:,0]/U,uv[:,:,1]/V
    dist=np.minimum(W*np.minimum(u,1.-u),H*np.minimum(v,1.-v))
    avg=cv2.warpPerspective(med,M,(a-x,b-y),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype('f')
    # 面积较大时同时参考两侧与底部。转为侧视时，只信任下方在同一平面的色标。
    footbase=np.median(foot,axis=0)
    lr=cv2.remap(edge,np.dstack([u.clip(0,1),(v-.048)*41./.903]),None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    ref=footbase+np.clip(lr-footbase,-5.,5.)*(.62*smoothstep((W-8.)/15.))
    # 同一石材分缝上下的亮度连续。只取纵向纹理变化，不复制相邻画面或跨时刻的色块。
    relief=foot-gaussian_filter1d(foot,5.,axis=0)
    streak=cv2.remap(np.float32(relief[None]),np.dstack([u*(U-1),np.zeros_like(u)]),None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    # 同一时刻的明暗变化保留少量比例。处理外缘时尊重原有檐口。
    stable=avg+np.clip(rgb-avg,-20.,20.)*.072
    stone=ref+.85*np.clip(streak,-3.5,3.5)
    interior=stable-stone
    target=stone+.049*interior
    fade=smoothstep((i-4564)/22.)*smoothstep((W-1.8)/4.5)*smoothstep((5253-i)/12.)
    edgew=smoothstep((dist+1.47)/1.53)
    raw=target-rgb
    # 邻边只有受内板污染的暗值要抬高。画面尺寸极小时避免提亮转角阴面。
    outside_limit=smoothstep((W-4.)/8.)
    wgt=np.maximum(smoothstep((dist+.24)/.68),outside_limit*edgew)
    delta=(raw*smoothstep((dist-.1)/1.45)[:,:,None]+np.maximum(raw,0)*(1.-smoothstep((dist-.1)/1.45))[:,:,None])
    delta*=fade*wgt[:,:,None]
    change=np.rint(delta).clip(-140,140).astype('i2')
    assert not change[dist<=-1.48].any()
    return change,dist
def render(name='北翼面光'):
    lo,hi=4562,5254
    target=out/name;target.mkdir(exist_ok=False)
    映色.install()
    data=take_rgb(lo,hi);colors=palette(data)
    med,edge=lightgrid(data)
    baselines={}
    with np.load(out/'北翼复看C.npz')as z:
        baselines={i:z['f'+str(i)]for i in range(lo,5226)}
    series={};coords=[];log=[]
    subset=[4570,4582,4641,4688,4800,4900,5015,5016,5017,5077,5168,5200,5218,5230,5245]
    atlas=Image.new('RGB',(312*3,188*len(subset)))
    dest=target/'原速对照.mp4'
    stream,cmd=c.encoder(dest,12,threads=3,preset='fast')
    bg=Image.new('RGB',(1920,1080),(16,26,29))
    pen=ImageDraw.Draw(bg);font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',28)
    for j,name0 in enumerate(('RAW','C','D')):
        pen.text((286+640*j,76),name0,font=font,fill='#eadec1')
    for y,note in ((125,'2.0x'),(612,'0.76x')):pen.text((16,y),note,font=font,fill='#c0cfcc')
    try:
        for j,s in enumerate(data):
            i,M,box,W,H,rgb,_,_,left,top,around=s
            x,y,a,b=box
            delta,dist=balance(s,med[j],edge[j],colors[j])
            coords.append([x,y]);series['f'+str(i)]=delta
            ref=correct(rgb,baselines[i]) if i in baselines else rgb
            revised=correct(rgb,delta)
            mask=dist>min(2,W*.18)
            assert np.any(mask)
            vals=[luminance(q)[mask]for q in (rgb,ref,revised)]
            avg=np.median(colors[j],axis=0)
            info=[i,W,int(np.any(delta!=0,axis=2).sum()),int(delta.min()),int(delta.max()),*avg,*[t.mean()for t in vals],*[t.std()for t in vals]]
            log.append(info)
            board=bg.copy()
            ImageDraw.Draw(board).text((882,970),'F %d'%i,font=font,fill='#c0cfcc')
            for k,patch in enumerate((rgb,ref,revised)):
                view=around.copy()
                view[y-top:b-top,x-left:a-left]=patch
                img=Image.fromarray(finishlook.grade(view))
                if i in subset:atlas.paste(img,(k*312,subset.index(i)*188))
                board.paste(img.resize((624,376),Image.Resampling.LANCZOS),(8+640*k,188))
                board.paste(img.resize((236,142),Image.Resampling.LANCZOS),(202+640*k,698))
            stream.stdin.write(board.tobytes())
    finally:
        stream.stdin.close();assert stream.wait()==0
    print(c.match(dest,len(log)))
    pts=out/(name+'.npz')
    with pts.open('xb')as f:np.savez_compressed(f,xy=np.array(coords,'i2'),interval=np.array([lo,hi],'i4'),**series)
    with (target/'全段对照.png').open('xb')as f:atlas.save(f,'PNG')
    with (target/'曝光记录.csv').open('x',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow('帧 宽度 变化像素 最低 最高 下边R 下边G 下边B 原亮度 C亮度 D亮度 原灰度标准差 C标准差 D标准差'.split())
        w.writerows(np.round(log,4))
    a=np.array(log)
    dataout=dict(首帧=lo,终帧不含=hi,原始层摘要=sha(pts),来源=SIGN,单帧最多像素=int(a[:,2].max()),修正帧=int(np.count_nonzero(a[:,2])),
       说明='取白墙下边的反射色，随投影面积增加引入左右余量和下方石材的列间明度差。仅调整内板区域含抗锯齿边缘，向外最多1.47像素。',统计顺序='原片、C、D。按投影面内部亮度均值。')
    for limit in (16.,8.,5.):
        use=a[:,1]>=limit
        metric=np.abs(np.diff(a[:,8:11],axis=0));valid=use[:-1]&use[1:]
        dataout[str(limit)]=dict(帧数=int(use.sum()),相邻帧数=int(valid.sum()),亮度均值=np.round(a[use,8:11].mean(0),3).tolist(),
              相邻变化均值=np.round(metric[valid].mean(0),3).tolist(),相邻变化百分之九十五=np.percentile(metric[valid],95,axis=0).round(3).tolist(),
              最大变化=np.round(metric[valid].max(0),3).tolist(),最大帧号=(lo+1+np.argmax(metric*valid[:,None],axis=0)).tolist())
    with pts.with_suffix('.json').open('x',encoding='utf8')as f:json.dump(dataout,f,ensure_ascii=False,indent=1)
    print(dataout)
if __name__=='__main__':render(*sys.argv[1:])
