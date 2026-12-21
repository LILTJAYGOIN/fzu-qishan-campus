"""AV11 的嘉锡楼后翼东墙，局部建筑修订 R1。原摄影的生成输入只读。
只改变后翼东面 5 层的中段和实墙两边的窄窗。南、北、屋顶、两边外跨及其他楼仍按原始顺序生成。
"""
from pathlib import Path
import sys,hashlib,io,json,zipfile,random
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT/'制作'))
import modules as parts
from geo import base,Scene,np,stable
from modules import Bay,vary
from jiaxi import east_hall
SOURCE=ROOT/'工程/qishan.zip'
FIX=ROOT/'工程/qishan_W09R1.zip'
SHA='9e5da64bf1e23e23d6685dee00d080d2aee14298a1405b90d94e01806bf0245a'
QA=ROOT/'核验/修订/W09R1'
SHADE=QA/'构件核对.json'
axis=base(150,750,16.53)
AX=62.727+9.8*.5
AY=17.332-24.913*.5
L,R=11.122-AY,23.912-AY
def sha(f):
    with f.open('rb')as fh:return hashlib.file_digest(fh,'sha256').hexdigest()
def local(p):
    u=p[...,0].astype('d')-axis.x;v=p[...,1].astype('d')-axis.y
    return np.stack((axis.c*u+axis.s*v,-axis.s*u+axis.c*v,p[...,2]),-1)
def project_wing(s,w,h,z,bay,n=0,skip=(),use=None,seed=0):
    """W09 东面单层。实墙 12.79 m 直接由原有整块面砖墙承担，墙后不再造窗。"""
    assert abs(w-24.913)<1e-6 and abs(h-20.633/5)<1e-6 and not skip and not use
    assert not n and not bay.floorband and not bay.screen and not bay.style and bay.body=='jxstone'
    seed=stable((s.mesh.key,round(s.x,1),round(s.y,1),round(z,2),seed))
    rnd=random.Random(seed)
    d=bay.depth;m=bay.body;bot=z+bay.sill;top=z+h-bay.head
    n=round((w-2*bay.edge)/bay.pitch);assert n==7
    pitch=(w-2*bay.edge)/n
    # 既保留端部原有大窗，也把两个被遮去半边的洞口压到墙外，做成各两扇的完整窄窗。
    gaps=[(0.,L),(R,w)]
    for left,right in gaps:
        s.box(left,0,z,right,d+.14,bot,m,(0,1,3,4))
        s.box(left,0,top,right,d+.14,z+h,m,(0,1,3,5))
        if bay.hood:
            parts.ledge(s,left-.018 if left==0 else left,right+.018 if right==w else right,0,top+.093,bay.hood,.133,bay.trim)
    prev=0.
    for i in range(n):
        x=bay.edge+pitch*(i+.5)
        x1=x-.5*pitch*bay.ratio;x2=x+.5*pitch*bay.ratio
        # 与 modules.window_row 同一套随机序列。取值后再抑制封闭跨，避免外跨的窗色和空调跟着改变。
        tint=bay.glass[rnd.randrange(len(bay.glass))]
        if rnd.random()<bay.lamp:tint='warmglass'if rnd.randrange(5)else'lit'
        cond=None
        if bay.ac and rnd.random()<bay.ac:
            cond=(x2-.527+(rnd.random()-.5)*.12,bot-.797+.077*rnd.random())
        if i in (2,3,4):continue
        if i==1:x2=L-.18
        if i==5:x1=R+.18;prev=R
        assert x2-x1>.92
        s.box(prev,0,bot,x1,d+.16,top,m,(0,1,3))
        if i in (1,5):
            # 稳定的窄侧窗采用闭合双扇。避免残留原来跨在分界上的上悬扇。
            fixed=vary(bay,mull=2)
            for step in range(50):
                key=seed+401*i+step
                draw=random.Random(key);draw.random();draw.choice([0,1])
                if draw.random()>=.139 and draw.random()>=.106:break
            parts.aperture(s,x1,x2,bot,top,fixed,tint,key)
        else:
            parts.aperture(s,x1,x2,bot,top,bay,tint,seed+401*i)
        prev=x2
        if i==1:s.box(prev,0,bot,L,d+.16,top,m,(0,1,3))
        if cond:
            cx,cz=cond
            if i==1:
                # 保留南侧有效窗下未圈的机型和管线，移到新窗台下。与中段墙角留有净距。
                assert abs(cz-12.53352)<.01
                s.instance('ExtAC1',(x1+x2)*.5-.033,-.016,cz,0,(1.06,.98,1.02),56)
            else:parts.condenser(s,cx,cz,bay.quality>1)
    s.box(prev,0,bot,w,d+.16,top,m,(0,1,3))
def fixed_hall(sc,zone,f,sand):
    """在生成新的全校分区时，可在 west.west 中以本函数替换一次 jiaxi.east_hall 调用。"""
    raw=parts.window_row
    used=[]
    def row(s,w,h,z,*a,**kw):
        if s.mesh.key=='W09'and np.allclose(axis.local(s.x,s.y),(AX,AY),atol=1e-6,rtol=0.):
            assert abs(s.a-106.53)<.001
            used.append(z)
            return project_wing(s,w,h,z,*a,**kw)
        return raw(s,w,h,z,*a,**kw)
    try:
        parts.window_row=row
        g=east_hall(sc,zone,f,sand)
        assert np.allclose(used,np.arange(5)*20.633/5)
        return g
    finally:parts.window_row=raw
def generate(corrected):
    sc=Scene()
    sand=Bay('latte','ivory','silver',('aqua','glass','smoked','greenGlass','gshade','blind'),3.36,.815,.91,.52,.36,3,.18,.19,.21,.84,True,2,.008,True)
    g=(fixed_hall if corrected else east_hall)(sc,'03 文源路与第一学科群',axis,sand)
    p,m=g.mesh.asarray()
    inst={k:np.asarray(x.inst,'f')for k,x in sc.mesh.items()if x.inst}
    return p,m,inst
def serial(x):
    buf=io.BytesIO();np.save(buf,x,allow_pickle=False)
    return buf.getvalue()
def save(f,v):
    with f.open('x',encoding='utf8')as fp:json.dump(v,fp,ensure_ascii=False,indent=1)
def make():
    assert not FIX.exists()and not SHADE.exists()and sha(SOURCE)==SHA
    v,m,old=generate(False)
    u,k,new=generate(True)
    assert old.keys()==new.keys()
    comp={};removed=[];moved=[];counts={}
    with zipfile.ZipFile(SOURCE)as z:
        def get(name):return np.load(io.BytesIO(z.read(name+'.npy')),allow_pickle=False)
        assert np.array_equal(v,get('W09_p')) and np.array_equal(m,get('W09_m'))
        assert len(v)==25600 and len(u)<len(v)
        base_doc=json.loads(z.read('scene.json'))
        refs={x['key']:x for x in base_doc['objects']}
        details=refs['W09']
        for pts,key in ((u.min((0,1)),'low'),(u.max((0,1)),'high')):
            assert np.allclose(pts,details[key],atol=.0001,rtol=0)
        details['count']=len(u)
        details['props']['check']+=' 后翼东面按原实墙范围收口。两侧窄窗宽度和设备位置推定。'
        comp['W09_p.npy']=serial(u);comp['W09_m.npy']=serial(k)
        for key,prev in old.items():
            arr=get(key+'_i')
            current=new[key]
            idx=[np.flatnonzero((arr==a).all(1)).item()for a in prev]
            assert np.all(np.diff(idx)==1)
            if np.array_equal(prev,current):continue
            assert key.startswith('ExtAC')and not refs[key]['anim']
            unused=[j for j,p in enumerate(prev)if not (p==current).all(1).any()]
            created=[q for q in current if not (q==prev).all(1).any()]
            for j in unused:
                p=prev[j];x,y,h=local(p)
                assert abs(x-(AX+.016))<.001 and 11.122<=y<=23.912
                item=dict(原型=key,原序号=idx[j],原位置=p[:3].tolist(),局部位置=[round(float(n),4)for n in (x,y,h)])
                if key=='ExtAC1':
                    assert idx[j]==79 and len(created)==1
                    item['新位置']=created[0][:3].tolist()
                    item['新局部位置']=local(created.pop()).round(4).tolist()
                    moved.append(item)
                else:removed.append(item)
            assert not created
            arr2=np.vstack([arr[:idx[0]],current,arr[idx[-1]+1:]])
            counts[key]=[len(arr),len(arr2)]
            refs[key]['instances']=len(arr2)
            comp[key+'_i.npy']=serial(arr2)
        assert len(moved)==1 and len(removed)==5
        assert sorted((r['原型'],r['原序号'])for r in removed)==[('ExtAC0',118),('ExtAC4',48),('ExtAC4',49),('ExtAC5',46),('ExtAC5',47)]
        # 所有外机带支架与管线均在墙界之外，按原型真实顶点检查。只查目标方向和本栋区间。
        ledger=[]
        for j in range(6):
            key='ExtAC'+str(j)
            group=key+'_i.npy'
            inst=np.load(io.BytesIO(comp[group]),allow_pickle=False)if group in comp else get(key+'_i')
            points=get(key+'_p')
            for no,a in enumerate(inst):
                x,y,h=local(a)
                if abs(x-AX-.016)>.1 or not 4.85<y<29.83:continue
                assert abs(a[3]-106.53)<.001
                lo=float(y+points[:,:,0].min()*a[4]);hi=float(y+points[:,:,0].max()*a[4])
                assert hi<11.122 or lo>23.912,(key,no,lo,hi)
                ledger.append([key,no,round(lo,4),round(hi,4)])
        assert len(ledger)==7
        # 旧立面中外凸到实墙前的窗扇、框和窗台，新的实墙范围不再有任何来自窗排的面。
        def count(p,ma):
            a=local(p)
            sel=(a[:,:,0].max(1)>67.659)&(a[:,:,0].min(1)<68.45)&(a[:,:,1].max(1)>11.123)&(a[:,:,1].min(1)<23.911)&(a[:,:,2].min(1)<20.54)&(a[:,:,2].max(1)>.46)
            return int(sel.sum()),[int(i)for i in np.flatnonzero(sel)if base_doc['materials'][ma[i]][4]==3]
        before=count(v,m);after=count(u,k)
        print('突出面',before[0],len(before[1]),after[0],len(after[1]),'W09',len(v),len(u),'外机',counts,flush=True)
        assert after[0]==0 and not after[1]
        comp['scene.json']=json.dumps(base_doc,ensure_ascii=False,indent=1,default=float).encode()
        with zipfile.ZipFile(FIX,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=2,allowZip64=True)as target:
            for entry in z.infolist():
                name=entry.filename
                target.writestr(name,comp[name] if name in comp else z.read(name))
        with zipfile.ZipFile(FIX)as rebuilt:
            assert rebuilt.namelist()==z.namelist()
            same=0
            for name in z.namelist():
                x=rebuilt.read(name)
                if name in comp:assert x==comp[name]
                else:assert x==z.read(name);same+=1
    report=dict(版本='AV11 / W09R1',基准=SHA,网格=sha(FIX),相同条目=same,变更=sorted(comp),旧面数=len(v),新面数=len(u),
        施工='只修嘉锡楼东面后翼，W 局部坐标 Y 11.122 至 23.912 m，五层各保留两侧一宽一窄两个窗洞。原实墙上不生成任何窗或机位。',
        原外凸面=before[0],原外凸玻璃=before[1],现外凸面=after[0],取消外机=removed,重归邻窗=moved,外机原型计数=counts,保留设备边缘=ledger)
    save(SHADE,report);print('逐项复核',same,report['网格'],flush=True)
if __name__=='__main__':make()
