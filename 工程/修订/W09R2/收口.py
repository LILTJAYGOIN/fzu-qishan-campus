"""嘉锡楼后翼盲评复核。以 R1 为底，保持实墙、窄窗、室外机。只动相邻三扇窗下部及原位草坪。"""
from pathlib import Path
import sys,math,collections
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'W09R1'))
from 实墙 import ROOT,FIX as PREV,axis,local,SHADE,sha,save,serial,zipfile,io,json,random,np,Scene
from geo import mat
MODEL=ROOT/'工程/qishan_W09R2.zip'
QA=ROOT/'核验/修订/W09R2'
REPORT=QA/'收口核对.json'
def read(path):return json.loads(path.read_bytes())
def raise_sill(v,m,doc):
    # W10 东段短廊，压顶 9.166 m。保留同一层三樘窗水平线和过梁。
    # 只抬窗下墙、窗台、下窗扇和把手。由 2.582 m 减为 2.167 m，逐面检查没有翻面。
    p=local(v)
    u=np.stack((p[:,:,1]-60.894,54.848-p[:,:,0],p[:,:,2]),axis=2)
    w=u[1411:1579]
    assert w[:,:,0].min()>-28.01 and w[:,:,0].max()<-27.416 and w[:,:,1].min()>-18.25 and w[:,:,1].max()<-7.368
    assert w[:,:,2].min()>8.024 and w[:,:,2].max()<12.04
    cap1=u[2162:2170];top=cap1[:,:,2].max()
    assert abs(top-9.166)<.001 and list(m[1469:1473])==list(map(mat,['cloud']*3+['metal']))
    assert doc['materials'][m[1506]][4]==3 and doc['materials'][m[1507]][4]==3
    assert abs(v[1469,:,2].min()-8.873)<.0001
    old=v.copy()
    mask=(w[:,:,2]>=8.85)&(w[:,:,2]<=9.966)
    v[1411:1579,:,2][mask]+=.415
    assert v[1472,:,2].min()>top+.1
    a,b=old[1411:1579],v[1411:1579]
    def normal(u):return np.cross(u[:,2]-u[:,0],u[:,3]-u[:,1])
    assert np.all(np.sum(normal(a)*normal(b),1)>0)
    assert np.array_equal(v[:1411],old[:1411])and np.array_equal(v[1579:],old[1579:])
    return dict(楼='W10 东段浅砖面三层朝南三樘窗',压顶最高米=round(float(top),3),原窗下口米=8.935,原滴边下缘米=8.858,
          新窗下口米=9.350,新滴边下缘米=9.273,新净距米=round(float(v[1472,:,2].min()-top),3),
          改变面=int(np.any(mask,axis=1).sum()),上口米=11.5175,压顶与玻璃最小前后间隔米=round(float(u[1506,:,0].min()-cap1[:,:,0].max()),3))
def garden(arr):
    # 原有铺地 Pk07 的开口。从平面点查到土标高 -0.132 米，走道 .016 米。
    # 减去压边石后的安全边界。每个顶点按原型、非均匀缩放和方位核查。
    randomizer=random.Random(507046)
    u=randomizer.uniform;pick=randomizer.choice;rad=math.radians;cos=math.cos;sin=math.sin
    sc=Scene()
    s=sc.new('Lawn','03 文源路与第一学科群','院间绿地',axis,kind='environment')
    paver=local(arr('Pk07_p'))
    assert abs(paver[6284,0,0]-69.79)<.006 and abs(paver[6279,0,1]-30.80)<.003
    soil=-.132
    left,right,bot,top=69.80,74.985,7.052,30.791
    def border(t,n):
        length=n/round(n/.922)
        for j in range(round(n/.922)):
            lev=u(.022,.032);col=pick(['curb','concrete','curb','curb'])
            a=length*j+.004;b=length*(j+1)-.004
            t.box(a,0,soil-.019,b,.093,lev-.011,'plinth')
            t.box(a,.0,lev-.011,b,.085,lev,col)
            t.quad((a,.085,lev),(b,.085,lev),(b,.093,lev-.011),(a,.093,lev-.011),col)
    border(s.at(left,top,-90),top-bot)
    border(s.at(right,bot,90),top-bot)
    border(s.at(left+.094,bot),right-left-.188)
    border(s.at(right-.094,top,180),right-left-.188)
    collection=collections.defaultdict(list);lookup={};clearances=[]
    def add(k,x,y,z,size,stretch=(.84,1.13)):
        if k not in lookup:lookup[k]=np.unique(arr(k+'_p').reshape(-1,3),axis=0).astype(float)
        theta=u(0,360);a=rad(theta);C=cos(a);S=sin(a)
        value=u(.067,177.941)
        scale=np.array([size*u(.891,1.093),size*u(.874,1.102),size*u(*stretch)])
        for _ in range(5):
            co=lookup[k]*scale
            pos=co[:,:2]@np.array([[C,S],[-S,C]])+[x,y]
            gap=min(pos[:,0].min()-left,right-pos[:,0].max(),pos[:,1].min()-bot,top-pos[:,1].max())
            if gap>.11:break
            scale*=.846
        else:return False
        v=[*axis.p(x,y,z),theta+axis.a,*scale,value]
        clearances.append([float(gap),float(co[:,2].max()+z),float(co[:,2].min()+z)])
        collection[k].append(v)
        return True
    centers=[(71.16,8.992,.63),(71.58,11.41,.846),(71.003,15.11,.774),(71.422,17.014,.52),(70.971,20.364,.729),
             (71.376,23.49,.662),(71.221,27.202,.75),(72.066,28.516,.682)]
    for i,(x,y,size) in enumerate(centers):
        name='WingLow'+('Bush' if i in (0,2,3,5,7) else 'Scrub'+str(i%2))
        assert add(name,x,y,-.148,size,(1.,1.219))
        # 自然的根际小圈，不把树穴延伸到硬地。低矮阔叶和零星花叶沿种植带生长。
        t=s.at(x,y,u(0,360))
        border0=[(cos(j*math.tau/13)*size*u(.56,.836),sin(j*math.tau/13)*size*u(.5,.847),-.116) for j in range(13)]
        for j,p in enumerate(border0):t.tri((0,0,-.105),border0[j-1],p,'mulch'if i%3 else'wetedge')
        for j in range(randomizer.randint(8,16)):
            a=u(0,math.tau);d=size*u(.69,1.51)
            xx=x+cos(a)*d;yy=y+sin(a)*d
            if xx<70.194 or yy<7.5 or yy>30.32:continue
            name=pick(['Mondo0','Mondo1','BankFern0','BankFern2','GrassB','Mondo4'])
            add('WingLow'+name,xx,yy,-.141,u(.484,.93))
    for y0,drift,n,idx in [(9.188,.321,8,0),(15.433,-.195,5,9),(22.336,-.283,7,4),(26.415,.383,13,8)]:
        for j in range(n):
            x=72.373+math.sin(j*.853)*.253+drift*j/7+u(-.172,.142)
            y=y0+.291*j+u(-.153,.152)
            add('ChemHedge'+str((idx+j%3)%12),x,y,-.14,u(.788,1.323))
    for j in range(135):
        x=u(70.121,74.681);y=u(7.426,30.452)
        if x>73.1 and 10.<y<27. and j%3:continue
        add('TuftEast'+str(j%8),x,y,-.132,u(.816,1.453))
        for i in range(randomizer.randint(0,3)):
            xx=x+u(-.116,.131);yy=y+u(-.113,.164)
            t=s.at(xx,yy,u(0.,360))
            length=u(.065,.17);width=u(.014,.041);z=u(-.123,-.116)
            color=pick(['fallen','fallen2','mulch','slip','wetbark'])
            for side in (-1,1):
                t.quad((0.,0.,z),(.48*length,side*width,z+.006),(length,side*width*.1,z+.003),(.55*length,0.,z-.003),color)
    co=np.array(clearances)
    v,m=s.mesh.asarray();raw=local(v)
    assert raw[:,:,0].min()>=left-.001 and raw[:,:,0].max()<=right+.001
    assert raw[:,:,1].min()>=bot-.001 and raw[:,:,1].max()<=top+.001
    log=dict(边界=[left,right,bot,top],地面=soil,追加数={k:len(q)for k,q in collection.items()},合计=len(co),离硬地最近米=round(float(co[:,0].min()),4),最高叶尖米=round(float(co[:,1].max()),4),收边落叶面=len(v))
    return v,m,collection,log
def make():
    assert sha(PREV)==read(SHADE)['网格']
    assert not REPORT.exists()
    with zipfile.ZipFile(PREV)as z:
        def arr(k):return np.load(io.BytesIO(z.read(k+'.npy')),allow_pickle=False)
        doc=json.loads(z.read('scene.json'));refs={o['key']:o for o in doc['objects']}
        comp={}
        v=arr('W10_p');m=arr('W10_m')
        sills=raise_sill(v,m,doc)
        comp['W10_p.npy']=serial(v)
        refs['W10']['props']['check']+=' 三层南侧窗台按连廊压顶高度推定。'
        v,m,q,bed=garden(arr)
        for k,r in q.items():
            a=arr(k+'_i')
            assert not refs[k]['anim']
            b=np.concatenate((a,np.array(r,'f')))
            comp[k+'_i.npy']=serial(b)
            refs[k]['instances']=len(b)
        for name,extra in [('Pk07_p',v),('Pk07_m',m)]:
            a=arr(name)
            b=np.concatenate([a,extra])
            comp[name+'.npy']=serial(b)
            if name.endswith('_p'):
                rec=refs['Pk07'];rec['count']=len(b)
                assert np.max(np.abs(np.asarray(rec['low'])-b.min((0,1))))<.0005
                high=b.max((0,1));low=b.min((0,1))
                assert np.max(np.abs(np.asarray(rec['high'])[:2]-high[:2]))<.0005 and .016<high[2]<.033
                rec['high']=high.tolist();rec['dims']=(high-low).tolist()
        print(sills,bed,flush=True)
        doc['info']['rearCourt']={'收口':sills,'植栽':bed}
        comp['scene.json']=json.dumps(doc,ensure_ascii=False,indent=1).encode('utf8')
        if not MODEL.exists():
            import copy
            with zipfile.ZipFile(MODEL,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=2,allowZip64=True)as dest:
                for e in z.infolist():dest.writestr(copy.copy(e),comp[e.filename] if e.filename in comp else z.read(e))
        with zipfile.ZipFile(MODEL)as rebuilt:
            assert rebuilt.namelist()==z.namelist()
            same=0
            for name in z.namelist():
                if name in comp:assert rebuilt.read(name)==comp[name]
                else:assert rebuilt.read(name)==z.read(name);same+=1
    assert not any(p.startswith(('W09','ExtAC'))for p in comp)
    save(REPORT,dict(基准=sha(PREV),新网格=sha(MODEL),窗台=sills,院内=bed,相同条目=same,变动=sorted(comp)))
if __name__=='__main__':make()
