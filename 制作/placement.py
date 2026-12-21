"""查固定的人、车与楼梯、路障、植被和基础设施。使用车身保守包络。
通过时只说明未检出该类交叉。平面落点另验地面高度。
"""
from geo import *
import collections
def candidates(k):
    return k.startswith(('Car','Bike','Student'))
def collider(k):
    return k in ('Lantern','Walklight','Bollard','Litterbin','Bench','Crossing','Palm') or k.startswith(('FanPalm','PalmWing','GroveWing','CrownWing','T04Tree','banyan','mango','casia','Avenue','broad','yellow','willow','camphor')) and not k.endswith('_end')
def box2d(k,f):
    x,y,z,a,sx,sy,sz,_=f
    w,d,h={'Car':(2.255,.889,1.42),'Bik':(.82,.252,1.11),'Stu':(.318,.312,1.79)}[k[:3]]
    return Frame(x,y,a).poly(rect(-w*sx,-d*sy,w*sx,d*sy)),z+.155,z+h*sz
def obstacle(k,f):
    x,y,z,a,sx,sy,sz,_=f
    w,d,h={'Lantern':(.177,.177,6.),'Walklight':(.124,.124,4.),'Bollard':(.168,.168,.75),'Litterbin':(.54,.213,1.034),'Bench':(.9,.33,.94),'Crossing':(.095,.095,3.626)}.get(k,(.222,.222,3.4))
    return Frame(x,y,a).poly(rect(-w*sx,-d*sy,w*sx,d*sy)),z,z+h*sz
def test(items,models,do_print=True):
    active=[];labels=[]
    for k,inst in items:
        if not candidates(k):continue
        for i,f in enumerate(inst):
            active.append(box2d(k,f));labels.append((k,i))
    plots=sh.STRtree([a[0] for a in active])
    visits=collections.defaultdict(list)
    location={}
    def sample(k,poly,low,high,omit=None):
        idx=plots.query(poly,'intersects')
        for j in idx:
            if j==omit:continue
            a,b,c=active[j]
            if low<c and high>b:
                if k not in visits[labels[j]]:visits[labels[j]].append(k)
                location[labels[j]]=np.round(a.centroid.coords[0],3).tolist()
    for k,ins in items:
        if collider(k):
            for i,f in enumerate(ins):sample(k,*obstacle(k,f))
    for i,(a,b,c) in enumerate(active):sample(labels[i][0],a,b,c,i)
    for k,p in models:
        if k.startswith(('Mt','Out','S01','Lakes','Land')):continue
        lo=p.min(axis=1);hi=p.max(axis=1)
        ids=np.flatnonzero((hi[:,2]>.175)&(lo[:,2]<2.16)&(hi[:,0]>-650.)&(lo[:,0]<650.))
        if not len(ids):continue
        # 批量筛掉所有远离落点的三角面
        testA=sh.box(lo[ids,0],lo[ids,1],hi[ids,0],hi[ids,1])
        hit=plots.query(testA)
        if not hit.shape[1]:continue
        for i in ids[np.unique(hit[0])]:
            poly=sh.MultiPoint(p[i,:,:2]).convex_hull
            sample(k,poly,lo[i,2],hi[i,2])
    if do_print:
        print('冲突候选',len(visits),'/',len(active),collections.Counter((l[0][:3],x) for l in visits for x in visits[l]).most_common(25))
        for l in list(visits)[:9]:print(l,location[l],visits[l])
    return {k:{'id':l,'index':int(i),'xy':location[l,i],'against':against} for (l,i),against in visits.items()for k in [l+'#'+str(i)]}
def read_scene():
    with zipfile.ZipFile(OUTPUT/'qishan.zip') as z:
        meta=json.loads(z.read('scene.json'))
        def get(k):return np.load(io.BytesIO(z.read(k+'.npy')),allow_pickle=False)
        parts=meta['objects']
        ins=[(r['key'],get(r['key']+'_i'))for r in parts if r['instances'] and (candidates(r['key'])or collider(r['key']))]
        static=((r['key'],get(r['key']+'_p'))for r in parts if not r['props'].get('template'))
        data=test(ins,static)
        (CACHE/'相交复查.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':read_scene()


def static(sc):
    for k,m in sc.mesh.items():
        if m.meta.get('template')or k.startswith(('Mt','Out','Land','S01','Lakes')):continue
        m.bake()
        for a,c in m.arr:yield k,a
def barrier(sc):
    # 检查整格车位，包括台阶、廊柱和单独定制的树池。忽略高处能正常通行的雨棚。
    blockers=[]
    for k,p in static(sc):
        z=p[:,:,2]
        p=p[(z.max(axis=1)>.175)&(z.min(axis=1)<2.14)]
        if not len(p):continue
        a=p[:,:,:2]
        xy=a.mean(axis=1)
        # 严格用面投影，不用斜向 AABB 即可保持狭窄院子可用
        blockers.extend(sh.convex_hull(sh.multipoints(a)))
    for k,m in sc.mesh.items():
        if collider(k):
            for f in m.inst:blockers.append(obstacle(k,f)[0])
    bt=sh.STRtree(blockers)
    def free(quad):return not len(bt.query(quad,'intersects'))
    return free
def settle(sc):
    # 现场合成结束后复检实例，避免树干、后补的路灯和两轮车相交
    parts=[(k,m.inst)for k,m in sc.mesh.items()if candidates(k)or collider(k)]
    hits=test(parts,static(sc),False)
    dropped=collections.Counter()
    for k,inst in parts:
        if not candidates(k):continue
        valid=[]
        for i,f in enumerate(inst):
            h=hits.get(k+'#'+str(i))
            if h and (k.startswith('Student') or any(not q.startswith('Student')for q in h['against'])):
                dropped[k[:3]]+=1
            else:valid.append(f)
        sc.mesh[k].inst=valid
    sc.info['parking']['车辆']=[sum(len(m.inst)for k,m in sc.mesh.items()if k.startswith(s))for s in ('Car','Bike')]
    sc.note('交叉复查：不采用受阻的候选落点',dict(dropped),'实际停放',sc.info['parking']['车辆'])

