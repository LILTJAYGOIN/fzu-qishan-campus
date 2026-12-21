"""按校方页眉的同形题字提取轮廓，和东门正照比对。描边、侧壁、前面在场景内均为独立几何。"""
from geo import *
from PIL import Image
import cv2
from shapely.geometry import LineString
@lru_cache(None)
def inscription():
    # 公开版直接读取场景内的题字轮廓。参考照片未随附。
    if not (ROOT/"考据/实景/校名轮廓依据_化工学院.png").is_file():
        return sh.from_wkb(bytes.fromhex(json.loads((DATA/"建筑题字.json").read_bytes())["inscription"]))
    src=ROOT/'考据'/'实景'/'校名轮廓依据_化工学院.png'
    raw=np.asarray(Image.open(src).convert('RGBA'))[:106,216:570,3]
    basis=cv2.GaussianBlur(cv2.resize(raw,(0,0),fx=5,fy=5,interpolation=cv2.INTER_CUBIC),(7,7),1.45)
    strokes,desc=cv2.findContours(np.uint8(basis>112),cv2.RETR_TREE,cv2.CHAIN_APPROX_SIMPLE)
    def contour(i):return strokes[i][:,0,:]*[.2,-.2]
    contours=[]
    for i,(adj,prev,first,parent)in enumerate(desc[0]):
        if parent>=0 or len(strokes[i])<3:continue
        holes=[]
        while first!=-1:
            if len(strokes[first])>=3:holes.append(contour(first))
            first=desc[0,first,0]
        c=Polygon(contour(i),holes).buffer(0).simplify(.135)
        if c.area>.1:contours.append(c)
    letters=union(contours).buffer(.068,quad_segs=1)
    x,y,w,h=letters.bounds
    return affine_transform(letters,[1/(w-x),0,0,1/(w-x),-(w+x)/(2*(w-x)),-(h+y)/(2*(w-x))])
def detail_gardens(sc):
    from gateway import detail_gardens as entrance
    return entrance(sc)

@lru_cache(None)
def entrance_name():
    # 公开版直接读取场景内的题字轮廓。参考照片未随附。
    if not (ROOT/"考据/实景/eg26B01.jpg").is_file():
        return sh.from_wkb(bytes.fromhex(json.loads((DATA/"建筑题字.json").read_bytes())["entrance_name"]))
    # EG26B。取实景中金字的闭合轮廓，不把照片当成材质。开槽与厚度从轮廓重新构造。
    image=ROOT/'考据/实景/eg26B01.jpg'
    raw=cv2.imdecode(np.fromfile(image,np.uint8),1)[1310:1554,1740:2410]
    h,s,v=cv2.split(cv2.cvtColor(raw,cv2.COLOR_BGR2HSV))
    prior=(h>10)&(h<35)&(s>80)&(v>126)
    c,idx,area,ctr=cv2.connectedComponentsWithStats(np.uint8(prior))
    body=(area[:,4]>57);body[0]=False
    mask=np.uint8(body[idx])*255
    contours,h=cv2.findContours(cv2.threshold(cv2.GaussianBlur(mask,(3,3),.78),127,255,cv2.THRESH_BINARY)[1],cv2.RETR_TREE,cv2.CHAIN_APPROX_NONE)
    def ring(n):
        from scipy.ndimage import gaussian_filter1d
        v=contours[n][:,0,:].astype(float)
        return gaussian_filter1d(v,.94,axis=0,mode='wrap')
    polys=[]
    for j,(q,r,i,parent)in enumerate(h[0]):
        if parent>=0 or abs(cv2.contourArea(contours[j]))<3:continue
        voids=[]
        while i>=0:
            if len(contours[i])>7 and abs(cv2.contourArea(contours[i]))>3:voids.append(ring(i))
            i=h[0,i,0]
        polys.append(Polygon(ring(j),voids).buffer(0).simplify(.27))
    p=union(polys).buffer(.39,quad_segs=2)
    return affine_transform(p,[.00779,0.,0.,-.00779,(-483.+130.)*.00779,.637+(365.-100.)*.00779])


def motto(t):
    from seals import vectors
    for j,letter in enumerate(vectors()):
        d=-1 if j<4 else 1
        x=(j%4-1.5)*1.216+d*16.558
        z=1.904
        for tris in triangles(letter):
            for tri in tris:
                t.tri(*[(x+a,-.164,z+b)for a,b in tri],'brassLetters')
        for poly in polygons(letter):
            for ring in rings(poly):
                ar=list(ring.coords)
                for (a,b),(c,d) in zip(ar[:-1],ar[1:]):
                    t.quad((x+a,-.164,z+b),(x+c,-.164,z+d),(x+c,-.126,z+d),(x+a,-.126,z+b),'brass')
