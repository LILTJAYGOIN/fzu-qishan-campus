"""只读 M1，比较同镜时域校正和取同一墙面反射色的校正。保留前版的所有材料。"""
from 北翼去闪 import *
from scipy.ndimage import gaussian_filter1d
from itertools import chain
from 侧幅 import SIGN
import 映色,finishlook,conform as c
import sys
def take_rgb(lo,hi):
    p=c.CUTS_DIR/'M1'
    h,rows=loadRolls(p)
    assert digest(h)==SIGN
    samples=[]
    for r in rows:
        if r['first']>=hi or r['end']<=lo:continue
        path,log=locations(p,r);meta=read(log);assert meta['bitexact']and sha(path)==meta['hash']
        with reader(path)as src:
            for tick in meta['timings']:
                a=frame(src);i=tick['frame']
                if i<lo or i>=hi:continue
                assert hashlib.md5(a).hexdigest()==tick['md5']and lo+len(samples)==i
                M,box,w,h=geometry(i)
                x,y,u,v=box
                rgb=a[y:v,x:u].copy()
                target=cv2.warpPerspective(rgb,M,(U,V),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
                # 取钢板左右窄缝中同一平面、同一材质、同一朝向的外墙。避开转角和窗框。
                probe=np.dstack(np.meshgrid(np.r_[np.linspace(-.080,-.046,6),np.linspace(1.040,1.083,6)],np.linspace(.048,.951,42)))
                coords=cv2.perspectiveTransform(np.float32(probe*[U,V]-.5),M)+np.float32([x,y])
                raw=cv2.remap(a,coords,None,cv2.INTER_LINEAR)
                # 供两种方法回读画面边缘，检查窗框与结构线。
                cx=round((x+u)/2);cy=round((y+v)/2)
                left=max(0,cx-156);top=min(892,cy-94)
                around=a[top:top+188,left:left+312].copy()
                samples.append((i,M,box,w,h,rgb,target,raw,left,top,around))
            done(src)
    assert len(samples)==hi-lo
    return samples
def lightgrid(samples):
    planes=np.array([v[6]for v in samples])
    base=median_filter(planes,size=(31,1,1,1),mode='reflect')
    ref=np.array([v[7]for v in samples],dtype='f')
    border=np.stack([np.median(v,axis=2)for v in np.split(ref,2,axis=2)],axis=2)
    # 围绕同一个空间点统计颜色。只用邻接石材确定照度和色偏趋势。
    border=gaussian_filter1d(gaussian_filter1d(median_filter(border,size=(9,1,1,1),mode='nearest'),2.2,axis=1),3.,axis=0)
    return base,border
def offset(s,reference,edge,side):
    i,M,box,W,H,rgb,*_=s
    x,y,a,b=box
    xx,yy=np.meshgrid(np.arange(a-x),np.arange(b-y))
    uv=cv2.perspectiveTransform(np.dstack([xx,yy]).astype('f'),np.linalg.inv(M))+.5
    u=uv[:,:,0]/U;v=uv[:,:,1]/V
    dist=np.minimum(W*np.minimum(u,1.-u),H*np.minimum(v,1.-v))
    med=cv2.warpPerspective(reference,M,(a-x,b-y),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype('f')
    diff=med-rgb
    gain=.91+.065*smoothstep((np.abs(diff).mean(axis=2)-7.)/16.)
    corrected=gain[:,:,None]*np.clip(diff,-94,94)
    # B 只去闪。C 再逐行对齐外墙的光色，抑制穿到外部的金属板暗纹。
    fade=smoothstep((W-6.8)/5.5)*smoothstep((i-4562)/28)*smoothstep((5225-i)/25)
    if side:
        pos=np.stack((u.clip(0,1),(v.clip(0,1)-.048)*41./.903),axis=2).astype('f')
        stone=cv2.remap(edge,pos,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        amount=.896*smoothstep((W-7.3)/8.8)
        # 取自经稳定后的当前面，防止让最亮像素超过边缘材质。
        corrected+=amount*np.maximum(stone-1.2-rgb-corrected,0.)*smoothstep((dist+1.53)/1.52)[:,:,None]
    delta=corrected*(fade*smoothstep((dist-.15)/1.15))[:,:,None]
    if side:
        border=smoothstep((dist+1.32)/1.37)
        outer=corrected
        # 紧邻外墙的区域仅校正混入内板的暗值，保留边缘日照变化。
        w=smoothstep((dist-.15)/1.15)
        delta+=fade*((1-w)*border)[:,:,None]*np.minimum(np.maximum(stone-2.-rgb,0.),np.maximum(0.,outer))
    change=np.rint(delta).clip(-126,126).astype('i1')
    # 不触及外框、窗户和转角外的像素。
    assert not change[dist< -1.33].any()
    return change,dist
def run(tag='北翼复看'):
    lo,hi=4562,5226
    p=out/tag;p.mkdir(exist_ok=False)
    映色.install()
    data=take_rgb(lo,hi)
    base,edge=lightgrid(data)
    with np.load(out/'北翼全段.npz')as z:before={i:z['f'+str(i)]for i in range(lo,hi)}
    series=[{},{}];xy=[];stats=[]
    show=[4677,4750,4880,4922,5015,5016,5017,5077,5170,5201]
    atlas=Image.new('RGB',(312*4,188*len(show)))
    results=[]
    for j,s in enumerate(data):
        i,M,box,W,H,rgb,_,_,left,top,around=s
        x,y,r,b=box
        xy.append([x,y])
        all=[rgb,correct(rgb,before[i])]
        counts=[]
        for k in (0,1):
            change,dist=offset(s,base[j],edge[j],k)
            series[k]['f'+str(i)]=change
            counts.append(int(np.any(change!=0,axis=2).sum()))
            all.append(np.clip(rgb.astype('i2')+change,0,255).astype('u1'))
        vals=[luminance(im).astype('f')[dist>2]for im in all]
        bd=np.mean(edge[j],axis=(0,1))
        stats.append([i,*counts,*[float(v.mean())for v in vals],*[float(v.std())for v in vals],*bd.tolist()])
        clip=[]
        for k,patch in enumerate(all):
            view=around.copy();view[y-top:b-top,x-left:r-left]=patch
            v=finishlook.grade(view)
            clip.append(v)
            if i in show:atlas.paste(Image.fromarray(v),(k*312,show.index(i)*188))
        results.append(clip)
    with (p/'比照.png').open('xb')as f:atlas.save(f,'PNG')
    with (p/'逐格.csv').open('x',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow('帧 B变化像素 C变化像素 底均 A均 B均 C均 底差 A差 B差 C差 边R 边G 边B'.split());w.writerows(np.round(stats,4))
    a=np.array(stats)
    mask=(np.array([s[3]for s in data])>=16)
    for k,d in enumerate(series):
        pt=out/(tag+'BC'[k]+'.npz')
        with pt.open('xb')as f:np.savez_compressed(f,xy=np.array(xy,dtype='i2'),interval=np.array([lo,hi],'i4'),**d)
        heads=[3,4,5+k]
        core=np.abs(np.diff(a[:,heads],axis=0))
        valid=mask[:-1]&mask[1:]
        row=dict(首帧=lo,终帧不含=hi,原始层摘要=c.sha(pt),来源=SIGN,单帧最多像素=int(a[:,k+1].max()),修正帧=int(np.count_nonzero(a[:,k+1])),
            说明='仅跟踪内板亮度与色偏变化' if not k else '对齐同一墙面两侧材质，跟踪内板亮度与色偏变化。最多延伸到投影边缘外 1.32 像素。',
            统计顺序='原片、初调、此版。选择有效投影宽不低于16像素的相邻画面，按内缩2像素区域求灰度均值。',
            样本数=int(valid.sum()),亮度均值=np.round(a[mask][:,heads].mean(0),3).tolist(),相邻变化均值=np.round(core[valid].mean(0),3).tolist(),
            相邻变化百分之九十五=np.round(np.percentile(core[valid],95,axis=0),3).tolist(),最大变化=np.round(core[valid].max(0),3).tolist(),
            最大帧号=(lo+1+np.argmax(core*valid[:,None],axis=0)).tolist())
        with pt.with_suffix('.json').open('x',encoding='utf8')as f:json.dump(row,f,ensure_ascii=False,indent=1)
        print(row,flush=True)
    # 动态复看是原画面的一块跟随裁窗。上面放大两倍，下面按宽银幕近似尺寸。
    dest=p/'北翼三试.mp4'
    mux,cmd=c.encoder(dest,14,threads=3,preset='fast')
    stage=Image.new('RGB',(1920,1080),(15,25,30));pen=ImageDraw.Draw(stage)
    font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',30)
    for i,name in enumerate(['A','B','C']):pen.text((300+640*i,96),name,font=font,fill=(225,231,222))
    for s,w in enumerate(('2.0x','0.76x')):pen.text((12,145+480*s),w,font=font,fill=(195,215,204))
    try:
        for n,result in enumerate(results):
            view=stage.copy();pen=ImageDraw.Draw(view)
            pen.text((880,975),'F %d'%(lo+n),font=font,fill=(195,215,204))
            for index,inset in enumerate(result[1:]):
                tile=Image.fromarray(inset)
                view.paste(tile.resize((624,376),Image.Resampling.LANCZOS),(8+640*index,195))
                view.paste(tile.resize((236,142),Image.Resampling.LANCZOS),(202+640*index,692))
            mux.stdin.write(view.tobytes())
    finally:
        mux.stdin.close()
        assert mux.wait()==0
    print(c.match(dest,hi-lo),flush=True)
if __name__=='__main__':run(*sys.argv[1:])
