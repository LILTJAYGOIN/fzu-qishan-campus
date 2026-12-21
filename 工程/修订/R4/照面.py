"""以 R3 固定机位和遮挡体检查入画时刻。R4 的改动不涉及建筑遮挡面。"""
from pathlib import Path
import numpy as np,sys,zipfile,json,math
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE.parent/'R3'))
import 视野 as project
QA=ROOT/'核验/修订/R4';FILE=QA/'视野.npz'
def pts(z,k,j):
    from 湖岸 import arr
    x,y,h,a,sx,sy,sz,_=arr(z,k+'_i')[j]
    v=(arr(z,k+'_p')*np.array([sx,sy,sz])).reshape(-1,3)
    s,c=math.sin(math.radians(a)),math.cos(math.radians(a))
    return v@np.array([[c,s,0],[-s,c,0],[0,0,1.]])+[x,y,h]
def prepare():
    from 湖岸 import arr,local,QA,PRIOR,MODEL,sha,REPORT,read,A,B,F
    data=read(REPORT)
    assert sha(PRIOR)==data['基准'] and sha(MODEL)==data['新网格']
    with np.load(project.CACHE)as source:rows=source['rows']
    assert rows.shape==(9960,24)
    groups={}
    def slim(k,v,s):
        v=np.asarray(v)
        _,j=np.unique(np.floor(v/s).astype('i4'),axis=0,return_index=True)
        groups[k]=v[j];print(k,len(j),flush=True)
    with zipfile.ZipFile(MODEL)as z,zipfile.ZipFile(PRIOR)as old:
        for key,tag in [('Pk05','岸路'),('Mob1','停车')]:
            v=arr(z,key+'_p')[len(arr(old,key+'_p')):]
            dots=[]
            for q in v:
                if q[:,2].max()<0:continue
                for r in (q[[0,1,2]],q[[2,3,0]]):
                    m=math.ceil(np.linalg.norm(r[1]-r[0])/.77)+1
                    n=math.ceil(np.linalg.norm(r[2]-r[0])/.77)+1
                    u=np.linspace(0,1,m)[:,None,None];w=np.linspace(0,1,n)[None,:,None]
                    p=r[0]+u*(r[1]-r[0])+(1-u)*w*(r[2]-r[0])
                    dots.extend(p.reshape(-1,3))
            if key=='Mob1':
                dots.extend([F.p(x+.129*(y-45),y,.078) for x in np.linspace(58,61,10) for y in np.linspace(40.1,51.,41)])
            slim(tag,dots,.358)
        tree=[]
        for item in data['核对']['避让']['位置']:
            k,j=item['原型'],item['序号']
            for src in (old,z):
                for key in (k,k+'_end'):
                    if key+'_i.npy' in src.namelist():tree.append(pts(src,key,j))
        slim('让道树丛',np.concatenate(tree),.832)
    with FILE.open('xb')as f:np.savez_compressed(f,rows=rows,**groups)
def test():
    project.QA=QA;project.CACHE=FILE
    project.coverage()
if __name__=='__main__':
    if '候选' in sys.argv:prepare()
    else:test()
