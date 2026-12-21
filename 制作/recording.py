"""《循弧入湖》24 格连拍。代表性原尺寸样片和全片同参数。相机与光影来自 fullflight。
每卷为可独立解码的 RGB 无损素材。全局序号从 0 计，终点不含。中断时只补未完成的卷。
"""
from fullflight import *
import shutil
import datetime
from fractions import Fraction
EDIT=ROOT/'剪辑'
CUTS_DIR=EDIT/'原始摄影'
def read(p):return json.loads(p.read_bytes())
def bitexact(path,n,expect=None):
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-nostdin','-threads','4','-i',str(path),'-map','0:v:0',
        '-pix_fmt','rgb24','-fps_mode','passthrough','-f','framemd5','-']
    data=subprocess.check_output(cmd).splitlines()
    hashes=[r.rsplit(b',',1)[-1].strip().decode()for r in data if r and not r.startswith(b'#')]
    assert len(hashes)==n
    if expect is not None:
        if hashes!=expect:raise ValueError((path,[i for i,(a,b)in enumerate(zip(hashes,expect))if a!=b][:5]))
    return hashes
def rawcamera(filename):
    assert not filename.exists()
    return subprocess.Popen(['ffmpeg','-v','error','-nostdin','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-framerate',str(FPS),'-i','pipe:0',
        '-c:v','libx264rgb','-crf','0','-threads','4','-pix_fmt','rgb24','-preset','veryfast','-color_range','pc','-colorspace','rgb',
        '-g','24','-movie_timescale','24000','-video_track_timescale','24000','-an','-n',str(filename)],stdin=subprocess.PIPE)
def test_codec(path):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    p=rawcamera(path);hashes=[]
    try:
        for i in range(9):
            a=np.random.default_rng(30+i).integers(0,256,(1080,1920,3),'u1')
            if i<7:a=255-(a>>4)
            p.stdin.write(a.data)
            hashes.append(hashlib.md5(a).hexdigest())
    finally:p.stdin.close();assert p.wait()==0
    print('RGB lossless',bitexact(path,9,hashes)==hashes,probe(path,9),times(path,9))
def timetable(config):
    names={}
    for a in config['samples']:
        f=place(a['from']);e=f+int(a['count'])
        assert 0<=f<e<=TOTAL and 24<=e-f<=360 and not f in names
        assert Path(a['name']).name==a['name']
        names[f]=dict(first=f,end=e,name=a['name'])
    rows=[];start=0;split=config.get('split',144)
    for f in sorted([*names,TOTAL]):
        assert start<=f
        # 将样片两端的非整卷余量均分。相邻卷间相机、时间和反射选择全部一致。
        if f>start:
            k=math.ceil((f-start)/split)
            steps=np.rint(np.linspace(start,f,k+1)).astype(int).tolist()
            rows.extend(dict(first=a,end=b)for a,b in zip(steps,steps[1:]))
        if f<TOTAL:rows.append(names[f]);start=names[f]['end']
    assert rows[0]['first']==0 and rows[-1]['end']==TOTAL and all(a['end']==b['first']for a,b in zip(rows,rows[1:]))
    return rows
def setup(tag):
    assert tag.isalnum()
    root=CUTS_DIR/tag;cfg=read(EDIT/('摄影表_'+tag+'.json'))
    assert cfg['total']==TOTAL and cfg['fps']==FPS and cfg['width']==1920 and cfg['height']==1080
    data=signature();data['制作/recording.py']=sha(Path(__file__))
    base=dict(版本=tag,摄影表=cfg,分卷=timetable(cfg),输入=data,摄影机='skyway.MASTER',快门=SHUTTER,同帧重拍反射=True,前帧复用=False)
    root.mkdir(parents=True,exist_ok=True)
    manifest=root/'摄影清单.json'
    if manifest.exists():
        old=read(manifest)
        if old!=base:
            print([k for k in base if base[k]!=old.get(k)])
            raise RuntimeError('本次拍摄与已有记录不同。用独立片号保存新版本。')
    else:jsonout(manifest,base)
    return root,base,digest(base)
def stem(row):return '%05d-%05d'%(row['first'],row['end'])
def locations(path,row):
    n=stem(row);return path/(n+'.mp4'),path/(n+'.json')
def finishroll(path,row,token,verify=False):
    movie,meta=locations(path,row)
    if not meta.exists():return False
    d=read(meta)
    assert movie.is_file() and d['token']==token and d['range']==row
    assert d['bytes']==movie.stat().st_size and d['bitexact'] and d['decode']['pix_fmt']=='gbrp'
    assert len(d['timings'])==row['end']-row['first']
    if verify:assert sha(movie)==d['hash']
    return True
def sit(path,row,config,token,cam):
    movie,meta=locations(path,row)
    if movie.exists():raise RuntimeError('先核验未登记文件 '+str(movie))
    f0=row['first'];f1=row['end'];length=f1-f0
    w=path/'在拍';w.mkdir(exist_ok=True)
    material=w/(stem(row)+'_'+datetime.datetime.now().strftime('%m%d_%H%M%S')+'.mp4')
    trace=material.with_suffix('.json')
    free=shutil.disk_usage(path).free
    if free<6*1024**3+length*7300000:raise OSError('保留后期空间，检查剩余容量')
    data=dict(token=token,range=row,timings=[],start=datetime.datetime.now().astimezone().isoformat(),gpu=healthy(cam,True))
    start=time.perf_counter()
    stream=rawcamera(material)
    try:
        for frame in range(f0,f1):
            s=at_frame(frame)
            tick=time.perf_counter()
            samples=config.get('by_chapter',{}).get(s.id,config['sample'])
            array=cam.image(frame,*samples)
            render=time.perf_counter()-tick
            stream.stdin.write(array.data)
            rec=dict(frame=frame,chapter=s.id,relative=frame-s.start,md5=hashlib.md5(array).hexdigest(),
                     rgb=np.round(array[::4,::4].mean((0,1)),3).tolist(),render=round(render,3),sample=samples,
                     panes=[round(float(v),6)for v in cam.lastPlanes[1]])
            if not 4.<np.mean(rec['rgb'])<250.:raise ValueError(rec)
            data['timings'].append(rec)
            if frame==f0 or (frame+1-f0)%8==0 or frame==f1-1:
                rec['gpu']=healthy(cam,True)
                data['elapsed']=round(time.perf_counter()-start,3);jsonout(trace,data)
                cam.note('格',frame,'卷',stem(row),round(render,3),'秒',rec['gpu'])
    finally:
        stream.stdin.close();rc=stream.wait()
    if rc:raise IOError('编码失败 '+str(rc))
    data.update(decode=probe(material,length),timeline=times(material,length))
    hashes=bitexact(material,length,[r['md5']for r in data['timings']])
    assert len(set(hashes))==length
    data.update(bitexact=True,bytes=material.stat().st_size,hash=sha(material),total=round(time.perf_counter()-start,3))
    if data['decode']['pix_fmt']!='gbrp':raise RuntimeError(data['decode'])
    jsonout(trace,data)
    material.replace(movie);trace.replace(meta)
    jsonout(path/'玻璃反射.json',cam.paneTable)
    print('已核 RGB',movie,round(data['bytes']/1.e6,2),'MB',flush=True)
def loadRolls(folder):
    base=read(folder/'摄影清单.json');token=digest(base)
    return base,[a for a in base['分卷'] if finishroll(folder,a,token)]
def progress(tag):
    folder=CUTS_DIR/tag;base,ready=loadRolls(folder)
    total=0;cost=0;bytes_=0;data=[]
    for r in ready:
        info=read(locations(folder,r)[1])
        cost+=info['total'];total+=len(info['timings']);bytes_+=info['bytes']
        data.extend(info['timings'])
    live=sorted((folder/'在拍').glob('*.json'),key=lambda f:f.stat().st_mtime)
    print(len(ready),'/',len(base['分卷']),total,'/',TOTAL,'frame',round(bytes_/2**30,2),'GiB',round(cost/max(1,total),3),'s/frame')
    if live:
        l=read(live[-1])
        print(l['range'],len(l['timings']),l['timings'][-1])
    return data
def roll(tag,mode,*filters):
    root,manifest,key=setup(tag)
    conf=manifest['摄影表']
    rows=manifest['分卷']
    if mode=='samples':
        order=[place(v['from'])for v in conf['samples']]
        rows=sorted((r for r in rows if 'name'in r),key=lambda r:order.index(r['first']))
    elif mode=='scan':
        for a in rows:print(stem(a),a.get('name',''))
        return
    elif mode!='shoot':raise ValueError(mode)
    if filters:rows=[r for r in rows if r.get('name')in filters or stem(r)in filters]
    if not rows:raise ValueError('空区间')
    cam=None
    for row in rows:
        if not finishroll(root,row,key):
            if cam is None:cam=Photography(conf['probes'])
            sit(root,row,conf,key,cam)
            assert finishroll(root,row,key)
    assert setup(tag)[2]==key
    progress(tag)
if __name__=='__main__':
    action=sys.argv[1];args=sys.argv[2:]
    if action=='test':test_codec(*args)
    elif action=='status':progress(*args)
    else:roll(args[0],action,*args[1:])

