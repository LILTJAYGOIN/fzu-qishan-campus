"""从本地已校验的 glTF 读取网格。用原法线和金属分区，细节颜色在模型空间重采样。
Tevy +Y up +Z forward → 本工程 +Z up +X forward。
"""
from geo import *
from tevy import MODELS,unpack
from scipy.spatial.transform import Rotation
def colorim(name,i=0):
    p=CACHE/f'un-{name}.glb.{i}.rgba'
    a=p.read_bytes()
    w,h=np.frombuffer(a,np.uint32,2)
    return np.frombuffer(a,np.uint8,offset=8).reshape(h,w,4)
def rot(m):
    return Rotation.from_quat(m).as_matrix()
SWAP=np.array([[0.,0.,1.],[1.,0.,0.],[0.,1.,0.]])
class Model:
    def __init__(self,k):
        self.k=k
        p=MODELS/(k+'.glb')
        data=p.read_bytes()
        path=CACHE/('un-'+p.name+'.bin')
        if not path.exists() or path.stat().st_mtime<p.stat().st_mtime:unpack([k])
        self.doc=doc=json.loads(data[20:20+int.from_bytes(data[12:16],'little')])
        self.raw=path.read_bytes()
        self.nodes=doc['nodes']
        self.lookup={q.get('name',str(i)):i for i,q in enumerate(self.nodes)}
        self.offs=np.cumsum([0]+[x['byteLength'] for x in doc['bufferViews']])
        assert self.offs[-1]==len(self.raw)
        self.accs={}
        self.textures={}
        self.trans=self.pose()
    def pose(self,changes=None):
        matrices=[None]*len(self.nodes)
        def rec(i,t):
            node=self.nodes[i]
            if changes and i in changes:node={**node,**changes[i]}
            if 'matrix'in node:b=np.array(node['matrix']).reshape(4,4).T
            else:
                b=np.eye(4)
                if 'rotation'in node:b[:3,:3]=rot(node['rotation'])
                b[:3,:3]*=np.array(node.get('scale',[1,1,1]))
                if 'translation' in node:b[:3,3]=node['translation']
            w=t@b;matrices[i]=w
            for j in node.get('children',[]):rec(j,w)
        for i in self.doc['scenes'][self.doc.get('scene',0)]['nodes']:rec(i,np.eye(4))
        return np.array(matrices)
    def read(self,index):
        if index in self.accs:return self.accs[index]
        a=self.doc['accessors'][index]
        key=a['bufferView'];v=self.doc['bufferViews'][key]
        off=int(self.offs[key])+a.get('byteOffset',0)
        n={'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16,'SCALAR':1}[a['type']]
        t=np.dtype({5120:'i1',5121:'u1',5122:'i2',5123:'u2',5125:'u4',5126:'f4'}[a['componentType']])
        arr=np.ndarray(shape=(a['count'],n),dtype=t,buffer=self.raw,offset=off,strides=(v.get('byteStride',t.itemsize*n),t.itemsize))
        if a.get('normalized',False)and t.kind in 'ui':arr=np.maximum(-1.,arr.astype(np.float32)/np.iinfo(t).max)
        self.accs[index]=arr
        return arr
    def tex(self,attributes,material,tri):
        v=material.get('pbrMetallicRoughness',{}).get('baseColorTexture')
        if v is None:return None
        uv=self.read(attributes.get('TEXCOORD_%s'%v.get('texCoord',0))).astype(np.float64)
        ij=v['index']
        if ij not in self.textures:self.textures[ij]=colorim(self.k,ij)
        tex=self.textures[ij]
        h,w=tex.shape[:2]
        tr=v.get('extensions',{}).get('KHR_texture_transform')
        if tr:
            a=tr.get('rotation',0)
            uv=(uv*tr.get('scale',[1.,1.]))@np.array([[cos(a),sin(a)],[-sin(a),cos(a)]])+tr.get('offset',[0.,0.])
        def sample(q):
            x,y=q[...,0],q[...,1]
            return tex[(y*h).astype(int)%h,(x*w).astype(int)%w,:3].astype(np.float32)
        st=uv[tri]
        center=np.mean(st,axis=1,keepdims=True)
        t=sample(center)*.10
        for a in [.61,.823,.912]:t=t+.30*sample(st*a+center*(1-a))
        return t
    def parts(self):
        for j,v in enumerate(self.nodes):
            if 'mesh'not in v:continue
            t=self.trans[j]
            R=SWAP@t[:3,:3];M=np.linalg.inv(R)
            for face in self.doc['meshes'][v['mesh']]['primitives']:
                assert face.get('mode',4)==4
                tri=self.read(face['indices']).reshape(-1,3)
                a=face['attributes']
                mesh=self.doc['materials'][face['material']]
                p=self.read(a['POSITION'])@R.T+SWAP@t[:3,3]
                n=self.read(a['NORMAL'])@M
                n/=np.maximum(1.e-6,np.linalg.norm(n,axis=1)[:,None])
                c=self.tex(a,mesh,tri)
                yield v.get('name',''),mesh['name'],p[tri],n[tri],c
if __name__=='__main__':
    from tevy import TARGET
    for k in TARGET:
        z=Model(k)
        l=list(z.parts());P=np.concatenate([p for _,_,p,n,c in l]).reshape(-1,3)
        print(k,len(P)//3,P.min(0).round(3),P.max(0).round(3))
        if k in ('motor-scooter','city-bicycle','family-sedan','suv','hatchback','family-minivan','estate-car'):
            print([(nm,np.round((SWAP@z.trans[i,:3,3]),3).tolist())for nm,i in z.lookup.items() if nm in ['wheel_F','wheel_FL','wheel_R','wheel_RR']])

