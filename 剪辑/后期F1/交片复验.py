"""对齐发行片与 M1、W1、F1B。复用全帧解码的像素，另查黑边、画面接缝和声音位置。
卷名右端不含。全局帧从零计。声轨偏移单位为单声道采样时刻。
"""
from pathlib import Path
from 宽幅 import ROOT,ACTIVE,BARS,H,N,T0,cv2,np
import csv,json,sys,subprocess,hashlib
from scipy.io import wavfile as wav
from scipy.signal import correlate
import 合片
c=合片.c
def soundcheck(movie,folder,start,n,source=None):
    sr,y=wav.read(ROOT/'剪辑/声音/F1B/雨线_连飞变奏.wav',mmap=True)
    assert sr==48000 and y.shape==(19920000,2) and start+n<=N
    source=movie if source is None else source
    sound=json.loads(source.with_suffix('.audio.json').read_bytes())
    assert sound['movie_hash']==c.sha(source)
    if source!=movie:
        import 交付色标
        assert movie==交付色标.verify(source,n,folder)
    assert sound['audio_hash']==c.sha(ROOT/'剪辑/声音/F1B/雨线_连飞变奏.wav')
    s=2000*start
    x=y[s:s+2000*n]
    pcm=subprocess.check_output(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(movie),'-map','0:a:0','-f','f32le','-'])
    raw=np.frombuffer(pcm,'<f4').reshape(-1,2)
    assert 0<=len(raw)-len(x)<1024
    decoded=raw[:len(x)]
    assert np.isfinite(decoded).all()
    shots={r.start for r in c.Shots[1:]}
    cuts={t['first']for t in c.read(c.CUTS_DIR/'M1/摄影清单.json')['分卷'][1:]}
    points=set(range(start+12,start+n,24))|cuts|shots|{start+6,start+n-6}
    rows=[]
    for t in sorted(k for k in points if start+5<=k<=start+n-5):
        sec=(t-start)*2000
        a=x[sec-9152:sec+9152]
        b=decoded[sec-9152:sec+9152]
        vals=[]
        for l,r in zip(a.T,b.T):
            co=correlate(r,l,mode='full',method='fft')
            j=int(np.argmax(co))+1-len(r)
            vals.extend([j,round(float(np.dot(l,r)/np.sqrt(np.dot(l,l)*np.dot(r,r)+1.e-18)),7)])
        rows.append([t,round(t/24,5),int(t in cuts),int(t in shots),*vals])
    with (folder/'声音逐秒对照.csv').open('x',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(['中点','秒','卷首','段首','左声道延迟','左相关','右声道延迟','右相关']);w.writerows(rows)
    rows=np.array(rows)
    rms=np.sqrt(np.mean(np.square(decoded),axis=0,dtype=np.float64))
    mono=decoded.mean(1)
    d=dict(母带=sound['audio_hash'],秒数=n/24,采样=len(decoded),包尾填充采样=len(raw)-len(decoded),对齐点=len(rows),卷间=int(rows[:,2].sum()),段间=int(rows[:,3].sum()),
           最大偏差=int(abs(rows[:,4::2]).max()),最低相关=float(rows[:,5::2].min()),平均相关=float(rows[:,5::2].mean()),
           左右均方根分贝=np.round(20*np.log10(rms),3).tolist(),
           单声道等权合并功率差分贝=round(float(10*np.log10(np.mean(mono*mono)/np.mean(rms*rms))),3),测量=sound['measurement'])
    c.jsonout(folder/'发行声音.json',d)
    print(d,flush=True)
    assert d['最大偏差']<=1 and d['最低相关']>.91 and d['测量']['tp']<-1.
def boundary(pic,t):
    # 跳过 4:2:0 采样可能影响的 8 行，只在黑边内部统计最大值。
    top=int(pic[:BARS-8].max());bottom=int(pic[-BARS+8:].max())
    area=pic[BARS:-BARS]
    gray=cv2.cvtColor(area,cv2.COLOR_RGB2GRAY)
    hist=cv2.calcHist([gray],[0],None,[256],[0.,256.]).ravel()
    m=np.cumsum(hist)/gray.size
    q=np.searchsorted(m,[.01,.5,.99])
    x=round(960-960*ACTIVE/H[t])
    seam=[]
    if x>=14:
        for j in (x,1920-x):
            # 查找突出的垂直接缝候选，窗框、树干和直线经过时也有可能得到高值。
            src=gray[::2,j-12:j+12].astype('i2')
            dif=np.abs(np.diff(src,axis=1)).mean(0)
            seam.append(round(float(np.mean(dif[10:13])-np.median(dif)),3))
    else:seam=[0.,0.]
    return [t,top,bottom,round(float(np.dot(hist,np.arange(256))/gray.size),4),*map(int,q),
            round(100.*float(m[8]),5),round(100.*float(1.-m[249]),5),x,*seam]
def write_checks(folder,rows):
    with (folder/'有效区与边缘.csv').open('x',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow('全局帧 上边峰值 下边峰值 有效区亮度 百分之一 中位 百分之九十九 8以下含百分比 250以上含百分比 左侧界线 左界差 右界差'.split());w.writerows(rows)
    a=np.array(rows);m=a[a[:,0]<9928]
    out=dict(帧数=len(a),起点=int(a[0,0]),终点不含=1+int(a[-1,0]),放映高度=ACTIVE,上下黑边=BARS,上边峰值=int(a[:,1].max()),下边峰值=int(a[:,2].max()),
        非淡出亮度范围=[round(float(m[:,3].min()),3),round(float(m[:,3].max()),3)],
        非淡出最大近黑百分比=round(float(m[:,7].max()),3),非淡出最大近白百分比=round(float(m[:,8].max()),3),
        左右边缘最高候选=[[int(a[i,0]),float(a[i,u])]for u in (10,11)for i in [np.argmax(a[:,u])]],
        最后一帧有效区平均亮度=float(a[-1,3]))
    c.jsonout(folder/'放映区复验.json',out)
    print(out,flush=True)
    assert max(out['上边峰值'],out['下边峰值'])<12
def verify(ed='F1'):
    work,folder,src,movie,record=c.names('M1',ed,'画面')
    source=movie
    if ed.startswith('F2'):
        import 交付色标
        movie=交付色标.verify(source,9960,folder)
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(movie)]))
    v,a=meta['streams']
    assert (v['codec_name'],v['width'],v['height'],v['pix_fmt'],v['color_space'],v['color_transfer'],v['color_primaries'],v['color_range'])==('h264',1920,1080,'yuv420p','bt709','bt709','bt709','tv')
    assert int(v['nb_frames'])==9960 and int(v['duration_ts'])==9960000 and v['r_frame_rate']=='24/1'
    assert (a['codec_name'],a['channels'],int(a['sample_rate']),a['duration_ts'])==('aac',2,48000,19920000)
    c.jsonout(folder/'媒体信息.json',meta)
    soundcheck(movie,folder,0,N,source)
    from 航线定帧 import Sequence
    sequence=Sequence()
    # 以独立的 1080p 有声长镜头为参照，逐格比对成片合框和调色后的像素。
    # 使用压缩前摘要，避免把两个 H.264 序列的码率分配差异误判为同一帧内容不同。
    if ed.startswith('F2'):
        core=c.read(ROOT/'核验/修订/W09R2/东门至图书馆_F2.json')
        assert core['patch']==c.read(ROOT/'核验/修订/W09R2/同机位验收.json')['批次']
        actual=ROOT/'验收/连拍/东门至图书馆_F2.mp4'
    else:
        core=c.read(ROOT/'核验/连续帧/M1/连拍/东门至图书馆_M1.json')
        actual=ROOT/'验收/连拍/东门至图书馆_M1.mp4'
    assert core['first']==5673 and core['end']==8448 and core['token']==c.read(folder/'合成输入.json')['批次']
    assert core['hash']==c.sha(actual)
    assert core['mix']=='F1B'
    import 宽幅 as scope
    stamp=hashlib.sha256()
    near=None
    if ed.startswith('F2'):
        near=c.read(ROOT/'核验/修订/W09R2/嘉锡楼后翼_W09R2.json')
        assert near['first']==810 and near['end']==1134 and near['patch']==core['patch'] and near['token']==core['token']
        assert near['hash']==c.sha(ROOT/'验收/连拍/嘉锡楼后翼_W09R2.mp4')
        close=hashlib.sha256();nearhits=[]
        district=c.read(ROOT/'核验/修订/R4/益清湖至机院_F2.json')
        district_sig=c.read(ROOT/'核验/修订/R3/同机位验收.json')['批次']
        assert district['first']==2676 and district['end']==3996 and district['edited']['R3']['签名']==district_sig
        assert district['hash']==c.sha(ROOT/'验收/连拍/益清湖至机院_F2.mp4') and district['token']==core['token']
        assert core['edited']['R3']['签名']==district_sig
        assert c.read(folder/'合成输入.json')['局部曝光']['R3']['签名']==district_sig
        latest=c.read(ROOT/'核验/修订/R4/同机位验收.json')['批次']
        stamp4=c.read(folder/'合成输入.json')['局部曝光']['R4']
        assert district['edited']['R4']['签名']==core['edited']['R4']['签名']==stamp4['签名']==latest
        assert district['edited']['R4']['玻璃']==stamp4['玻璃']
        assert district['edited']['R4']['机院近景']==core['edited']['R4']['机院近景']==stamp4['机院近景']
        wallhash=hashlib.sha256();wallhits=[]
    base_finish=scope.finish;hits=[]
    def trace(rgb,i,style=3,side=None):
        frame=base_finish(rgb,i,style,side)
        if core['first']<=i<core['end']:
            hits.append(i)
            stamp.update(hashlib.md5(frame).digest())
        if near and near['first']<=i<near['end']:
            nearhits.append(i);close.update(hashlib.md5(frame).digest())
        if near and district['first']<=i<district['end']:
            wallhits.append(i);wallhash.update(hashlib.md5(frame).digest())
        return frame
    scope.finish=trace
    read=c.frame;rows=[]
    def assess(feed):
        im=read(feed)
        if '-vf' in feed.args:
            sequence.take(im,len(rows))
            rows.append(boundary(im,len(rows)))
        return im
    c.frame=assess
    合片.main('check',ed)
    assert len(rows)==N
    write_checks(folder,rows)
    sequence.save(folder)
    assert hits==list(range(5673,8448))
    check=dict(版本=ed,首帧=hits[0],末帧=hits[-1],帧数=len(hits),样片摘要=core['graded'],正片摘要=stamp.hexdigest(),
               一致=stamp.hexdigest()==core['graded'],口径='按播放顺序比较合框调色后、压缩前的 RGB 帧。音轨另比对 F1B 母带。')
    c.jsonout(folder/'东门长镜头核对.json',check)
    print(check)
    assert check['一致']
    if near:
        assert nearhits==list(range(810,1134))
        cut=dict(版本=ed,首帧=nearhits[0],末帧=nearhits[-1],帧数=len(nearhits),样片摘要=near['graded'],正片摘要=close.hexdigest(),
                 一致=close.hexdigest()==near['graded'],口径=check['口径'])
        c.jsonout(folder/'嘉锡楼近景核对.json',cut)
        print(cut)
        assert cut['一致']
        assert wallhits==list(range(2676,3996))
        walls=dict(版本=ed,首帧=wallhits[0],末帧=wallhits[-1],帧数=len(wallhits),样片摘要=district['graded'],正片摘要=wallhash.hexdigest(),
                   一致=wallhash.hexdigest()==district['graded'],口径=check['口径'])
        c.jsonout(folder/'益清湖至机院核对.json',walls)
        print(walls)
        assert walls['一致']
def short(movie,start,n,tag):
    qa=ROOT/'核验/宽银幕'/tag
    qa.mkdir(exist_ok=False,parents=True)
    v=ROOT/movie
    first,n=int(start),int(n)
    soundcheck(v,qa,first,n)
    with c.reader(v,'709')as s:
        rows=[boundary(c.frame(s),idx)for idx in range(first,first+n)]
        c.done(s)
    write_checks(qa,rows)
if __name__=='__main__':
    if sys.argv[1:2]==['clip']:short(*sys.argv[2:])
    else:verify(*sys.argv[1:])

