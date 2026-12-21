"""西翼院落补植。只在总图内的草地补园林层，保留既有路口、树池和通行净距。
棕榈行次据 T1 和福万A04 拟配，树种仅代表外形近似。
"""
from geo import *
from baseplan import SITE
from teaching_wings import local
from anchors import TREES
VEG='16 植物与水生群落'
def phoenix(g,i):
    # 羽状复叶，轴线向外下弯。羽片由掌根向叶尖逐渐变窄，沿羽轴混合破损、枯黄和幼叶。
    rng=random.Random(141300+i*3269)
    u=rng.uniform
    H,r,R,leaves=[(5.953,.272,3.836,46),(5.246,.316,3.392,48),
          (5.467,.253,3.804,51),(6.219,.285,3.886,42),(5.579,.334,3.661,52)][i]
    X,Y=u(-.32,.27),u(-.41,.32)
    def center(z):
        t=z/H
        return (X*t*t+.075*sin(t*3.82),Y*t+.071*sin(t*5.631),z)
    def rad(z):
        return r+.133*max(.0,1-z/.86)+.134*max(.0,1-(H-z)/1.296)+.016*sin(z*2.19)
    q=center(-.27)
    for j,z in enumerate(np.linspace(.033,H,39+i*2)):
        g.rod(q,center(z),rad(q[2]),rng.choice(['bark4','bark3','wetbark','bark4','bark']),12,rad(z)-.012)
        if j%3:g.rod(center(z-.018),center(z+.009),rad(z)+.012,'bark5',12,rad(z)+.006)
        q=center(z)
    for j in range(174):
        az=j*2.39996+u(-.082,.096)
        z=H-2.872+j*.01631+u(-.051,.044)
        if (j<79 and rng.random()<.331)or rng.random()<.089:continue
        def scale(a,h,w):
            x,y,_=center(z+h)
            return x+cos(a+az)*(rad(z)+w),y+sin(a+az)*(rad(z)+w),z+h
        m=rng.choice(['bark5','bark4','wetbark','bark2','slip'])
        p=scale(u(-.043,.062),u(-.052,.089),u(.037,.129)*(.29+j/174))
        a,b,c,d=scale(-.332,.02,.001),scale(-.027,-.164,-.011),scale(.292,-.017,.002),scale(.016,.132,.006)
        for x,y in ((a,b),(b,c),(c,d),(d,a)):g.tri(x,y,p,m)
    for j in range(20):
        a=j*2.3995;d=u(.482,.918)
        x,y,z=center(H-.15-j*.036)
        g.rod((x,y,z-.326),(x+d*cos(a),y+d*sin(a),z+u(-.671,.143)),.134,rng.choice(['bark4','slip','bark5']),6,.087)
    return fronds(g,center,H,R,leaves,rng)

def fronds(g,center,H,R,n,rng):
    u=rng.uniform
    total=0
    for j in range(n):
        f=(j+.59)/n
        older=j<5;droop=j<11
        angle=j*2.39995+u(-.293,.317)
        ca,sa=cos(angle),sin(angle)
        X,Y,Z=center(H-.492+.822*f+u(-.108,.13))
        L=(.587+.454*sin(pi*min(1.,f*1.087))-.29*f**3)*R*u(.87,1.15)
        apex=2.514+1.131*f+u(-.69,.701)
        drop=4.294*(1.-f)**.837+.671+u(-.689,.588)+.139*cos(angle*2.299)
        if older:apex-=.897;drop-=.563
        if f>.881:apex-=.486*(f-.881)*8.97
        dev=u(-.438,.418);wag=u(-.24,.212)
        def axis(t):
            d=.016+t*L
            l=dev*t*t*1.317+wag*sin(pi*t)+.131*cos(angle*3.7)*sin(t*4.462)
            return X+d*ca-l*sa,Y+d*sa+l*ca,Z+t*(apex-drop*t)
        # 同一组折线采样，羽片基部与轴不留缝。
        seg=11
        nodes=[axis(j/seg)for j in range(seg+1)]
        for k,(p,q)in enumerate(zip(nodes,nodes[1:])):
            g.rod(p,q,.087-.077*k/seg,'slip' if older else 'frond3'if f>.55 else 'frond2',5,.087-.077*(k+1)/seg)
        tone=rng.choice(['frond','frond','frond2','green'] if f<.736 else ['frond2','frond3','frond2'])
        if older and rng.random()<.668:tone=rng.choice(['slip','bark3','fallen2','frond'])
        count=round(38+11*L)
        fold=u(.27,1.05);shade=u(-.238,.271)
        for side in (-1,1):
            roll=u(-.517,.546)
            tear=u(.36,.91);widthTear=u(.024,.147) if rng.random()<(.86 if droop else .391)else .0
            for a in range(count):
                if rng.random()<(.218 if droop else .051):continue
                t=.127+.861*(a+.433+u(-.411,.419))/count
                k=int(t*seg)
                x,y,z=lerp(nodes[k],nodes[k+1],t*seg-k)
                # 以小叶基部与叶轴夹角控制蓬松度，保留水平方向的纹理变化。
                length=.976*u(.721,1.143)*sin(pi*max(.005,t-.056))**.628*(1.-.305*f)
                if abs(t-tear)<widthTear:length*=u(.08,.43)
                if older:length*=u(.412,.92)
                stretch=u(.15,.66)+.274*t+.15*sin(t*9.+roll*2)
                sp=side*u(.372,.897)*(.91+.18*sin(14.11*t+side*roll))
                width=(.008+.011*length)*u(.722,1.24)
                tilt=atan2(apex-2*drop*t,L)
                lg=length*stretch*cos(tilt);vz=length*stretch*sin(tilt)
                twist=u(-.15,.11)+.18*sin(a*.592+side*.741)+roll
                hang=length*(u(.178,.634)+.162*(1.-f)+.19*sin(7.*t+side*.737))
                if older:hang+=.218
                def pt(v,w):
                    along=v*lg+w*width+.063*twist*sin(pi*v)
                    off=sp*length*v*(1.242-.249*v)+.063*(.74+v)*twist*v*v
                    lift=length*(.211+.299*twist+.154*fold)*sin(v*2.932+shade*v)+vz*v-hang*v*v+.026*w*twist
                    return x+along*ca-off*sa,y+along*sa+off*ca,z+lift
                c=tone if rng.random()>.159 else ('frond2' if f>.599 else 'frond')
                v1=pt(.382,-1.);v2=pt(.382,1.)
                g.quad(pt(.0,-.423),pt(.0,.423),v2,v1,c)
                tail=pt(.733,.591);rear=pt(.733,-.591)
                g.quad(v1,v2,tail,rear,c)
                tip1=pt(.908,-.28);tip2=pt(.908,.28)
                g.quad(rear,tail,tip2,tip1,c)
                g.tri(tip1,tip2,pt(1.,.0),c if rng.random()>.011 else 'fallen')
                total+=1
    return total

def old_rows(sc):
    # 参照点位于园路、草地中的既有根位。保留原模型中每一项缩放、风相、转角和位置。
    targets=[
        ('T03',77.10,-44.80,3),('T03',75.09,-35.09,0),('T03',73.58,-25.88,4),('T03',72.55,-16.50,2),
        ('T03',71.54,-6.84,1),('T03',75.35,-.35,3),('T03',72.34,11.99,2),('T03',73.35,20.90,4),
        ('T02',51.75,-24.98,5),('T02',40.82,-15.40,6),('T02',50.07,7.27,7),
        ('T02',50.59,21.62,8),('T03',51.74,-8.73,9),
        ('T03',81.11,2.35,10),('T03',81.51,9.51,11),('T03',90.18,3.8,12)]
    tx=defaultdict(list)
    for name,x,y,tid in targets:
        a,b=local(name).p(x,y)
        selected=[]
        for key,m in sc.mesh.items():
            if m.meta.get('plant')not in TREES:continue
            for j,v in enumerate(m.inst):
                if abs(v[0]-a)+abs(v[1]-b)<.039:selected.append((key,j,v))
        if not selected:continue
        assert len(selected)==1
        key,j,v=selected[0];sc.mesh[key].inst.pop(j)
        tx[tid].append((key,v))
    return tx
def canopy(sc,records):
    from shoretrees import form_tree
    tx={};cnt=0
    # 三翼同侧可见的树群较高。广场一侧接矮乔木，主视线下保留冠间空隙。
    recipes=[
      ('banyan',.462,2.234,6.912,16.944,73,9),('camphor',.379,2.725,6.366,13.907,-31,9),
      ('banyan',.339,1.721,5.992,12.791,184,10),('camphor',.367,2.697,6.354,15.466,128,9),
      ('banyan',.315,2.419,5.016,11.796,-46,9),
      ('mango',.241,1.328,2.382,5.382,-67,6),('casia',.232,1.681,3.114,6.278,148,6),
      ('camphor',.236,1.563,3.022,5.532,221,7)]
    for idx,rows in sorted(records.items()):
        kind='palm' if idx<5 else recipes[idx-5][0]
        tag=('PalmWing' if idx<5 else 'CrownWing')+str(idx)
        g=sc.new(tag,VEG,('福万广场 · 羽叶棕榈 'if idx<5 else '西翼庭院 · 实景树形 ')+str(idx+1),template=True,style=3 if idx<5 else 1,plant=kind)
        if idx<5:cnt+=phoenix(g,idx)
        else:
            v=rows[0][1]
            t=sc.new(tag+'_end',VEG,'西翼庭院 · 梢叶 '+str(idx+1),template=True,style=13,plant='terminal',parent=tag)
            form_tree(g,t,kind,(kind,*v[:2],*recipes[idx-5][1:]),616266+idx*3367,v[3])
            t.mesh.bake()
        g.mesh.bake()
        g.mesh.inst=[v for key,v in rows]
        tx[tag]=[key for key,v in rows]
    sc.info['wingTransfer']=tx
    return cnt
def yardsoil(sc,st):
    from stepclear import scene_rows
    from midcourt import exclusion
    from placement import collider,candidates,box2d,obstacle
    from scipy.spatial import cKDTree
    region=rect(-313,-92,-70,217)
    targets=union([local(k).poly(rect(-58.,-39.,58.,37.))for k in ('T01','T02','T03','T05')]+[
        local('T03').poly(rect(70.,-46.,95.,21.))])
    from midcourt import F
    targets=targets.union(F.poly(rect(-47.23,-39.,57.5,42.)))
    scope=region.intersection(SITE).intersection(targets)
    no=union([st.road,st.built,st.lakes,st.apron,st.track,st.parking.buffer(.291),*st.custom,*getattr(st,'citypave',[]),
              *(p for _,p in exclusion())])
    zone=scope.difference(no.buffer(.188,quad_segs=2))
    verts=[]
    mats=list(map(mat,'step paver pavement stoneGrey tile slate plaza granite curb plinth asphaltlight road'.split()))
    for k,v,c in scene_rows(sc):
        q=v[np.isin(c,mats)&(np.ptp(v[:,:,2],axis=1)<.007)&(v[:,0,2]>-.1)&(v[:,0,2]<6.8)&(v[:,:,0].min(1)<-68)&(v[:,:,0].max(1)>-315)&(v[:,:,1].min(1)<219)&(v[:,:,1].max(1)>-94)]
        if len(q):verts.extend(sh.polygons(q[:,:,:2]))
    for k,m in sc.mesh.items():
        if not(collider(k)or candidates(k)):continue
        for v in m.inst:
            if not (-315<v[0]<-68 and -94<v[1]<219 and v[2]<1.92):continue
            verts.append((box2d if candidates(k)else obstacle)(k,v)[0])
    hard=sh.STRtree(verts)
    sh.prepare(zone)
    return zone,hard
def available(pts,zone,hard,gap):
    good=np.flatnonzero(sh.contains_xy(zone,*pts[:,:2].T))
    if not len(good):return good
    idx=hard.query(sh.points(pts[good,:2]),predicate='dwithin',distance=gap)[0]
    keep=np.ones(len(good),bool)
    keep[idx]=False
    return good[keep]

def roots(sc):
    return np.array([v[:2] for m in sc.mesh.values() if m.meta.get('plant')in TREES for v in m.inst if -324<v[0]<-62 and -99<v[1]<215])
def groves(sc,zone,hard):
    from midcourt import F
    from shoretrees import form_tree
    from scipy.spatial import cKDTree
    trees=roots(sc)
    areas=zone.buffer(-.984,quad_segs=3)
    sh.prepare(areas)
    used=[]
    # 设定候选中心而非强制落位。建筑、地面覆盖、车辆等发生局部改动时，在同一草地内小范围择位。
    for n,(name,a,b,kind,r,fork,R,h,ang,k) in enumerate([
        ('T03',23.51,-25.109,'camphor',.29,2.691,4.43,12.762,97,8),
        ('T03',-43.57,17.39,'banyan',.304,1.974,4.71,11.547,47,9),
        ('T04',-21.446,25.27,'mango',.265,2.268,4.36,9.818,83,7),
        ('T04',-37.316,-26.696,'camphor',.326,2.886,4.791,12.356,200,9),
        ('T01',24.734,14.873,'mango',.238,1.96,3.63,10.355,56,7),
        ('T01',-37.537,17.887,'casia',.234,2.876,3.902,12.472,193,7),
        ('T02',-30.19,16.772,'banyan',.341,1.687,5.026,11.795,114,9),
        ('T05',7.732,16.367,'camphor',.269,2.445,4.086,11.428,21,7)]):
        f=F if name=='T04'else local(name)
        base=np.array(f.p(a,b))
        idx=np.arange(1048)
        t=idx*2.399963;s=5.717*np.sqrt(idx/len(t))
        xy=base+np.column_stack([s*np.cos(t),s*np.sin(t)])
        xy=xy[available(xy,areas,hard,1.228)]
        if not len(xy):continue
        sep=cKDTree(trees).query(xy)[0]
        score=np.minimum(8.862,sep)-.379*np.linalg.norm(xy-base,axis=1)
        i=np.argmax(score)
        if sep[i]<5.62:continue
        x,y=xy[i]
        key='GroveWing'+str(n)
        g=sc.new(key,VEG,'教学楼林间 · '+name+' '+str(n+1),template=True,style=1,plant=kind)
        t=sc.new(key+'_end',VEG,'教学楼林间 · 末梢 '+str(n+1),template=True,style=13,plant='terminal',parent=key)
        form_tree(g,t,kind,(kind,x,y,r,fork,R,h,ang,k),53781+64221*n,f.a)
        g.mesh.bake();t.mesh.bake()
        # 两株靠边的长枝朝前庭发展，风摆时保留沿桥的净距。枢轴和树池位置不变。
        da={4:141.,0:42.}.get(n,0.)
        s=.969 if da else 1.
        sc.instance(key,float(x),float(y),-.131,f.a+da,(s,s,1.),31.17+n*2.886)
        trees=np.vstack([trees,[x,y]])
        used.append((key,kind,[round(float(t),4)for t in (x,y,sep[i])]))
    return used
def understory(sc,zone,hard):
    from scipy.spatial import cKDTree
    points=roots(sc)
    sh.prepare(zone)
    close=cKDTree(points)
    rng=random.Random(9531202);u=rng.uniform
    xy=[];seeds=[]
    # 低枝集中在林下及两处建筑夹角。保留草坪，不在林隙中均匀布点。
    spread=np.array([(x,y)for x,y in points if zone.distance(Point(x,y))<1.59])
    f=local('T03')
    for j,(x,y) in enumerate(spread):
        xx,yy=f.local(x,y)
        lawn=71.<xx<96. and -48.<yy<23.
        chance=rng.random()
        if not lawn and chance<.306:continue
        rot=u(.0,tau)
        size=u(.638,1.386)
        d=u(.351,1.703)
        for i in range(23 if lawn else 15 if chance>.58 else 9):
            a=rot+rng.gauss(0.,1.082)
            radius=.442+abs(rng.gauss(1.027*d,.613))
            xy.append((x+radius*cos(a),y+radius*sin(a)))
            seeds.append((j,size,lawn,rot))
    xy=np.array(xy)
    rings=zone.buffer(-.143,quad_segs=2)
    sh.prepare(rings)
    valid=available(xy,rings,hard,.471)
    count=defaultdict(int)
    close0=close.query(xy)[0]
    source_keys=set()
    taken=[]
    rootzone=sc.new('T09Soil','14 园林','教学区 · 根颈、落叶和裸土边缘',kind='environment',src='T1+M',check='林下覆盖程度据照片估计')
    for i in valid:
        x,y=xy[i];group,s,lawn,angle=seeds[i];d=close0[i]
        if d<.316:continue
        r=rng.random()
        if r<.229 and d>1.078:
            # 同一簇花叶颜色趋近，体型随边缘变化。
            name='Boug'+str((group//3+int(r>.192))%6)if lawn or group%6==0 else rng.choice(['Bush','Scrub1','Scrub0','Garden'])
            scale=u(.48,.88)*s
            if not sh.contains_xy(rings,x,y) or zone.boundary.distance(Point(x,y))<.814*scale:continue
            if len(hard.query(Point(x,y),predicate='dwithin',distance=1.23*scale)):continue
            if any(abs(a-x)<.839 and abs(b-y)<.839 and (a-x)**2+(b-y)**2<.48 for a,b in taken):continue
            taken.append((x,y))
            dz=-.151;radius=.593*scale
        else:
            if r<.346:name='BankFern'+str((group+i)%4)
            elif r<.56:name='Mondo'+str((group+i)%5)
            elif r<.736:name='Patch'+str((group+i)%3)
            elif r<.904:name='BankSprout'+str((group+i)%3)
            else:name='GrassB'
            scale=u(.466,.924)*min(1.187,s)
            dz=-.139 if name.startswith(('Bank','Mondo'))else -.157
            radius=.264*scale
        tag='WingLow'+name
        if tag not in sc.mesh:
            old=sc.mesh[name]
            target=sc.new(tag,VEG,'院间丛植 · '+old.name,**old.meta)
            target.mesh.arr=[old.asarray()]
            source_keys.add(name)
        sc.instance(tag,float(x),float(y),dz,u(0,360),(scale*u(.883,1.174),scale*u(.828,1.102),scale*u(.758,1.251)),u(1.,178.))
        count[name]+=1
        if r<.386 or i%21==0:
            y0=radius*u(.616,1.188)
            pts=[]
            for j in range(16):
                a=tau*j/16.; rr=u(.782,1.221)
                pts.append((x+rr*radius*cos(a),y+rr*y0*sin(a)))
            patch=Polygon(pts).intersection(zone)
            if not patch.is_empty:rootzone.polygon(patch,-.122+(i%7)*.0011,rng.choice(['mulch','piece','natural','wetedge']))
        for j in range(2 if r<.613 else 0):
            X=x+u(-.472,.509);Y=y+u(-.417,.464)
            if not sh.contains_xy(zone,X,Y):continue
            tag0='TuftEast'+str((j+i)%8)
            sc.instance(tag0,X,Y,-.129,u(0.,360),u(.661,1.284),u(.0,117.))
            count['草芽']+=1
            for a in range(rng.randrange(1,5)):
                x1,y1=X+u(-.234,.234),Y+u(-.233,.233)
                z=-.118+u(-.006,.012)
                t=rootzone.at(x1,y1,u(0.,360))
                l,w=u(.053,.161),u(.014,.04)
                tone=rng.choice(['fallen','fallen2','mulch','slip','wetbark','bark5'])
                for side in (1,-1):
                    t.quad((0.,.0,z),(.474*l,side*w,z+.009),(l,side*w*.158,z+.004),(.585*l,.0,z-.002),tone)
                count['落叶']+=1
    return dict(count)
def plant(sc,st):
    from botany import tie
    records=old_rows(sc)
    leaflets=canopy(sc,records)
    zone,hard=yardsoil(sc,st)
    extra=groves(sc,zone,hard)
    tie(sc)
    patches=understory(sc,zone,hard)
    # 西二车坪灌木保持根位，修去遮住另一层小草和石沿的旺长顶梢。
    f=local('T02')
    for key in ('WingLowScrub0','WingLowBush'):
        m=sc.mesh[key]
        for i,v in enumerate(m.inst):
            x,y=f.local(*v[:2])
            if 47.9<x<50.2 and 4.61<y<8.461:
                m.inst[i]=(*v[:4],v[4]*.747,v[5]*.83,v[6]*(.438 if y<6.1 else .63),v[7])
    from teaching_verge import groundedge
    groundedge(sc,hard)
    sc.info['teachingGrove']=dict(保留原根位=sum(map(len,records.values())),羽片原型数=leaflets,补植树及到原树最近米=extra,花草=patches)
    sc.note('公共教学区·院落',sc.info['teachingGrove'])

