"""只读 M1 通过核验的卷，按原时间线调色、排字和贴声。输出连续 1080p 试片。"""
import sys,hashlib,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'制作'))
import conform as c
from filmcheck import tracking
SECTIONS={
 '临水':(6969,7850,'日晷至双桥'),
 '北翼':(4820,4959,'晋江楼北翼'),
 '开场':(0,174,'文源路片头'),
 '新片头':(0,174,'雨后文源路'),
 '收尾':(9663,9960,'回望校园片尾'),
 '东门':(5673,8448,'东门至图书馆')}
def extract(k):
    first,end,title=SECTIONS[k]
    name=title+'_M1'
    folder,manifest,ready,token=c.catalog('M1',False)
    wide=k in ('开场','收尾','东门','新片头')
    actors={};actorproof=None
    if k=='东门':
        from 衣料层 import load
        from 北翼去闪 import apply
        actors,actorproof=load()
        assert actorproof['基准']==token
    audio=manifest['摄影表']['music'] if k not in ('收尾','东门','新片头')else 'F1B'
    if wide:
        import 宽幅
        宽幅.install()
        if k in ('东门','收尾','新片头'):
            import 映色
            映色.install()
    rows=[r for r in ready if r['first']<end and r['end']>first]
    assert rows and rows[0]['first']<=first and rows[-1]['end']>=end and all(a['end']==b['first']for a,b in zip(rows,rows[1:]))
    dst=c.ROOT/'验收/连拍'/(name+'.mp4')
    qa=c.ROOT/'核验/连续帧/M1/连拍'
    qa.mkdir(exist_ok=True,parents=True)
    log=qa/(name+'.json')
    if log.exists():
        assert c.read(log)['hash']==c.sha(dst)and c.read(log)['token']==token
    else:
        assert not dst.exists()
        t=time.monotonic()
        pic=qa/(name+'_'+str(time.time_ns())+'.mp4')
        writer,cmd=c.encoder(pic,13,threads=5)
        n=first;links=[];dig=hashlib.sha256()
        try:
            for r in rows:
                assert c.finishroll(folder,r,token,True)
                src,meta=c.locations(folder,r);d=c.read(meta)
                with c.reader(src)as stream:
                    for j,item in enumerate(d['timings']):
                        rgb=c.frame(stream)
                        i=r['first']+j
                        assert i==item['frame'] and hashlib.md5(rgb).hexdigest()==item['md5']
                        if not(first<=i<end):continue
                        assert i==n
                        if i in actors:rgb=apply(rgb,i,*actors[i])
                        result=宽幅.finish(rgb,i,3) if wide else c.finish(rgb,i,3)
                        dig.update(hashlib.md5(result).digest())
                        writer.stdin.write(result.data)
                        n+=1
                    c.done(stream)
                links.append(dict(movie=src.name,hash=d['hash'],lo=max(r['first'],first),hi=min(end,r['end'])))
                print(k,n,'/',end,flush=True)
        finally:
            writer.stdin.close()
            assert writer.wait()==0
        assert n==end
        check=c.match(pic,end-first)
        c.mux(c.ROOT/'剪辑/声音'/audio,pic,dst,str(first),str(end-first),'循弧入湖 · '+title,'320k')
        a=c.read(dst.with_suffix('.audio.json'))
        assert a['identical']and c.sha(dst)==a['movie_hash']
        c.jsonout(log,dict(tag='M1',token=token,first=first,end=end,length=end-first,style=3,
            links=links,picture=check,mix=audio,actor=actorproof,projection=宽幅.spec() if wide else '16∶9',hash=a['movie_hash'],graded=dig.hexdigest(),seconds=round(time.monotonic()-t,2)))
    tag='接拍'+k+'M1'
    if not (c.ROOT/'核验/连续帧'/tag/'复验.json').is_file():tracking(tag,dst,end-first)
if __name__=='__main__':
    for k in sys.argv[1:]:extract(k)

