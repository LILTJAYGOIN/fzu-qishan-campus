"""旗山·共用米制几何。Blender 和离线渲染器都从同一组面和实例读取。"""
from pathlib import Path
from math import sin, cos, pi, tau, radians, degrees, sqrt, atan2, hypot, floor, ceil, dist
import numpy as np, shapely as sh, mapbox_earcut as ear
from shapely.affinity import affine_transform
from shapely import Polygon,Point,LineString,box as rect
from functools import lru_cache
from collections import defaultdict
import csv, time, json, io,zipfile, random, os, sys, zlib
ROOT=Path(__file__).resolve().parents[1]
CACHE=ROOT/'工作台'
DATA=ROOT/'制作/data'
OUTPUT=ROOT/'工程'
M=100/73.9665
from palette import colors,material_table
def xy(u,v):return (float((u-430)*M),float((790-v)*M))
def uv(x,y):return (float(430+x/M),float(790-y/M))
def polar(r,theta):
    a=radians(theta);return (r*cos(a),r*sin(a))
def direction(a,b):return degrees(atan2(b[1]-a[1],b[0]-a[0]))
def lerp(a,b,f):return tuple((1-f)*x+f*y for x,y in zip(a,b))
def sweep(a,b,n):return [lerp(a,b,(k+.5)/n) for k in range(n)]
def piecewise(points):
    return [xy(*p) for p in points]
def stable(s):return zlib.crc32(str(s).encode('utf8'))
def circle(x,y,r,n=32):return [(x+r*cos(tau*i/n),y+r*sin(tau*i/n)) for i in range(n)]
def arc(x,y,r,a,b,n=24):return [(x+r*cos(radians(a+(b-a)*i/n)),y+r*sin(radians(a+(b-a)*i/n))) for i in range(n+1)]
def rings(p):
    return [p.exterior,*p.interiors]
def polygons(p):
    if p is None or p.is_empty:return
    if p.geom_type=='Polygon':
        if p.area>1e-6:yield p
    elif hasattr(p,'geoms'):
        for g in p.geoms:yield from polygons(g)
def union(ps):
    ps=[p for p in ps if p is not None and not p.is_empty]
    if not ps:return Polygon()
    return sh.union_all(ps,grid_size=.004)
def triangles(p):
    for poly in polygons(p):
        arr=[np.asarray(q.coords,dtype=np.float64)[:-1,:2] for q in rings(poly)]
        v=np.concatenate(arr,axis=0)
        ids=ear.triangulate_float64(v,np.cumsum(list(map(len,arr)),dtype=np.uint32))
        yield v[ids.reshape(-1,3)]
def vec(p,q):
    a,b,c=[y-x for x,y in zip(p,q)]
    n=sqrt(a*a+b*b+c*c) or 1
    return a/n,b/n,c/n
def cross(u,v):return (u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
def norm(t):
    n=sqrt(sum(q*q for q in t)) or 1
    return tuple(q/n for q in t)
class Frame:
    __slots__=('x','y','z','a','c','s')
    def __init__(self,x=0,y=0,a=0,z=0):
        self.x=x;self.y=y;self.z=z;self.a=a;self.c=cos(radians(a));self.s=sin(radians(a))
    def p(self,x=0,y=0,z=None):
        u=self.x+x*self.c-y*self.s;v=self.y+x*self.s+y*self.c
        return (u,v,self.z+z) if z is not None else (u,v)
    def local(self,x,y):
        u=x-self.x;v=y-self.y
        return (self.c*u+self.s*v,-self.s*u+self.c*v)
    def poly(self,p):
        if not isinstance(p,sh.Geometry):p=Polygon(p)
        return affine_transform(p,[self.c,-self.s,self.s,self.c,self.x,self.y])
    def sub(self,x=0,y=0,a=0,z=0):return Frame(*self.p(x,y),a+self.a,z+self.z)
    at=sub
def base(u,v,a=16.3,z=0):return Frame(*xy(u,v),a,z)
def mat(m):
    if type(m)==str:return colors[m]
    return m
# 面朝向依次为 南、东、北、西、顶、底。每个面只存一份四角点和材质。
BOX=((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0))
ALL=range(6);OPEN=range(5)
class Mesh:
    def __init__(self,key,zone,name,meta):
        self.key=key;self.zone=zone;self.name=name;self.meta=meta
        self.attributes=None;self.faces=[];self.mats=[];self.plot=[];self.parts=[];self.arr=[];self.inst=[];self.anim=[]
    def bake(self):
        if self.faces:
            v=np.asarray(self.faces,np.float32)
            m=np.asarray(self.mats,np.uint16)
            self.faces=[];self.mats=[]
            self.arr.append((v,m))
    def asarray(self):
        self.bake()
        return tuple(np.concatenate(r,axis=0) if len(r)>1 else r[0] for r in zip(*self.arr))
    def face(self,a,b,c,d,m):
        self.faces.append((a,b,c,d));self.mats.append(mat(m))
        if len(self.faces)>42000:self.bake()
class Draft(Frame):
    __slots__=('mesh','scene')
    def __init__(self,f,mesh,scene):
        super().__init__(f.x,f.y,f.a,f.z)
        self.mesh=mesh;self.scene=scene
    def at(self,x=0,y=0,a=0,z=0):return Draft(self.sub(x,y,a,z),self.mesh,self.scene)
    def related(self,key,title,**kwargs):
        return self.scene.new(key,self.mesh.zone,title,self,**kwargs)
    def footprint(self,p,label='',levels=0,top=0,ground=True):
        w=self.poly(p)
        self.mesh.plot.append(w)
        if ground:self.scene.blocks.append(w)
        self.mesh.parts.append((label,levels,round(top,2),sh.to_wkt(w,rounding_precision=3)))
    def quad(self,a,b,c,d,m):self.mesh.face(self.p(*a),self.p(*b),self.p(*c),self.p(*d),m)
    def tri(self,a,b,c,m):
        v=self.p(*c);self.mesh.face(self.p(*a),self.p(*b),v,v,m)
    def box(self,x0,y0,z0,x1,y1,z1,m,faces=ALL,cap=None):
        if x1<x0:x0,x1=x1,x0
        if y1<y0:y0,y1=y1,y0
        if z1<z0:z0,z1=z1,z0
        w,h,t=x1-x0,y1-y0,z1-z0
        if w<.001 or h<.001 or t<.001:return
        u,v,z0=self.p(x0,y0,z0);z1=z0+t
        a=w*self.c;b=w*self.s;c=-h*self.s;d=h*self.c
        verts=((u,v,z0),(u+a,v+b,z0),(u+a+c,v+b+d,z0),(u+c,v+d,z0),
               (u,v,z1),(u+a,v+b,z1),(u+a+c,v+b+d,z1),(u+c,v+d,z1))
        mesh=self.mesh;idx=mat(m)
        for k in faces:
            i,j,q,r=BOX[k];mesh.face(verts[i],verts[j],verts[q],verts[r],cap if k==4 and cap is not None else idx)
    def block(self,x,y,z,w,d,h,m,**kw):
        self.box(x-w*.5,y-d*.5,z,x+w*.5,y+d*.5,z+h,m,**kw)
    def flat(self,x0,y0,x1,y1,z,m):
        self.quad((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),m)
    def panel(self,x0,x1,y,z0,z1,m):
        self.quad((x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),m)
    def tube(self,x,y,z0,z1,r,m,n=10,top=None,cap=True):
        if z1<z0:z0,z1=z1,z0
        top=r if top is None else top
        x,y=self.p(x,y);z0+=self.z;z1+=self.z
        p0=(x+r,y,z0);q0=(x+top,y,z1)
        for i in range(1,n+1):
            co=cos(i*tau/n);si=sin(i*tau/n)
            p=(x+co*r,y+si*r,z0);q=(x+co*top,y+si*top,z1)
            self.mesh.face(p0,p,q,q0,m)
            if cap:
                center=(x,y,z1)
                self.mesh.face(q0,q,center,center,m)
            p0,q0=p,q
    def rod(self,a,b,r,m,n=6,r2=None):
        a=self.p(*a);b=self.p(*b);axis=vec(a,b)
        ex=norm(cross(axis,(0,0,1) if abs(axis[2])<.85 else (0,1,0)));ey=cross(axis,ex)
        if r2 is None:r2=r
        for i in range(n+1):
            c=cos(i*tau/n);s=sin(i*tau/n)
            u,v,w=[c*x+s*y for x,y in zip(ex,ey)]
            p=(a[0]+r*u,a[1]+r*v,a[2]+r*w);q=(b[0]+r2*u,b[1]+r2*v,b[2]+r2*w)
            if i:self.mesh.face(p0,p,q,q0,m)
            p0,q0=p,q
    def beam(self,a,b,w,t,m,closed=True):
        # 矩形截面的倾斜梁，截面 Y 沿水平侧向
        ax,ay,az=a;bx,by,bz=b
        L=hypot(bx-ax,by-ay)
        if L<1e-4:
            self.block(ax,ay,min(az,bz),w,t,abs(bz-az),m)
            return
        if abs(bz-az)<1e-4:
            s=self.at(ax,ay,direction(a,b))
            s.box(0,-w*.5,az-t*.5,L,w*.5,az+t*.5,m,ALL if closed else (0,2,4,5))
            return
        a=self.p(*a);b=self.p(*b);V=vec(a,b);X=norm((-V[1],V[0],0));Y=cross(V,X)
        def shift(p,k,l):return tuple(t0+xx*w*k+yy*t*l for t0,xx,yy in zip(p,X,Y))
        end=[[shift(p,k,l) for k,l in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]] for p in [a,b]]
        for i in range(4):self.mesh.face(end[0][i-1],end[0][i],end[1][i],end[1][i-1],m)
        if closed:
            self.mesh.face(*end[0][::-1],m);self.mesh.face(*end[1],m)
    def strip(self,points,w,t,m,closed=False):
        ps=list(points)
        for a,b in zip(ps,ps[1:]+(ps[:1] if closed else [])):self.beam(a,b,w,t,m,False)
    def polygon(self,p,z,m,reverse=False):
        if not isinstance(p,sh.Geometry):p=Polygon(p)
        for fs in triangles(p):
            for a,b,c in fs:
                if reverse:b,c=c,b
                self.tri((*a,z),(*b,z),(*c,z),m)
    def prism(self,p,z0,z1,m,cap=None,bottom=False):
        if not isinstance(p,sh.Geometry):p=Polygon(p)
        if z0>z1:z0,z1=z1,z0
        for poly in polygons(p):
            poly=sh.orient_polygons(poly)
            self.polygon(poly,z1,cap or m)
            if bottom:self.polygon(poly,z0,m,True)
            for ring in rings(poly):
                pts=list(ring.coords)
                for (x,y),(u,v) in zip(pts,pts[1:]):
                    self.quad((x,y,z0),(u,v,z0),(u,v,z1),(x,y,z1),m)
    def stairs(self,x,y,width,n,rise=.16,tread=.35,z=0,m='step',rail=True):
        # 从 (x,y,z) 沿局部 +Y 登阶
        for i in range(n):
            self.box(x-width/2,y+i*tread,z-.1,x+width/2,y+(i+1)*tread,z+(i+1)*rise,m,(0,1,3,4))
        if rail:
            for dx in (-width/2,width/2):
                self.beam((x+dx,y,z+.23),(x+dx,y+n*tread,z+n*rise+.23),.26,.5,'curb')
                handrail(self,[(x+dx,y,z+.4),(x+dx,y+n*tread,z+n*rise+.4)],.67,1.6,'alloy')
    def write(self,text,x,y,z,h,m='sign',font='simhei',span=1.08,vertical=False):
        # 字形以实际三角面保存，编辑工程无需外部字体
        for i,ch in enumerate(text):
            left=x-h*.5+(0 if vertical else (i-(len(text)-1)/2)*h*span)
            basez=z-h*.49-((i-(len(text)-1)/2)*h*span if vertical else 0)
            for a,b,c in glyph(font,ch):
                self.tri((left+a[0]*h,y,basez+a[1]*h),(left+b[0]*h,y,basez+b[1]*h),(left+c[0]*h,y,basez+c[1]*h),m)
    def instance(self,key,x=0,y=0,z=0,a=0,s=1,seed=0,anim=None):
        p=self.p(x,y,z)
        self.scene.instance(key,*p,a+self.a,s,seed,anim)
def handrail(g,pts,height=1.02,gap=1.55,m='alloy',crossbar=True):
    for a,b in zip(pts[:-1],pts[1:]):
        l=dist(a,b)
        if l<.05:continue
        n=ceil(l/gap)
        for f in [i/n for i in range(n)]:
            x,y,z=lerp(a,b,f)
            g.block(x,y,z,.065,.065,height,m)
        for v in [height,height*.57,height*.27] if crossbar else [height]:
            g.beam((a[0],a[1],a[2]+v),(b[0],b[1],b[2]+v),.058,.058,m,False)
    g.block(*pts[-1],.065,.065,height,m)

@lru_cache(None)
def fontdata(name):
    from fontTools.ttLib import TTFont
    path=Path('C:/Windows/Fonts')/(name+'.ttf')
    if not path.exists():path=Path('C:/Windows/Fonts/msyh.ttc')
    f=TTFont(str(path),fontNumber=0,lazy=True)
    return f.getGlyphSet(),f.getBestCmap(),f['head'].unitsPerEm
@lru_cache(None)
def glyph(name,char):
    from fontTools.pens.basePen import BasePen
    gs,mp,em=fontdata(name)
    if ord(char) not in mp:return []
    class Pen(BasePen):
        def __init__(self):super().__init__(gs);self.lines=[];self.line=[]
        def _moveTo(self,p):self.line=[p]
        def _lineTo(self,p):self.line.append(p)
        def _curveToOne(self,p1,p2,p3):
            p0=self.line[-1]
            for k in [1/3,2/3,1.]:
                self.line.append(tuple((1-k)**3*a+3*k*(1-k)**2*b+3*k*k*(1-k)*c+k**3*d for a,b,c,d in zip(p0,p1,p2,p3)))
        def _qCurveToOne(self,p1,p2):
            p0=self.line[-1]
            for t in [.5,1]:self.line.append(tuple((1-t)**2*a+2*t*(1-t)*b+t*t*c for a,b,c in zip(p0,p1,p2)))
        def _closePath(self):
            if len(self.line)>2:self.lines.append(Polygon(np.asarray(self.line)/em).buffer(0))
            self.line=[]
    pen=Pen();gs[mp[ord(char)]].draw(pen)
    p=Polygon()
    for g in pen.lines:
        if not g.is_empty:p=p.symmetric_difference(g)
    if p.is_empty:return []
    a,b,c,d=p.bounds
    p=affine_transform(p,[1,0,0,1,(1-a-c)/2,(1-b-d)/2])
    return np.concatenate(list(triangles(p.simplify(.0014))))
class Scene:
    def __init__(self):
        self.mesh={};self.blocks=[];self.paths=[];self.info={};self.groups=defaultdict(list)
        self.assets=[];self.t0=time.perf_counter()
    def new(self,key,zone,name,f=None,**meta):
        if key in self.mesh:raise ValueError('duplicate '+key)
        f=f or Frame()
        ms=Mesh(key,zone,name,meta)
        self.mesh[key]=ms;self.groups[zone].append(key)
        return Draft(f,ms,self)
    def building(self,key,zone,name,f,src='P+M',ht='',check='',detail='C',**kw):
        m=self.new(key,zone,name,f,kind='building',src=src,ht=ht,check=check,detail=detail,**kw)
        self.assets.append(m.mesh)
        return m
    def instance(self,key,x,y,z,a=0,s=1,seed=0,anim=None):
        if isinstance(s,(float,int,np.floating)):s=(s,s,s)
        m=self.mesh[key]
        m.inst.append((x,y,z,a,*s,seed))
        if anim is not None:m.anim.append([len(m.inst)-1,anim])
    def note(self,*args):
        for m in self.mesh.values():m.bake()
        print('%6.1fs'%(time.perf_counter()-self.t0),len(self.mesh),'objects',sum(len(a[1]) for m in self.mesh.values() for a in m.arr),'faces',*args,flush=True)
    def save(self,stem='qishan'):
        self.note('共用网格')
        packed=dict(units='m',materials=material_table,objects=[],info=self.info)
        out=OUTPUT/(stem+'.zip')
        with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=2,allowZip64=True) as z:
            def put(name,data):
                a=io.BytesIO();np.save(a,data,allow_pickle=False)
                z.writestr(name+'.npy',a.getvalue())
            for key,m in self.mesh.items():
                if not m.arr:continue
                ar,mi=m.asarray()
                if not np.isfinite(ar).all():raise ValueError(key)
                lower=ar.min(axis=(0,1));upper=ar.max(axis=(0,1))
                rec=dict(key=key,name=m.name,zone=m.zone,props=m.meta,count=len(ar),dims=np.round(upper-lower,3).tolist(),
                         low=lower.tolist(),high=upper.tolist(),instances=len(m.inst),anim=m.anim)
                if m.plot:
                    p=union(m.plot);rec.update(footprint=sh.to_wkt(p,rounding_precision=3),parts=m.parts)
                packed['objects'].append(rec)
                put(key+'_p',ar)
                put(key+'_m',mi)
                if m.attributes is not None:
                    assert m.attributes.shape==(len(ar),4,6),key
                    put(key+'_a',m.attributes)
                    rec['attributes']=True
                if hasattr(m,'outfit'):
                    assert m.outfit.shape==(len(ar),4,3)
                    put(key+'_uv',m.outfit.astype(np.float32))
                    rec['outfit']=True
                if m.inst:put(key+'_i',np.asarray(m.inst,dtype=np.float32))
            j=json.dumps(packed,ensure_ascii=False,indent=1,default=float)
            z.writestr('scene.json',j.encode())
            (DATA/(stem+'.json')).write_text(j,encoding='utf8')
        self.note('%s %.1f MB'%(out.name,out.stat().st_size/1e6))
        return packed

