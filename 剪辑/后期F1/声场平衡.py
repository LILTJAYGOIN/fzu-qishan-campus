"""F1B 的近声微调。保持乐队和环境底不变。对已经试听过的分轨施加局部增益差值。"""
from 声音 import *
def run(name='F1B'):
    source=A/'F1';base=A/'CF6'
    assert name.isalnum()and not (A/name).exists()
    folder=target(name)
    for n in ['连飞逐音.csv','乐句.json','近声记录.json','拟音落点.json','补声位置.json','树冠声位.json']:
        shutil.copyfile(source/n,folder/n)
    match(folder)
    info=json.loads((source/'合成来源.json').read_bytes())
    assert all(filehash(ROOT/k)==d for k,d in info['工程依赖'].items())
    out=get(source,'雨后_校园').copy()
    changes=[]
    def local(folder0,src,start,end,exposure,delta,description,fadein=.27):
        track=get(folder0,src)
        a=round(SR*(start-fadein));b=round(SR*(end+fadein))
        q=track[a:b].copy()
        q=fade(q,fadein,fadein)
        q*=db(exposure)*(db(delta)-1.)
        out[a:b]+=q
        changes.append(dict(声音=description,源=str(folder0.name)+'/'+src,起止秒=[start,end],渐变秒=fadein,补偿分贝=delta,原分轨相对增益=exposure))
    local(base,'路面近声',293.4,297.66,.63,-1.75,'湿石上的脚步',.5)
    local(base,'余滴与车铃',302.132,302.359,1.62,-5.52,'门厅前单滴',.124)
    local(source,'树冠远近',244.494,245.663,-1.94,-1.48,'东门右侧榕树',.201)
    local(source,'树冠远近',305.277,305.992,-1.94,-1.97,'前厅侧面樟树',.28)
    put(folder,'雨后_校园',out)
    out+=get(source,'雨线_乐队')
    put(folder,'预混',fade(noise_filter(out,26,'high'),.076,.762))
    del out
    master(folder)
    track=listen(folder)
    m=json.loads(track.with_suffix('.json').read_bytes())
    ref=[Path(__file__),source/'合成来源.json',source/'分轨/雨线_乐队.wav',source/'分轨/树冠远近.wav',source/'分轨/雨后_校园.wav',
         base/'分轨/路面近声.wav',base/'分轨/余滴与车铃.wav',*(folder/'分轨').glob('*.wav'),track]
    doc=dict(版本=name,基础='F1',乐队='沿用 F1/分轨/雨线_乐队.wav',输出='本版雨后_校园与乐队相加，26 Hz 高通和片首片尾淡化后生成预混。',
        局部增益=changes,范围='只调整直达声。保留早反射及空间尾音。',测量=m['result'],工程依赖={p.relative_to(ROOT).as_posix():filehash(p)for p in ref})
    with (folder/'合成来源.json').open('x',encoding='utf-8')as f:json.dump(doc,f,ensure_ascii=False,indent=1)
if __name__=='__main__':run(*sys.argv[1:])

