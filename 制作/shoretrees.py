"""思勤湖日晷南侧的临水树群。落点继承岸线模型，不改底图坐标。
bird_02、鸟03、hg02 用于判断林隙和树冠疏密。树种、风向偏冠和年龄为生态拟配。
表中 XY 为原点相对米，源模型落点只用于定位，从已有实例继承旋转、三向比例、根脚和风相。
"""
from grow import blade,shift,grow,tau,twig,species,bent
from geo import *
# 源树、XY、树干半径、分叉起始高、冠层半宽、顶高、受光侧方位、骨干枝数
STEMS=[
('camphor1',107.24,-29.37,.167,3.72,3.454,10.2,-22.,5),
('mango1',111.90,-24.02,.218,2.041,4.22,9.92,53.,5),
('mango0',116.87,-18.62,.171,1.541,3.714,8.62,3.,4),
('casia2',108.72,-16.13,.182,3.264,3.81,9.713,112.,6),
('banyan2',117.53,-13.45,.344,1.276,5.392,11.505,-19.,6),
('casia0',111.87,-11.63,.141,3.027,3.683,12.28,62.,4),
('camphor3',116.68,-7.41,.216,2.347,4.219,9.812,19.,5),
('mango5',107.20,-3.99,.199,2.498,3.901,10.78,48.,6),
('casia3',115.61,-.65,.137,1.798,3.224,8.22,-41.,5),
('camphor2',110.94,2.46,.155,2.761,3.895,11.27,-15.,5),
('willow0',111.03,7.13,.192,1.553,4.936,8.583,15.,5)]
def spine(g,form,r,stem,openSide,trunkmat,rng):
    # 根颈与主干共用弯曲轴，生长中回正。根盘向树干背阴侧推进。
    u=rng.uniform
    banyan=form=='banyan'
    turn=openSide+u(-.79,.94)
    lean=u(.32,.77) if form in ['willow','banyan','mango'] else u(.127,.605)
    axis=[(.0,.0,-.59),(-.006,-.018,.015),shift((0.,0.,0.),r*.284,turn,.167)]
    for f in (.258,.516,.736,1.,1.118,1.218):
        height=.213+f*(stem-.213)
        offset=turn+.428*sin(tau*1.013*f)+.459*f
        axis.append(shift((.0,.0,height),lean*(.69*f+.288*f*f),offset,.0))
    grow(g,axis,[r*w for w in (1.29,1.412,1.289,1.103,1.011,.957,.927,.735,.371)],trunkmat,19,turn,.127 if not banyan else .186)
    for j in range(rng.randrange(4,8 if not banyan else 11)):
        a=turn+j*2.39996+u(-.387,.429)
        D=r*u(2.46,4.881 if banyan else 3.916)
        width=r*u(.206,.517)
        p0=lerp(axis[3],axis[4],u(.07,.938))
        p1=shift(axis[2],r*.976,a+.144,u(.01,.157))
        p2=shift(axis[1],D*.682,a-.086,u(-.042,.069))
        p3=shift(axis[1],D,a+u(-.34,.13),-.112)
        grow(g,[p0,p1,p2,p3],[width*.516,width,.657*width,.062*width],trunkmat,8,a,.171)
        # 细横根在表土中消失。
        if banyan or rng.random()<.58:
            p4=shift(p2,.346,a+.62,-.112)
            bent(g,p2,p4,width*.419,.008,rng,trunkmat,5,3)
    for j in range(8 if banyan else 3):
        a=turn+2.44*j
        da=u(-1.42,1.344)
        pts=[shift(v,r*(1.243-.053*k+.062*cos(a+k*1.141)),a+da*k/8.-.29*sin(k*.65),.0)for k,v in enumerate(axis[1:])]
        size=u(.081,.225) if banyan else u(.055,.093)
        grow(g,pts,[r*size*(1.3-.512*k/7.)for k in range(8)],trunkmat,6,turn+da)
    return axis

def pendant(g,t,b,end,angle,rng,mat):
    # 榕树从主杈下方抽生气根，有的接地成为支柱，有的悬止于草面以上。
    u=rng.uniform
    if end:
        z=b[2]
        foot=shift(b,u(.08,.446),angle,-z-.26)
        p=lerp(foot,b,.241)
        q=shift(lerp(p,b,.766),u(.059,.227),angle+1.52,.051)
        radius=u(.044,.103)
        grow(g,[foot,p,q,b],[radius*1.35,radius*.841,radius*.737,radius],mat,9,angle,.139)
    base=b
    for i in range(rng.randint(3,9)):
        d=i*2.4
        b=shift(base,u(.009,.067),d,-.015)
        tip=shift(b,u(.036,.127),d,u(.393,.921)*(max(.67,b[2]-u(.798,1.285)))*-1)
        bent(g,b,tip,u(.007,.019),.002,rng,mat,4,3)

def bow(a,b,i,t):
    # 分枝在实际弧线上取根。弦长小的一端限制切线长度，避免倒刺或折角。
    pre=a[max(0,i-1)];p=a[i];q=a[i+1];post=a[min(len(a)-1,i+2)]
    l=dist(p,q)
    f=min(.432,.819*l/max(.001,dist(pre,q)))
    g=min(.439,.832*l/max(.001,dist(p,post)))
    return tuple((1.-3.*t*t+2.*t*t*t)*y+(3.*t*t-2.*t*t*t)*z+
           t*(1.-t)*(1.-t)*f*(z-x)-t*t*(1.-t)*g*(w-y)
           for x,y,z,w in zip(pre,p,q,post))
def curve(g,a,r,m,n,key,f):
    v=[];w=[]
    for i in range(len(r)-1):
        for t in (.0,.333,.667):
            v.append(bow(a,r,i,t));w.append((1.-t)*r[i]+t*r[i+1])
    grow(g,v+[a[-1]],w+[r[-1]],m,n,key,f)

def spray(g,t,start,az,elev,length,form,rng,mat,bright):
    u=rng.uniform
    end=shift(start,length*cos(elev),az,length*sin(elev))
    q=shift(lerp(start,end,.46),u(.026,.133),az+1.378,u(-.064,.118))
    grow(g,[start,q,end],[.019,.011,.0047],mat,4,az,.056)
    mango=form=='mango';willow=form=='willow';loose=form=='casia'
    colour=species[form][0]
    h=u(.311,.662)*(1.09 if mango else .842 if loose else 1.)
    direction=az+u(-.68,.596)
    shade=rng.choice(colour)
    bias=(-.46 if mango else -.36 if willow else .146 if loose else .038)
    if willow and end[2]<6.692:
        L=min(u(1.251,3.993),end[2]-.86)
        if L>.664:
            for j in range(2):
                d=az+j*2.28
                drop=shift(end,.116,d,.023)
                finish=shift(drop,u(.179,.731),d,-L*u(.58,1.042))
                bent(t,drop,finish,.008,.0027,rng,mat,3,4)
                blade(g,drop,u(.34,.617),dist(drop,finish),d,-1.411,u(-1.452,1.398),rng.choice([220,221]))
                for k in range(4):
                    m=lerp(drop,finish,.15+.228*k)
                    blade(t,m,.057,u(.217,.388),d+k*2.4,u(-1.556,-1.135),u(-.719,.761),214)
    count=rng.randrange(6,10) if loose or willow else rng.randrange(9,14)
    for i in range(count):
        a=direction+i*2.39996+u(-.621,.79)
        q=lerp(q if i==0 else start,end,u(.312,.994))
        angle=u(-.831,1.081)+bias+elev*.158
        scale=u(.657,1.286)*h
        color=rng.choice(colour) if rng.random()<.538 else shade
        if bright and i%4==0 and not mango:color=rng.choice([211,200,199,203])
        w=u(.745,1.187)*scale
        blade(g,q,w,scale,a,angle,u(-1.548,1.561),color)
        if i==0 or (i in (3,7,10) and rng.random()<.32):
            b=shift(q,.833*scale*cos(angle),a,.833*scale*sin(angle))
            t.rod(q,b,.0056,mat,3,.0021)
            twig(t,b,a,angle*.614,rng,form)
    # 用独立随机源，不改变骨架主枝的已有方向。枝尖少数偏长，迎风面保留细小缺口。
    from avenue import endtwig
    v=random.Random(stable((form,round(start[0],3),round(start[1],3),round(start[2],3))))
    if not willow and (v.random()<.463 if bright else v.random()<.296):
        orient=az+v.uniform(-1.377,1.481)
        q=shift(end,v.uniform(.18,.532),orient,v.uniform(-.193,.306))
        t.rod(end,q,.0056,mat,4,.0027)
        endtwig(t,q,orient,elev*.67,form,v.getrandbits(32))
        for i in range(3):
            d=orient+2.34*i
            extent=v.uniform(.281,.489)
            blade(g,q,extent*.641,extent,d,v.uniform(-.514,.998),v.uniform(-1.461,1.211),v.choice(colour))


def form_tree(g,t,kind,row,key,turn):
    # 骨干再分二级枝，侧枝端以向阳倾角抽出不同数量的小枝。
    _,_,_,radius,fork,R,H,az,n=row
    rng=random.Random(key);u=rng.uniform
    side=radians(az-turn)
    banyan=kind=='banyan';willow=kind=='willow';mango=kind=='mango';loose=kind=='casia'
    trunkmat=rng.choice([222,223,224,225]if banyan else [222,133,134,223,135,224])
    axis=spine(g,kind,radius,fork,side,trunkmat,rng)
    apical=H-axis[-1][2]
    orient=side+u(-1.2,1.24)
    tips=0
    for i in range(n+1):
        a=orient+2.39996*i+u(-.516,.512)
        f=i/n
        start=lerp(axis[5],axis[6],u(.13,.893)) if i==0 else lerp(axis[6],axis[7],u(.0,1.)) if i<n else axis[-2]
        angle=cos(a-side)
        L=R*(.716-.412*f*f+.122*angle)*u(.852,1.212)
        high=apical*((.331 if willow or banyan else .417)+.621*f)*u(.832,1.108)
        if i==n:high=H-start[2]-.77;L=R*u(.142,.228)
        diverge=u(-.776,.757)
        p1=shift(start,L*u(.157,.324),a+diverge,.361*high)
        p2=shift(start,L*.512,a+.45*diverge,.583*high+u(-.214,.31))
        p3=shift(start,L*.793,a-.262,.751*high)
        p4=shift(start,L,a+.066,high)
        rail=[start,p1,p2,p3,p4]
        r=radius*u(.427,.631)
        if i in (n-1,n):r*=1.024
        curve(g,rail,[r*1.024,r*.853,r*.687,r*.381,r*.089],trunkmat,11,a,.162)
        if banyan and i<5:
            pRoot=bow(rail,None,1,u(.38,.939))
            pendant(g,t,pRoot,i in [0,2],a,rng,trunkmat)
        for j in range(6 if banyan or R>4. else 5):
            b=(j+1)*.614
            sel=min(3,int(.561+b))
            node=bow(rail,None,sel,min(.98,.21+(.561+b)%1.*.813))
            bend=1. if j%2==0 else -1.
            az=a+bend*u(.613,1.481)
            if j==4:az=a+u(-.446,.612)
            reach=R*u(.209,.414)
            dz=apical*u(.048,.301)
            if willow or j%3==2:dz*=.26
            if i==0:dz*=.8
            if i>=n-1:dz=min(H-.55-node[2],dz)
            mid=shift(node,.546*reach,az+bend*.312,dz*.312+u(.012,.228))
            cap=shift(node,reach,az,dz)
            rb=min(.061,r*(.48 if sel==1 else .304))
            curve(g,[node,mid,cap],[rb,rb*.637,.0091],trunkmat,7,az,.105)
            if j==0:
                # 在原主枝尖补接短梢，不能让木截面悬在树冠边缘。
                detail=random.Random(key*13+i*97)
                for last in range(3):
                    d=a+2.4*last
                    spray(g,t,p4,d,detail.uniform(-.441,.986),detail.uniform(.328,.693),kind,detail,trunkmat,i>1)
            if willow and j<2:
                blade(g,cap,.552,min(3.115,cap[2]-.68),az,-1.375,u(-1.45,1.513),220)
            # 前梢方向抬起，外侧与下风侧大小有别。枝条分布不做球冠裁剪。
            for k in range(4 if loose else 5):
                d=az+k*2.4+u(-.431,.366)
                if loose and j%2==0 and k==1:continue
                if i==0 and angle<-.381 and k%3==1:continue
                p=bow([node,mid,cap],None,1,u(.619,1.)) if k!=4 else mid
                elevation=u(-.517,.946) if k else u(.472,1.37)
                arm=u(.427,.964)*(1.261 if banyan else 1.)
                join=shift(p,arm*cos(elevation),d,arm*sin(elevation))
                bent(g,p,join,.019,.011,rng,trunkmat,4,2)
                for u0 in [1.,.58] if k%2 or not loose else [1.]:
                    d2=d+u(-.479,.457)+(1.-u0)*4.612
                    el=u(-.61,1.15) if k else u(.459,1.437)
                    if mango:el-=.15
                    spray(g,t,lerp(p,join,u0),d2,el,u(.314,.817),kind,rng,trunkmat,(el>.47 and angle>-.36))
                    tips+=1
    return tips

def stand(sc):
    from botany import tie
    from anchors import zone
    area=zone()
    changed={}
    for i,row in enumerate(STEMS):
        key,x,y,*_=row
        parent=sc.mesh[key]
        idx=min(range(len(parent.inst)),key=lambda q:hypot(parent.inst[q][0]-x,parent.inst[q][1]-y))
        item=parent.inst[idx]
        assert hypot(item[0]-x,item[1]-y)<.033 and sh.contains_xy(area,*item[:2]),(i,key,item)
        kind=parent.meta['plant']
        code=kind+'S'+str(i)
        g=sc.new(code,'16 植物与水生群落','南馆水岸 · '+parent.meta.get('species',kind)+' '+str(i+1),
                 template=True,style=2 if kind=='willow'else 1,plant=kind)
        t=sc.new(code+'_end','16 植物与水生群落','水岸末梢叶 · '+str(i+1),template=True,style=13,plant='terminal',parent=code)
        count=form_tree(g,t,kind,row,708121+i*11351,item[3])
        g.mesh.inst=[parent.inst.pop(idx)]
        changed[code]=dict(source=key,xyz=list(item[:3]),sprays=count)
        g.mesh.bake();t.mesh.bake()
    tie(sc)
    sc.info['shoreStand']=changed

