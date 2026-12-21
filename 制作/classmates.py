"""校园化人物建模。仅下载并封存原页面注明 CC0、带公开 GLB 下载的部件。"""
from geo import *
import hashlib
from tevy import MODELS
SOURCE='https://mint.gg/free-3d-models/'
FILES=['realistic-young-asian-man','realistic-young-asian-woman','man-in-shorts','young-woman-in-white-t-shirt','korean-man-in-casual-clothes','student-with-backpack','korean-woman-in-casual-clothes']
FILE=MODELS/'人物来源.json'
def obtain(names):
    import requests
    from concurrent.futures import ThreadPoolExecutor
    from bs4 import BeautifulSoup
    saved=json.loads(FILE.read_bytes()) if FILE.exists() else {}
    def grab(k):
        dest=MODELS/(k+'.glb')
        if k in saved and dest.exists() and saved[k]['sha256']==hashlib.sha256(dest.read_bytes()).hexdigest():return saved[k]
        src=SOURCE+k
        r=requests.get(src,timeout=55);r.raise_for_status()
        soup=BeautifulSoup(r.content,'html.parser')
        assert 'CC0' in soup.get_text() and soup.find('a',href='/free-3d-models/download/'+k)
        uri=SOURCE+'download/'+k
        if dest.exists() and dest.read_bytes()[:4]==b'glTF':
            data=dest.read_bytes()
        else:
            r=requests.get(uri,timeout=52);r.raise_for_status()
            data=r.content
        assert data[:4]==b'glTF' and len(data)==int.from_bytes(data[8:12],'little')
        if not dest.is_file():dest.write_bytes(data)
        doc=json.loads(data[20:20+int.from_bytes(data[12:16],'little')])
        print(k,dest.stat().st_size,doc.keys(),doc.get('extensionsRequired',[]),doc['meshes'][0]['primitives'][0].keys(),flush=True)
        return dict(page=src,name=soup.find('h1').get_text(),license='CC0-1.0',url=uri,bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    with ThreadPoolExecutor(3)as pool:
        for k,z in zip(names,pool.map(grab,names)):
            saved[k]=z;FILE.write_text(json.dumps(saved,indent=1,ensure_ascii=False),'utf8')
if __name__=='__main__':obtain(sys.argv[1:]or FILES)


def source(k):
    raw=(MODELS/(k+'.glb')).read_bytes()
    n=int.from_bytes(raw[12:16],'little')
    doc=json.loads(raw[20:20+n])
    buf=memoryview(raw)[28+n:]
    def read(index):
        q=doc['bufferViews'][index];n=q.get('byteOffset',0)
        return buf[n:n+q['byteLength']]
    def acc(j):
        a=doc['accessors'][j]
        count={'VEC2':2,'VEC3':3,'SCALAR':1}[a['type']]
        fmt={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        return np.frombuffer(read(a['bufferView']),fmt,offset=a.get('byteOffset',0),count=a['count']*count).reshape(a['count'],count)
    m=doc['meshes'][0]['primitives'][0]
    a=m['attributes'];tri=acc(m['indices']).reshape(-1,3)
    p=acc(a['POSITION'])[:,[2,0,1]].astype(float)
    n=acc(a['NORMAL'])[:,[2,0,1]].astype(float)
    uv=acc(a['TEXCOORD_0']).astype(np.float32)
    src=read(doc['images'][doc['textures'][0]['source']]['bufferView'])
    return p,n,tri,uv,src
@lru_cache(None)
def model(k):
    import cv2
    p,n,tri,uv,src=source(k)
    tex=cv2.imdecode(np.frombuffer(src,np.uint8),cv2.IMREAD_COLOR)[:,:,::-1].copy()
    p[:,2]-=np.min(p[:,2])
    p*=[1.774,1.651,1.775,1.643,1.738,1.745,1.668][FILES.index(k)]/np.max(p[:,2])
    # 基准中心取骨盆和双踝中间，消除鞋面多边形数量不等的偏置。
    p[:,1]-=.5*(np.percentile(p[:,1],.4)+np.percentile(p[:,1],99.6))
    p[:,0]-=np.median(p[(.27<p[:,2])&(p[:,2]<.54),0])
    if FILES.index(k) in (0,4,6):
        from sleevecut import open_seam
        p,n,tri,uv=open_seam(p,n,tri,uv,FILES.index(k))
    return p,n,tri,uv,tex
def sample(tex,coords):
    h,w=tex.shape[:2];ij=(np.clip(coords,0,.999999)*[w,h]).astype(int)
    return tex[ij[...,1],ij[...,0]].astype(np.float32)


def marker(sc,key,index,base='近景同学',zone='学生',posed=None,moving=False,**tags):
    from automotive import finish,finalize
    k=FILES[index]
    sc.info['garments']=FILES
    p,n,tri,coords,tex=model(k)
    colors=sample(tex,coords[tri])
    if posed is not None:
        p,n=posed[:,:3],posed[:,3:]
    g=sc.new(key,zone,base,template=True,asset=k,**tags)
    attr=finish(g,'fabricRGB',p[tri],n[tri],colors)
    finalize(g,[attr])
    uv=coords[tri[:,[0,1,2,2]]]
    g.mesh.outfit=np.dstack((uv,np.full(uv.shape[:2],-1.-index)))
    return g
def probe(folder='MensA'):
    from render import Renderer,save
    sc=Scene()
    for i in range(len(FILES)):
        t=marker(sc,'S'+str(i),i)
        for j,a in enumerate([-90,90,20,-35]):
            sc.instance('S'+str(i),i*5+(j-1.5)*1.053,0,.004,a)
    g=sc.new('ground','t','地面');g.box(-200,-200,-1,200,200,.0,'paver')
    sc.save('近景试衣')
    r=Renderer('近景试衣',(1280,720),shsize=4096,near=3072,reflect=0.,ao=25,street=0.,dome=1024,probes=0,planar=0)
    for i in range(len(FILES)):
        goal=(i*5,.0,.898)
        r.bake(1,goal,24.)
        save(CACHE/folder/f'front{i}.jpg',r.frame(((i*5-.021,-6.214,1.47),goal,46.),0.,16))
        r.note(i,r.ctx.error)

