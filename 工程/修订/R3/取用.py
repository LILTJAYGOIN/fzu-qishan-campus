"""选择 F2 每格使用的摄影来源。只读取已有底片，不更改网格、相机或摄影表。"""
from 窗序 import old,render3,QA,read,save,sha,Path,VIEW,c,BASE,check,source,sv,w,cv2
from itertools import groupby
import sys
HOLD={'原幅':[(1344,1356)],'侧幅':[]}
PROOF=QA/'取用检查.json'
def use(i,kind='原幅'):
    return render3.use(i,kind) and not any(a<=i<b for a,b in HOLD[kind])
def version(i,kind='原幅'):
    return 'R3S' if use(i,kind) else 'W09R2' if old.use(i,kind) else 'M1' if kind=='原幅' else 'W1'
def spec():
    result={}
    for kind in HOLD:
        seen={i for a,b in read(VIEW)['总计'][kind] for i in range(a,b+1)}
        retained={i for a,b in HOLD[kind] for i in range(a,b)}
        assert all(use(i,kind) for i in seen)
        assert all(render3.use(i,kind) and not old.use(i,kind) for i in retained)
        base=set(old.plan(kind));current=set(render3.plan(kind))
        assert all(use(i,kind) for i in current&base)
        assert all((use(i,kind) or old.use(i,kind)) for i in (current|base)-retained)
        start=0 if kind=='原幅' else 4193
        assert all(start<=i<9960 for i in current|base)
        rows=[]
        for name,piece in groupby(range(start,9960),lambda i:version(i,kind)):
            frames=list(piece)
            rows.append([frames[0],frames[-1]+1,name])
        assert sum(b-a for a,b,_ in rows)==9960-start
        n3=sum(b-a for a,b,k in rows if k=='R3S')
        n2=sum(b-a for a,b,k in rows if k=='W09R2')
        assert n3==len(current)-len(retained) and n2==len(base-current)
        result[kind]=dict(拍摄并集=len(current|base),直接候选=len(seen),沿用原片的余量=len(retained),
                 取R3S=n3,取W09R2=n2,放映取用=n2+n3,区间右端不含=rows)
    return result
def checked():
    data=read(PROOF)
    assert data['取用']==spec() and data['程序']==sha(Path(__file__)) and data['摄影交接']==sha(QA/'交接点.json')
    assert all(v['五级以上']==0 for v in data['端点'])
    return data['取用']
def test(preview=False):
    table=spec()
    if not preview:check()
    folder,_,rows,key=c.catalog('M1')
    assert key==BASE
    records=[]
    for kind,item in table.items():
        spans=item['区间右端不含']
        for j,(a,b,k) in enumerate(spans):
            if k not in ('W09R2','R3S'):continue
            # 用交界处同一时刻的两份摄影比，避免把无人机位移算成错误。
            # 两端的取景若没有重叠，分别与 M1 或 W1 对照。片尾没有切回原卷的交界。
            for i,side,other in ((a,'入',j-1),(b-1,'出',j+1)):
                if not 0<=other<len(spans):continue
                left=old if k=='W09R2' else render3
                if preview and not left.where(kind,i).with_suffix('.json').is_file():continue
                raw=source(i,folder,rows) if kind=='原幅' else sv.read(sv.R/w.NAME,i)
                right=spans[other][2]
                ref=raw
                if right=='W09R2' and old.use(i,kind):ref=old.restore(raw,i,kind)
                elif right=='R3S' and render3.use(i,kind):ref=render3.restore(raw,i,kind)
                else:right='M1' if kind=='原幅' else 'W1'
                im=left.restore(raw,i,kind)
                dif=cv2.absdiff(ref,im).max(axis=2)
                rec=dict(幅=kind,帧=i,方向=side,采用=k,对照=right,五级以上=int((dif>=5).sum()),峰值=int(dif.max()),均差=round(float(dif.mean()),7))
                records.append(rec)
                print(kind,i,side,k,right,rec['五级以上'],rec['峰值'],flush=True)
    if preview:return
    assert all(x['五级以上']==0 for x in records)
    bridge=[read(render3.where('原幅',i).with_suffix('.json')) for i in range(1353,1363)]
    assert all(x['五级以上']==0 for x in bridge)
    data=dict(取用=table,端点=records,转角过渡=[[v['帧'],v['五级以上'],v['峰值']] for v in bridge],
           程序=sha(Path(__file__)),摄影交接=sha(QA/'交接点.json'),规则='零起帧号，区间右端不含。底片逐帧取其一。比较的是同一时刻的放映来源和相邻版次，重叠不足时对原片。')
    if not PROOF.exists():save(PROOF,data)
    assert data==read(PROOF) and table==checked()
if __name__=='__main__':test('预查' in sys.argv[1:])
