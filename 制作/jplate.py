"""晋江楼金属题名。J3 校方揭牌照中的笔画轮廓，按裙楼墙端、檐口和窗组节距校正。
影像投影、安装深度以及刷色为近似。只在建模时读图，字面、背板、金属侧边均为几何。
"""
from geo import *
import cv2
def outline():
    # 公开版直接读取场景内的题字轮廓。参考照片未随附。
    if not (ROOT/"考据/实景/hz04.jpg").is_file():
        return sh.from_wkb(bytes.fromhex(json.loads((DATA/"建筑题字.json").read_bytes())["outline"]))
    photo=ROOT/'考据/实景/hz04.jpg'
    im=cv2.imdecode(np.fromfile(photo,np.uint8),1)
    assert im.shape[:2]==(845,1269)
    b,g,r=im[75:143,504:736,:].transpose(2,0,1).astype('f4')
    # 侧边偏黄，字面为带蓝调的拉丝金属。
    a=np.clip((179.-(.25*b+.5*g+.25*r))*.065+.38,0.,1.)*np.clip((b-r+6.1)/5.,.0,1.)
    v=cv2.resize(a,None,fx=6,fy=6,interpolation=cv2.INTER_CUBIC)
    v=cv2.GaussianBlur(v,(11,11),2.73)
    curves,t=cv2.findContours(np.uint8(v>.483),cv2.RETR_TREE,cv2.CHAIN_APPROX_NONE)
    def rectify(q):
        pa=(curves[q][:,0,:]+.5)/6.-.5
        u=pa[:,0]+504.;v=pa[:,1]+75.
        # 投影消失点约在行 -1100。与窗带、边柱的竖边分开估计。
        edge=470.-(v-54.)*46./295.
        x=(u-edge)*(4.534/142.)*(1100.+218.)/(v+1100.)-12.61
        z=21.174-(v-54.)*(1100.+349.)/(v+1100.)*(21.174-10.891)/295.
        return np.column_stack([x,z])
    ink=[]
    for j,(_,_,i,parent)in enumerate(t[0]):
        if parent>=0 or cv2.contourArea(curves[j])<87.:continue
        holes=[]
        while i>=0:
            if cv2.contourArea(curves[i])>9:holes.append(rectify(i))
            i=t[0,i,0]
        g=Polygon(rectify(j),holes).buffer(0).simplify(.0031)
        if g.area>.005:ink.append(g)
    poly=union(ink).buffer(.008,quad_segs=2)
    assert 6.7<poly.bounds[2]-poly.bounds[0]<7.91 and 1.76<poly.bounds[3]-poly.bounds[1]<2.28
    return poly
def letters(s,parent):
    ink=outline()
    # 朝南，外抱边与背板相连，正面收 8 mm 亮边。
    for p in polygons(ink):
        # 让背板跨过墙板拼缝，小笔画同样独立固定。
        core=p.buffer(-.027)
        pins=[]
        if not core.is_empty:
            x0,z0,x1,z1=core.bounds
            for x in np.arange(x0,x1,.53):
                for z in np.arange(z0,z1,.58):
                    q=core.intersection(rect(x,z,x+.53,z+.58))
                    if q.area<.011:continue
                    v=q.representative_point()
                    if all(v.distance(w)>.25 for w in pins):pins.append(v)
        if not pins:pins=[(core if not core.is_empty else p).representative_point()]
        for v in pins:parent.rod((v.x,-58.464,v.y),(v.x,-58.497,v.y),.017,'brass',8)
        for r in rings(p):
            q=list(r.coords)
            for (x,z),(X,Z) in zip(q,q[1:]):
                s.quad((x,-58.496,z),(x,-58.602,z),(X,-58.602,Z),(X,-58.496,Z),'brass')
        for a in triangles(p):
            for q in a:
                s.tri(*[(x,-58.602,z)for x,z in q],'alloy')
                s.tri(*[(x,-58.496,z)for x,z in reversed(q)],'bronze')
        for a in triangles(p.buffer(-.008,quad_segs=1)):
            for q in a:s.tri(*[(x,-58.606,z)for x,z in q],'metal')
if __name__=='__main__':
    q=outline()
    print(q.bounds,q.area,len(list(polygons(q))))
    print([p.bounds for p in polygons(q)])

