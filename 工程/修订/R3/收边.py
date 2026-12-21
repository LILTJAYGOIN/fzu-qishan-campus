"""紫金楼南翼实墙和 63 号楼高低翼套叠的网格修正。以给定的 R2 包为基准。"""
import sys,zipfile,io,json,hashlib,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(ROOT/'制作'),str(HERE.parent/'W09R2'),str(HERE.parent/'W09R1')]
from 收口 import MODEL as PREV,REPORT as BASE_REPORT,read,save,sha,serial
from geo import Scene,base,np,mat
import modules as mo
from modules import Bay,vary
import campus
ORIGIN=base(490,358)
CIVIL=base(265,565,16.3)
MODEL=ROOT/'工程/qishan_R3.zip'
QA=ROOT/'核验/修订/R3'
REPORT=QA/'两处核对.json'
def local(a,f):
    x=a[...,0].astype(float)-f.x;y=a[...,1].astype(float)-f.y
    return np.stack((x*f.c+y*f.s,-x*f.s+y*f.c,a[...,2]),axis=-1)
def arr(z,name):
    return np.load(io.BytesIO(z.read(name+'.npy')),allow_pickle=False)
def scene(k,f):
    sc=Scene();g=sc.building(k,'复核',k,f)
    return sc,g
def readout(sc,g):
    v,m=g.mesh.asarray()
    units={k:np.asarray(a.inst,np.float32) for k,a in sc.mesh.items() if a.inst}
    return v,m,units
def endwall(east=False,repair=False):
    sc,g=scene('N01',ORIGIN)
    orang=Bay('granite','latte','steel',('smoked','glass','gshade','greenGlass','petrol','night'),3.63,.694,1.04,.79,.334,3,.175,.184,.042,.99,False,2,.008,True,False,1)
    t=g.at(-130.78,-38.69)
    w=45.784;d=9.352
    edge=t.at(w,0,90.) if east else t.at(0,d,-90.)
    b=vary(orang,body='terra',ratio=.579,ac=.079,edge=.83)
    for j in (1,2):
        mo.window_row(edge,d,4.08,4.08*j,vary(b,ratio=0.,ac=0.)if repair else b,2,seed=j)
    return readout(sc,g)
def hall(repair=False):
    sc,g=scene('C03',CIVIL)
    narrow=Bay('stone','latte','steel',('smoked','gshade','glass','aqua','blind','navy'),2.76,.491,.62,.54,.312,2,.0,0,.17,.85,False,2,.012)
    tall=vary(narrow,ratio=.71,pitch=5.42,ac=.018,head=1.54,sill=3.6,hood=.25,trim='beige',mull=4)
    x0,x1,y0,y1=-21.4,44.95,76.26,95.28
    body,cap,h='khaki','sandstone',15.68
    W=x1-x0;D=y1-y0
    s=mo.blockhouse(g,(x0+x1)/2,(y0+y1)/2,W,D,1,h,vary(tall,body=body,head=2.87,sill=h-5.79),label='大跨厂房',
         ends=vary(tall,body=body,ratio=.66,head=2.6,sill=h-6.56),cols={2:round(W/6.4)},plant=0,roof=cap,trim=.24,drains=False,
         blank=(1,) if repair else ())
    for j in range(2):
        tr=s if j==0 else s.at(0,0,180)
        mo.skin_roof(tr,-W*.5-.16,-D*.5-.22,W*.5+.17,.04,h+.39,h+1.26,cap,'silvergrey',round(W/.99),2)
    for sign in [-1,1]:
        if repair and sign==1:continue
        t=s.at(W*.502*sign,0,90*sign)
        t.box(-2.82,-.12,0,2.82,.28,6.5,'metal')
        for j in range(22):t.box(-2.71,-.22,j*.28+.04,2.71,-.1,j*.28+.102,'alloy')
        mo.ledge(t,-3.2,3.2,-.26,6.79,1.86,.18,'silvergrey')
        campus.holes(t,5.43,-.09,6.38,3,3,.77,.39)
    return readout(sc,g)
def high(repair=False):
    sc,g=scene('C03',CIVIL)
    narrow=Bay('stone','latte','steel',('smoked','gshade','glass','aqua','blind','navy'),2.76,.491,.62,.54,.312,2,.0,0,.17,.85,False,2,.012)
    face=vary(narrow,body='honey',ac=.024);ends=vary(narrow,edge=1.2)
    # 长跨和高段共用内墙。屋脊最高点 17.084 米，第五层西窗下口须避开金属脊盖。
    blanks={}
    if repair:
        for j,src in ((2,face),(3,ends)):
            upper=vary(src,sill=1.37,ac=0.)if j==3 else src
            blanks[j]=[vary(src,ratio=0.,ac=0.)]*4+[upper]
    mo.blockhouse(g,39.02,84.23,12.14,17.59,5,20.18,face,label='东侧高段',ends=ends,plant=0,fronts=blanks)
    return readout(sc,g)
def search(v,m,g):
    q,h,ac=g
    starts=np.flatnonzero((v==q[0]).all(axis=(1,2)))
    for i in starts:
        if np.array_equal(v[i:i+len(q)],q)and np.array_equal(m[i:i+len(q)],h):return int(i),int(i+len(q))
    raise ValueError((len(q),starts[:9]))

# 用世界坐标切分低翼。沿南段与北段各自入墙约半米，北侧保留 2.255 米余跨。
# 只对低跨墙、坡屋面和盖板生效，原先贯穿窗带的装卸门和雨棚在 hall(True) 中取消。
XJOIN,YJOIN=33.52,92.74
def clip(v,m):
    p=local(v,CIVIL)
    out=[];labels=[]
    def cut(poly,idx,bound,sign):
        ret=[]
        for a,b in zip(poly,poly[1:]+poly[:1]):
            first=sign*(a[idx]-bound);last=sign*(b[idx]-bound)
            if first>=0:ret.append(a)
            if first*last<0:ret.append(a+first/(first-last)*(b-a))
        return ret
    def emit(poly,t):
        if len(poly)<3:return
        seq=[CIVIL.p(*a) for a in poly]
        for item in ([seq]if len(seq)==4 else [[seq[0],seq[i-1],seq[i],seq[i]] for i in range(2,len(seq))]):
            if np.linalg.norm(np.cross(np.subtract(item[2],item[0]),np.subtract(item[3],item[1])))>1e-7:
                out.append(item);labels.append(t)
    for orig,poly,t in zip(v,p,m):
        if poly[:,0].max()<=XJOIN or poly[:,1].min()>=YJOIN:
            out.append(orig);labels.append(t);continue
        if poly[:,0].min()>=XJOIN and poly[:,1].max()<=YJOIN:continue
        pts=list(poly)
        emit(cut(pts,0,XJOIN,-1),t)
        emit(cut(cut(pts,0,XJOIN,1),1,YJOIN,1),t)
    new=np.asarray(out,v.dtype);tag=np.asarray(labels,m.dtype)
    q=local(new,CIVIL)
    assert np.logical_or(q[:,:,0].max(1)<=XJOIN+.0001,q[:,:,1].min(1)>=YJOIN-.0001).all()
    return new,tag
def revision():
    def compute(k,tag,make,span):
        old=make(False);new=make(True)
        v=arr(z,k+'_p');m=arr(z,k+'_m')
        start,end=search(v,m,old)
        assert (start,end)==span
        p,r=new[:2]
        if tag=='低跨':p,r=clip(p,r)
        sets.setdefault(k,[]).append((start,end,p,r))
        for key,units in old[2].items():
            for a in units:
                if any(np.array_equal(a,b)for b in new[2].get(key,())):continue
                idx=int(np.flatnonzero((arr(z,key+'_i')==a).all(1)).item())
                u=local(a,ORIGIN if k=='N01'else CIVIL)
                if k=='N01':assert (key,idx)in [('ExtAC2',93),('ExtAC1',146)]
                else:assert abs(u[0]-32.934)<.001 and 79.<u[1]<91.
                omitted.append(dict(区=tag,原型=key,序号=idx,位置=a[:3].round(4).tolist(),局部=u.round(4).tolist()))
        for key,units in new[2].items():
            for a in units:assert any(np.array_equal(a,b)for b in old[2].get(key,()))
        info[tag]=dict(栋=k,原面区间右开=[start,end],新面数=len(p))
        if k=='N01':
            kinds=np.asarray([row[4]for row in doc['materials']])
            info[tag]['旧玻璃面']=int((kinds[old[1]]==3).sum())
            assert not (kinds[r]==3).any()
            info[tag]['新玻璃面']=0
        elif tag=='低跨':
            info[tag]['脊盖最高']=round(float(p[:,:,2].max()),4)
            assert (p[:,:,2].max()<17.09)
        else:
            original=local(old[0],CIVIL);revised=local(p,CIVIL)
            sel=lambda v:(v[:,:,0].min(1)>44.51)&(v[:,:,1].min(1)>75.53)&(v[:,:,1].max(1)<92.95)
            assert np.array_equal(old[0][sel(original)],p[sel(revised)])
            keys=np.asarray([row[4]for row in doc['materials']])[r]
            west=(keys==3)&(revised[:,:,0].max(1)<33.5)&(revised[:,:,1].min(1)>75.77)&(revised[:,:,1].max(1)<92.8)
            assert west.any()
            low=float(p[west,:,2].min())
            assert low>17.4
            info[tag]['西顶窗玻璃最小标高']=round(low,4)
            info[tag]['东立面保留面']=int(sel(revised).sum())
    assert sha(PREV)==read(BASE_REPORT)['新网格']
    assert not REPORT.exists()and not MODEL.exists()
    edits={};sets={};info={};omitted=[]
    with zipfile.ZipFile(PREV)as z:
        doc=json.loads(z.read('scene.json'))
        refs={o['key']:o for o in doc['objects']}
        compute('N01','紫金西端',lambda b:endwall(False,b),(56041,56255))
        compute('N01','紫金东端',lambda b:endwall(True,b),(56600,56838))
        compute('C03','低跨',hall,(0,3424))
        compute('C03','高段',high,(9005,13497))
        assert len(omitted)==8
        for k in sets:
            oldv=arr(z,k+'_p');v=oldv.copy();m=arr(z,k+'_m')
            for l,h,p,r in sorted(sets[k],reverse=True):
                v=np.concatenate((v[:l],p,v[h:]))
                m=np.concatenate((m[:l],r,m[h:]))
            assert v.shape==(len(m),4,3)and np.isfinite(v).all()
            assert all(np.allclose(calc(v,(0,1)),calc(oldv,(0,1)),atol=.0001,rtol=0.) for calc in (np.min,np.max))
            edits[k+'_p.npy']=serial(v);edits[k+'_m.npy']=serial(m)
            refs[k]['count']=len(m)
            refs[k]['props']['check']+=' '+('南翼二、三层实墙不设侧窗及外机。'if k=='N01'else '高段东窗让出洞口，低跨坡屋面收进交界。')
        for k in sorted({a['原型']for a in omitted}):
            mask=[a['序号'] for a in omitted if a['原型']==k]
            assert not refs[k]['anim']and len(mask)==len(set(mask))
            units=arr(z,k+'_i')
            keep=units[~np.isin(np.arange(len(units)),mask)]
            refs[k]['instances']=len(keep)
            edits[k+'_i.npy']=serial(keep)
        doc['info']['sideWalls']=info
        edits['scene.json']=json.dumps(doc,ensure_ascii=False,indent=1).encode('utf8')
        with zipfile.ZipFile(MODEL,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=2,allowZip64=True)as new:
            for x in z.infolist():
                k=x.filename
                new.writestr(k,edits[k]if k in edits else z.read(k))
        with zipfile.ZipFile(MODEL)as zz:
            assert z.namelist()==zz.namelist()
            for k in z.namelist():
                assert zz.read(k)==(edits[k]if k in edits else z.read(k))
            fixed=len(z.namelist())-len(edits)
    rec=dict(基准=sha(PREV),新网格=sha(MODEL),修改项=sorted(edits),不变项=fixed,区间=info,取消设备=omitted,
        保留='W09、W10 与院落植栽及面砖材质沿用 W09R2。紫金楼正面红字、台阶、前厅与南面窗格不变。建筑外接框、投影登记、CF6 航线和全部原卷不变。')
    save(REPORT,rec)
    print(rec['新网格'],len(edits),fixed,info,flush=True)
if __name__=='__main__':revision()
