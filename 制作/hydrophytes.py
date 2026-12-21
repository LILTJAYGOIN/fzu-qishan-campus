"""荷叶柄与水面相交位置。以 0.6 m 空间索引按需计算近景的弯月面和极小波纹。
交点计算以实际植株位置和非均匀缩放为准，无位图与屏幕定位。可从存盘场景重建。
"""
import math
import numpy as np
import io
from collections import defaultdict
SLOTS=16384
CELL=.60
def map_stems(archive,doc,keep=None):
    if not keep:keep=None
    cells=defaultdict(list)
    count=0
    for item in doc['objects']:
        key=item['key'];stems=item['props'].get('rootline',[])
        if not stems or not item['instances'] or (keep is not None and key not in keep):continue
        pts=np.load(io.BytesIO(archive.read(key+'_i.npy')))
        for x,y,z,a,sx,sy,sz,seed in pts.tolist():
            phi=math.radians(a)
            c=math.cos(phi);s=math.sin(phi)
            for idx,(xa,ya,za,xb,yb,zb,normal_radius) in enumerate(stems):
                f=(-1.25-z-sz*za)/(sz*(zb-za))
                px=sx*(xa+f*(xb-xa));py=sy*(ya+f*(yb-ya))
                X=x+c*px-s*py;Y=y+s*px+c*py
                phase=math.fmod(seed*1.456+idx*1.80345,math.tau)
                stemr=normal_radius*.5*(sx+sy)
                r=.204+.029*math.sin(phase)
                for i in range(math.floor((X-r)/CELL),math.floor((X+r)/CELL)+1):
                    for j in range(math.floor((Y-r)/CELL),math.floor((Y+r)/CELL)+1):
                        h=((i*73856093)^(j*19349663))&(SLOTS-1)
                        cells[h].append((X,Y,phase,stemr))
                count+=1
    data=np.zeros((SLOTS+sum(map(len,cells.values())),4),'f4')
    cursor=SLOTS
    for index,entries in cells.items():
        data[index,0:2]=cursor,len(entries)
        data[cursor:cursor+len(entries)]=entries
        cursor+=len(entries)
    return data,count
def generate(c,z,doc,keys):
    data,n=map_stems(z,doc,keys)
    b=c.buffer(data.tobytes());b.bind_to_storage_buffer(5)
    return b,n
