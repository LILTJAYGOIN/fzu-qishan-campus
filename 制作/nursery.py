"""保持已复核的树位、树高和冠型。修改局部岸线时其它路段不重新掷签。
生成用的位置表随源文件保存，后续可按范围重画。正标高的花池树仍随其建筑。
"""
from geo import *
FILE=DATA/'avenues.npz'
def prior():
    parts={}
    with zipfile.ZipFile(OUTPUT/'迭代/精修K.zip')as z:
        for o in json.loads(z.read('scene.json'))['objects']:
            if o['instances'] and o['props'].get('plant','') in ('camphor','mango','banyan','casia','yellow','broad','willow','forest','palm','avenue','shrub'):
                pts=np.load(io.BytesIO(z.read(o['key']+'_i.npy')))
                parts[o['key']]=pts[pts[:,2]<.19]
    np.savez_compressed(FILE,**parts)
def align(sc,st):
    # 湖岸、建筑入口正在依照片复核。其余范围的三维实例采用 K 轮的变换。
    from yiqing import contour
    area=union([base(490,358).poly(union([rect(-175.,-258.,-136.,49.),rect(-148.,-.84,88.,24.)])),contour().buffer(25.81),base(265,565).at(48.5,-8.98,75.83).poly(rect(-48,-58,48,24)),
                base(645,414).poly(rect(-78.,78.,-37.,147.)),
                base(150,750,16.53).poly(rect(41.4,46.2,83.3,73.1))])
    from shore import changes
    f,boxes=changes()
    area=area.union(union(f.poly(rect(*v)) for v in boxes))
    sh.prepare(area)
    with np.load(FILE)as npz:
        for k in npz.files:
            if k not in sc.mesh:continue
            m=sc.mesh[k]
            old=npz[k]
            isnew=sh.contains_xy(area,old[:,0],old[:,1])
            if m.inst:
                now=np.array(m.inst)
                keep=(now[:,2]>=.19)|sh.contains_xy(area,now[:,0],now[:,1])
                m.inst=[tuple(p)for p in now[keep].tolist()]
            m.inst.extend([tuple(p)for p in old[~isnew].tolist()])
    # 晋江楼两庭按 JA16、JA17。施工航拍中的绿化现状和总图水庭有差别，树位交给院落建模。
    court=base(690,598,16.38).poly(union([rect(-51.25,-20.31,42.32,13.12),rect(-14.39,-58.14,42.63,-22.1),rect(-70.28,11.02,-31.91,31.51)]))
    for k,m in sc.mesh.items():
        if m.meta.get('plant') and m.meta.get('plant')!='terminal' and m.inst:
            m.inst=[p for p in m.inst if p[2]>.194 or not sh.contains_xy(court,*p[:2])]
    planting=[]
    for k,m in sc.mesh.items():
        if m.meta.get('plant','') in ('camphor','mango','banyan','casia','yellow','broad','willow','forest','palm','avenue'):
            for x,y,z,a,w,d,h,seed in m.inst:
                if z<.19:planting.append((x,y,z,w,k))
    planting.sort(key=lambda p:stable((round(p[0],2),round(p[1],2))))
    return planting
if __name__=='__main__':prior()
