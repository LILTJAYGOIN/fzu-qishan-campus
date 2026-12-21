"""入口的窗洞、玻璃、地面和门厅。所有坐标相对门框，+Y 指向室内。
只在有实质内景的门厅开洞。保留裁剪面以外的建筑网格和已有材质。
"""
from geo import *
def cut(g,box):
    # 依次以六个半空间分离盒子外侧，最后丢弃完全进入切口的凸面。
    lo,hi=np.array(box[:3]),np.array(box[3:])
    mesh=g.mesh
    mesh.bake()
    baked=[];hits=0
    for raw,material in mesh.arr:
        if not len(raw):continue
        v=raw.astype('f8')
        v[:,:,0],v[:,:,1]=g.local(v[:,:,0],v[:,:,1])
        v[:,:,2]-=g.z
        flag=np.logical_and((v.max(1)>lo).all(1),(v.min(1)<hi).all(1))
        if not flag.any():
            baked.append((raw,material));continue
        hits+=int(flag.sum())
        if not flag.all():baked.append((raw[~flag],material[~flag]))
        leftover=[];colors=[]
        def emit(q,m):
            if len(q)<3:return
            def push(a,b,c,d):
                ab=b-a;ac=c-a
                if np.linalg.norm(np.cross(ab,ac))>1.e-7:
                    leftover.append([a,b,c,d]);colors.append(m)
                elif d is not c and np.linalg.norm(np.cross(ac,d-a))>1.e-7:
                    leftover.append([a,c,d,d]);colors.append(m)
            if len(q)==4:push(*q)
            else:
                for i in range(1,len(q)-1):push(q[0],q[i],q[i+1],q[i+1])
        for face,m in zip(v[flag],material[flag]):
            r=face[:3] if np.allclose(face[2],face[3],atol=.000003,rtol=0.) else face
            for axis,edge,sign in ((2,lo[2],1),(2,hi[2],-1),(0,lo[0],1),(0,hi[0],-1),(1,lo[1],1),(1,hi[1],-1)):
                if len(r)<3:break
                a=r[-1];before=sign*(a[axis]-edge)<0.
                keep=[];out=[]
                for b in r:
                    after=sign*(b[axis]-edge)<0.
                    if before!=after:
                        p=a+(b-a)*((edge-a[axis])/(b[axis]-a[axis]))
                        keep.append(p);out.append(p)
                    (out if after else keep).append(b)
                    before=after;a=b
                emit(out,m)
                r=keep
        if leftover:
            q=np.asarray(leftover)
            q[:,:,0],q[:,:,1]=g.p(q[:,:,0],q[:,:,1])
            q[:,:,2]+=g.z
            # 米制世界坐标打包成单精度后，厘米以下裁剪交点可能重合。
            # 把仅剩后半的三角面前置，不保留没有面积的面。
            q=q.astype('f4')
            def area(i,j):
                return np.linalg.norm(np.cross(q[:,i]-q[:,0],q[:,j]-q[:,0]),axis=1)>1.e-8
            A=area(1,2);B=area(2,3)
            sub=(~A)&B
            q[sub]=q[sub][:,[0,2,3,3]]
            good=A|B
            if good.any():baked.append((q[good],np.asarray(colors,np.uint16)[good]))
    mesh.arr=baked
    return hits
def interior(g,w,h,depth,kind):
    # 室内漫反射和点状光源的参数进入场景档案，由渲染器按相机距离选择。
    g.mesh.meta.setdefault('hall_lighting',[]).append([*g.p(0,0,0),w,g.c,g.s,h,depth])
    if kind=='N02':g.mesh.meta['lobby_qg']=True
    half=w/2
    accent={'S08':'tea','H05':'brass','H06':'garnet','N08':'green','N06':'deepblue','N02':'bronze','C05':'cobalt','H04':'garnet'}.get(kind,'navyblue')
    cover={'H04':'slab','S08':'porcelain','H06':'beige','N08':'cloud','N06':'ash'}.get(kind,'ivory')
    g.box(-half,-.223,-.077,half,depth,.029,'slate',cap='tile')
    g.box(-half,-.144,h-.062,half,depth+.038,h+.083,'cloud')
    for side in (-1,1):
        x=side*(half-.026)
        g.block(x,depth*.5-.079,.011,.129,depth+.242,h-.029,cover)
        g.block(x-side*.036,depth*.5-.126,.019,.186,depth+.191,.186,'plinth')
        g.block(x-side*.051,depth*.5-.023,h-.156,.162,depth+.166,.121,'pale')
        g.block(x-side*.356,depth*.498,.021,.174,depth-.22,.017,'stoneGrey')
    # 内侧墙和下一扇分区门。
    g.box(-half,depth-.019,.0,half,depth+.156,h,cover)
    g.box(-half,depth-.059,.031,half,depth-.015,.192,'plinth')
    dx=(.187*half if kind in ('N06','H06','C05')else -.235*half if kind in ('H05','N08')else 0.)
    for x in (dx-1.071,dx+1.071):
        g.block(x,depth-.105,.021,.122,.184,h-.071,'grayframe')
    hh=min(h-.172,2.265)
    for j in (-1,1):
        x=dx+.509*j
        g.block(x,depth-.089,.043,.998,.079,hh-.059,'steel')
        g.panel(x-.449,x+.449,depth-.136,.243,hh-.096,'gshade' if j==1 else 'glass')
        g.block(x-j*.364,depth-.208,.846,.031,.04,.617,'chrome')
    g.block(dx,depth-.157,hh,2.218,.196,.09,'grayframe')
    if h>2.674:g.block(dx,depth-.128,hh+.113,2.027,.118,h-hh-.295,'ash')
    # 楼层索引牌。保留版面与字色，不虚构具体实验室名称。
    side=-1 if dx>0. else 1
    x=side*(half+abs(dx)+1.185)*.5+dx
    ww=min(1.619,max(.616,half+abs(dx)-1.779))
    g.block(x,depth-.137,.867,ww,.103,1.047,'metal')
    g.block(x,depth-.211,.922,ww-.041,.059,.932,'pale')
    g.block(x,depth-.251,1.724,ww-.067,.026,.112,accent)
    for i in range(7):
        z=.981+.103*i
        g.block(x-.087,depth-.249,z,ww*.492,.026,.029,'dark')
        g.block(x+.339*ww,depth-.25,z,.081,.026,.036,accent)
    if half>3.727:
        # 等候椅靠墙布置，留出向内的通道。
        m=g.at(-side*(half-.604),depth*.54,side*90.)
        for j in range(3):
            x=(j-1)*.607
            m.block(x,0,.491,.562,.537,.063,'ash')
            m.block(x,.22,.571,.561,.071,.412,'grayframe')
            m.block(x,-.049,.442,.047,.395,.058,'steel')
        m.block(0,0,.368,1.831,.108,.096,'steel')
        for x in (-.78,.78):
            m.block(x,0,.053,.059,.079,.333,'alloy')
            m.block(x,0,.032,.089,.578,.048,'iron')
    # 风口、线性灯具以及天花板拼缝
    for x in np.arange(-half+.64,half,.941):g.block(x,depth*.5,h-.077,.009,depth,.018,'grayframe')
    for j in (.252,.742):
        y=j*depth
        for x in (-.26*w,.26*w):
            g.block(x,y,h-.117,.307,.991,.074,'silver')
            g.block(x,y,h-.132,.246,.911,.019,'light')
            g.block(x+.342,y,h-.077,.241,.418,.021,'ash')
            for k in range(6):
                g.block(x+.342,y-.169+k*.065,h-.082,.223,.025,.011,'steel')
    for i in range(1,int(depth+.26)):
        g.block(0,i,.032,w-.284,.013,.003,'slate')
    # 下沉的入户吸水垫与边角，位置沿着主门扇
    g.box(-1.271,.124,.029,1.271,1.153,.047,'metal',cap='charcoal')
    for j in range(11):g.flat(-1.23,.147+j*.091,1.23,.179+j*.091,.052,'steel')
    if kind in ('H05','S08','C05','H06'):
        # 告示架采用两片斜板。背部连接杆落地。
        f=g.at(half-1.056,.923,-22.)
        for a in (-.225,.225):
            f.beam((a,-.291,.052),(a,.0,1.197),.045,.059,'alloy')
            f.beam((a,.313,.052),(a,.0,1.196),.041,.048,'metal')
        f.quad((-.284,-.262,.324),(.284,-.262,.324),(.284,-.069,1.156),(-.284,-.069,1.156),accent)
        f.quad((-.236,-.236,.467),(.236,-.236,.467),(.236,-.105,1.026),(-.236,-.105,1.026),'chalk')

def entry(g,w,h):
    """裁去门洞。玻璃在前后墙体之外单独传光。"""
    key=g.mesh.key
    depth={'C05':5.687,'N08':4.248,'H04':4.342,'S08':4.198,'H05':6.717,'H06':5.104,'N06':4.484}.get(key,3.773)
    half=w/2-.151
    removed=cut(g,(-half,-.932,.011,half,depth+.032,h-.022))
    g.mesh.meta.setdefault('service_voids',[]).append({'at':list(g.p(0,0,0)),'a':g.a,'w':2*half,'h':h,'d':depth,'cut':removed})
    interior(g,2*half,h,depth,key)
    # 不锈钢门套，多扇门。短跨保留一副对开门。
    bottom=.048
    split=min(h-.19,2.267 if key not in ('N06','C05')else 2.419)
    frame='alloy' if key in ('C05','H05','N06')else 'steel'if key in ('H04','H06')else 'grayframe'
    n=2*max(2,round(half/1.14))
    width=2.*half/n
    active={n//2-1,n//2} if n<8 or key=='H05'else {n//2-3,n//2-2,n//2+1,n//2+2}
    for j in range(n):
        a=-half+j*width;b=a+width;x=.5*(a+b)
        if j in active:
            sd=1 if j+1 in active else -1
            X=x+sd*(width*.5-.141)
            # 玻璃夹和拉手分别接触门扇。
            for y in (-.443,-.121):
                g.rod((X,y,.769),(X,y,1.554),.023,'chrome',8)
                for z in [.867,1.441]:
                    g.rod((X,y,z),(X,-.281,z),.018,'steel',8)
                    g.rod((X,-.331,z),(X,-.241,z),.029,'grayframe',9)
            g.block(x,-.272,.052,width-.061,.072,.132,frame)
            for z in (.112,split-.116):
                g.block(x-sd*(width*.5-.108),-.272,z,.164,.089,.087,'metal')
            g.block(x,-.272,split-.059,width-.05,.071,.074,frame)
        else:g.block(x,-.269,bottom,width,.079,.073,frame)
        g.panel(a+.009,b-.009,-.28,.093,split-.011,'balustrade')
        if split+.123<h:
            g.panel(a+.016,b-.016,-.28,split+.063,h-.035,'balustrade')
    for j in range(n+1):
        x=-half+j*width
        if j and j in active and j-1 in active:
            g.block(x,-.272,split,.052,.081,h-split,frame)
            g.block(x,-.285,.153,.013,.009,split-.171,'ash')
        else:g.block(x,-.279,.031,.083,.102,h-.023,frame)
    for z in [.043,split,h-.019]:
        g.block(0,-.269,z-.025,2*half+.103,.189,.083,frame)
    # 阻挡带贴在玻璃上。各扇之间留出合页和密封条的宽度。
    col={'H05':'cream','C05':'silvergrey','H06':'garnet','N06':'slateblue'}.get(key,'silvergrey')
    for j in range(n):
        x=-half+(j+.5)*width
        g.block(x,-.293,1.103,width-.111,.014,.048,col)
        g.block(x,-.293,1.168,width-.116,.015,.012,'winter')
        if j in active:g.block(x,-.309,1.294,.094,.008,.093,'garnet')
    x=-half+.533*width
    g.block(x,-.295,1.287,.237,.012,.346,'chalk')
    g.block(x,-.305,1.581,.211,.008,.018,'garnet')
    for j in range(6):g.block(x-.011*(j%3),-.306,1.34+j*.029,.174-.023*(j%3),.007,.006,'silvergrey')

