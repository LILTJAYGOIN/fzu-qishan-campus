"""第一学科群北楼内院低跨与东端楼梯。
环资附跨东、南边线取自 P159744，西面避开 P40397–398 的架空连廊。
B1 校园地图中景有明显浅屋面。层数及立面尚无完整实景，以隔壁 2F 低跨作高度参考。
"""
from modules import *
def annex(g,b):
    # g = W02；y 加 99.76 还原为北楼局部坐标
    p=g.at(-36.323,-115.54+99.76)
    h=7.628
    sand=vary(b,body='beige',trim='jxstone',pitch=3.211,ratio=.78,head=.66,sill=1.171,ac=.167,hood=.113,edge=.42,frame='sash')
    bl=blockhouse(p,0,0,24.661,13.522,2,h,sand,label='院内浅色低跨（高度暂估）',
         ends=vary(sand,ratio=.489,pitch=4.36,ac=.076,sill=1.368),blank=(2,3),plant=0,roof='rooflight',drains=False,trim=.338)
    for xx in (-11.838,11.85):
        p.tube(xx,-6.873,.267,h+.128,.083,'pipe',9)
        p.rod((xx,-6.873,.268),(xx,-7.041,.196),.083,'pipe',9)
        for z in (.453,2.528,3.84,5.72,7.077):p.tube(xx,-6.873,z,z+.053,.094,'metal',8)
        p.block(xx,-7.021,.125,.515,.47,.019,'steel')
        for j in range(-3,4):p.block(xx+j*.064,-7.021,.145,.041,.416,.009,'jet')
    # 小屋面防水卷材搭接、变形缝、檐内泄水
    for x in (-10.91,-7.883,-4.856,-1.829,1.198,4.225,7.252,10.279):
        p.block(x,.0,h+.087,.037,13.11,.009,'coping')
    for y in [-6.12,6.093]:
        p.block(.0,y,h+.088,24.186,.154,.011,'roof')
        for x in [-11.72,11.74]:p.block(x,y,h+.102,.36,.247,.017,'grayframe')
    p.block(-12.667,.47,7.813,.985,6.814,.168,'rooflight')
    p.block(-12.685,.47,7.977,.926,6.84,.047,'coping')
    for xx in [-10.84,8.528]:
        p.tube(xx,4.383,h+.079,h+.713,.128,'metal',10)
        p.tube(xx,4.383,h+.627,h+.749,.184,'silver',10)
    # 东侧入口。保留正中人行路。实景尚不足以认定低跨用途，不写门牌。
    e=p.at(12.367,-1.661,90)
    e.block(.0,-.117,.137,4.336,.363,3.426,'stoneGrey')
    for x in [-1.982,1.982]:e.block(x,-.227,.18,.495,.508,3.484,'jxstone')
    glazed(e,-1.73,1.73,-.341,.298,2.687,4,1,'alloy',.077,.073,('night','smoked','navy'),2,.0)
    glazed(e,-1.73,1.73,-.341,2.69,3.381,4,1,'alloy',.077,.063,('aqua','petrol'),1,.0)
    for x in [-.137,.137]:e.tube(x,-.509,1.041,1.72,.022,'silver',8)
    e.box(-2.498,-.858,.134,2.498,.22,.273,'plinth',cap='step')
    e.box(-2.641,-1.077,.131,2.641,-.839,.198,'stone',cap='step')
    skin_roof(e,-2.34,-1.905,2.34,.013,3.519,3.63,'skyroof','silver',4,2)
    for xx in [-1.893,1.893]:e.rod((xx,-1.774,3.597),(xx,-.122,4.276),.025,'silver',7)
def stair_wall(p,n,H):
    """东端狭窗留 157 mm 实体进深。内侧黑色橡胶、外侧滴水线和窗台。"""
    a,b=-1.669,.774
    x0,x1=-3.013,2.882
    p.box(x0,-.018,.14,a,.516,H+.231,'porcelain')
    p.box(b,-.018,.14,x1,.516,H+.231,'porcelain')
    p.box(a,.241,.14,b,.516,H+.231,'plinth')
    p.box(-3.056,.399,15.849,2.971,4.02,H+.181,'ivory',cap='roof')
    u=.14
    for k in range(n):
        for j in range(2):
            z=k*3.94+1.671+j*.739;z1=z+.449
            p.box(a,-.018,u,b,.293,z,'porcelain')
            p.box(a+.004,.187,z,b-.003,.225,z1,'jet')
            glazed(p,a+.035,b-.035,.141,z+.027,z1-.026,3,1,'grayframe',.064,.044,('night','navy','smoked','gshade'),1,0.)
            for xx in [a+.018,b-.018]:p.block(xx,.074,z+.02,.031,.179,z1-z-.041,'silver')
            p.box(a-.065,-.127,z-.057,b+.067,.189,z+.014,'ivory',cap='coping')
            p.box(a-.063,-.119,z-.079,b+.064,-.09,z-.054,'grayframe')
            p.box(a,-.026,z1-.024,b,.164,z1+.008,'stoneGrey')
            # 左右窄扇沿导轨错开，四周压边
            xx=b-.091 if (j+k)%2 else a+.091
            p.block(xx,.071,z+.171,.022,.045,.109,'metal')
            u=z1
    p.box(a,-.018,u,b,.291,H+.231,'porcelain')
    for x in [-3.096,2.924]:p.block(x,-.137,.05,.164,.49,H+.275,'cloud')

def chem_motto(s):
    """2022年福大新闻网 26889、2023年院庆 jxgE01 及 P42_641 交叉复原中墙。
    旧图 chemAct01 仅四字，保留两侧透空格门和吊顶纵深。"""
    from jiaxi import letters
    s.box(-3.884,14.251,3.872,3.89,20.44,7.231,'slab')
    s.box(-3.957,14.125,3.911,3.951,14.284,4.071,'stoneGrey')
    for j in range(9):
        x=-3.891+j*.864
        for lower,upper,b in ((4.068,4.681,'slab'),(4.688,5.971,'slab'),(5.978,7.218,'slate')):
            s.box(x+.004,14.159,lower,x+.86,14.268,upper,b)
    # 字、徽与后方墙体分离，同一套立面在低角度和斜俯视均可见。
    for side,text in [(-1,'筚路蓝缕'),(1,'守正创新')]:
        letters(s,text,side*1.565,14.112,5.333,.574,'brassLetters','bronze','simkai',1.217,False,.044)
    for x in [-3.844,3.844]:
        s.box(x-.047,14.118,3.972,x+.047,14.196,7.236,'steel')
    def stroke(pts,r=.013,mat='alloy'):
        for (x,z),(y,w) in zip(pts,pts[1:]):
            s.rod((x,14.063,z+6.491),(y,14.063,w+6.491),r,mat,6)
    for r in [.361,.347,.289]:stroke(arc(0,0,r,0,360,56),.0085)
    stroke(arc(.009,-.023,.183,113.,319.,36),.015)
    stroke([(-.038,-.098),(-.038,.181),(.081,.181)],.014)
    stroke([(-.038,.063),(.029,.063)],.013)
    stroke(arc(.044,-.066,.055,193.,360.,12),.014)
    stroke([(.099,-.067),(.099,.088)],.014)
    for j in range(34):
        a=j*tau/34.
        stroke([(.308*cos(a),.308*sin(a)),(.332*cos(a),.332*sin(a))],.005)
    # 内凹反光槽、线灯与洗墙筒灯。近侧石墙在低角度照片里高亮，后方保留暗面。
    for xx in [-3.697,3.697]:
        s.box(xx-.09,7.943,7.026,xx+.09,14.51,7.235,'porcelain')
    for yy in (8.167,10.193,12.41):
        s.block(0.,yy,7.033,7.313,.139,.192,'slab')
    for x in [-2.178,.0,2.178]:
        for y in (9.046,10.72,12.936):
            s.block(x,y,7.101,.211,.211,.15,'grayframe')
            s.tube(x,y,7.093,7.106,.072,'light',10)
def indoor_greenery(s,x,y,scale):
    """光滑陶盆、室内喜林芋。盆底和地板相接。"""
    p=s.at(x,y,19.,.205)
    p.tube(0,0,.022,.441,.243,'stoneGrey',18,.332)
    p.tube(0,0,.414,.488,.344,'porcelain',18,.328)
    p.tube(0,0,.488,.49,.311,'mulch',19)
    rng=random.Random(stable((x,y)));u=rng.uniform
    for j in range(19):
        a=j*2.401+u(-.13,.14);b=scale*u(.27,.779)
        frac=(j+.25)/19.
        r=(.51-.181*frac)*scale
        h=.483+(frac*.652+b)*scale
        root=(.061*cos(a),.061*sin(a),.467)
        elbow=(.172*cos(a),.172*sin(a),h-.26)
        neck=(r*cos(a),r*sin(a),h)
        p.rod(root,elbow,.014,'pine2',5,.011);p.rod(elbow,neck,.011,'pine',5,.008)
        m=rng.choice(('pine','frond','leafgreen','pine2','frond2'))
        def arcpt(f,sd):
            w=sin(f*pi)**.67*.146*sd
            t=r+f*.35-.062*f*f
            return t*cos(a)-w*sin(a),t*sin(a)+w*cos(a),h+.093*sin(f*pi)-f*f*.237-.26*abs(w)
        for side in [-1,1]:
            for i in range(5):
                f=i*.2;k=(i+1)*.2
                q=[arcpt(f,0),arcpt(k,0),arcpt(k,side),arcpt(f,side)]
                p.quad(*q,m)
def foyerdetail(s):
    # JX2 校友活动门厅下可见灯、室内绿植、壁面消防箱和玻璃门腰贴。
    indoor_greenery(s,-1.338,5.715,.957)
    indoor_greenery(s,2.531,6.866,.824)
    for x in (-2.758,2.758):
        d=1 if x>0 else -1
        w=s.at(x,4.941,-90*d)
        w.block(.0,.312,.185,6.102,.563,4.311,'ivory')
        w.box(-3.077,-.016,.207,3.087,.147,.377,'stoneGrey')
        if d<0:
            w.block(-.418,-.027,.722,1.076,.31,1.337,'grayframe')
            w.box(-.934,-.212,.741,.083,-.162,2.03,'garnet')
            for xx in (-.658,-.151):
                w.block(xx,-.209,.956,.34,.026,.802,'glass')
                w.block(xx+.153,-.262,1.222,.042,.057,.126,'metal')
            w.write('消火栓',-.401,-.254,1.918,.142,'ivory','simhei',1.48)
        else:
            for t in (-.85,.41,1.67):
                w.box(t-.568,-.066,1.109,t+.573,.078,2.366,'wood')
                w.box(t-.539,-.085,1.146,t+.534,-.041,2.329,'slab')
                for j in range(9):w.block(t,-.095,1.37+j*.071,.832,.015,.016,'grayframe')
    # 开向通道的门扇，顶部窄铰链与闭门器
    for x in (-2.121,-.001,2.121):
        for u in (-.936,.924):
            s.block(x+u,1.868,2.464,.219,.192,.092,'grayframe')
            for z in [.323,2.198]:s.block(x+u,1.862,z,.112,.153,.126,'alloy')
        s.panel(x-.947,x+.947,1.844,1.363,1.499,'garnet')
        for xx in [x-.541,x+.541]:s.write('福州大学',xx,1.838,1.43,.078,'ivory','simkai',1.521)
    for x in [-2.474,2.474]:
        for y in [-2.402,-1.308,-.245,.81]:
            s.tube(x,y,3.949,4.059,.043,'alloy',8)
            s.tube(x,y,4.045,4.087,.026,'steel',6)
    # 雨棚接水槽及端部排水弯头，避开金字和门牌
    for x in [-2.583,2.583]:
        s.box(x-.071,-2.477,3.836,x+.067,1.382,3.996,'grayframe',cap='slate')
        s.rod((x,-2.278,3.887),(x,-2.289,3.698),.047,'pipe',7)
        s.rod((x,-2.289,3.698),(x,-2.473,3.689),.046,'pipe',7)

def southport(g,b):
    """环资 35 号东南端。四根图示角柱约 0.62 m，P77017—20、39158—59。
    总图 4F/1，卫星图东南角为浅色面。按有顶单层廊推定，不封闭图上的虚线边。
    """
    x0,x1=27.337,33.341
    y0,y1=-151.012,-142.984
    g.footprint(rect(x0,y0,x1,y1),'东南角有顶廊',1,4.186,False)
    g.mesh.meta['ht']+='。P39158、39159、77017 至 77020。东南角廊柱约 0.62 m'
    g.mesh.meta['check']+=' 东南角按虚线和柱位作单层敞廊，上盖和朝向仍需照片复核。'
    # 台地、线性排水，进门台阶高差分到近路方向。
    g.prism(rect(24.913,y0,27.328,-143.),.03,.161,'step',cap='tile')
    g.box(x0-.055,y0-.052,-.157,x1+.073,y1+.133,.164,'step',cap='pavement')
    for x in [x0+.253,x1-.26]:
        g.box(x-.046,y0+.19,.163,x+.041,y1-.291,.168,'plinth')
    for x in [27.055,33.046]:
        for y in [-150.695,-143.313]:
            # 倚墙角的柱身替代背后被遮挡的小段裙墙表面。
            g.block(x,y,.161,.622,.626,3.785,'jxstone')
            g.block(x,y,.159,.68,.689,.608,'granite',cap='coping')
            g.block(x,y,3.563,.727,.707,.225,'cloud')
            for z in [.801,1.758,2.715]:g.block(x,y,z,.627,.628,.013,'plinth')
        g.block(x,-146.96,3.551,.379,7.703,.477,'ivory')
    for y in [-150.696,-146.825,-143.295]:
        g.block(30.117,y,3.568,6.42,.323,.461,'jxstone')
        g.block(30.13,y,3.539,1.784,.152,.045,'grayframe')
        g.block(30.13,y,3.521,1.689,.097,.021,'warmbulb')
    g.box(26.721,y0-.139,3.946,33.507,y1+.033,4.123,'ivory',cap='rooflight')
    g.box(26.711,y0-.153,4.098,33.517,y1+.035,4.197,'jxstone',cap='coping')
    for x in [26.887,33.366]:
        g.block(x,-147.127,4.182,.193,7.864,.138,'porcelain',cap='eave')
    for x in [27.341,32.623]:g.tube(x,-150.429,.211,3.965,.059,'pipe',8)
    g.box(27.44,-151.182,.124,32.623,-151.1,.142,'jet')
    for t in np.arange(27.461,32.61,.067):
        g.block(t,-151.139,.141,.041,.131,.014,'metal')
    # 东端退进的单层实验室，仍留出向北的侧路。
    blockhouse(g,21.848,-149.006,9.821,4.163,1,4.125,
               vary(b,body='beige',ratio=.674,edge=.716,ac=.0,hood=.182),label='东南低层侧室',
               ends=vary(b,ratio=.428,edge=.64,ac=.0,hood=.0),blank=(2,3),plant=0,trim=.33,roof='rooflight')

def labcourt(g,sand):
    # 化学实验楼南、北翼间的小楼。P39294、40515—16、40822。按 1F 图签落地，X 为架空廊。
    body=vary(sand,body='beige',edge=.556,sill=1.176,ratio=.712,hood=.148,head=.839,ac=.079,style=0)
    end=vary(body,ratio=.52,edge=.697,ac=.0)
    g.mesh.meta['check']='西侧低跨按 P39294、40515、40516、40822 恢复一层进退和接廊。其余屋脊、侧门和窗型为推估。'
    g0=g.at(-54.456,59.743)
    blockhouse(g0,0,0,20.279,12.839,1,4.691,body,label='北院一层实验跨',door=-1,ends=end,blank=(3,),plant=1,rooftype=0,trim=.352)
    blockhouse(g,-47.369,69.095,6.152,6.088,1,4.558,vary(body,ratio=.625,ac=0.),label='北院连室',ends=end,blank=(0,2),plant=0,trim=.326)
    g.box(-44.502,53.386,.094,-43.101,55.351,4.552,'pale',cap='roof')
    g.box(-44.559,53.307,4.53,-43.046,55.412,4.672,'ivory',cap='coping')
    p=g.at(-52.034,53.26)
    p.box(-1.208,-.461,.11,1.204,.433,3.847,'jxstone')
    glazed(p,-1.034,1.031,-.482,.263,3.003,3,2,'alloy',.079,.046,('navy','gshade','glass'),2,.014)
    p.box(-1.247,-.912,.118,1.251,-.352,.273,'granite',cap='step')
    g.footprint(rect(-53.743,47.229,-50.323,53.314),'跨院雨廊',1,4.034,False)
    g.box(-53.818,47.201,3.776,-50.247,53.33,4.064,'pale',cap='roof')
    for x in [-53.461,-50.601]:
        g.block(x,50.3,3.619,.216,6.024,.217,'ivory')
        g.block(x,50.3,4.048,.182,6.016,.127,'pale',cap='coping')
        for y in [47.856,52.927]:
            g.block(x,y,.076,.318,.334,3.668,'jxstone')
            g.block(x,y,.086,.388,.398,.658,'granite')
    for y in [47.836,52.977]:
        g.block(-52.013,y,3.501,3.696,.236,.141,'eave')

