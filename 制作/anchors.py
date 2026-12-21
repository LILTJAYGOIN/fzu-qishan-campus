"""使已检查的散布在别处重建时保持位置。只保存原型的米制变换，网格、骨骼、表演随原型更新。
本轮改变的位置列在 regions。新区域在此追加范围后照常生成。点表不保存建筑或地形。
"""
from geo import *
FILE=DATA/'庭院落点_AV2.npz'
TREES=('camphor','mango','banyan','casia','yellow','broad','willow','forest','palm','avenue')
def regions():
    # 同一原点标识的局部米制矩形，顺序为左、下、右、上。只含在原红线内的改造段。
    from shore import changes
    from weststacks import patch
    return [patch(),
        changes(),
        (base(508,476),[(10.37,43.391,30.51,61.311),(23.11,5.433,30.76,11.663),(29.19,78.813,36.429,86.417)]),
        (base(435,790,16.08),[(-74.91,-15.92,-57.6,-4.23),(-62.17,-30.23,-44.8,-12.84),(-47.2,-47.63,-31.25,-26.33),(-36.2,-64.03,-17.12,-42.06),(-22.44,-69.91,-5.27,-57.07)]),
        (base(150,750,16.53),[(15.,-156.,35.,-141.),(-68.,46.01,-40.81,73.4),(16.6,71.25,26.63,78.39)]),
        (base(645,414),[(-33.6,94.,-18.9,120.41),(14.,-194.4,54.3,54.1)]),
    ]
def eligible(k,meta):
    return (k.startswith(('Student','Patch','Shed','Boug','Scrub')) or k in ('Bush','Garden','GrassB','Reeds')
            or meta.get('plant')in TREES)
def save(source,dst=FILE):
    # 每个基线只导出一次。另存新版时显式提供新路径，避免覆盖原有坐标。
    if dst.exists():raise FileExistsError(dst)
    data={}
    with zipfile.ZipFile(source) as z:
        for item in json.loads(z.read('scene.json'))['objects']:
            k=item['key']
            if not item['instances'] or not eligible(k,item['props']):continue
            assert not item.get('anim')
            pts=np.load(io.BytesIO(z.read(k+'_i.npy')))
            data[k]=pts[pts[:,2]<.194] if not k.startswith('Student')else pts
    np.savez_compressed(dst,**data)
    print(len(data),sum(map(len,data.values())),dst.stat().st_size)
def increment():
    """以后重排某一片院落时，在此返回该片世界米制多边形。只登记本期新增变化。
    默认 None，不占新用地。先按 baseplan 更新实际建模范围，勿把历史改区一并重算。
    """
    from baseplan import JAX
    # 东门照壁后 48 m 实景草坡。仅重排坡脚、两侧侧沟与等候者。
    return JAX.poly(rect(308.41,-19.15,345.91,19.15))
def zone():
    from baseplan import SITE
    from northstacks import padzone
    from fuwansquare import region
    change=union([f.poly(rect(*box)) for f,areas in regions() for box in areas]+[padzone(),region()]).intersection(SITE)
    patch=increment()
    if patch is not None:change=change.union(patch.intersection(SITE))
    sh.prepare(change)
    return change
def streetkeep(sc):
    """只刷新东门附近的随机街具，延续旧版其余道路的点位和旋向。"""
    from baseplan import JAX
    area=JAX.poly(rect(260.9,-39.66,366.42,40.38))
    with np.load(DATA/'沿路街具_AV10.npz')as db:
        for name in db.files:
            mesh=sc.mesh[name]
            a=db[name];b=np.asarray(mesh.inst,dtype=float).reshape(-1,8)
            fixed=a[~sh.contains_xy(area,a[:,0],a[:,1])]
            nearby=b[sh.contains_xy(area,b[:,0],b[:,1])]
            mesh.inst=list(map(tuple,fixed.tolist()))+list(map(tuple,nearby.tolist()))
def keep(sc,st):
    area=zone()
    kept=0;new=0
    with np.load(FILE)as table:
        for k in table.files:
            m=sc.mesh.get(k)
            if m is None:continue
            assert not m.anim and eligible(k,m.meta)
            a=table[k]
            b=np.asarray(m.inst,float).reshape(-1,8)
            fixed=a[~sh.contains_xy(area,a[:,0],a[:,1])]
            redo=sh.contains_xy(area,b[:,0],b[:,1])
            if not k.startswith('Student'):redo|=b[:,2]>=.194
            m.inst=list(map(tuple,fixed.tolist()))+list(map(tuple,b[redo].tolist()))
            kept+=len(fixed);new+=int(redo.sum())
    from botany import tie
    tie(sc)
    st.plants=[(x,y,z,w,k) for k,m in sc.mesh.items() if m.meta.get('plant')in TREES
               for x,y,z,angle,w,d,h,seed in m.inst]
    sc.info['scatter']={'source':FILE.name,'retained_before_settle':kept,'updated_or_elevated':new,
                        'live_trees':len(st.plants),'regions':sh.to_wkt(area,rounding_precision=3)}
def compare(path):
    from collections import Counter
    area=zone()
    result=[]
    with zipfile.ZipFile(path)as z,np.load(FILE)as table:
        keys=set(z.namelist())
        # 踏步冲突是单点修正，不让其周边整片随机重排。以档案中实际移栽或移出的位置作小范围复核。
        moves=json.loads(z.read('scene.json'))['info'].get('stepMoves',[])
        # 控制街道树形的局部替换。仍按每一棵源树的八项变换比较。源名表和原型实例逐行对应。
        original=defaultdict(list)
        info=json.loads(z.read('scene.json'))['info']
        for name,origins in (info.get('avenueTransfer',{})|info.get('wingTransfer',{})).items():
            entries=np.load(io.BytesIO(z.read(name+'_i.npy')))
            assert len(entries)==len(origins)
            for k,v in zip(origins,entries):original[k].append(v)
        tracked=defaultdict(list)
        for row in moves:
            tracked[row['k']].append(np.asarray(row['source'],np.float32).tobytes())
            if 'new'in row:tracked[row['k']].append(np.asarray(row['new'],np.float32).tobytes())
        def loadpts(pts,k):
            valid=~sh.contains_xy(area,pts[:,0],pts[:,1])
            if not k.startswith('Student'):valid&=pts[:,2]<.194
            return Counter(q.tobytes()for q in pts[valid]if q.tobytes()not in tracked[k])
        cast=info.get('continuousCast',{})
        data={m['key']:m['props']for m in json.loads(z.read('scene.json'))['objects']}
        def phase(k,owner,pts):
            # 只还原已在出场表登记的三位同学的动作相位，位置、朝向、比例七项仍须逐字节相同。
            if not cast or owner not in ('Student0','Student7','StudentRain1'):return pts
            from baseplan import JAX
            t=round(cast['delay_s']['卧龙桥北']*cast['fps'])/cast['fps']
            original={a[:7].tobytes():float(a[7])for a in table[k]}
            for a in pts:
                x,y=JAX.local(*a[:2])
                if owner=='StudentRain1'and hypot(x-4.681,y+13.937)>=.38:continue
                start=original.get(a[:7].tobytes())
                if start is None:continue
                duet=cast.get('talk',{}).get(owner)
                if duet:
                    assert data[owner]['stride']==duet['now']
                    restore=duet['to_sec']/duet['now']-duet['from_sec']/duet['previous']
                else:restore=t/data[owner]['stride']
                delta=(float(a[7])+restore-start+.5)%1.-.5
                if abs(delta)<2.e-6:a[7]=start
            return pts
        for k in table.files:
            file=k+'_i.npy'
            now=loadpts(phase(k,k,np.load(io.BytesIO(z.read(file)))),k) if file in keys else Counter()
            if k in original:now+=loadpts(np.asarray(original[k]),k)
            if k in ('Student0','Student1','Student7'):
                secondary=('StudentRain' if k=='Student1' else 'StudentStand')+k[-1]+'_i.npy'
                if secondary in keys:now+=loadpts(phase(k,secondary[:-6],np.load(io.BytesIO(z.read(secondary)))),k)
            orig=loadpts(table[k],k)
            result.append([k,int(sum(orig.values())),int(sum((orig-now).values())),int(sum((now-orig).values()))])
    print(np.sum([q[1:]for q in result],axis=0),[q for q in result if q[2] or q[3]][:16])
    return result
if __name__=='__main__':
    result=compare(OUTPUT/'qishan.zip')
    if len(sys.argv)>1:
        path=ROOT/'核验/全域'/sys.argv[1]
        path.mkdir(exist_ok=True,parents=True)
        with (path/'区域外落点.csv').open('w',encoding='utf-8-sig',newline='')as f:
            w=csv.writer(f);w.writerow(['原型','修改区外原落点','减少或调整','新增或调整'])
            w.writerows(result)

