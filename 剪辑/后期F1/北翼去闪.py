"""对已拍原片做局部曝光去闪。只读原录像与摄像机，另存亮度差值，逐帧可撤销。
投影面从 J02 取。用相邻时刻同一个面上的曝光作参照，不重排、缩放、替换或混合帧。
"""
from 北翼测光 import *
from recording import loadRolls,CUTS_DIR,locations,sha,read,digest
from conform import reader,frame,done
import hashlib,json
from scipy.ndimage import median_filter
# 只在白墙内钢板的投影里测量。中心采样剔除边界。
U,V=56,76
P=np.float32([[-.5,V-.5],[U-.5,V-.5],[U-.5,-.5],[-.5,-.5]])
def geometry(f):
    pt=project(f)-.5
    a=pt[1]-pt[0];b=pt[3]-pt[0]
    H=np.linalg.norm(b)
    W=(b[0]*a[1]-b[1]*a[0])/H
    x,y=np.floor(pt.min(axis=0)-1).astype(int)
    x1,y1=np.ceil(pt.max(axis=0)+2).astype(int)
    assert 0<=x<x1<1920 and 0<=y<y1<1080
    proj=cv2.getPerspectiveTransform(P,(pt-[x,y]).astype('f'))
    return proj,(int(x),int(y),int(x1),int(y1)),float(W),float(H)
def luminance(rgb):return cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY)
def take(lo,hi):
    root=CUTS_DIR/'M1'
    h,rows=loadRolls(root)
    assert digest(h)==read(out.parent/'续拍前核验.json')['原摄影批次']
    images=[]
    for r in rows:
        if r['first']>=hi or r['end']<=lo:continue
        movie,log=locations(root,r);meta=read(log)
        assert sha(movie)==meta['hash'] and meta['bitexact']
        with reader(movie)as s:
            for item in meta['timings']:
                rgb=frame(s)
                f=item['frame']
                if not lo<=f<hi:continue
                assert hashlib.md5(rgb).hexdigest()==item['md5'] and f==lo+len(images)
                M,box,w,hh=geometry(f)
                x,y,x1,y1=box
                cut=rgb[y:y1,x:x1].copy()
                grey=luminance(cut)
                Y=cv2.warpPerspective(grey,M,(U,V),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
                images.append((f,box,M,w,hh,cut,Y))
            done(s)
    assert len(images)==hi-lo
    return images
def correct(rgb,delta):
    assert delta.ndim==2 or delta.shape==rgb.shape
    step=delta[:,:,None]if delta.ndim==2 else delta
    return np.uint8(np.clip(rgb.astype('i2')+step,0,255))
def smoothstep(x):
    t=np.clip(x,0.,1.)
    return t*t*(3.-2.*t)
def apply(rgb,n,delta,xy):
    x,y=xy;h,w=delta.shape[:2]
    dst=rgb.copy()
    dst[y:y+h,x:x+w]=correct(rgb[y:y+h,x:x+w],delta)
    return dst
def build(title,lo,hi):
    frames=take(lo,hi)
    grid=np.array([r[-1] for r in frames])
    # 只沿时间计算同一世界坐标的中位曝光，不对图像做空间模糊。
    stable=median_filter(grid,size=(31,1,1),mode='reflect')
    tab=[];layers={};boxes=[];rows=[]
    for k,(n,box,M,W,H,cut,raw)in enumerate(frames):
        x,y,x1,y1=box
        XX,YY=np.meshgrid(np.arange(x1-x),np.arange(y1-y))
        uv=cv2.perspectiveTransform(np.dstack([XX,YY]).astype('f'),np.linalg.inv(M))+.5
        u=uv[:,:,0]/U;v=uv[:,:,1]/V
        dist=np.minimum(W*np.minimum(u,1.-u),H*np.minimum(v,1.-v))
        weight=.80*smoothstep((dist-.28)/1.4)*smoothstep((W-7)/10)
        current=luminance(cut).astype('f')
        ref=cv2.warpPerspective(stable[k],M,(x1-x,y1-y),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        delta=np.rint(weight*np.clip(ref-current,-40.,40.)).astype('i1')
        changed=correct(cut,delta)
        result=luminance(changed)
        interior=dist>2
        original=current[interior]
        revised=result[interior]
        hits=np.count_nonzero(delta)
        assert not np.any(delta[dist<=.28]) and hits<9600
        tab.append([n,x,y,x1,y1,hits,int(delta.min()),int(delta.max()),round(float(original.mean()),4),round(float(revised.mean()),4),round(float(original.std()),4),round(float(revised.std()),4)])
        layers['f'+str(n)]=delta;boxes.append([x,y])
        rows.append((cut,changed))
    layers['xy']=np.array(boxes,dtype='i2')
    layers['interval']=np.array([lo,hi],dtype='i4')
    path=out/(title+'.npz')
    with path.open('xb')as z:np.savez_compressed(z,**layers)
    with (out/(title+'.csv')).open('x',encoding='utf-8-sig',newline='')as f:
        wr=csv.writer(f);wr.writerow('全局帧 x y x1 y1 变化像素 最低调整 最高调整 原亮度均值 修后亮度均值 原标准差 修后标准差'.split())
        wr.writerows(tab)
    data=np.array(tab)
    stats=dict(首帧=lo,终帧不含=hi,原始层摘要=sha(path),受影响帧=int(sum(data[:,5]>0)),单帧最多像素=int(data[:,5].max()),相邻变化原修=[],均值原修=[])
    inside=data[:,5]>620
    for series in [data[:,8],data[:,9]]:
        step=np.abs(np.diff(series))[inside[1:]&inside[:-1]]
        stats['相邻变化原修'].append(np.round([step.mean(),np.percentile(step,95),step.max()],3).tolist())
        stats['均值原修'].append(round(float(series[inside].mean()),3))
    with (out/(title+'.json')).open('x',encoding='utf-8')as f:json.dump(stats,f,ensure_ascii=False,indent=1)
    print(stats,flush=True)
    peaks=np.argsort(np.abs(np.diff(data[:,8]))*(inside[1:]&inside[:-1]))[::-1]
    centers=[]
    for i in peaks:
        if i<2 or i+3>=len(rows)or any(abs(i-q)<10 for q in centers):continue
        centers.append(int(i))
        if len(centers)>=3:break
    img=Image.new('RGB',(6*160,len(centers)*2*162),(16,27,30))
    pen=ImageDraw.Draw(img);font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',15)
    for j,c in enumerate(sorted(centers)):
        for b in range(2):
            for x,i in enumerate(range(c-2,c+4)):
                im=Image.fromarray(rows[i][b]);im=im.resize((im.width*2,im.height*2),Image.Resampling.NEAREST)
                im.thumbnail((159,137),Image.Resampling.LANCZOS)
                top=(j*2+b)*162
                img.paste(im,(x*160+80-im.width//2,top))
                pen.text((x*160+4,top+138),f'{"A" if not b else "B"} {lo+i}   {data[i,8+b]:.1f}',font=font,fill='#d5c6a7'if not b else '#a4dcdf')
    img.save(out/(title+'.png'))
if __name__=='__main__':build(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))

