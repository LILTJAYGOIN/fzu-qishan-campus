"""保留原装文件。以码流复制补全 MP4 的 nclx、H.264 的 VUI 及方形像素声明。"""
from pathlib import Path
import hashlib,sys,json,subprocess,csv
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'影片'
OPT=["-map","0:v:0","-map","0:a:0","-map_metadata","0","-map_chapters","0","-c","copy","-bsf:v","h264_metadata=video_full_range_flag=0:colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:sample_aspect_ratio=1/1","-colorspace:v","bt709","-color_primaries:v","bt709","-color_trc:v","bt709","-color_range:v","tv","-movflags","+faststart+write_colr","-movie_timescale","48000","-video_track_timescale","24000"]
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hashbytes(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def save(p,d):
    if not p.exists():
        with p.open('x',encoding='utf8')as f:json.dump(d,f,ensure_ascii=False,indent=1)
    else:assert read(p)==d,p
def run(*a):return subprocess.check_output([str(k)for k in a])
def name(src):return src.with_stem(src.stem+'_709')
def rel(p):return p.relative_to(ROOT).as_posix()
def metadata(f):
    return json.loads(run('ffprobe','-v','error','-of','json','-show_streams','-show_format',f))
def tracks(f):
    # 不比较头里的 extradata。SPS 的三个色彩字段和 SAR 正是此次更正的对象。
    data=run('ffmpeg','-nostdin','-v','error','-xerror','-i',f,'-map','0:v','-map','0:a','-c','copy','-f','streamhash','-hash','sha256','-')
    payload=[list(map(str.strip,row.split(',')))for row in data.decode().splitlines() if row and not row.startswith('#')]
    assert len(payload)==2,payload
    points={}
    for k in ['v:0','a:0']:
        arr=run('ffprobe','-v','error','-select_streams',k,'-show_packets','-show_entries','packet=pts,dts,duration,size,flags','-of','compact=p=0',f)
        lines=[l for l in arr.splitlines()if l.startswith(b'pts=')]
        points[k]=dict(数量=len(lines),时标摘要=hashbytes(arr),头=lines[0].decode(),尾=lines[-1].decode())
    return dict(音视频包=payload,时码=points)
def header(path):
    with path.open('rb')as f:
        a=f.read(1024*1024)
    assert a.find(b'moov')>0 and b'colrnclx\x00\x01\x00\x01\x00\x01\x00'in a,path
    q=subprocess.run(['ffmpeg','-nostdin','-v','info','-i',str(path),'-an','-c:v','copy','-frames:v','1','-bsf:v','trace_headers','-f','null','-'],capture_output=True,check=True)
    lines=q.stderr.decode('utf8','replace').splitlines()
    values={}
    for field,expected in [('video_full_range_flag',0),('colour_primaries',1),('transfer_characteristics',1),('matrix_coefficients',1)]:
        match=[int(l.rsplit('=',1)[1])for l in lines if 'trace_headers' in l and (' '+field+' ')in l]
        assert match and all(i==expected for i in match),(field,match)
        values[field]=match[0]
    return values
def verify(src,n,qa,create=False):
    dst=name(src)
    p=qa/('正片色标.json'if n==9960 else '短片色标.json')
    if p.exists():
        d=read(p)
        assert d['原文件']==rel(src)and d['交付文件']==rel(dst)and d['原摘要']==sha(src)and d['交付摘要']==sha(dst)
        assert header(dst)==d['H264']and d['帧数']==n
        return dst
    if create and not dst.exists():
        subprocess.run(['ffmpeg','-nostdin','-v','error','-n','-xerror','-i',str(src),*OPT,str(dst)],check=True)
    assert dst.exists()
    a=metadata(src);b=metadata(dst)
    v,u=b['streams']
    assert [v['color_space'],v['color_transfer'],v['color_primaries'],v['color_range'],v['sample_aspect_ratio']]==['bt709','bt709','bt709','tv','1:1']
    assert v['codec_name']=='h264'and v['width']==1920 and v['height']==1080 and v['r_frame_rate']=='24/1'and v['duration_ts']==n*1000 and int(v['nb_frames'])==n
    assert u['codec_name']=='aac'and u['channels']==2 and u['sample_rate']=='48000'and u['duration_ts']==n*2000
    for x,y in zip(a['streams'],b['streams']):
        for k in ('codec_name','start_pts','time_base','duration_ts','nb_frames'):
            assert x[k]==y[k],(k,x[k],y[k])
    for k in ['title','comment','artist']:
        assert a['format'].get('tags',{}).get(k)==b['format'].get('tags',{}).get(k)
    assert a['format']['duration']==b['format']['duration']
    vui=header(dst)
    orig=tracks(src);final=tracks(dst)
    assert orig==final,(orig,final)
    assert final['时码']['v:0']['数量']==n and final['时码']['a:0']['数量']==int(u['nb_frames'])
    cols=['color_range','color_space','color_transfer','color_primaries','sample_aspect_ratio']
    data=dict(原文件=rel(src),原摘要=sha(src),交付文件=rel(dst),交付摘要=sha(dst),帧数=n,交付字节=dst.stat().st_size,
        原标记={k:a['streams'][0].get(k,'未声明')for k in cols},交付标记={k:v[k]for k in cols},H264=vui,
        容器='nclx 1/1/1，有限范围',码流与时间戳一致=True,音视频=final,选项=OPT)
    print(data,flush=True)
    save(p,data)
    return dst
def main(ed='F2'):
    assert ed.isalnum()
    qa=ROOT/'核验/成片'/ed
    verify(OUT/f'循弧入湖_福州大学旗山校区_{ed}.mp4',9960,qa,True)
    if ed=='F2':verify(OUT/'思勤湖_90秒_F2.mp4',2160,qa,True)
if __name__=='__main__':main(*sys.argv[1:])
