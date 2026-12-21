"""思勤湖南馆前的明暗草斑。实体叶片顺割草方向伏倒，草穗只出现在局部返长草丛。
现状影像只支持开敞坡面与林带位置，地被形态、养护痕迹、根区大小为推定。
"""
from geo import *
from grow import grow,shift,blade
from shoretrees import STEMS

def carpet(sc,j):
    # 沿匍匐茎逐节长叶。高草由茎秆托出稀疏小穗。叶根和茎节留在同一点。
    g=sc.new('ShoreMat%02d'%j,'16 植物与水生群落','林隙 · 伏草与抽穗 %02d'%(j+1),template=True,style=0,plant='herb')
    r=random.Random(20581+j*841);u=r.uniform
    tall=j>=5
    dry=j in (3,6)
    lean=u(-.6,.59)
    colours=(['boxwood','grassdark','tea','fallen2','frond3'] if dry else
         ['leafgreen','grassdark','natural','boxwood','leafgreen','greenbud','tea'] if j%2 else
         ['ficus','laurel','laurel2','grassdark','leafgreen','greenbud'])
    for i in range(7 if tall else 11):
        a=i*2.4+u(-.61,.34)
        h=shift((0.,.0,-.016),u(.044,.254),a,u(-.006,.009))
        for n in range(r.randrange(3,6)):
            t=a+u(-.411,.425)
            q=shift(h,u(.024,.053),t,u(.007,.018) if n<2 else u(-.004,.007))
            blade(g,h,.0042,dist(h,q),t,atan2(q[2]-h[2],hypot(q[0]-h[0],q[1]-h[1])),.11,'natural')
            for k in range(r.randrange(2,5)):
                d=(t+2.399*k+n*1.741 if tall else lean+u(-1.33,1.51))
                rise=u(.096,.201) if tall else u(.029,.091)
                w=u(.0032,.0085)
                m=r.choice(colours)
                joint=shift(q,rise*u(.088,.39),d,rise*.73)
                end=shift(joint,rise*u(.313,.975),d+.316,rise*u(-.28,.521))
                l=shift(q,w,d+pi*.5,.0);rr=shift(q,-w,d+pi*.5,.0)
                b=shift(joint,w*.712,d+pi*.5,w*.27);c=shift(joint,-w*.712,d+pi*.5,-w*.27)
                g.quad(l,rr,c,b,m);g.tri(b,c,end,m)
            h=q
        if tall and i in (1,3,4,6) and j!=8:
            a+=lean
            p=shift(q,.013,a,u(.056,.105))
            b=shift(p,u(.021,.089),a,u(.092,.193))
            tip=shift(b,u(.012,.036),a,u(.051,.089))
            grow(g,[q,p,b,tip],[.0022,.0019,.00155,.0011],'tea',3,a)
            m=r.choice(['slip','fallen2','frond3','frond2','goldleaf'])
            for i1 in range(7):
                leaf=lerp(b,tip,i1/7.)
                blade(g,leaf,.006,u(.011,.027),a+i1*2.391,1.133,u(-.348,.57),m)
    g.mesh.bake()

def edge(worn,poly,st):
    """对已建根区叠加不等宽蹭露，脚印外侧保留草尖。沿用全局落点与原随机序列。"""
    if not poly.intersects(rect(80.,-42.,125.,9.2)):return
    r=random.Random(47181);u=r.uniform
    for _,x,y,rad,*_ in STEMS:
        if not sh.contains_xy(poly,x,y):continue
        for j in range(3 if rad>.18 else 2):
            a=u(.0,tau)
            cx=x+u(.411,.912)*cos(a);cy=y+u(.395,.817)*sin(a)
            L=u(.338,1.153)*(.78+rad);W=u(.23,.703)
            verts=[]
            for i in range(23):
                t=i*tau/23.
                p=u(.79,1.14)*(1.+.091*cos(4.*t+a)+.135*sin(3.*t))
                verts.append((p*L*cos(t),p*W*sin(t)))
            w=Frame(cx,cy,degrees(a)).poly(verts)
            worn.append(w)

def clumps(g,poly,wear,tri,ok,height,stones):
    from anchors import zone
    from verge import saw
    sc=g.scene
    if not poly.intersects(rect(79.,-43.,126.,9.12)):return
    if 'BankFern0' not in sc.mesh:
        from understory import rosette,creepers
        for i in range(5):rosette(sc,i)
        for i in range(3):creepers(sc,i)
    if 'ShoreMat00' not in sc.mesh:
        for j in range(9):carpet(sc,j)
    region=zone().intersection(poly).intersection(rect(79.,-43.,126.,9.12)).buffer(-.303)
    if region.is_empty:return
    rocks=union(Frame(x,y,a).poly(rect(-w*.523,-d*.515,w*.523,d*.515)) for x,y,w,d,_,a,_ in stones)
    land=region.difference(rocks)
    sh.prepare(land)
    if land.is_empty:return
    rng=random.Random(22914+round(poly.area));u=rng.uniform
    x0,y0,x1,y1=land.bounds
    num=[0,0,0]
    for j in range(round(land.area*1.04)):
        x=u(x0,x1);y=u(y0,y1)
        if not sh.contains_xy(land,x,y):continue
        hill=sin(.772*x+1.914*y+.67*sin(1.883*y))*.36+sin(y*.566-x*1.115)*.31+.33*saw(x,y)
        if hill<u(-.481,.592):continue
        nearby=min(hypot(x-X,y-Y)-r for _,X,Y,r,*_ in STEMS)
        if nearby<.48:continue
        tall=nearby<2.591 or (hill>.297 and j%3==1)
        angle=u(-.542,.794)+.15*sin(x);scale=u(.622,1.172)
        row=Frame(x,y,degrees(angle))
        for l in range(rng.randrange(4,15)):
            X,Y=row.p(rng.gauss(.0,.594),rng.gauss(.0,.251))
            if not sh.contains_xy(land,X,Y):continue
            idx=int(tri.find_simplex([X,Y]))
            if idx<0 or not ok[idx]:continue
            if sh.contains_xy(wear,X,Y) and rng.random()<.938:continue
            erect=tall and rng.random()<.623
            if not erect and j%5==1:
                key=rng.choice(['BankSprout1','BankSprout0','BankSprout2'])
                size=u(.411,.894)*scale;num[2]+=1
            else:
                key='ShoreMat%02d'%(rng.choice([5,6,7,8,8])if erect else rng.randrange(5))
                size=u(.61,1.24)*scale;num[int(erect)]+=1
            g.instance(key,X,Y,height(X,Y)-.005,degrees(angle)+u(-74.,81.),(size,size*u(.746,1.239),size*u(.711,1.276)),u(1.,301.))
    rec=sc.info.setdefault('shoreRegrowth',{'short':0,'tall':0,'creeper':0,'worn_m2':0.})
    for i,a in enumerate(['short','tall','creeper']):rec[a]+=num[i]
    rec['worn_m2']=round(rec['worn_m2']+wear.intersection(land).area,3)

