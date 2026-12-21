"""文源路入口的行道树。保留根位、偏转和风相。按校内 avenB03 攀附气根与截枝、
avenD01 阔叶层次和 ds05 路缘分叉拟配。物种及冠径不是植物普查值。
"""
from grow import *
from anchors import TREES
from baseplan import SITE
F=Frame(-459.25,-180.298,16.56)
VARIANTS=[
# 型、根颈半径、主分杈标高、参考冠高、侧向冠展、骨干枝数、连续主干倾角
('banyan',.272,2.184,9.82,4.447,8,.166),
('banyan',.287,2.742,9.32,3.661,8,.128),
('camphor',.219,3.371,10.23,3.896,7,.068),
('banyan',.293,2.813,11.09,4.683,9,.129),
('mango',.231,2.82,9.56,4.184,6,.074),
('banyan',.212,2.731,10.41,3.947,8,.041),
('banyan',.249,2.508,9.74,4.033,7,.147),
('camphor',.244,3.167,11.231,4.237,8,.109),
('banyan',.329,2.291,9.875,4.077,9,.164),
('banyan',.231,2.742,10.137,3.834,7,.051),
('casia',.177,3.072,9.49,3.663,7,.071),
('camphor',.284,2.818,10.807,4.39,8,.047),
('banyan',.317,2.453,10.677,4.311,9,.128),
('banyan',.261,2.837,10.473,3.654,7,.129),
('camphor',.198,3.146,9.85,3.752,7,.093),
('banyan',.232,2.961,10.104,4.205,8,.047),
('camphor',.258,2.676,10.268,4.464,8,.116),
('banyan',.341,2.382,10.625,4.621,9,.152)]
def arc3(g,points,radii,n,skin,key,scale=.11):
    # 二次切角。端点和半径都参与，保持交接处有足够搭接，不把枝杈拉成折线。
    p=[points[0]];r=[radii[0]]
    for i in range(1,len(points)-1):
        for j in [-1,1]:
            p.append(lerp(points[i],points[i+j],.209))
            r.append(.791*radii[i]+.209*radii[i+j])
    grow(g,p+[points[-1]],r+[radii[-1]],skin,n,key,scale)
def trim(g,p,t,theta,r,skin,u,open_cut=False):
    # 斜截面和不等宽的愈伤隆起。只在部分旧枝上有浅色木质部。
    a=shift(p,r*.769,theta,.11*r);b=shift(a,r*u(.186,.62),theta,r*u(.4,.74))
    size=r*u(.213,.484)
    c=shift(b,size*.243,theta,.06*size)
    g.rod(p,a,size*1.327,skin,8,size)
    g.rod(a,b,size,skin,9,size*.963)
    g.rod(b,c,size*.976,skin,11,size)
    normal=norm(vec(b,c));U=norm(cross(normal,(0.,0.,1.)));V=cross(normal,U)
    def pt(a,r,depth):
        return tuple(v+size*(r*cos(a)*x+r*sin(a)*y*.92+depth*z)for v,x,y,z in zip(c,U,V,normal))
    size0=.681 if open_cut else .351
    for j in range(11):
        a0=j*tau/11;a1=(j+1)*tau/11
        w=.86+.09*sin(3*a0+theta)
        w1=.86+.09*sin(3*a1+theta)
        edge0=pt(a0,w,.197);edge1=pt(a1,w1,.197)
        low0=pt(a0,size0,.059);low1=pt(a1,size0,.059)
        g.quad(pt(a0,1.,-.03),pt(a1,1.,-.03),edge1,edge0,skin)
        g.quad(edge0,edge1,low1,low0,skin if j%3 else 'bark5')
        g.tri(low0,low1,pt(0.,0.,.018),'slip'if open_cut else 'wetbark')
def trunk(g,t,kind,r,f,H,l,serial,skin,rng):
    u=rng.uniform
    az=u(.0,tau)
    phase=u(-1.13,.89)
    body=[(.0,.0,-.263),(.0,.0,.012)]
    for k in (.088,.229,.495,.76,.973,1.077,1.22):
        body.append(shift((0.,0.,0.),l*f*(k**1.6)+r*.189*sin(3.75*k),az+phase*cos(k*3.068)+.46*sin(k*5.1),f*k))
    fig=kind=='banyan'
    arc3(g,body,[r*a for a in (1.43,1.213,1.116,1.039,.947,.912,.937,.796,.527)],18,skin,phase,.138 if fig else .067)
    # 截顶处收口。新生主侧枝包住截面外沿，内圈露出旧木的暗斑。
    a,b=body[-2:]
    ax=norm(vec(a,b));xx=norm(cross(ax,(0.,1.,0.)));yy=cross(ax,xx)
    def scar(phi,w,h):
        return tuple(t+r*(h*z+w*(cos(phi)*x+sin(phi)*y))for t,x,y,z in zip(b,xx,yy,ax))
    for k in range(16):
        p=k*tau/16;q=(k+1)*tau/16
        a=scar(p,.503,-.101);b0=scar(q,.503,-.101)
        c=scar(q,.368,.039);d=scar(p,.368,.039)
        g.quad(a,b0,c,d,skin)
        g.tri(c,d,scar(.0,.0,-.03),'wetbark')
    n=rng.randint(4,8 if fig else 6)
    # 根脊以较钝的半径融进表土，伸展不超过这一树穴的半宽。
    for j in range(n):
        d=az+tau*(j+u(-.247,.252))/n
        a=lerp(body[1],body[3],u(.76,1.24))
        bend=u(-.557,.492)
        L=u(.384,.649)
        b=shift(lerp(body[2],a,.393),r*.797,d+.116,.076)
        c=shift((0.,0.,0.),r*1.174,d,.061)
        d0=shift((0.,0.,0.),L*.911,d+bend*.464,-.021)
        end=shift((0.,0.,0.),L,d+bend,-.183)
        size=r*u(.169,.467)
        arc3(g,[a,b,c,d0,end],[size*.751,size,size*.812,size*.71,.0481*size],7,skin,d,.119)
    # 实景中多株细根由分杈沿着较老的主干缠绕。不做等长环形放射。
    if fig:
        for j in range(rng.randrange(4,14)):
            d=az+j*2.411+u(-.397,.581)
            r0=r*u(.046,.188)
            points=[];radii=[]
            t0=u(-.159,.231)
            m=rng.randrange(5,9)
            for k,p in enumerate(body[1:m]):
                v=k/(m-2)
                scale=(1.114-v*.313)*(1.+.049*sin(tau*v+phase))
                points.append(shift(p,r*scale,d+t0*k+.142*cos(v*5.+j),-.147 if k==0 else .0))
                radii.append(r0*(1.136-v*.483+.143*sin(k+phase)))
            points+=[body[m]];radii+=[.012]
            arc3(g,points,radii,6,skin,d,.156)
    if serial in (0,3,5,8,12,15):
        trim(g,lerp(body[4],body[5],u(.324,.963)),t,az+u(-.94,1.92),r,skin,u,serial in (5,12))
    # 从旧分叉收口附近抽生的枝芽
    if serial%5 not in (2,3):
        for j in range(3 if fig else 1):
            q=lerp(body[4],body[5],u(-.41,1.076))
            d=az+2.407*j
            a=shift(q,r*.9,d,.06)
            cap=shift(q,u(.354,.628),d,u(.18,.56))
            t.rod(a,cap,.011,skin,5,.003)
            for i in range(8):
                pt=lerp(a,cap,.461+.065*i)
                blade(t,pt,.063,u(.094,.146),d+i*2.39,u(.066,.727),u(-1.147,1.107),rng.choice((213,215,216)))
    return body,az
def endtwig(t,p,d,el,kind,seed):
    # 互生、低垂的末梢，近景单叶均各自铰在小枝上。
    rng=random.Random(seed);u=rng.uniform
    sz=u(.279,.577)
    tip=shift(p,sz*cos(el),d,sz*sin(el))
    mid=shift(lerp(p,tip,.52),sz*.135,d+1.081,.062*sz)
    t.rod(p,mid,.0058,223,3,.0032);t.rod(mid,tip,.0035,223,3,.0011)
    mango=kind=='mango';fine=kind=='casia'
    n=rng.randrange(6,14);leaf=rng.choice((213,214,215,216,217))
    twist=u(.0,tau)
    for i in range(n):
        k=(i+1)/n
        v=lerp(p,mid,2*k)if k<.5 else lerp(mid,tip,2*k-1.)
        size=u(.129,.251)if mango else u(.071,.146)
        az=d+(1 if (i%2==0)else -1)*u(.57,1.476)
        pitch=u(-1.23,.01) if mango else el+u(-.854,.766)
        m=219 if fine and i%3==2 else 218 if k>.86 and seed%4==3 else rng.choice([leaf,leaf,213,214,216])
        blade(t,v,size*u(.321,.417 if mango else .643),size,az,pitch,.712*sin(i*1.493+twist)+u(-.477,.492),m)
def fan(g,t,loc,d,up,kind,light,rng,minor,scale=1.):
    # 面向光隙的枝叶从枝尖向外伸，簇根沿枝轴分散。局部新叶只从末端梢长出。
    u=rng.uniform
    length=u(.293,.748)*scale
    tip=shift(loc,length*cos(up),d,length*sin(up))
    mid=shift(lerp(loc,tip,.57),.078,d+.882,.079)
    g.rod(loc,mid,.012,minor,4,.007)
    g.rod(mid,tip,.007,minor,3,.002)
    tints=species[kind][0]
    n=rng.randint(7,11)
    shade=rng.choice(tints)
    free=t is not None and (light or rng.random()<.77)
    for i in range(n):
        f=(i+.57)/n
        v=lerp(loc,mid,2*f) if f<.5 else lerp(mid,tip,2*f-1.)
        angle=d+2.39996*i+u(-.455,.428)
        tilt=up*.372+u(-.761,1.124)+(-.444 if kind=='mango' else .0)
        h=u(.312,.538)*scale
        clr=rng.choice(tints) if i%3 else shade
        if light and i>n-3 and rng.random()<.491:clr=rng.choice([199,200,203,208,212])
        blade(g,v,h*u(.713,1.081),h,angle,tilt,u(-1.321,1.496),clr)
    if free:endtwig(t,tip,d,up,kind,rng.getrandbits(32))
    if free and light and rng.random()<.287:endtwig(t,mid,d+1.338,up*.691,kind,rng.getrandbits(32))


def scaffold(g,t,i,spec=None):
    kind,radius,fork,H,R,n,lean=spec or VARIANTS[i]
    rng=random.Random(844091+i*21313)
    u=rng.uniform
    skin=rng.choice([222,224,225,134,223] if kind=='banyan' else [222,224,135,225])
    body,az=trunk(g,t,kind,radius,fork,H,lean,i,skin,rng)
    margin=H-fork
    seed=u(-.72,1.253)
    top=u(.312,.726)
    fig=kind=='banyan'
    # 恢复榕属行道树截枝后分成数个不等高分杈的结构。每一杈有自己的优势方向，
    # 在外侧形成有空隙的二次树冠。上方偏向采光，侧面常保留雨后下垂的外梢。
    base=3 if (fig or kind=='mango') and n>6 else 2
    limb=[]
    q0=u(.831,1.017)
    habit=u(.91,1.068)
    sector=u(-1.541,1.793)
    hollow=u(.051,.296) if fig else u(.048,.19)
    for k in range(base):
        d=az+2.39996*k+u(-.316,.27)
        m=5 if k==0 else (6 if k==1 else 7)
        p=lerp(body[m],body[m+1],u(.33,.912))
        flight=R*u(.147,.285)*(1.-.194*k)
        rise=margin*u(.132,.244)
        if k==2:rise*=1.218
        r0=radius*u(.574,.719)*(1.-.093*k)
        knee=shift(p,flight*.41,d+u(-.182,.527),rise*u(.25,.651))
        elbow=shift(p,flight,d,rise)
        arc3(g,[p,knee,elbow],[r0*1.133,r0*.96,r0*.779],12,skin,d,.144)
        limb.append((p,knee,elbow,d,r0))
    for j in range(n):
        f=j/(n-1)
        k=j%base
        p,knee,elbow,heading,r0=limb[k]
        division=j//base
        if division==0:
            p0=lerp(knee,elbow,u(.327,.917))
            d=heading+u(-.667,-.131)
        elif division==1:
            p0=lerp(knee,elbow,u(.827,1.))
            d=heading+u(.174,.916)
        else:
            p0=elbow
            d=heading+u(-.349,.451)+((-1.)**k)*(division-2)*1.17
        if j+base>=n:p0=elbow
        # 冠幅同时受近侧空隙和旧剪口影响。冠心偏移和侧枝长短单独控制。
        h0=margin*(.327+.646*f)*u(.871,1.026)
        width=R*(.927-f**2*.644)
        length=width*habit*(.936+hollow*cos(d-az-sector)+.109*sin(2*d+seed))*u(.823,1.166)
        high=max(.74, min(H-p0[2]-.729,h0+fork*q0-p0[2]))
        if j==n-1:
            high=H-.77-p0[2];length=R*u(.146,.319)
        if fig and j<=1:
            length*=1.084
        # 重力压弯的第一段、避让邻枝的折点以及向光的第二轮上抽。
        turn=u(-.475,.646)
        lift=u(.17,.439) if fig else u(.318,.539)
        p1=shift(p0,u(.191,.331)*length,d+turn,lift*high)
        p2=shift(p0,u(.436,.591)*length,d+.673*turn,high*u(.459,.605))
        p3=shift(p0,u(.682,.871)*length,d+turn*.148,high*u(.647,.904))
        p4=shift(p0,length,d-u(.071,.289)*turn,high)
        rail=[p0,p1,p2,p3,p4]
        radius0=r0*u(.529,.751)*(1.-.127*f)
        arc3(g,rail,[radius0*b for b in (1.132,.921,.607,.334,.098)],9,skin,d,.102)
        if fig and j in (0,1,3) and i%4!=1:
            # 已干枯的短气根成束垂下，给行人留净高
            z=lerp(p1,p2,u(.0,.71))
            L=min(u(.391,1.779),z[2]-2.064)
            if L>.274:
                for k in range(rng.randrange(2,9)):
                    a=shift(z,u(.0,.086),k*2.4,.0)
                    b=shift(a,u(.012,.106),d+.379,u(.46,1.018)*-L)
                    bent(t,a,b,u(.005,.019),.002,rng,skin,4,3)
        if (i+j)%7==3:trim(g,p1,t,d+u(-1.796,-1.222),radius0*.832,skin,u,(i+j)%5==4)
        # 同一杈的二级枝朝树冠以外伸展。短枝以簇为单位共享下垂角和抽芽状态。
        side=1. if rng.random()>.5 else -1.
        B=rng.randrange(6,9)if fig else rng.randrange(5,8)
        for b in range(B):
            part=1 if b<2 else 2 if b<5 else 3
            a=lerp(rail[part],rail[part+1],u(.076,.933))
            angle=d+side*(-1 if b%2 else 1)*u(.48,1.517)
            if b==B-1:angle=d+u(-.334,.321)
            reach=R*u(.184,.411)*(1.12-.151*f)
            dz=margin*u(.042,.367)
            if b==1:dz*=.41
            if b==0 and j<3:dz*=.233
            dz=max(3.37-a[2],min(H+u(-.46,.37)-a[2],dz))
            end=shift(a,reach,angle,dz)
            a1=shift(a,reach*u(.226,.508),angle+side*u(.102,.437),dz*u(.341,.562)+u(-.125,.18))
            a2=shift(a,reach*u(.659,.793),angle-.084*side,dz*u(.616,.889))
            base_r=radius0*(.472 if part==1 else .326)
            arc3(g,[a,a1,a2,end],[base_r,base_r*.737,.015,.007],6,skin,angle)
            if b==0 and j%3==2:continue
            cluster=u(.847,1.24)
            cap=rng.randrange(4,7) if b>0 else rng.randrange(2,5)
            angle0=angle+u(-.61,.427)
            spread=u(.911,1.837) if fig else u(.993,2.219)
            pitch=u(-.426,.819) if b>0 else u(-.523,.351)
            pitch=max(.21,pitch) if end[2]<3.48 else pitch
            for k in range(cap):
                x=lerp(a1,a2,u(.247,.927))if k==0 else lerp(a2,end,u(.031,1.021))
                direction=angle0+(-1)**k*spread*u(.196,1.26)
                elev=pitch+u(-.511,.796) if k else u(.491,1.192)
                seg=u(.26,.941)
                node=shift(x,seg*cos(elev),direction,max(3.024-x[2],seg*sin(elev)))
                g.rod(x,node,.012,skin,4,.004)
                for l in range(2):
                    d0=direction+u(-.784,.601)+(1.579*side if l else .0)
                    light=(j>1 and k!=2 and cos(d0-az)>.132)
                    anchor=node if not l else lerp(x,node,u(.319,.711))
                    beta=elev*.487+u(-.501,.661)
                    if anchor[2]<3.48:beta=max(beta,.032)
                    fan(g,t,anchor,d0,beta,kind,light,rng,skin,cluster*(1.097 if not l else .877))
        for k in range(4+(j+i)%3):
            loc=p4 if k==0 else lerp(p3,p4,u(.757,1.))
            fan(g,t,loc,d+1.693*k,u(-.377,1.245),kind,True,rng,skin,u(.876,1.31))
def row(sc,st):
    from botany import tie
    f=F;entries={-1:[],1:[]}
    for k,m in sc.mesh.items():
        if m.meta.get('plant') not in TREES:continue
        for j,v in enumerate(m.inst):
            if abs(v[2]-.069)>.0011:continue
            x,y=f.local(*v[:2])
            if 31.<x<198. and abs(abs(y)-16.57)<.641 and sh.contains_xy(SITE,*v[:2]):
                entries[1 if y>0 else -1].append((x,k,j,v))
    choice={-1:[1,3,2,0,4,8,14,5,11,7,17,12,9,15,6,16,10,13],
          1:[7,6,10,12,15,1,8,17,2,9,4,3,14,0,11,5,13,16]}
    tt=defaultdict(list)
    remove=defaultdict(list)
    for side,p in entries.items():
        for j,(x,k,index,v) in enumerate(sorted(p)):
            w=(j+3*(j//18))%18
            t=choice[side][w]
            tt[t].append((k,v))
            remove[k].append(index)
    for k,rows in remove.items():
        for j in sorted(rows,reverse=True):sc.mesh[k].inst.pop(j)
    tx={}
    for idx,records in sorted(tt.items()):
        name='AvenueC%02d'%idx
        kind=VARIANTS[idx][0]
        desc={'camphor':'樟','mango':'芒果','banyan':'榕','casia':'细叶乔木'}[kind]
        zone='16 植物与水生群落'
        g=sc.new(name,zone,'文源路 · '+desc+' '+str(idx+1),template=True,style=1,plant=kind)
        t=sc.new(name+'_end',zone,'文源路 · 末梢 '+str(idx+1),template=True,style=13,plant='terminal',parent=name)
        scaffold(g,t,idx)
        g.mesh.bake();t.mesh.bake()
        g.mesh.inst=[v for k,v in records]
        tx[name]=[k for k,v in records]
    boulevard(sc,tx,st)
    tie(sc)
    st.plants=[(x,y,z,w,k) for k,m in sc.mesh.items() if m.meta.get('plant')in TREES
               for x,y,z,angle,w,d,h,seed in m.inst]
    sc.info['avenueTransfer']=tx
    sc.note('文源路单株补细',sum(map(len,tx.values())),'株',len(tx),'种枝架')


def boulevard(sc,tx,st):
    # BIRD10 文源路。分隔带树冠有断口，路口处收低。沿用既有米制位置和种子。
    # 既有 0.49 和 0.5684 是单株的放置尺度，不改位姿，逐株长成不同的树冠。
    layer='16 植物与水生群落'
    data=[]
    for name in ('broad0','broad1','broad2','broad3'):
        m=sc.mesh[name]
        for i,v in enumerate(m.inst):
            x,y=F.local(*v[:2])
            if abs(y)<.051 and abs(v[2]-.29)<.001 and 38<x<193 and sh.contains_xy(SITE,*v[:2]):
                data.append((x,name,i,v))
    plan=[
      ('camphor',.197,3.627,7.749,3.661,6,.115),
      ('banyan',.261,3.204,9.84,4.13,9,.056),
      ('camphor',.218,2.729,8.996,3.159,7,.086),
      ('camphor',.222,3.184,10.433,3.783,7,.051),
      ('banyan',.31,3.852,10.646,4.632,8,.075),
      ('camphor',.187,3.617,8.14,3.347,6,.116),
      ('casia',.21,3.131,9.24,3.527,7,.108),
      ('camphor',.297,2.744,11.273,4.213,8,.066),
      ('banyan',.193,3.179,7.481,3.344,6,.149),
      ('camphor',.259,3.215,9.59,4.092,8,.072)]
    ids=defaultdict(list)
    for j,(x,source,idx,v) in enumerate(sorted(data)):
        key='WenMedian%02d'%j
        spec=plan[j%len(plan)]
        g=sc.new(key,layer,'文源路分隔带 · 枝架 '+str(j+1),template=True,style=1,plant=spec[0])
        t=sc.new(key+'_end',layer,'文源路分隔带 · 梢叶 '+str(j+1),template=True,style=13,plant='terminal',parent=key)
        scaffold(g,t,91+j*2,spec)
        g.mesh.bake();t.mesh.bake()
        g.mesh.inst=[v];tx[key]=[source]
        ids[source].append(idx)
    for source,indices in ids.items():
        for i in sorted(indices,reverse=True):sc.mesh[source].inst.pop(i)
    # 小叶新梢在既有种植带内成片伸出，交叉口保持原有视距。
    shrub=[]
    regs=defaultdict(list)
    rng=random.Random(515789)
    bed=st.medians["wen"].buffer(-.55)
    sh.prepare(bed)
    for name,m in sc.mesh.items():
        if not name.startswith(('Boug','Ixora')) and name!='Bush':continue
        for v in m.inst:
            x,y=F.local(*v[:2])
            if not (40.<x<196. and abs(y)<2.63 and .242<v[2]<.46):continue
            if sh.contains_xy(SITE,*v[:2]):shrub.append((x,y,v))
    from budtips import templates
    # 复用原型，按朝向和道路侧别分出新枝组。
    if 'BudTips00' not in sc.mesh:templates(sc,layer)
    for x,y,v in sorted(shrub):
        q=(.5+.5*cos(.326*x+.482*y))
        if q<.127 or rng.random()<.18:continue
        for i in range(rng.randint(2,6)):
            dx,dy=F.p(x+rng.uniform(-.444,.533),y+rng.uniform(-.163,.171))
            if not sh.contains_xy(bed,dx,dy):continue
            z=.317
            s=rng.uniform(1.168,1.761)
            h2=rng.uniform(1.18,1.69)*min(1.349,v[6]+.371)
            red=(sin(x*.176+y*.271)>.612 and rng.random()<.492)
            k=rng.randrange(7) if red else rng.randrange(7,15)
            regs['BudTips%02d'%k].append((dx,dy,z,rng.random()*360.,s*.951,s,h2*(.899+.241*q),rng.random()*37.))
    for k,v in regs.items():sc.mesh[k].inst.extend(v)
    sc.info['medianRegrowth']=dict(root_count=len(data),shoots=sum(map(len,regs.values())),provenance='BIRD10，树种、高差和枝冠宽度估计')

