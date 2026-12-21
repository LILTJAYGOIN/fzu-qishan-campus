"""法学楼。门廊题字据 H5，树池与开放回廊据 H3、H4、H6。
层高、入口轴向、各栋设备在总图上未标注，按相对尺度复原。
"""
from modules import *
from building_detail import access_unit
from jiaxi import letters

def roofs(g,i):
    # 按梯间、风管和维护通道分组，避开屋顶女儿墙。不同栋的冷凝机不共用台座。
    rng=random.Random(6356+i)
    for sign in [-1,1]:
        xy1=((-15.921,-4.791),(16.28,3.687)) if not i else ((-16.557,-4.461+i),(16.49,5.354-i*1.519))
        x,y=xy1[int(sign>0)]
        height=(2.496,2.652,2.271)[i]
        w=(3.434 if sign<0 else 4.2)if not i else 4.638
        s=g.at(x,y,180 if sign<0 else 0,16.754)
        access_unit(s,0,0,.024,w,5.61,height,('latte','honey','sand')[i],'ivory',rng,int(i==1))
        s.box(-w*.5-.18,-2.981,height+.209,w*.5+.18,-2.841,height+.279,'coping')
        s.tube(w*.5-.361,1.838,height+.215,height+.782,.14,'slip',8)
        s.tube(w*.5-.361,1.838,height+.758,height+.894,.27,'alloy',8)
        if (i,sign) in [(1,1),(2,-1),(0,1)]:
            x0=w*.5-.551
            s.tube(x0,-2.31,.12,height+.463,.049,'iron',8)
            s.tube(x0,-2.31,height+.45,height+1.863,.019,'alloy',6)
    # 机组、线槽与架空支架。每行保留检修余量。
    layouts=[
        [(-14.46,-15.321,3,2.176,.831,3),(6.29,12.32,2,3.811,.903,0),(-7.117,16.213,2,2.639,.696,2)],
        [(-5.42,12.751,4,2.354,1.,3),(9.797,16.48,2,3.283,.901,5),(-14.476,-12.47,2,2.245,.746,2)],
        [(7.284,15.382,3,2.043,.856,3),(-14.819,-16.68,3,2.99,.791,0),(3.472,-13.9,2,2.2,.773,3)]]
    for x,y,count,d,s,typ in layouts[i]:
        a=g.at(x,y,z=16.823)
        w=(count-1)*d
        for n in range(count):
            roofplant(a,n*d,0,0,s*rng.uniform(.977,1.022),typ,180 if y<0 else 0)
        side=-1 if y>0 else 1
        for j in range(2):
            d0=(1.013+j*.144)*side
            a.block(.5*w,d0,.189-.061*j,w+2.61,.105,.098,'pipe'if j else'metal')
            for n in range(count):duct(a,[(n*d-.485+.163*j,d0,.242),(n*d-.485+.163*j,.628*side,.242),(n*d-.485+.163*j,.314*side,.351)],.037,'alloy')
        for q in np.linspace(-1.11,w+1.11,ceil((w+2.22)/1.97)+1):
            a.block(q,1.09*side,.012,.139,.586,.123,'concrete')
        a.block(w+1.252,1.046*side,.002,.46,.58,.432,'filter',cap='coping')
    for n in range(10+i):
        x,y=(rng.uniform(-18.,18.),(-1 if n%2 else 1)*rng.uniform(11.28,17.98))
        if any(a-1.935<x<a+(l-1)*d+1.883 and abs(y-b)<1.913 for a,b,l,d,s,ty in layouts[i]):continue
        z=16.821
        g.tube(x,y,z,z+.114,.236,'roofdark')
        g.tube(x,y,z+.107,z+.549,.093,'pipe')
        g.tube(x,y,z+.518,z+.67,.156,'metal',12,top=.131)

def atrium(g):
    # 开敞木台，板件错接。原图 P159359 的内线沿三侧留植带。
    x0=-2.361;y0=-.542
    t=g.at(x0,y0)
    t.box(-9.673,-5.88,.098,14.852,5.749,.235,'slate')
    rng=random.Random(801712)
    ring=Point(0,0).buffer(2.463,quad_segs=24)
    for k,y in enumerate(np.arange(-5.837,5.714,.16)):
        begin=-9.688
        end=begin+1.887+(k*1.711)%2.784
        while begin<14.838:
            if end>14.069:end=14.84
            p=rect(begin,y,end-.009,y+.151).difference(ring)
            t.polygon(p,.245,'deck' if rng.random()>.247 else 'wood')
            if k%4==1 and end<14.146 and hypot(end,y)>2.592:
                t.tube(end-.031,y+.031,.244,.249,.009,'iron',5)
            begin=end;end+=rng.choice([2.774,3.8,4.284])
    # 低矮环形坐凳，四周木平台和树下地被之间留排水边。
    t.prism(ring,.124,.634,'plinth',cap='mulch')
    t.prism(ring.buffer(.081).difference(ring.buffer(-.383)),.621,.698,'slate',cap='wood')
    for a in range(0,360,9):
        t.at(0,0,a).flat(2.081,-.006,2.55,.006,.7,'iron')
    for s in (-1,1):
        t=g.at(0,5.424 if s>0 else -6.527,180 if s<0 else 0)
        t.box(-12.511,.0,.122,12.482,1.181,.339,'plinth',cap='mulch')
        for x in np.arange(-12.35,12.398,.894):
            t.flat(x,-.005,x+.018,1.181,.342,'granite')
    # 台阶平接内院。两层边廊的方砖柱与白色梁线分开。
    for sign in [1,-1]:
        t=g.at(.017,6.927 if sign>0 else -7.371,0 if sign>0 else 180)
        h=4.185;d=1.128 if sign>0 else 1.949
        for j in (1,2,3,4):
            b=j*h
            t.box(-14.295,-.082,b-.317,14.293,d,b,'ivory',cap='tile' if j!=4 else 'roof')
            if j!=4:
                t.box(-14.262,-.073,b,14.262,.105,b+.856,'porcelain',OPEN,cap='coping')
                t.block(0,-.084,b+.934,28.572,.057,.058,'grayframe')
            if j<3:
                for x in np.arange(-12.212,13.011,2.677):
                    t.flat(x-.295,.18,x+.295,.769,b-.323,'light')
        for x in np.linspace(-14.077,14.106,7):
            t.block(x,0,.212,.574,.697,16.681,'latte')
            t.block(x,-.167,.214,.582,.408,.229,'plinth')
            t.block(x,.2,16.851,.622,1.14,.315,'coping')
    # 信箱位于廊下，保留活动照片中通往木台的门洞，不加临时横幅。
    q=g.at(13.627,2.271,-90)
    q.block(0,0,.174,5.416,.592,1.826,'steel')
    for i in range(10):
        for j in range(6):
            x=-2.402+i*.534;v=.278+j*.276
            q.block(x,-.301,v,.514,.061,.266,'metal')
            q.block(x,-.337,v+.178,.317,.017,.026,'iron')
            q.block(x+.163,-.342,v+.094,.063,.015,.046,'brass')

def law(g,tan,cler):
    # P43330、P43335。院楼南北两翼进深不同，东边为窄跨。西口与树池轴线对齐。
    bay=vary(tan,body='latte',frame='grayframe',pitch=3.961,ratio=.641,mull=2,lips=True,quality=2,ac=.089,trim='porcelain')
    for south in (True,False):
        y,d=((-14.269,10.31) if south else (13.464,11.652))
        s=blockhouse(g,.209,y,40.236,d,4,16.73,bay,label='南楼' if south else '北楼',fronts={2 if south else 0:vary(bay,body='beige',pitch=3.712,ac=.123,trim='ivory')},ends=vary(cler,pitch=3.87,ratio=.57,hood=.118),plant=0,trim=.838)
        t=s.at(0,-.5*d if south else .5*d,0 if south else 180)
        for x in np.linspace(-19.73,19.73,11):
            t.block(x,-.145,.285,.472,.347,16.562,'latte')
        t.box(-20.27,-.649,16.027,20.23,.035,16.284,'ivory')
        for j in (1,2,3):
            t.box(-20.198,-.307,4.182*j-.28,20.263,.011,4.182*j-.038,'beige')
    for a,x,w in [(90,16.627,5.143),(-90,-16.663,4.729)]:
        b=vary(cler,body='beige'if a>0 else'latte',pitch=3.91,ratio=.606,frame='grayframe',mull=2,quality=2)
        blockhouse(g,x,-.693,16.995,w,4,16.73,b,a=a,blank=(1,3),plant=0,drains=False,label='东侧窄跨' if a==90 else '西侧窄跨')
    atrium(g)
    roofs(g,0)
    # P159388 的西入口上盖，门梁尺度按 H5 合影的七个题字估算。
    q=g.at(-19.102,-.831,-90)
    portals(q,5.951,.181,3.208,'',False,'latte')
    q.box(-4.688,-3.161,.017,4.757,.108,.181,'granite',cap='tile')
    q.box(-4.774,-3.286,3.793,4.836,.246,4.213,'porcelain',cap='coping')
    for x in (-4.356,4.368):
        q.block(x,-2.639,.155,.623,.669,3.812,'latte')
        q.block(x,-.868,.164,.529,.549,3.794,'latte')
    for x in np.linspace(-4.376,4.376,5):
        q.block(x,-1.719,3.644,.244,3.117,.266,'ivory')
    for y in (-3.041,-1.428):
        q.block(0,y,3.579,9.517,.244,.323,'ivory')
    q.box(-4.757,-3.289,3.644,4.788,-3.063,4.162,'ivory')
    q.block(0,-3.276,4.211,9.674,.16,.073,'slate')
    t=q.related('H01ID','法学院 · 西廊金字',kind='sign',src='H5')
    letters(t,'福州大学法学院',.0,-3.334,3.913,.442,'goldleaf','bronze','simkai',1.98,False,.042)
    q.stairs(0,-3.217,9.421,2,.096,.443,-.013,'granite',False)
    q.flat(-4.71,-10.089,4.735,-3.711,.062,'paver')

