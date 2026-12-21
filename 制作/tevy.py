"""仅选用标明 CC0-1.0、尺寸为米的固定版本，校验原模型散列。与影片一起保存来源。"""
from geo import ROOT,OUTPUT,CACHE
import json,hashlib,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests
MODELS=OUTPUT/'部件'
NOTE=MODELS/'来源.json'
TARGET={'family-sedan':2,'suv':1,'estate-car':1,'hatchback':1,'family-minivan':2,'motor-scooter':2,'city-bicycle':2,'step-through-shopping-bicycle':1,'delivery-scooter':2,'casual-walker':1,'cyclist':1,'park-bench':1,'street-gully-grate':0}
def obtain(items):
    source='https://tevy.dev'
    MODELS.mkdir(exist_ok=True)
    catalog=CACHE/'tevy.models.json'
    if not catalog.exists():
        r=requests.get(source+'/models.json',timeout=60)
        r.raise_for_status();catalog.write_bytes(r.content)
    models={x['slug']:x for x in json.loads(catalog.read_bytes())['models']}
    manifest=json.loads(NOTE.read_bytes()) if NOTE.exists() else {}
    def fetch(pair):
        name,lod=pair
        assert name in models
        m=models[name]
        assert m['license']=='CC0-1.0' and m['units']=='meters' and m['up']=='+Y'
        f=next(f for f in m['files'] if f['lod']==lod)
        addr=source+f['path']
        dest=MODELS/(name+'.glb')
        if dest.exists() and hashlib.sha256(dest.read_bytes()).hexdigest()==f['sha256']:d=dest.read_bytes()
        else:
            r=requests.get(addr,timeout=25);r.raise_for_status();d=r.content
            assert len(d)==f['bytes'] and d[:4]==b'glTF' and hashlib.sha256(d).hexdigest()==f['sha256'],name
            dest.write_bytes(d)
        print(name,len(d),flush=True)
        return dict(site=source+'/models/'+name,name=m['name'],license=m['license'],url=addr,version=m['version'],units=m['units'],date=m['updated'],**f)
    with ThreadPoolExecutor(3)as ex:
        for k,f in zip(items,ex.map(fetch,items.items())):manifest[k]=f
    NOTE.write_text(json.dumps(manifest,indent=2,ensure_ascii=False),'utf8')
def unpack(items):
    subprocess.run(['node',str(ROOT/'制作/unmesh.mjs'),*[str(MODELS/(k+'.glb')) for k in items]],check=True,cwd=ROOT)
if __name__=='__main__':obtain(TARGET)
