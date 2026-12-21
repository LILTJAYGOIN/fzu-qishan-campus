"""在摄影原帧 MD5 核验后、成片曲线前应用北翼墙面色彩及日晷前人物亮度差值。原拍摄程序及素材只读。
用法见交付说明。固定 AV11、CF6、M1，成片编号可另选不重名版本。
"""
import sys,json,csv,hashlib
from pathlib import Path
from 北翼去闪 import out,apply,np
import conform as c
BASE_FINISH,BASE_GRADE=c.finish,c.grade
def prepare(label,ed=None,mode='trial'):
    import 宽幅 as w,映色,侧幅 as sv
    from 试底复看 import joint
    if mode!='trial':
        w.install()
        映色.install()
        assert sv.SIGN==c.digest(c.read(c.CUTS_DIR/'M1'/'摄影清单.json'))
        work,qa=c.project(ed)
        if mode=='assemble':
            wide=work/'宽银幕剧照'
            wide.mkdir(exist_ok=True)
            pos={c.place(u) for u in c.STILLS}|{5226,5928,5982,7040,7085,7161,7290,7766,9846}
            seams=[]
            tally=hashlib.sha256()
    layer=out/(label+'.npz')
    op=c.read(layer.with_suffix('.json'))
    key=c.sha(layer);assert key==op['原始层摘要']
    if '来源'in op:assert op['来源']==sv.SIGN
    with np.load(layer)as x:
        lo,hi=list(map(int,x['interval']))
        assert lo==op['首帧'] and hi==op['终帧不含']
        xy=x['xy']
        table={i:(x['f'+str(i)],tuple(map(int,xy[i-lo])))for i in range(lo,hi)}
    layers=dict(北翼差值=c.rel(layer),摘要=key,起点=lo,终点不含=hi)
    if mode!='trial':
        from 衣料层 import load,LAYER
        actors,light=load()
        assert not set(actors).intersection(table)and light['基准']==sv.SIGN
        table.update(actors)
        layers['近景']=dict(来源=c.rel(LAYER),参数=light)
    marker=[-1]
    def adjust(rgb,i,style):
        marker[0]=i
        native=rgb
        if i in table:rgb=apply(rgb,i,*table[i])
        if not style or mode=='trial':return BASE_FINISH(rgb,i,style)
        extra=None
        if w.window(i):
            extra=w.read(sv.R/w.NAME,i)
            if mode=='assemble':
                measures=joint(native,extra)  # 搭接基准用调色前的两次曝光。
                digest=hashlib.sha256(extra).hexdigest()
                tally.update(bytes.fromhex(digest))
                seams.append([i,digest,*measures])
        picture=w.finish(rgb,i,style,extra)
        if mode=='assemble' and i in pos:
            # 发行前的成片静帧，含放映黑边和字稿。与无字的全幅剧照另存。
            p=wide/(c.label(i)+'.png')
            if p.is_file():assert np.array_equal(picture,np.array(w.Image.open(p)))
            else:w.Image.fromarray(picture).save(p,compress_level=3)
        if mode=='assemble' and i==c.TOTAL-1:
            assert len(seams)==c.TOTAL-w.T0-1
            assert len({q[1]for q in seams})==len(seams)
            with (qa/'侧幅搭接.csv').open('x',encoding='utf-8-sig',newline='')as stream:
                wr=csv.writer(stream)
                wr.writerow(['全局帧','追加底片像素摘要']+[k+v for k in ('左','右')for v in ('像素均差','区块均差','区块P99','平均偏移')])
                wr.writerows(seams)
            a=np.asarray([q[2:]for q in seams])
            c.jsonout(qa/'两侧逐格核对.json',dict(放映=w.spec(),首帧=seams[0][0],末帧=seams[-1][0],数量=len(seams),像素总摘要=tally.hexdigest(),
               平均=np.mean(a,axis=0).round(4).tolist(),最大绝对差=np.max(np.abs(a),axis=0).round(4).tolist(),
               差异最高帧=[seams[j][0]for j in np.argmax(np.abs(a),axis=0)]))
        return picture
    def still(rgb):
        i=marker[0]
        if i in table:rgb=apply(rgb,i,*table[i])
        return BASE_GRADE(rgb)
    c.finish=adjust
    c.grade=still
    return layers
def main(mode,ed='F1',label='北翼面光'):
    folder,manifest,rows,key=c.catalog('M1',mode not in ('trial',))
    assert key==c.read(out.parent/'续拍前核验.json')['原摄影批次']
    if mode=='sound':
        c.sound('M1',ed,'F1B');return
    layers=prepare(label,ed,mode)
    if mode=='trial':
        import 验片段
        验片段.SECTIONS['北翼复看']=(4820,4959,'北翼校正')
        验片段.extract('北翼复看');return
    assert mode in ('assemble','clean','check')
    work,qa=c.project(ed)
    import 宽幅 as w,侧幅 as sv,映色
    # 与源码内默认的 16∶9 调色版共用校验和编码程序，写出实际构图参数。
    save=c.jsonout
    def journal(path,data):
        if isinstance(data,dict)and data.get('edition')==ed and 'notes'in data:
            data['notes']='全幅 16∶9 无字净片，含局部光色修正、全片显示曲线。' if data.get('style')==0 else '同机位左右附加底片，1920×804 有效画幅，1080 容器，含字稿。全片时序与 M1 一一对应，无插帧。'
        save(path,data)
    c.jsonout=journal
    log=qa/('净片输入.json' if mode=='clean'else '合成输入.json')
    desc=dict(批次=key,素材='M1',剪辑=ed,场景='AV11',音乐='F1B'if mode!='clean'else None,字稿=0 if mode=='clean'else 3,构图='16∶9' if mode=='clean'else w.spec(),
         侧幅来源=None if mode=='clean'else c.read(sv.R/w.NAME/'侧幅记录.json'),曲线=映色.CURVE,后期文件={s.name:c.sha(s)for s in [Path(__file__),Path(w.__file__),Path(sv.__file__),Path(映色.__file__),Path(__file__).with_name('衣料层.py'),Path(__file__).with_name('日晷近景.py'),Path(__file__).with_name('北翼去闪.py'),Path(__file__).with_name('北翼测光.py'),Path(__file__).with_name('北翼校色.py'),Path(__file__).with_name('北翼面光.py'),c.ROOT/'制作/conform.py',c.ROOT/'制作/finishlook.py']},局部曝光=layers)
    if log.exists():assert desc==c.read(log)
    else:
        assert mode in ('assemble','clean')
        with log.open('x',encoding='utf8')as f:json.dump(desc,f,ensure_ascii=False,indent=1)
    if mode=='assemble':c.picture('M1',ed,3)
    if mode=='clean':c.picture('M1',ed,0,'净片')
    if mode=='check':c.check('M1',ed)
if __name__=='__main__':main(*sys.argv[1:])
