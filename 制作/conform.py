"""循弧入湖 · 连飞剪辑。只接受已完整登记的 RGB 摄影卷。逐帧核对再调色。
python 制作/conform.py assemble M1 F1 3
python 制作/conform.py sound M1 F1 CF6
python 制作/conform.py clean M1 F1
python 制作/conform.py check M1 F1
"""
from recording import CUTS_DIR,read,locations,finishroll,digest,sha,stem,loadRolls,FPS,TOTAL,ROOT,place,label,probe,times,jsonout,at_frame,Shots
from flow_audio import mux,listen
from finishlook import grade,finish,record,ART,WIDTH,HEIGHT
import sys,time,datetime,subprocess as sp,json,hashlib,os,csv
from pathlib import Path
import numpy as np,cv2
from PIL import Image
cv2.setNumThreads(2)
NAME='循弧入湖_福州大学旗山校区'
TITLE='循弧入湖 · 福州大学旗山校区'
MOVIES=ROOT/'影片'
REV=ROOT/'核验/成片'
RAWBYTES=WIDTH*HEIGHT*3
STILLS='1a.71 2c.84 2e.73 3a.219 4b.55 5b.94 5c.145 6e.80 7b.377 7c.265 7d.260 8a.108 8c.146 8g.277 9d.420'.split()
def rel(p):return p.relative_to(ROOT).as_posix()
def media(root,name):return root/(name+'.mp4')
def stamp():return datetime.datetime.now().astimezone().isoformat()
def project(ed):
    assert ed and ed.isalnum()
    work,qa=ART/ed,REV/ed
    for p in (work,qa):p.mkdir(parents=True,exist_ok=True)
    return work,qa
def catalog(tag,full=True):
    assert tag and tag.isalnum()
    folder=CUTS_DIR/tag
    pack,ready=loadRolls(folder);token=digest(pack)
    if full:
        if len(ready)!=len(pack['分卷']):raise RuntimeError(f'还有 {len(pack["分卷"])-len(ready)} 卷未核，不生成全片')
        assert ready[0]['first']==0 and ready[-1]['end']==TOTAL
        assert all(a['end']==b['first']for a,b in zip(ready,ready[1:]))
    return folder,pack,ready,token
def rolltext(folder,rows,name):
    file=folder/name
    commands=['ffconcat version 1.0']
    for r in rows:commands.append("file '"+locations(folder,r)[0].name+"'")
    txt='\n'.join(commands)+'\n'
    if file.exists():assert file.read_text('utf8')==txt
    else:file.write_bytes(txt.encode('ascii'))
    return file
def reader(source,colour='raw'):
    cmds=['ffmpeg','-nostdin','-v','error','-xerror','-threads','4','-filter_threads','2']
    if source.suffix=='.ffconcat':cmds+=['-f','concat','-safe','1']
    cmds+=['-i',str(source),'-map','0:v:0','-an','-sn','-fps_mode','passthrough']
    if colour=='709':
        cmds+=['-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int']
    cmds+=['-pix_fmt','rgb24','-f','rawvideo','pipe:1']
    return sp.Popen(cmds,stdout=sp.PIPE,bufsize=RAWBYTES)
def frame(feed):
    buf=feed.stdout.read(RAWBYTES)
    if len(buf)!=RAWBYTES:raise EOFError(len(buf))
    return np.frombuffer(buf,np.uint8).reshape((HEIGHT,WIDTH,3))
def done(feed):
    assert not feed.stdout.read(1)and feed.wait()==0
def encoder(dest,level,threads=7,preset='slow'):
    if dest.exists():raise FileExistsError(dest)
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-filter_threads','2','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-framerate',str(FPS),'-i','pipe:0',
        '-map','0:v:0','-an','-vf','scale=in_range=pc:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p',
        '-c:v','libx264','-profile:v','high','-preset',preset,'-threads',str(threads),'-crf',str(level),'-g','48','-bf','3',
        '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-color_range','tv','-movflags','+faststart',
        '-movie_timescale','24000','-video_track_timescale','24000','-n',str(dest)]
    return sp.Popen(cmd,stdin=sp.PIPE),cmd
def names(tag,ed,kind):
    work,qa=project(ed)
    title=NAME+('' if ed=='F1'else '_'+ed)
    return work,qa,media(work,kind),media(MOVIES,title),qa/(kind+'记录.json')
def match(p,n):
    a=probe(p,n);clock=times(p,n)
    assert (a['width'],a['height'],a['r_frame_rate'])==(WIDTH,HEIGHT,'24/1')
    assert a['pix_fmt']=='yuv420p'and a['color_space']=='bt709' and a['color_range']=='tv'and a['codec_name']=='h264'
    assert abs(float(a['duration'])-n/FPS)<.000001
    return dict(decode=a,pts=clock,file=rel(p),bytes=p.stat().st_size,sha256=sha(p))
def timing(work,rows,folder):
    path=work/'剪辑表.csv'
    with path.open('w',encoding='utf-8-sig',newline='')as stream:
        tab=csv.writer(stream)
        tab.writerow(['段落','名称','首帧(0起)','终帧(不含)','开始秒','结束秒','片长秒','原始素材卷'])
        for s in Shots:
            used=[r for r in rows if r['first']<s.end and r['end']>s.start]
            tab.writerow([s.id,s.title,s.start,s.end,round(s.start/FPS,5),round(s.end/FPS,5),round((s.end-s.start)/FPS,5),
                ' / '.join(locations(folder,r)[0].name for r in used)])
def picture(tag,ed,style='3',kind='画面'):
    style=int(style)
    raw,pack,rows,token=catalog(tag)
    work,qa,dest,public,journal=names(tag,ed,kind)
    clean=kind=='净片';level=11 if clean else 13
    if clean:
        assert style==0
    else:assert style in (1,2,3)
    if journal.exists():
        s=read(journal)
        assert s['token']==token and s['style']==style and s['picture']['sha256']==sha(dest)
        print('已有',dest);return
    seq=rolltext(raw,rows,'连飞原卷.ffconcat')
    if not clean:
        record(work,style);timing(work,rows,raw)
    stills=work/'剧照';stills.mkdir(exist_ok=True)
    pos={place(i)for i in STILLS}
    t=time.monotonic()
    doc=dict(time=stamp(),source=tag,edition=ed,token=token,list=rel(seq),style=style,crf=level,fps=FPS,count=TOTAL,
           input_checks=[],stills=[],scripts={f.name:sha(f)for f in [Path(__file__),Path(__file__).with_name('finishlook.py')]},
           notes='按原片帧序直连。原片和时间线一一对应。无插帧、无裁切、无跨段变速。按 RGB 单帧核对后套用同一色彩曲线。')
    wait=work/(kind+'_'+datetime.datetime.now().strftime('%y%m%d_%H%M%S')+'.mp4')
    writer,params=encoder(wait,level)
    doc['encode']=params
    checks=[];n=0
    try:
        with reader(seq)as stream:
            for r in rows:
                src,met=locations(raw,r)
                d=read(met)
                assert d['token']==token and d['range']==r and d['bitexact']
                link=hashlib.sha256()
                for item in d['timings']:
                    assert item['frame']==n and at_frame(n).id==item['chapter']
                    a=frame(stream)
                    source=hashlib.md5(a).hexdigest()
                    if source!=item['md5']:raise ValueError(('源帧不符',n,src))
                    checks.append(source)
                    b=finish(a,n,style)
                    link.update(hashlib.md5(b).digest())
                    if not clean and n in pos:
                        path=stills/(label(n)+'.png')
                        Image.fromarray(grade(a)).save(path,compress_level=3)
                        doc['stills'].append(dict(index=n,second=round(n/FPS,5),file=rel(path),hash=sha(path)))
                    writer.stdin.write(b.data)
                    n+=1
                assert n==r['end']
                doc['input_checks'].append(dict(movie=src.name,hash=d['hash'],checked=r['end']-r['first'],absolute=[r['first'],r['end']],link=link.hexdigest()))
                doc.update(current=n,seconds=round(time.monotonic()-t,2))
                jsonout(qa/(kind+'合成进度.json'),doc)
                print(kind,n,TOTAL,doc['seconds'],flush=True)
            done(stream)
    finally:
        writer.stdin.close();rc=writer.wait()
    if rc:raise RuntimeError(rc)
    assert len(checks)==n==TOTAL and len(set(checks))==TOTAL
    pic=match(wait,n)
    assert not dest.exists()
    wait.replace(dest);pic['file']=rel(dest)
    doc.update(complete=stamp(),seconds=round(time.monotonic()-t,2),picture=pic,unique=len(set(checks)))
    jsonout(journal,doc)
    print(dest,pic,flush=True)
def sound(tag,ed,audio='CF6'):
    work,qa,dest,public,journal=names(tag,ed,'画面')
    doc=read(journal)
    assert audio.isalnum()
    assert doc['source']==tag and sha(dest)==doc['picture']['sha256']
    audio_dir=ROOT/'剪辑'/'声音'/audio
    public.parent.mkdir(exist_ok=True,parents=True)
    credits='福州大学旗山校区局部三维复原 · 原创配乐《雨线》 · 地形 Mapzen Terrain Tiles, GMTED2010 and SRTM courtesy of the U.S. Geological Survey, ETOPO1 from NOAA.'
    mux(audio_dir,dest,public,'0',str(TOTAL),TITLE,'320k',credits)
    v=match(public,TOTAL);soundcheck=read(public.with_suffix('.audio.json'))
    assert soundcheck['identical']and soundcheck['movie_hash']==v['sha256']
    v.update(master=rel(dest),source=tag,edition=ed,token=doc['token'],audio=rel(listen(audio_dir)),audio_check=soundcheck)
    jsonout(qa/'发行核验.json',v)
    print(public,v['sha256'],v['bytes'],flush=True)
def check(tag,ed):
    raw,pack,rows,token=catalog(tag)
    work,qa,dest,public,journal=names(tag,ed,'画面')
    part=read(journal);style=part['style']
    output=read(qa/'发行核验.json')
    assert sha(public)==output['sha256'] and output['token']==token==part['token']
    seq=rolltext(raw,rows,'连飞原卷.ffconcat')
    details=[];prev=None;drifts=[]
    knots={v['first']for v in rows}
    cuts={s.start for s in Shots}
    tested={place(k)for k in STILLS}|knots|cuts|{24,44,73,130,9959,9903}
    info=dict(film=rel(public),hash=output['sha256'],rolls=len(rows),markers=len(cuts),source=tag,edition=ed,
         description='经 709 矩阵解码，与预计母版逐帧对照。画面误差按 480 像素宽量度。全尺寸抽查含全部卷首和定位点。均方峰值比按 RGB 三通道计算。')
    def reduced(v):return cv2.resize(v,(480,270),interpolation=cv2.INTER_AREA)
    contact=qa/'交界';contact.mkdir(exist_ok=True)
    with reader(seq)as s,reader(public,'709')as g:
        for i in range(TOTAL):
            a=finish(frame(s),i,style)
            b=frame(g)
            v=reduced(a);w=reduced(b)
            err=np.mean(cv2.absdiff(v,w))
            new=hashlib.blake2s(b,digest_size=16).hexdigest()
            snr=None;prevErr=None;motion=None
            if i in tested:
                snr=round(cv2.PSNR(a,b),3)
            if i and prev is not None:
                motion=np.mean(cv2.absdiff(w,prev))
                prevErr=np.mean(cv2.absdiff(w,previous))
                if err>prevErr+.23:drifts.append(i)
            if i in cuts and i:
                Image.fromarray(np.concatenate([prev,w],axis=1)).save(contact/(label(i)+'.jpg'),quality=94)
            details.append([i,round(i/FPS,6),at_frame(i).id,int(i in knots),int(i in cuts),new,round(float(cv2.cvtColor(w,cv2.COLOR_RGB2GRAY).mean()),4),
                round(float(err),5),round(float(motion),5)if i else None,round(float(prevErr),5)if i else None,snr])
            prev=w;previous=v
            if (i+1)%600==0:print('画面回读',i+1,flush=True)
        done(g);done(s)
    path=qa/'逐帧回读.csv'
    with path.open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f)
        w.writerow(['帧号','秒','标记','卷首','段首','解码帧摘要','亮度','距相应母版','相邻画面差','距上一母版','原尺寸PSNR'])
        w.writerows(details)
    err=[row[7]for row in details]
    exact=[row[10]for row in details if row[10]is not None]
    found={};same=[]
    for row in details:
        key=row[5]
        if key in found:same.append([found[key],row[0]])
        found[key]=row[0]
    info.update(decoded=len(details),exact_samples=len(exact),duplicate=same,drifts=drifts,avg_low_error=round(float(np.mean(err)),5),
         p99_low_error=round(float(np.percentile(err,99)),5),max_low_error=round(float(max(err)),5),min_psnr=min(exact),
         median_psnr=round(float(np.median(exact)),3),status='完成解码与对照')
    jsonout(qa/'母版对照.json',info)
    print(str(info)[:981],flush=True)
    assert not [r for r in same if r[-1]<9928] and max(err)<4 and not drifts
if __name__=='__main__':
    mode,tag,ed,*arg=sys.argv[1:]
    if mode=='assemble':picture(tag,ed,*arg)
    elif mode=='clean':picture(tag,ed,0,'净片')
    elif mode=='sound':sound(tag,ed,*arg)
    elif mode=='check':check(tag,ed)
    else:raise ValueError(mode)

