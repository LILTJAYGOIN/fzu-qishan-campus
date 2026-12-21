"""R4 优先取用表。在每处交界核对同一时刻旧底片与新摄影。"""
from 园路摄影 import film,r,c,sv,w,old,render3,取用,source,QA,ROOT,Path,read,save,sha,cfg,BASE,checked
import sys,cv2
from itertools import groupby
REPORT=QA/'取用检查.json'
# 让前景白楼反光与远处的少量明暗变化在原卷内结束。两处余量都在直接候选之外。
KEEP={'原幅':[(1344,1356),(2456,2464)],'侧幅':[]}
def take(i,kind='原幅'):return film.use(i,kind) and not any(a<=i<b for a,b in KEEP[kind])
def version(i,kind='原幅'):return 'R4' if take(i,kind) else 取用.version(i,kind)
def table():
    result={}
    for kind in film.WORK:
        earlier=取用.spec()[kind]
        planned=set(film.plan(kind));second=set(old.plan(kind));third=set(render3.plan(kind))
        visible={i for a,b in read(QA/'直接可见.json')['总计'][kind] for i in range(a,b+1)}
        assert visible<=planned and all(take(i,kind)for i in visible)
        start=0 if kind=='原幅' else 4193
        assert all(start<=i<9960 for i in planned)
        assert all(i in planned for a,b in KEEP[kind] for i in range(a,b))
        spans=[];tally={}
        for key,part in groupby(range(start,9960),lambda i:version(i,kind)):
            frames=list(part)
            spans.append([frames[0],frames[-1]+1,key])
            tally[key]=len(frames)+tally.get(key,0)
        assert sum(tally.values())==9960-start
        assert tally['R4']==len(planned)-sum(b-a for a,b in KEEP[kind])
        result[kind]=dict(拍摄并集=len(planned|second|third),R4候选=len(visible),放映取用=sum(tally.get(k,0)for k in ('R4','R3S','W09R2')),
            各版取用=tally,区间右端不含=spans)
    return result
def confirm():
    data=read(REPORT)
    assert data['取用']==table() and data['程序']==sha(Path(__file__)) and data['前序验收']==sha(取用.PROOF)
    assert all(x['五级以上']==0 for x in data['交界'] if x['向内偏移']==0)
    return data['取用']
def compare(preview=False):
    if not preview:checked()
    plan=table();取用.checked()
    folder,_,rows,key=c.catalog('M1');assert key==BASE
    tests=[]
    for kind,v in plan.items():
        for a,b,tag in v['区间右端不含']:
            if tag!='R4':continue
            for i,step in ((a,1),(b-1,-1)):
                if i==9959:continue
                for shift in range(3):
                    n=i+shift*step
                    if preview and not film.where(kind,n).with_suffix('.json').is_file():continue
                    raw=source(n,folder,rows) if kind=='原幅' else sv.read(sv.R/w.NAME,n)
                    earlier=取用.version(n,kind)
                    ref=(render3 if earlier=='R3S' else old).restore(raw,n,kind)
                    final=film.restore(raw,n,kind)
                    v=cv2.absdiff(final,ref).max(axis=2)
                    rec=dict(幅=kind,帧=n,交界=i,向内偏移=shift,方向='入' if step>0 else '出',上版=earlier,五级以上=int((v>=5).sum()),峰值=int(v.max()),均差=round(float(v.mean()),7))
                    tests.append(rec)
                    print(kind,n,rec['方向'],earlier,rec['五级以上'],rec['峰值'],flush=True)
    if preview:return
    assert all(v['五级以上']==0 for v in tests if not v['向内偏移'])
    out=dict(取用=plan,程序=sha(Path(__file__)),前序验收=sha(取用.PROOF),交界=tests,
           说明='所有帧号从零开始。在每个转入或转出 R4 的交界，取连续三帧与上版同帧比较。沿用上版的交界由取用.py 检查。首尾帧在表中右端不含。')
    if not REPORT.exists():save(REPORT,out)
    assert read(REPORT)==out and confirm()==plan
if __name__=='__main__':compare('预查'in sys.argv[1:])

