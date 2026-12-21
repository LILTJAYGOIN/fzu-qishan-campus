"""F2 合成入口。沿用后期 F1，在原始摄影回读后、局部测光之前还原 W09R2 的同帧曝光。"""
import sys,json,hashlib,time
from pathlib import Path
from 收口 import ROOT,HERE,QA,MODEL as FIX,save,sha
from 院景 import patch as fix
from 补摄 import c,sv,w,md,r
import 合片
from PIL import Image,ImageDraw,ImageFont
import numpy as np
NEAR='嘉锡楼后翼_W09R2'
EAST='东门至图书馆_F2'
REPORT=QA/'同机位验收.json'
PROOF='东墙'
def checked(quick=False):
    k=fix.source_check()
    if not quick:
        q=fix.read(REPORT)
        assert q['批次']==k and q['输入']==fix.BASE and q['局部模型']==sha(FIX)
        for h in fix.WORK:
            records=fix.read(QA/(h+'逐帧差异.json'))
            assert q['补摄'][h]['清单摘要']==r.digest(records)
            assert [a['帧']for a in records]==fix.plan(h)
    return k
def install(quick=False):
    key=checked(quick)
    old=合片.prepare;primary=w.read
    # 正片多留两个近景和一个回望。所有时间使用原始 CF6 全局帧号。
    c.STILLS=c.STILLS+['914','984','2152']
    def getside(p,i,*args,**kwargs):
        im=primary(p,i,*args,**kwargs)
        return fix.restore(im,i,'侧幅')
    w.read=getside
    def compose(label,ed=None,mode='trial'):
        assert mode in ('check','assemble','clean')
        layers=old(label,ed,mode)
        finish=c.finish;grade=c.grade
        state=[None,None]
        def corrected(rgb,i,style):
            frame=fix.restore(rgb,i)
            state[:]=[i,frame]
            return finish(frame,i,style)
        def still(rgb):
            assert state[0] is not None
            return grade(state[1])
        c.finish=corrected;c.grade=still
        layers['W09R2']=dict(签名=key,新版模型=sha(FIX),摄影记录=c.rel(fix.CAMERA),原始场景='AV11',相机='CF6',程序=sha(Path(__file__)),
                 定位='R2 同时包含实墙、面砖、小院和相邻窗台。在调色前核对取代 M1 的同一时刻。')
        return layers
    合片.prepare=compose
    return key
def pictures():
    # 先检查同一时刻的画格，另存新版无字全幅 PNG，原卷和原有净片均保留。
    key=install(True)
    合片.prepare('北翼面光','F2','check')
    out=QA/'修订画面';out.mkdir(exist_ok=True)
    folder,_,rows,k=c.catalog('M1')
    assert k==fix.BASE
    from 北翼测光 import project
    from 实墙 import axis
    b=np.array([axis.p(67.65,y,z)for y,z in [(8.7,-.55),(25.94,-.55),(25.94,21.8),(8.7,21.8)]])
    font=ImageFont.truetype(str(ROOT/'剪辑/字稿/notoserifsc/NotoSerifSC[wght].ttf'),24)
    for i in [914,984,1031,859,2144,2349,948,1020]:
        if not fix.where('原幅',i).with_suffix('.json').exists():continue
        a=fix.source(i,folder,rows)
        u=fix.restore(a,i)
        prev=w.fl.grade(a)
        full=c.finish(a,i,0)
        assert np.array_equal(full,w.fl.grade(u))
        if not (out/(str(i)+'全幅.png')).is_file():
            with (out/(str(i)+'全幅.png')).open('xb')as f:Image.fromarray(full).save(f,'PNG',compress_level=3)
            with (out/(str(i)+'放映.png')).open('xb')as f:Image.fromarray(c.finish(a,i,3)).save(f,'PNG',compress_level=3)
        fr=Image.new('RGB',(1668,995),(14,31,34))
        d=ImageDraw.Draw(fr)
        mid=project(i,b).mean(0)
        x=int(np.clip(round(mid[0]-406),0,1920-812))
        y=int(np.clip(round(mid[1]-450),0,180))
        for j,img in enumerate((prev,full)):
            face=Image.fromarray(img[y:y+900,x:x+812])
            px=16+j*824
            fr.paste(face,(px,75))
            text=('原版  /  嘉锡楼后翼' if j==0 else '修订  /  后翼及院落')
            d.text((px+4,18),text,font=font,fill=('#c4ccc4'if j==0 else'#f1d592'))
            d.text((px+806,18),f'{i/24:06.3f} s    ·    {i:04d}',font=font,anchor='rt',fill='#bbcbc3')
        dest=out/f'{i}前后.png'
        if not dest.is_file():
            with dest.open('xb')as f:fr.save(f,'PNG',compress_level=3)
        print(i,md(full),flush=True)
def clip(name,start,end,early=False):
    key=install(early)
    folder,_,rows,token=c.catalog('M1')
    assert token==fix.BASE
    meta=合片.prepare('北翼面光','F2','check')
    dst=ROOT/'验收/连拍'/(name+'.mp4')
    proof=QA/(name+'.json')
    assert not dst.exists()and not proof.exists()
    picture=QA/(name+'_画面_'+str(time.time_ns())+'.mp4')
    writer,_=c.encoder(picture,13,threads=4)
    n=start;dig=hashlib.sha256();pieces=[]
    try:
        for row in rows:
            if row['first']>=end or row['end']<=start:continue
            assert c.finishroll(folder,row,token,True)
            src,log=c.locations(folder,row)
            with c.reader(src)as feed:
                for item in c.read(log)['timings']:
                    a=c.frame(feed);i=item['frame']
                    assert md(a)==item['md5']
                    if not start<=i<end:continue
                    assert n==i
                    im=c.finish(a,i,3)
                    dig.update(hashlib.md5(im).digest())
                    writer.stdin.write(im.data);n+=1
                c.done(feed)
            pieces.append([src.name,c.read(log)['hash']])
            print('样片',n,end,flush=True)
    finally:
        writer.stdin.close()
        assert writer.wait()==0
    assert n==end
    pic=c.match(picture,n-start)
    c.mux(ROOT/'剪辑/声音/F1B',picture,dst,str(start),str(end-start),'循弧入湖 · '+name.split('_')[0],'320k','福州大学旗山校区三维复原 · 嘉锡楼后翼修订 W09R2 · 原创配乐《雨线》 · Mapzen Terrain Tiles, GMTED2010 and SRTM courtesy of the U.S. Geological Survey, ETOPO1 from NOAA.')
    audio=c.read(dst.with_suffix('.audio.json'))
    assert audio['identical'] and audio['movie_hash']==sha(dst)
    save(proof,dict(token=token,patch=key,model=sha(FIX),first=start,end=end,graded=dig.hexdigest(),hash=sha(dst),mix='F1B',
                    edited=meta,picture=pic,source=pieces))
def run(mode,edition='F2'):
    assert edition.startswith('F2')and edition.isalnum()
    if edition!='F2':assert mode in ('clean','assemble','sound','check')
    if mode=='定帧':pictures();return
    if mode=='近景':clip(NEAR,810,1134,True);return
    if mode=='中轴':clip(EAST,5673,8448);return
    if mode=='短片':
        install()
        import 临水
        original=临水.folder
        output=QA/'思勤湖';output.mkdir(exist_ok=False)
        临水.folder=output;临水.picture=output/'临水.mp4'
        临水.movie=ROOT/'影片/思勤湖_90秒_F2.mp4'
        save(output/'尾奏.json',c.read(original/'尾奏.json'))
        临水.assemble(False);临水.mux();临水.audit()
        return
    assert mode in ('clean','assemble','sound','check')
    install()
    work,qa=c.project(edition)
    if mode=='check':
        assert not (qa/'母版对照.json').exists() and not (qa/'发行声音.json').exists()
    if mode=='sound':
        assert not c.names('M1',edition,'画面')[3].exists()
    if mode=='assemble':
        assert not (qa/'合成输入.json').exists() and not (work/'画面.mp4').exists()
    if mode=='clean':
        assert not (qa/'净片输入.json').exists() and not (work/'净片.mp4').exists()
    if mode=='check':
        import 交片复验
        交片复验.verify(edition)
    else:合片.main(mode,edition)
if __name__=='__main__':run(*sys.argv[1:])
