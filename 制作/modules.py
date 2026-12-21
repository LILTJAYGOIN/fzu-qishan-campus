"""可复用的实物构件。X 沿面宽，+Y 指向室内。"""
from geo import *
from math import copysign
from dataclasses import dataclass

GL=('glass','gshade','glass','aqua','petrol','smoked','greenGlass','reflecting','blue')
def glazed(g,x0,x1,y,z0,z1,n=4,rows=1,frame='alloy',depth=.08,fac=.086,tints=GL,detail=1,light=.022):
    if x1-x0<.075 or z1-z0<.075:return
    n=max(1,n);w=(x1-x0)/n;h=(z1-z0)/rows
    val=stable((int(g.x*10),int(g.y*10),int(x0*7),int(z0*10),int(y*5)))
    for i in range(n):
        x=x0+w*i
        for j in range(rows):
            val=(1664525*val+1013904223)&0xffffffff
            z=z0+h*j;shade=tints[(val>>16)%len(tints)]
            if (val&1023)<1024*light:shade='warmglass' if val%3 else 'lit'
            g.panel(x,x+w,y,z,z+h,shade)
            if detail>1 and w>.85 and (val>>6)%9==0 and shade not in ('warmglass','lit'):
                g.panel(x+.035,x+w-.035,y-.016,z+h*(.28+.5*((val>>9)%6)/5),z+h-.03,'blind')
            if detail>1 and h>1.9 and w>1.05 and (val>>2)%13==0:
                g.quad((x+.05,y-.34,z+.18),(x+w-.05,y-.34,z+.18),(x+w-.05,y-.022,z+h*.67),(x+.05,y-.022,z+h*.67),'reflecting')
                g.beam((x,y-.34,z+.18),(x+w,y-.34,z+.18),.065,.08,frame)
    for i in range(n+1):
        x=x0+i*w
        if not detail:g.panel(x-fac*.5,x+fac*.5,y-.035,z0,z1,frame)
        else:g.box(x-fac*.5,y-depth,z0,x+fac*.5,y+.014,z1,frame,(0,1,3,4))
    for j in range(rows+1):
        z=z0+j*h
        if not detail:g.panel(x0,x1,y-.05,z-fac*.5,z+fac*.5,frame)
        else:g.box(x0,y-depth-.012,z-fac*.5,x1,y-.012,z+fac*.5,frame,(0,4,5))
def ledge(g,x0,x1,y,z,projection=.24,h=.13,m='pale'):
    g.box(x0,y-projection,z-h,x1,y+.08,z,m)
def portals(g,w,baseZ=0,h=3.6,letters='',canopy=True,mat='slab',depth=2.9):
    through=letters and g.mesh.key in ('C05','S08','N06','N08','H04','H05','H06','T01','T02','T03','T05')
    if through:
        from vestibule import entry
        entry(g.at(0,0,z=baseZ),w,h)
    else:
        g.box(-w/2,-.24,baseZ,w/2,.14,baseZ+h+.18,'dark')
        glazed(g,-w/2+.22,w/2-.22,-.28,baseZ+.04,baseZ+h,max(3,round(w/1.12)),1,'silver',.105,.088,('smoked','petrol','night'),1,.035)
    for x in [-w*.5,w*.5]:
        g.block(x,-.22,baseZ,.52,.74,h+.67,mat)
    if not through:
        ledge(g,-w*.5,w*.5,-.33,baseZ+h*.76,.09,.11,'metal')
        for i in range(2*int(w/3)):
            x=(i//2)*2.08+(i%2)*.26-(int(w/3)-1)*1.04-.13
            g.block(x,-.49,baseZ+.86,.052,.065,.73,'chrome')
    g.box(-w*.5,-.61,baseZ+h,w*.5,.04,baseZ+h+1,mat)
    if letters and (not canopy or depth<=2 or g.mesh.key=='O01'):g.write(letters,0,-.643,baseZ+h+.52,min(.74,w/len(letters)*.82),'sign')
    if canopy:
        g.box(-w*.58,-depth,baseZ+h-.22,w*.58,-.35,baseZ+h-.08,'lightGlass')
        for x in np.linspace(-w*.58,w*.58,max(4,round(w/1.5))):
            g.box(x-.072,-depth-.06,baseZ+h-.34,x+.072,0,baseZ+h-.066,'alloy')
            if g.mesh.key=='O01' and depth>2:
                # 红线外沿用已归档的门厅，避免通用模块连带改动。
                g.rod((x,-depth+.44,baseZ+h),(x,-.15,baseZ+h+1.4),.028,'metal',4)
        if g.mesh.key=='O01':
            ledge(g,-w*.59,w*.59,-depth,baseZ+h,.12,.37,'alloy')
            return
        # 牌面前方保持净空。钢拉杆在两侧墙垛上，于玻璃外缘的侧梁承力。
        # 原先每榀梁各有斜拉杆，跨过了中间的字面，且下端没有落在梁上。
        h0=baseZ+h
        if depth>2:
            for sg in (-1,1):
                x=sg*w*.574
                g.block(x,.167,h0+1.083,.202,1.064,.411,'steel')
                g.block(x,-.264,h0-.22,.211,.51,1.57,'alloy')
                a=(x,-depth+.324,h0-.036);b=(x,-.38,h0+1.278)
                g.block(x,a[1],h0-.155,.177,.29,.172,'steel')
                g.rod(a,b,.035,'metal',10)
                for pt,target in [(a,b),(b,a)]:
                    g.rod(pt,lerp(pt,target,.087),.059,'alloy',10)
                    g.rod((x-.108,pt[1],pt[2]),(x+.108,pt[1],pt[2]),.037,'steel',8)
            if letters:
                # 钢梁头部的铝板包边承托独立字板。板面略出挑，以门前视高复核。
                depth0=-depth-.179
                ht=min(.732,w/len(letters)*.833)
                half=min(.554*w,max(1.55,len(letters)*ht*.545+.346))
                top=h0+.52+ht*.55+.065
                mid=h0+.52-ht*.55-.067
                for x in np.linspace(-half+.136,half-.136,2+int(half*1.17)):
                    g.block(x,-depth+.028,h0-.298,.071,.182,top-h0+.259,'steel')
                    g.box(x-.126,-depth-.096,h0-.083,x+.126,-depth+.194,h0-.045,'alloy')
                    g.rod((x,-depth+.081,top-.13),(x,-depth+.448,h0-.108),.023,'metal',7)
                dye={'C05':'pale','H06':'stone','N06':'cloud','S08':'ivory','N08':'porcelain'}.get(g.mesh.key,mat)
                g.box(-half,depth0,mid,half,-depth-.046,top,dye)
                for z0 in (mid-.022,top-.003):
                    g.box(-half-.011,depth0-.006,z0,half+.011,-depth+.08,z0+.022,'sash')
                g.write(letters,0,depth0-.029,h0+.52,ht,'sign')
                g.mesh.meta.setdefault('door_letters',[]).append(
                    dict(label=letters,base=list(g.p(0,0,h0)),a=g.a,w=float(w),d=depth,height=ht,letter_y=depth0-.029))
        ledge(g,-w*.59,w*.59,-depth,h0,.12,.37,'alloy')
        # 内檐落水唇、铝合金包边、橡胶压条
        g.box(-w*.59,-depth-.081,h0-.116,w*.59,-depth-.05,h0-.093,'steel')
        g.box(-w*.578,-depth-.09,h0+.151,w*.578,-depth+.091,h0+.176,'silver')
        for sg in (-1,1):
            x=sg*w*.5
            g.block(x,-.462,baseZ+.052,.571,.351,.158,'plinth')
            g.block(x,-.61,baseZ+1.14,.116,.052,.207,'dark')
            g.block(x,-.642,baseZ+1.185,.083,.015,.07,'winter')
        if through:return
        # 窄的门扇防撞带及玻璃上的小告示。纸面不编写具体通知。
        n=max(3,round(w/1.12));cell=(w-.44)/n
        for j in range(n):
            x=-w*.5+.22+(j+.5)*cell
            g.block(x,-.384,baseZ+1.153,cell-.125,.015,.046,'silvergrey')
            g.block(x,-.385,baseZ+1.225,cell-.125,.014,.011,'winter')
        if depth>2 and w>4.:
            x=-w*.5+.22+.514*cell
            g.block(x,-.397,baseZ+1.335,.256,.013,.338,'chalk')
            g.block(x,-.406,baseZ+1.632,.216,.008,.021,'garnet')
            for j in range(6):
                g.block(x-.011*(j%3),-.408,baseZ+1.403+j*.029,.183-.02*(j%3),.007,.007,'silvergrey')
from building_detail import condenser,roofplant,roofworks,outlets,louvre,duct,aperture
def parapet(g,x0,y0,x1,y1,h,m='ivory',height=.67,w=.23):
    g.box(x0,y0,h,x1,y0+w,h+height,m,cap='eave')
    g.box(x0,y1-w,h,x1,y1,h+height,m,cap='eave')
    g.box(x0,y0+w,h,x0+w,y1-w,h+height,m,cap='eave')
    g.box(x1-w,y0+w,h,x1,y1-w,h+height,m,cap='eave')
def corridor(g,a,b,w,z0,z1,closed=True,bands=1,mat='ivory',roof='roofdark',piers=0,glass='petrol',left_open=None):
    # 轴线接到相邻建筑，底面留空。开敞式的走廊保留透视。
    d=dist(a,b);h=(z1-z0)/bands
    s=g.at(*a,direction(a,b))
    for i in range(bands):
        z=z0+i*h
        s.box(0,-w/2,z,d,w/2,z+.35,mat)
        for side in (-1,1):
            p=s.at(0 if side<0 else d,side*w/2,0 if side<0 else 180)
            if closed:
                glazed(p,0,d,.085,z+.35,z+h-.22,max(2,round(d/1.25)),2,'steel',.17,.073,(glass,'blue','aqua','greenGlass'),1,.005)
                p.box(0,-.045,z+.31,d,.15,z+.49,'metal')
            else:
                gap=left_open if side>0 else None
                spans=[(.1,d-.1)] if not gap else [(.1,gap[0]),(gap[1],d-.1)]
                for A,B in spans:handrail(p,[(A,.15,z+.35),(B,.15,z+.35)],1,1.4,'alloy')
                for j in range(0,int(d/5)+1):
                    x=(j+.5)*d/(int(d/5)+1)
                    if gap and gap[0]-.16<x<gap[1]+.16:continue
                    p.block(x,.3,z+.3,.31,.32,h,'pale')
    s.box(0,-w/2-.19,z1-.24,d,w/2+.19,z1+.13,mat,cap=roof)
    if piers:
        locations=piers if isinstance(piers,tuple) else np.linspace(1,d-1,piers) if piers>1 else [d*.5]
        for x in locations:
            for side in (-1,1):s.block(x,side*(w*.5-.46),-.18,.48,.48,z0+.25,'concrete')
    if hasattr(g,'footprint'):s.footprint(rect(0,-w/2,d,w/2),'连廊',bands,z1,ground=False)
def pergola(g,a,b,width=3.5,h=3.48,spacing=5.7,glazing=False):
    l=dist(a,b)
    s=g.at(*a,direction(a,b));n=max(1,round(l/spacing))
    for y in [-width*.38,width*.38]:
        for i in range(n+1):s.block(l*i/n,y,0,.29,.29,h,'ivory')
        s.box(0,y-.11,h-.34,l,y+.11,h,'alloy')
    s.box(-.1,-width/2,h,l+.1,width/2,h+.24,'ivory',cap='lightGlass' if glazing else 'rooflight')
    if glazing:
        for i in range(n*3):s.block(l*i/(n*3),0,h+.24,.1,width,.12,'whiteframe')
    s.flat(0,-width*.6,l,width*.6,.096,'plaza')
    s.footprint(rect(0,-width/2,l,width/2),'雨廊',1,h,ground=True)
def skin_roof(g,x0,y0,x1,y1,z,zhi,roof='skyroof',frm='alloy',nx=8,ny=6):
    def ht(y):return (y-y0)*(zhi-z)/(y1-y0)+z
    g.quad((x0,y0,z),(x1,y0,z),(x1,y1,zhi),(x0,y1,zhi),roof)
    for i in range(nx+1):
        x=x0+(x1-x0)*i/nx
        g.beam((x,y0,z+.047),(x,y1,zhi+.047),.105,.194,frm)
    for j in range(ny+1):
        y=y0+(y1-y0)*j/ny
        g.beam((x0,y,ht(y)+.041),(x1,y,ht(y)+.041),.14,.14,frm)

@dataclass
class Bay:
    body:str='beige'
    trim:str='ivory'
    frame:str='grayframe'
    glass:tuple=GL
    pitch:float=3.78
    ratio:float=.68
    sill:float=1.02
    head:float=.53
    depth:float=.27
    mull:int=3
    floorband:float=.12
    hood:float=.22
    ac:float=.06
    edge:float=.55
    tall:bool=False
    quality:int=1
    lamp:float=.011
    lips:bool=False
    screen:bool=False
    style:int=0
from dataclasses import replace as vary
def window_row(s,w,h,z,bay,n=0,skip=(),use=None,seed=0):
    # 后墙在 +depth 位置。窗间墙、过梁、窗台和分梃均为独立构件。
    bt=bay
    seed=stable((s.mesh.key,round(s.x,1),round(s.y,1),round(z,2),seed))
    rnd=random.Random(seed);d=bt.depth
    margin=bt.edge
    n=n or max(1,round((w-2*margin)/bt.pitch))
    pitch=(w-2*margin)/n
    bot=z+bt.sill;top=z+h-bt.head
    m=bt.body
    if top<bot+.32 or bt.ratio<.01 or w-2*margin<.85:
        s.box(0,0,z,w,d+.21,z+h,m,(0,1,3))
    else:
        if bot>z+.01:s.box(0,0,z,w,d+.14,bot,m,(0,1,3,4))
        if top<z+h-.01:s.box(0,0,top,w,d+.14,z+h,m,(0,1,3,5))
        prev=0.
        for i in range(n):
            if i in skip:continue
            x=margin+pitch*(i+.5)
            aw=pitch*bt.ratio
            if bt.style==1 and i%3==0:aw*=.6
            if bt.style==2 and i%3==1:aw*=.54
            if bt.style==3:aw*=.55 if i%2 else 1.
            x1=x-aw*.5;x2=x+aw*.5
            s.box(prev,0,bot,x1,d+.16,top,m,(0,1,3))
            prev=x2
            tint=bt.glass[rnd.randrange(len(bt.glass))]
            if rnd.random()<bt.lamp:tint='warmglass' if rnd.randrange(5) else 'lit'
            if bt.quality==0:
                s.panel(x1,x2,d,bot,top,tint)
                s.panel(x1+aw*.48,x1+aw*.52,d-.03,bot,top,bt.frame)
                if aw>2:s.panel(x1,x2,d-.06,top-.54,top-.456,bt.frame)
            else:
                # 与外机布置分开取随机数，换窗型不影响外部构件的相对排列
                (use if callable(use) else aperture)(s,x1,x2,bot,top,bt,tint,seed+401*i)
            if bt.ac and rnd.random()<bt.ac:
                condenser(s,x2-.527+(rnd.random()-.5)*.12,bot-.797+.077*rnd.random() if bt.sill>.86 else bot+.2,bt.quality>1)
            if bt.lips and bt.quality==0:
                s.box(x1-.047,-.098,bot-.095,x2+.047,d,bot+.013,bt.trim,(0,1,3,4,5))
        s.box(prev,0,bot,w,d+.16,top,m,(0,1,3))
    if bt.floorband:
        ledge(s,0,w,0,z+h-.045,.104,bt.floorband,bt.trim)
    if bt.hood:
        ledge(s,-.018,w,0,top+.093,bt.hood,.133,bt.trim)
    if bt.screen:
        for k in range(n+1):
            x=margin+k*pitch
            s.block(x,-.12,z,.18,.38,h,bt.trim)
def facade(g,w,levels,H,bay,start=0,n=0,front=False,columns=0,entrance='',drains=False,custom=None):
    h=(H-start)/levels
    for j in range(levels):
        b=custom(j) if custom else bay
        if b is None:continue
        window_row(g,w,h,j*h+start,b,n,seed=j)
    if columns:
        for x in np.linspace(.24,w-.24,columns+1):
            g.block(x,-.26,start,.42,.62,H-start+.21,bay.trim)
    if drains:outlets(g,w,start,h,levels,bay.edge,bay.pitch)
    if front:
        width=min(max(5.25,w*.195),12.2)
        if width>w-2:width=w*.72
        g.block(w*.5,-.22,-.03,width+1,1.17,1.03,'plinth',cap='pavement')
        portals(g.at(w*.5,-.26),width,.99,min(3.52,h-.76),entrance,True,bay.trim)
        tread=.315 if g.mesh.key=='H05' else .384
        g.stairs(w*.5,-.776-6*tread,width+1,6,.162,tread)
def sides(g,w,d):
    return [(g.at(-w/2,-d/2),w),(g.at(w/2,-d/2,90),d),(g.at(w/2,d/2,180),w),(g.at(-w/2,d/2,-90),d)]
def blockhouse(g,x,y,w,d,F,H,bay,a=0,z=0,label='主体',ends=None,door=-1,letters='',cols=None,plant=1,skirt=True,
               roof='roof',drains=True,blank=(),fronts=None,trim=.76,ground=True,rooftype=0,cap=True):
    """上边界 H，底标高 z。按单元记录位置和楼层，高低翼可分别编辑。"""
    s=g.at(x,y,a);top=H
    s.footprint(rect(-w/2,-d/2,w/2,d/2),label,F,H,ground)
    t=bay.depth+.09
    s.box(-w/2+t,-d/2+t,z,w/2-t,d/2-t,H,'plinth' if skirt else bay.body,cap=roof)
    if z<.11 and skirt:
        s.box(-w/2-.082,-d/2-.082,-.22,w/2+.082,d/2+.082,.44,'plinth')
    if ends is None:ends=vary(bay,ratio=.34,pitch=5.6,mull=1,ac=.0,hood=0,quality=1,edge=1.56,lips=False,screen=False)
    if isinstance(door,int):door=[door]
    for i,(p,l) in enumerate(sides(s,w,d)):
        B=fronts[i] if fronts and i in fronts else (ends if i%2 else bay)
        if i in blank:B=vary(B,ratio=0,hood=0,ac=0)
        if type(B)==list:
            custom=lambda j:B[j]
            first=next(v for v in B if v)
        else:custom=None;first=B
        facade(p,l,F,H,first,z,front=i in door,columns=cols.get(i,0) if cols else 0,entrance=letters if door and i==door[0] else '',
               drains=drains and l>21 and first.quality>0,custom=custom)
    if not cap:return s
    s.box(-w/2-.19,-d/2-.19,H-.09,w/2+.19,d/2+.19,H+.087,bay.trim,cap=roof)
    parapet(s,-w/2,-d/2,w/2,d/2,H+.06,bay.trim,trim,.255)
    if z>.01:s.box(-w/2,-d/2,z-.27,w/2,d/2,z+.09,bay.trim)
    roofworks(s,w,d,H,bay,plant,rooftype,trim,label,roof)
    if rooftype==1:
        s.block(0,-.16*d,H+.12,w*.45,5.14,1.31,'metal')
        skin_roof(s,-w*.225,-.16*d-2.6,w*.225,-.16*d+2.6,H+1.45,H+1.8,'skyroof','alloy',max(4,int(w*.28)),3)
    elif rooftype==2:
        for i in range(3):
            s.block(0,(-.24+.24*i)*d,H+.16,w*.46,.24,1.41,'ivory')
        for u in np.linspace(-w*.23,w*.23,11):s.block(u,0,H+1.54,.29,.57*d,.31,'alloy')
    return s

