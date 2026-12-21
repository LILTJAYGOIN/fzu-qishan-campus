"""R4。益清湖的弧堤、亭前步道和北院停车排。以 R3 整包为基准，未更改建筑及摄影机。"""
from pathlib import Path
import sys,json,io,zipfile
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent/'R3'),str(ROOT/'制作')]
from 收边 import arr,local,sha,serial,read,save,MODEL as PRIOR,REPORT as PREVIOUS
from geo import Scene,Frame,base,xy,Point,LineString,Polygon,rect,mat,np,sh,polygons
from scipy.interpolate import CubicSpline
from yiqing import contour
QA=ROOT/'核验/修订/R4'
MODEL=ROOT/'工程/qishan_R4.zip'
REPORT=QA/'园路核对.json'
F=base(265.,565.)
A=Frame(*xy(344.108,480.9))
B=Frame(-141.,415.)
def plaza(z,k,f,m='paver'):
    a=local(arr(z,k+'_p'),f)
    ids=arr(z,k+'_m')
    ok=(ids==mat(m))&(np.ptp(a[:,:,2],axis=1)<.001)&(a[:,0,2]>.0)&(a[:,0,2]<.12)
    return sh.union_all([Polygon(p[:,:2]) for p in a[ok] if np.linalg.norm(p[:,:2],axis=1).min()<90])
def paths(z):
    sc=Scene();g=sc.new('Pk05','','')
    rec={};patch={}
    top=local(arr(z,'Pk05_p'),A)[0]
    assert np.isclose(top[1,2],.022) and np.allclose(top[2,:2],-top[1,:2],atol=.00005)
    # 按弧堤末格的切线和路幅接入圆厅散水。末端缘石逐渐放低。
    tangent=top[1,:2]/np.linalg.norm(top[1,:2])
    along=np.array([-tangent[1],tangent[0]])
    apron=plaza(z,'Pk07',A)
    join=LineString([(0,0),along*4])
    gap=join.intersection(apron).distance(Point(0,0))
    assert 2.31<gap<2.43
    pts=np.array([along*x for x in (0.,.52,1.21,1.91,2.32,2.58,2.84)])
    verts=np.outer([.879,.896,.947,1.,1.12,1.24,1.33],tangent)
    shore=B.local(*Frame(*xy(326.16,493.77),7.18).p(0,13.98))
    # 引桥端沿原有方向，绕过两侧树干，接到圆厅西边的连续铺地。
    p=np.array([shore,(-1.33,1.45),(-1.34,4.28),(-.81,7.22),(-.19,9.55),(.26,11.88),(1.89,14.18),(3.31,16.17),(3.76,17.53)])
    dist=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    spl=CubicSpline(dist,p,axis=0,bc_type=((1,[-.12499,.99216]),(1,[.182,.9834])))
    ts=np.linspace(0,dist[-1],33);slope=spl(ts,1);slope/=np.linalg.norm(slope,axis=1,keepdims=True)
    norm=np.column_stack((slope[:,1],-slope[:,0]))
    normals=norm*np.interp(ts,[0,2.7,12,dist[-1]],[1.26,1.064,1.061,1.235])[:,None]
    for name,f,c,n,cap in [('弧堤',A,pts,verts,.022),('亭前',B,spl(ts),normals,.039)]:
        foot=g.at(f.x,f.y)
        left=c-n;right=c+n
        # 末格斜收进铺地，施工缝小于一厘米。边石按步道宽度收边。
        if name=='亭前':
            left[0],right[0]=[B.local(*Frame(*xy(326.16,493.77),7.18).p(x,13.98)) for x in (-1.26,1.26)]
            assert left[-1,1]>left[-2,1] and right[-1,1]>right[-2,1]
        else:left[0]=top[2,:2];right[0]=top[1,:2]
        cross=np.linspace(0.,1.,len(c))
        def at(i,q,h):return (*((1-q)*left[i]+q*right[i]),h)
        ht=cap+(.028-cap)*cross
        curb=np.maximum(ht+.006,(.107 if name=='弧堤' else .051)+(.028-(.107 if name=='弧堤' else .051))*np.clip((cross-.50)*2.6,0,1))
        for i in range(len(left)-1):
            j=i+1
            assert sh.is_ccw(sh.LinearRing([left[i],right[i],right[j],left[j]])) and Polygon([left[i],right[i],right[j],left[j]]).is_valid
            foot.quad(at(i,0,ht[i]),at(i,1,ht[i]),at(j,1,ht[j]),at(j,0,ht[j]),'paver')
            for edge,inside in ((0,.076),(1,.924)):
                ost=0 if edge==0 else 1
                a,b=(edge,inside) if not ost else (inside,edge)
                foot.quad(at(i,edge,-.184),at(j,edge,-.184),at(j,edge,curb[j]),at(i,edge,curb[i]),'stoneGrey')
                if cross[i]<.81:
                    foot.quad(at(i,a,curb[i]),at(i,b,curb[i]),at(j,b,curb[j]),at(j,a,curb[j]),'curb')
                    foot.quad(at(i,inside,ht[i]),at(j,inside,ht[j]),at(j,inside,curb[j]),at(i,inside,curb[i]),'slate')
            if (name=='亭前' and i%5==2) or (name=='弧堤' and i==2):
                u,v=at(i,.084,ht[i]+.004),at(i,.916,ht[i]+.004)
                delta=tuple(np.array([*(c[j]-c[i]),0.])*.056)
                foot.quad(u,v,tuple(np.add(v,delta)),tuple(np.add(u,delta)),'slate')
        support=plaza(z,'Pk07',f)
        poly=Polygon(np.vstack([left,right[::-1]]))
        assert poly.is_valid and support.buffer(.006).covers(LineString([left[-1],right[-1]]))
        world=f.poly(poly)
        assert contour().intersection(world).area<.001
        patch[name]=world
        rec[name]=dict(长度=round(LineString(c).length,3),接入面积=round(poly.intersection(support).area,4),
                       水域重合=round(contour().intersection(world).area,5),终点=list(map(float,f.p(*c[-1]))))
    rec['弧堤']['原缺口中心线']=round(gap,3)
    return g.mesh.asarray(),patch,rec
def parking(z):
    sc=Scene();g=sc.new('Mob1','','',F);road=sc.new('Rd01','','',F)
    # 北院支路。沿用原有的路肩内外两条直线，保留原车道宽度。
    pp=arr(z,'Rd01_p');mm=arr(z,'Rd01_m')
    v=local(pp,F)
    def edge(i):
        a,b=v[i,:2,:2]
        return lambda y:float(a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]))
    lip=edge(31107);inside=edge(31126)
    assert abs(lip(45.5)-inside(45.5)-1.744)<.035
    lower,upper=41.72,49.32
    area=Polygon([(-5.24,43.33),(-4.61,42.67),(53.3,42.67),(55.4,42.58),(56.73,42.24),(57.35,41.93),(inside(lower)+.13,lower),
                  (inside(upper)+.13,upper),(57.39,49.09),(56.2,48.64),(54.55,48.45),(-4.77,48.45),(-5.24,47.87)])
    assert area.is_valid
    # 角部压向人行道下方的部分与支路内边逐坐标截齐。
    boundary=Polygon([(-15,39),(inside(39),39),(inside(51),51),(-15,51)])
    strip=area.intersection(boundary)
    g.prism(strip,-.18,.032,'plinth','road2')
    kerb=LineString([(-5.,42.9),(-5.3,43.26),(-5.3,47.92),(-4.8,48.536),(54.55,48.536),(56.2,48.731),(57.39,49.18)])
    kerb2=LineString([(39.18,42.593),(53.25,42.593),(55.37,42.495),(56.7,42.165),(57.3,41.849)])
    for side in [kerb,kerb2]:g.prism(side.buffer(.079,cap_style='flat',join_style='round'),-.128,.139,'stoneGrey','curb')
    for x in [-2.4,15.3,34.11,55.25]:
        g.flat(x-.411,48.074,x+.41,48.399,.037,'slate')
        for j in range(13):g.flat(x-.367+j*.058,48.1,x-.345+j*.058,48.346,.041,'iron')
    # 自行车棚前沿朝向南侧人行道。现有铺地至车棚的草带留一条连续入口。
    bike=Polygon([(-.39,26.81),(16.5,26.81),(16.48,28.08),(17.21,29.51),(-.81,29.51),(-.41,28.67)])
    g.prism(bike,-.143,.029,'plinth','paver')
    foot=plaza(z,'Pk07',F)
    lots=plaza(z,'Mob1',F,'concrete')
    assert foot.intersection(bike).area>1 and lots.intersection(bike).area>1
    assert lots.intersection(strip).area>60
    # 原道路网不动。保留支路内侧人行道和路缘石的面材，只让入口随坡道沉下。
    ids=[31062,31063,31064,31077,31079,31107,31126,38829,38847,38850]
    assert [int(mm[i])for i in ids]==[mat('paver')]*5+[mat('plinth')]*2+[mat('curb')]*3
    def cut(poly,level,sg):
        pts=[]
        for a,b in zip(poly,poly[1:]+poly[:1]):
            x=(a[1]-level)*sg;y=(b[1]-level)*sg
            if x>=0:pts.append(a)
            if x*y<0:pts.append(a+(b-a)*(x/(x-y)))
        return pts
    def height(p,i):
        x,y,h=p
        front=np.clip((x-inside(y))/(lip(y)-inside(y)),0.,1.)
        strength=np.clip(min((y-(lower-1.52))/1.52,(upper+1.52-y)/1.52),0.,1.)
        if h>0:
            profile=.032-.094*front if mm[i]!=mat('curb') else .038-.091*front
            h=h*(1.-strength)+profile*strength
        return x,y,h
    for i in ids:
        quad=list(v[i,:3] if np.array_equal(v[i,2],v[i,3]) else v[i])
        y=[-1,lower-1.52,lower,upper,upper+1.52,100]
        for a,b in zip(y,y[1:]):
            group=cut(cut(quad,a,1),b,-1)
            p=[height(x,i) for x in group]
            for j in range(2,len(p)):road.tri(p[0],p[j-1],p[j],mm[i])
    # 整行车位的止挡在南，入位沿北侧。车、车棚和标线本身不移动。
    rset=road.mesh.asarray()
    newp=np.concatenate([np.delete(pp,ids,axis=0),rset[0]])
    newm=np.concatenate([np.delete(mm,ids),rset[1]])
    assert len(newp)==len(newm)
    rec=dict(车道宽=round(48.45-42.67,3),接入宽=round(upper-lower,3),入口纵坡=round(.094/(lip(45.5)-inside(45.5)),4),
             车道面积=round(strip.area,2),自行车棚入口面积=round(bike.area,2),路肩分割面=ids,原路肩重建面=int(len(rset[0])))
    return g.mesh.asarray(),(newp,newm),{'车道':F.poly(strip),'棚前':F.poly(bike)},rec
OFFSETS={'banyan4':([84],-3.316,5.83),'camphor2':([111],-1.59,5.13),'broadR1':([5],0.,5.58),
    'Bush':([1524,1525,1526],0.,5.58),'Patch0':([651,652],0.,5.58),'Patch2':([371],0.,5.58),
    'GrassB':([325,326],0.,5.58),'Scrub1':([314],0.,5.58)}
def renew(doc,z):
    edits={};idx={x['key']:x for x in doc['objects']}
    paths_mesh,garden,rec=paths(z)
    for name,shape in garden.items():
        clear=shape.distance(sh.from_wkt(idx['C07']['footprint']))
        assert clear>.48
        rec[name]['距圆厅几何']=round(clear,3)
    lot,street,approach,rec['接入']=parking(z)
    areas={**garden,**approach}
    for k,extra in [('Pk05',paths_mesh),('Mob1',lot),('Rd01',street)]:
        p,m=extra
        if k!='Rd01':
            p=np.concatenate((arr(z,k+'_p'),p))
            m=np.concatenate((arr(z,k+'_m'),m))
        assert np.isfinite(p).all() and p.shape==(len(m),4,3)
        added=rec['接入']['原路肩重建面'] if k=='Rd01' else len(extra[0])
        assert np.min(np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)[-added:])>1.e-8
        low=p.min(axis=(0,1));high=p.max(axis=(0,1))
        idx[k].update(low=low.tolist(),high=high.tolist(),dims=np.round(high-low,3).tolist(),count=len(m))
        idx[k]['props']['check']+=' '+{'Pk05':'沿既有弧堤和引桥接到圆厅铺地。','Mob1':'北院在原停车排北侧补一条通道，补车棚前入口。','Rd01':'北院支路的车位入口做下沉路肩。'}[k]+'接点、材料和宽度为推定。'
        edits[k+'_p.npy']=serial(p);edits[k+'_m.npy']=serial(m)
    lane=areas['车道'];moved=[]
    for k,(ids,dx,dy) in OFFSETS.items():
        old=arr(z,k+'_i');new=old.copy()
        assert not idx[k]['anim']
        for j in ids:
            x,y=F.local(*old[j,:2]);assert lane.contains(Point(*old[j,:2]))
            new[j,:2]=F.p(x+dx,y+dy)
            assert lane.distance(Point(*new[j,:2]))>1.75
            moved.append(dict(原型=k,序号=j,原位置=old[j,:3].tolist(),新位置=new[j,:3].tolist()))
        edits[k+'_i.npy']=serial(new)
        if k+'_end'in idx:
            assert np.array_equal(arr(z,k+'_end_i'),old)
            edits[k+'_end_i.npy']=edits[k+'_i.npy']
    # 检查通行带内的植被根点。树最外层小枝叶与主树保留相同变换和编号。
    total=0;near=[];trees=[]
    scope=sh.union_all(list(areas.values()));sh.prepare(scope)
    for k,ob in idx.items():
        if not ob['instances'] or k.endswith('_end') or ob['props'].get('bulk')in ('car','bike') or ob['anim']:continue
        data=edits.get(k+'_i.npy')
        p=arr(z,k+'_i') if data is None else np.load(io.BytesIO(data))
        js=p[:,2]<1
        assert not sh.intersects_xy(scope,p[js,0],p[js,1]).any(),k
        total+=int(js.sum())
        if ob['props'].get('style')==1:
            for j in np.where(js)[0]:
                if -246.<p[j,0]<-155. and 297.<p[j,1]<405.:trees.append((k,j,p[j,:2]))
    for k,(ids,dx,dy) in list(OFFSETS.items())[:3]:
        for j in ids:
            pos=next(v for x,i,v in trees if x==k and j==i)
            dist=min(float(np.linalg.norm(pos-v))for x,i,v in trees if x!=k or i!=j)
            assert dist>4.2
            near.append([k,j,round(dist,3)])
    rec['避让']=dict(位置=moved,乔木最近间距=near,不相交根点及静态构件=total)
    doc['info']['shorePaths']=rec
    edits['scene.json']=json.dumps(doc,ensure_ascii=False,indent=1).encode('utf8')
    return edits,rec
def build():
    assert sha(PRIOR)==read(PREVIOUS)['新网格']
    assert not MODEL.exists()and not REPORT.exists()
    with zipfile.ZipFile(PRIOR)as z:
        base=json.loads(z.read('scene.json'))
        edits,rec=renew(base,z)
        assert set(edits)<=set(z.namelist())
        for k in ('N01','C03','C07','C06','W09','W10','Car','Bike'):
            assert not any(s.startswith(k) for s in edits)
        with zipfile.ZipFile(MODEL,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=2,allowZip64=True)as dest:
            for path in z.namelist():dest.writestr(path,edits[path] if path in edits else z.read(path))
        with zipfile.ZipFile(MODEL)as dest:
            assert z.namelist()==dest.namelist()
            for path in dest.namelist():assert dest.read(path)==(edits[path] if path in edits else z.read(path)),path
            n=len(z.namelist())-len(edits)
    save(REPORT,dict(基准=sha(PRIOR),新网格=sha(MODEL),程序=sha(Path(__file__)),修改项=sorted(edits),未变项=n,核对=rec,
          保留='所有建筑、湖面、原始道路中心线和车道、停车格、车辆、人物和摄影机不变。原型实例顺序与数量不变。'))
    print(n,'未变',len(edits),'项改动',rec['接入'],rec['避让']['乔木最近间距'],flush=True)
if __name__=='__main__':build()
