"""分区改动前已检查的绿化点。只覆盖会随候选停车格和建筑外包变化的落点。
记录位置、旋转、三向比例、风相，引用仍可编辑的原型。统一坐标的新增用地可在 regions 中另给多边形。
"""
from geo import *
from anchors import TREES
def apply(sc,st,regions=None):
    from botany import tie
    replaced=[]
    with np.load(DATA/'庭院补充_AV8.npz')as src:
        for k in src.files:
            m=sc.mesh.get(k)
            if m is None or m.anim:raise KeyError(k)
            v=src[k]
            old=np.asarray(m.inst,np.float64).reshape(-1,8)
            if np.array_equal(v,old):continue
            if regions is not None:
                v=v[~sh.contains_xy(regions,*v[:,:2].T)]
                p=old[sh.contains_xy(regions,*old[:,:2].T)]
                v=np.concatenate([v,p])
            m.inst=list(map(tuple,v.tolist()))
            replaced.append(k)
    tie(sc)
    st.plants=[(x,y,z,w,k) for k,m in sc.mesh.items() if m.meta.get('plant')in TREES
               for x,y,z,angle,w,d,h,seed in m.inst]
    sc.info['scatter'].update(garden='庭院补充_AV8.npz',reused_groups=replaced,live_trees=len(st.plants))
    sc.info['woody']['large']=len(st.plants)
    print('保留已有铺植',len(replaced),len(st.plants))
