"""取回 16∶9 无字净片，按原卷帧号和显示曲线独立重建抽样图，比较图像位置和局部修正。"""
import sys,hashlib,subprocess,json
from 宽幅 import ROOT,np,cv2,fl
from 航线定帧 import Sequence
from 侧幅 import SIGN
import 映色,衣料层,conform as c
from 北翼去闪 import out,apply
def read(path,offset,decode709=False):
    args=['ffmpeg','-nostdin','-v','error','-xerror','-threads','3','-filter_threads','2','-ss','%.8f'%(offset/24),'-i',str(path),'-an','-frames:v','1']
    if decode709:args+=['-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int']
    return np.frombuffer(subprocess.check_output(args+['-pix_fmt','rgb24','-f','rawvideo','-']),'u1').reshape((1080,1920,3))
def inspect(ed='F1'):
    w,q,dst,_,meta=c.names('M1',ed,'净片')
    a=c.read(meta)
    assert a['picture']['sha256']==c.sha(dst) and a['token']==SIGN and a['style']==0 and a['unique']==9960
    folder,_,rolls,sign=c.catalog('M1')
    assert sign==SIGN
    映色.install()
    study=q/'净片点检.json'
    assert not study.exists()
    actors,b=衣料层.load()
    assert b['基准']==SIGN
    adjust=out/'北翼面光.npz'
    assert c.sha(adjust)==c.read(adjust.with_suffix('.json'))['原始层摘要']
    targets=sorted(set(Sequence().indices)|{0,4387,4564,4801,5016,5077,5253,5979,6916,6968,6994,7039,7040,7057,7072,9959})
    if ed.startswith('F2'):
        targets=sorted(set(targets)|{858,914,980,1020,1031,2144,2333,4500,4532,5545,6863,8337})
    if ed.startswith('F2'):
        sys.path.insert(0,str(ROOT/'工程/修订/R3'))
        import 合成
        assert c.read(q/'净片输入.json')['局部曝光']['R3']['签名']==合成.check()
        assert c.read(q/'净片输入.json')['局部曝光']['R4']['签名']==合成.fourth.checked()
        plan=合成.choice.confirm()
        assert c.read(q/'净片输入.json')['局部曝光']['R4']['取用']==plan
        assert c.read(q/'净片输入.json')['局部曝光']['R4']['机院近景']==合成.幕墙.proof(合成.mx)
        bounds={n for a,b,k in plan['原幅']['区间右端不含'] for n in (a,b-1)}
        targets=sorted(set(targets)|bounds|{240,332,1344,1450,2793,2800,2804,2835,2855,2874,2907,3184,3193,3320,3387,3516,3542,3574,3591,3605,3551,3552,3688,3734,3769,3805,3841,3887,3888,5396,5952,9850})
    with np.load(adjust)as z:
        lo,hi=z['interval']
        xy=z['xy']
        north={i:(z['f'+str(i)],tuple(map(int,xy[i-lo])))for i in targets if lo<=i<hi}
    rows=[]
    for n in targets:
        block=next(t for t in rolls if t['first']<=n<t['end'])
        src,log=c.locations(folder,block)
        rgb=read(src,n-block['first'])
        assert hashlib.md5(rgb).hexdigest()==c.read(log)['timings'][n-block['first']]['md5']
        seen=read(dst,n,True)
        if ed.startswith('F2'):rgb=合成.restore(rgb,n)
        raw=fl.grade(rgb)
        keys=north.get(n,actors.get(n))
        ref=fl.grade(apply(rgb,n,*keys)) if keys else raw
        band=cv2.cvtColor(seen,cv2.COLOR_RGB2GRAY)
        v=cv2.absdiff(seen,ref)
        item=dict(帧=n,秒=round(n/24,4),标记=c.at_frame(n).id,PSNR=round(cv2.PSNR(ref,seen),3),平均绝对差=round(float(v.mean()),4),
                  上下各百行亮度=[round(float(i.mean()),3)for i in (band[:100],band[-100:])])
        if keys:
            y=cv2.cvtColor(raw,cv2.COLOR_RGB2GRAY)
            g=cv2.cvtColor(ref,cv2.COLOR_RGB2GRAY)
            affected=cv2.absdiff(y,g)>=3
            if affected.any():
                item['修正部位']='北翼' if n in north else '人物'
                item['修正像素']=int(affected.sum())
                item['修正区与原始亮度差均值']=round(float(cv2.absdiff(y,band)[affected].mean()),3)
                item['修正区与成片亮度差均值']=round(float(cv2.absdiff(g,band)[affected].mean()),3)
        rows.append(item)
        if len(rows)%10==0:print(len(rows),'/',len(targets),flush=True)
    stats=dict(版次=ed,来源=a['picture']['file'],标记数=len(set(t['标记'] for t in rows)),点数=len(rows),
        最低PSNR=min(r['PSNR']for r in rows),平均绝对差最高=max(r['平均绝对差']for r in rows),
        上下百行最低平均亮度=min(min(r['上下各百行亮度'])for r in rows),
        方法='43 个定位段各取一帧，另取起止和局部画面。定位原卷后核对原 RGB 摘要，按版次还原补摄、局部光色和显示曲线。以 BT.709 回读净片 RGB 并比较原尺寸。修正区仅统计调色后灰度差至少为 3 的像素。')
    print(stats)
    with study.open('x',encoding='utf8')as f:json.dump({**stats,'检查':rows},f,ensure_ascii=False,indent=1)
    assert stats['标记数']==43 and stats['上下百行最低平均亮度']>8 and stats['平均绝对差最高']<6 and stats['最低PSNR']>26
if __name__=='__main__':inspect(*sys.argv[1:])
