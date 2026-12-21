"""针对已建踏步、石平台检查树干与地被落点。先检查当前场景再提取允许的原型变化。
位于水下的水生草本独立校核，不把上部投影重叠当作穿插。所有移动都留存米制变换。
"""
from geo import *
from anchors import TREES
from baseplan import SITE
def growth(k,meta):
    return meta.get('plant')in TREES or k.startswith(('Patch','Scrub','Boug','Bush','Garden','Mondo','Sedge','GrassB','Chip','Shed','WingLow'))
def steps(v,m):
    q=v[m==colors['step']]
    if not len(q):return q
    return q[(np.ptp(q[:,:,2],axis=1)<.003)&(q[:,0,2]>.047)&(q[:,0,2]<5.42)]
def entrylane():
    from baseplan import JAX
    return JAX.poly(union([rect(281.201,18.73,351.98,27.603),rect(292.3,-27.603,351.98,-18.73)]))
def examine(placed,stairs):
    px=np.asarray([v[:3] for k,j,v in placed])
    idx=sh.STRtree(sh.points(px[:,:2]))
    problems={};under={};count=0
    from midcourt import exclusion
    from baseplan import JAX
    for key,area in exclusion()+[('J03车行',entrylane()),('E01北侧石栏',JAX.poly(rect(-21.,-20.89,14.387,20.15)))]:
        for i in idx.query(area,predicate='intersects'):
            k,j,v=placed[i]
            if v[2]>.326 or k.startswith('T04Tree') or v[2]<-.32:continue
            problems[k,j]=dict(on=key+'通道',ceiling_m=.067,source=list(map(float,v)))
    for key,q in stairs:
        if not len(q):continue
        count+=len(q)
        rows,objects=idx.query(sh.polygons(q[:,:,:2]),predicate='intersects')
        for r,i in zip(rows,objects):
            k,j,v=placed[i]
            if k.startswith(('Shed','Chip','GrassB')):continue
            level=float(q[r,0,2])
            if level-v[2]<.083 or v[2]>.31 or not sh.contains_xy(SITE,*v[:2]):continue
            target=under if k.startswith('Sedge')and v[2]<-.38 else problems
            target[k,j]=dict(on=key,ceiling_m=round(level,4),source=list(map(float,v)))
    return problems,under,count
def scene_rows(sc):
    for k,m in sc.mesh.items():
        if m.meta.get('template')or m.inst:continue
        data=m.asarray()
        if len(data)==2:yield k,*data
def adjust(sc,st):
    from botany import tie
    from anchors import streetkeep
    streetkeep(sc)
    # 行道树与固定小灌木共用索引。脚下地坪按实际导出的水平面。
    placed=[(k,j,v) for k,m in sc.mesh.items() if growth(k,m.meta) for j,v in enumerate(m.inst)]
    stairs=[(k,steps(v,c))for k,v,c in scene_rows(sc)]
    hits,wet,total=examine(placed,stairs)
    from overhang import avoid
    decks=avoid(sc,placed,hits)
    occupied=[(v[0],v[1]) for k,j,v in placed if (k,j) not in hits and sc.mesh[k].meta.get('plant') in TREES]
    for k,m in sc.mesh.items():
        if k.startswith(('Lantern','Litterbin','Bench','Bollard','FanPalm','Walklight','Student','Bike','Car')):
            occupied.extend([v[:2]for v in m.inst])
    forbidden=union([st.road,st.built,st.lakes,st.apron,st.track,st.parking.buffer(.46),*st.custom,*getattr(st,'citypave',[])])
    from midcourt import exclusion
    forbidden=forbidden.union(union([p for _,p in exclusion()])).union(entrylane())
    permitted=SITE.difference(forbidden.buffer(.81,quad_segs=3))
    sh.prepare(permitted)
    # 防止选择未在旧道路列表中的石坪、走廊、专门建模的小路或台阶。
    names=['step','paver','pavement','stoneGrey','tile','slate','plaza','granite','plinth']
    mats=[colors[k]for k in names if k in colors]
    pieces=[]
    for k,v,c in scene_rows(sc):
        q=v[np.isin(c,mats)]
        if not len(q):continue
        q=q[(np.ptp(q[:,:,2],axis=1)<.007)&(q[:,0,2]>.007)&(q[:,0,2]<8.1)]
        if len(q):pieces.extend(sh.polygons(q[:,:,:2]))
    hard=sh.STRtree(pieces)
    from scipy.spatial import cKDTree
    dest=[]
    for (k,j),hit in hits.items():
        if sc.mesh[k].meta.get('plant')not in TREES:continue
        v=hit['source'];x,y=v[:2]
        angle=np.arange(8928)*2.39996323
        rad=np.sqrt(np.arange(8928)*.153+.37)
        points=np.column_stack([x+rad*np.cos(angle),y+rad*np.sin(angle)])
        points=points[sh.contains_xy(permitted,*points.T)]
        if len(points):
            separation=cKDTree(occupied).query(points)[0]
            mask=separation>2.538
            points=points[mask];separation=separation[mask]
        if len(points):
            near=hard.query(sh.points(points),predicate='dwithin',distance=.862)[0]
            keep=np.ones(len(points),bool);keep[near]=False
            if hit.get('under_deck'):
                # 位置需给偏冠和低枝留出空间。兼顾隔壁建筑的架空连廊和室外雨蓬。
                margin=min(4.18,max(2.93,3.664*max(v[4],v[5])))
                near=decks.query(sh.points(points),predicate='dwithin',distance=margin)[0]
                keep[near]=False
            points=points[keep];separation=separation[keep]
        if not len(points):
            # 半径约 37 m 仍无安全绿地时保留源实例信息，不为了凑株数侵入广场、车道或水面。
            hit['hold']='周围未找到可保留通道净距的绿地，保留源位与原型供复核'
            continue
        distance=np.linalg.norm(points-[x,y],axis=1)
        i=np.argmin(distance-.349*np.minimum(separation,5.841))
        a,b=points[i]
        dest.append((float(a),float(b)))
        occupied.append([a,b])
        # 原路缘树池移至东门绿地后，树根重新落到草地原土层。
        root=-.13 if hit['on']=='J03车行通道'and .065<v[2]<.081 else v[2]
        hit.update(new=[float(a),float(b),root,*v[3:]],move_m=round(float(distance[i]),3),separation_m=round(float(separation[i]),3))
    changes=[]
    for (k,j),hit in sorted(hits.items(),reverse=True):
        m=sc.mesh[k]
        if 'new'in hit:m.inst[j]=tuple(hit['new'])
        else:m.inst.pop(j)
        changes.append(dict(k=k,**hit))
    tie(sc)
    st.plants=[(x,y,z,w,k)for k,m in sc.mesh.items()if m.meta.get('plant')in TREES for x,y,z,a,w,d,h,s in m.inst]
    sc.info['stepMoves']=changes
    sc.note('踏步调整',total,'面，移栽',len(dest),'株，调整地被',len(changes)-len(dest),'水下另验',len(wet))
def review(tag=None,root=OUTPUT):
    with zipfile.ZipFile(root/'qishan.zip')as z:
        def ar(k,n):return np.load(io.BytesIO(z.read(k+'_'+n+'.npy')))
        meta=json.loads(z.read('scene.json'));objects=meta['objects']
        plants=[];stairs=[]
        for m in objects:
            k=m['key']
            if m['instances']:
                if growth(k,m['props']):
                    for j,v in enumerate(ar(k,'i')):plants.append((k,j,v))
            elif not m['props'].get('template'):
                c=ar(k,'m')
                if np.any(c==colors['step']):stairs.append((k,steps(ar(k,'p'),c)))
        hits,below,n=examine(plants,stairs)
        actual=[]
        for (k,j),row in below.items():
            v=row['source']
            ceiling=v[2]+v[6]*float(np.max(ar(k,'p')[:,:,2]))
            actual.append(dict(key=k,xy=v[:2],plant_top_m=round(ceiling,4),step_m=row['ceiling_m']))
            assert ceiling<row['ceiling_m']-.057
        changes=meta['info'].get('stepMoves',[])
        for q in changes:
            pts=ar(q['k'],'i')
            assert not np.any(np.all(pts==np.float32(q['source']),axis=1))
            if 'new'in q:assert np.sum(np.all(pts==np.float32(q['new']),axis=1))==1
    report=dict(检查范围='红线范围内的地面乔木与固定绿化落点，检验 step 水平面，Z=0.047 至 5.42 m。架空层投影另见 overhang。非全形体碰撞检测。',
        踏步和台面数=n,检查落点含外围=len(plants),陆生根点冲突=list(hits.values()),低于平台的水生草本=actual,校正=changes)
    print('踏步',n,'残余',len(hits),'水下',len(actual),'修正',len(changes))
    if tag:
        out=ROOT/'核验/全域'/tag
        out.mkdir(parents=True,exist_ok=True)
        (out/'踏步与根点.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    if hits:raise RuntimeError(list(hits)[:5])
    return report
if __name__=='__main__':review(sys.argv[1]if len(sys.argv)>1 else None)

