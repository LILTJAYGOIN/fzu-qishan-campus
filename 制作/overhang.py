"""树梢与连廊、架空门厅、挑檐净距检查。只在原红线内按主干落点验竖直方向。
搭接到树冠外围的细枝不等于主干穿楼。地砖、扶手和标牌不作楼板判定。
"""
from geo import *
from anchors import TREES
from baseplan import SITE
import re
def tree_rows(meta,abc):
    keys={m['key']:m for m in meta}
    for k,o in keys.items():
        if not o['instances'] or o['props'].get('plant')not in TREES:continue
        top=max(o['high'][2],keys.get(k+'_end',o)['high'][2])
        instances=abc(k,'i')
        mask=sh.contains_xy(SITE,*instances[:,:2].T)&(instances[:,2]<.331)
        for j in np.flatnonzero(mask):
            i=instances[j]
            yield k,int(j),list(map(float,i)),float(i[2]+i[6]*top)
def slabs(objects,abc):
    for o in objects:
        if o['instances'] or o['high'][2]<1.1 or o['low'][2]>22.:continue
        k=o['key']
        if not re.match('[WSCTHRNJEL][0-9][0-9]',k)and o['props'].get('kind')!='building':continue
        p=abc(k,'p')
        lo=p[:,:,2].min(1);hi=p[:,:,2].max(1)
        idx=np.flatnonzero((lo>1.04)&(lo<22.)&(hi-lo<.22))
        if not len(idx):continue
        a=p[idx,:,:2]
        # 仅取面积足够的水平或微坡面，避免把窄铝条和台阶当建筑屋盖
        def cross(x,y):return x[:,0]*y[:,1]-x[:,1]*y[:,0]
        v=a[:,2]-a[:,0]
        area=.5*abs(cross(a[:,1]-a[:,3],v))
        idx=idx[area>.726]
        if len(idx):yield k,p[idx],abc(k,'m')[idx]
def avoid(sc,placed,hits):
    # 附加层板判定放在旧有踏步修正同一轮。只移被证实会穿过楼板的行道树。
    # 由原型实际高度、角度和缩放验算。一个根点命中多个面时也只移动一次。
    actors=[]
    for k,m in sc.mesh.items():
        if m.inst or m.meta.get('template') or not re.match('[WSCTHRNJEL][0-9][0-9]',k):continue
        m.bake()
        if not m.arr:continue
        actors.append(dict(key=k,instances=0,props=m.meta,high=[0.,0.,max(z[0][:,:,2].max()for z in m.arr)],low=[0.,0.,min(z[0][:,:,2].min()for z in m.arr)]))
    def array(k,n):return sc.mesh[k].asarray()[0 if n=='p'else 1]
    stems=[(k,j,t)for k,j,t in placed if sc.mesh[k].meta.get('plant')in TREES and t[2]<.331 and sh.contains_xy(SITE,*t[:2])]
    points=sh.STRtree(sh.points([v[:2]for k,j,v in stems]))
    exclusion=[]
    for key,g,m in slabs(actors,array):
        polys=sh.polygons(g[:,:,:2]);exclusion.extend(polys)
        face,obs=points.query(polys,predicate='intersects')
        for j,i in zip(face,obs):
            k,ix,v=stems[i]
            if (k,ix)in hits:continue
            h=float(g[j,:,2].min())
            x,y,z,a,b,c,d,r=v
            p=array(k,'p').reshape(-1,3)*[b,c,d]
            if z+p[:,2].max()<h:continue
            f=Frame(x,y,a)
            xy=p[:,:2]@np.array([[f.c,f.s],[-f.s,f.c]])+[x,y]
            above=p[:,2]+z>h
            if not sh.contains_xy(polys[j],*xy[above].T).any():continue
            hits[k,ix]=dict(on=key+'架空层投影',ceiling_m=round(h,4),source=list(map(float,v)),under_deck=True)
    # 单独审视邵武楼门洞下的绿化。落叶仍留在坪上，旧蕨丛不从石坪中间长出。
    s=base(150,750,16.53).at(19.44,119.64)
    deck=s.poly(rect(45.,17.31,56.433,33.594))
    for k,i,v in placed:
        if k.startswith(('Patch','Bush','Boug','Scrub')) and sh.contains_xy(deck,*v[:2]) and v[2]<.26:
            hits[k,i]=dict(on='W14入口石坪',ceiling_m=.102,source=list(map(float,v)))
    return sh.STRtree(exclusion)
def inspect(model,report=None):
    with zipfile.ZipFile(model)as z:
        def ar(k,n):return np.load(io.BytesIO(z.read(k+'_'+n+'.npy')))
        scene=json.loads(z.read('scene.json'));items=scene['objects']
        placed=list(tree_rows(items,ar))
        idx=sh.STRtree(sh.points([v[2][:2]for v in placed]))
        n=0;hits={};close={}
        for code,g,m in slabs(items,ar):
            n+=len(g)
            aa=sh.polygons(g[:,:,:2])
            rid,hit=idx.query(aa,predicate='intersects')
            for j,i in zip(rid,hit):
                name,k,pos,top=placed[i]
                h=float(g[j,:,2].min())
                if top<h-.12 or h<pos[2]+.84:continue
                prev=hits.get(i)
                if prev and prev['板底_m']<h:continue
                hits[i]=dict(树组=name,索引=k,坐标=pos[:3],原型顶点高_m=round(top,3),建筑=code,板底_m=round(h,4),材质=material_table[int(m[j])][0])
        data=dict(说明='原红线内乔木主干中心自根点向上投影到层板。计入冠顶高度，不检查离轴枝叶，交叠不必然等于穿插。板面大于 0.726 ㎡，高差小于 0.22 m，统一标高 1.04 至 22 m。',树数=len(placed),覆盖板面=n,相交=list(hits.values()))
        if report:
            report.parent.mkdir(parents=True,exist_ok=True)
            report.write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
        print(len(placed),n,len(hits))
        for o in data['相交'][:32]:print(o['树组'],o['索引'],np.round(o['坐标'],3),o['原型顶点高_m'],o['建筑'],o['板底_m'],o['材质'])
        return data
if __name__=='__main__':
    tag=sys.argv[1]
    root=CACHE/sys.argv[2]if len(sys.argv)>2 else OUTPUT
    inspect(root/'qishan.zip',(CACHE if len(sys.argv)>2 else ROOT/'核验/全域'/tag)/('乔木净空'+tag+'.json'))

