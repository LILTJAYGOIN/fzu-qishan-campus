"""按零起的全局帧号提取修订后的原幅 RGB。读取摄影卷，不通过发行片或 LUT。"""
from 合成 import ROOT,c,stage,check,raw_restore,choice,fourth,render3,old,source,BASE,Path,sys,save,np,sha,Image
import argparse,取用
from 合成 import mx,幕墙,source_version
def export(dest,frames):
    assert dest.resolve().is_relative_to(ROOT.resolve())and not dest.exists()
    assert frames and len(frames)==len(set(frames)) and all(0<=i<9960 for i in frames)
    a=stage.checked();b=check();取用.checked();extra=fourth.checked();choices=choice.confirm();mxinfo=幕墙.proof(mx)
    folder,_,rows,key=c.catalog('M1')
    assert key==BASE
    dest.mkdir(parents=True)
    table=[]
    for i in frames:
        rgb=raw_restore(source(i,folder,rows),i)
        version=source_version(i)
        p=dest/f'{i:05d}.png'
        with p.open('xb')as f:Image.fromarray(rgb).save(f,'PNG',compress_level=3)
        with Image.open(p)as picture:assert np.array_equal(rgb,np.asarray(picture))
        table.append(dict(帧=i,文件=p.name,底片=version,哈希=sha(p),像素=render3.md(rgb)))
        print(p,i,version,flush=True)
    save(dest/'提取记录.json',dict(原始摄影=key,W09R2=a,R3S=b,R4=extra,优先机院近景=mxinfo,采用=choices,曲线='原摄影程序的镜头响应。未加后期显示曲线、局部曝光修正、画幅或排印。',输出=table))
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('indices',nargs='+',type=int)
    opt=parser.parse_args()
    export(opt.folder,opt.indices)
