"""杨鸿耀楼的东墙、北墙楼梯间和屋顶。均用第一学科群的局部米制坐标。
东墙开口据 SW01、SWNEW07。北面窗型据 SWNEW05 / 06。未辨清的下部和设备排列为推算。
"""
from modules import *
from building_detail import coping, bracket
from jiaxi import letters
W,D,H=41.61,17.84,20.23
FLOOR=H/5
def veneer(p,x0,x1,z0,z1,depth,holes,body):
    # 按洞口切分面砖。过梁、两侧窗肚、窗台各有进深。
    xt=sorted({z0,z1}|{z for a,b,c,d in holes for z in (c,d)})
    for u,v in zip(xt,xt[1:]):
        cursor=x0
        for a,b,c,d in sorted(holes):
            if v<=c or u>=d:continue
            assert a>=cursor and b<=x1 and c>=z0 and d<=z1
            if a>cursor:p.box(cursor,0,u,a,depth,v,body,(0,1,3,4,5))
            cursor=b
        if cursor<x1:p.box(cursor,0,u,x1,depth,v,body,(0,1,3,4,5))
def east(p,lab):
    holes=[]
    for j in range(5):
        # 高窄窗的下部有一块砖色实栏。最底层大部被榕树遮住。
        z=FLOOR*j
        z0=z+(.79 if j<4 else .416);z1=z+3.627
        holes.append((9.442,11.122,z0,z1))
        b=vary(lab,depth=.231,frame='metal',trim='pale',mull=2,lips=False,tall=False)
        aperture(p,9.442,11.122,z0,z1,b,['night','smoked','navy','blue','night'][j],11183+j)
        if j in (1,3,4):
            p.block(10.282,.084,z0+.072,1.633,.163,.431,'buff',cap='pale')
            p.panel(9.454,11.107,.004,z0+.432,z0+.48,'alloy')
            for x in [9.671,10.781]:
                p.block(x,-.007,z0+.113,.168,.021,.072,'slab')
    # 东南端仅最高层有转角窗和薄挑檐。窄墙上方收白色压顶。
    holes.append((.514,7.964,17.502,19.422))
    veneer(p,0,D,.391,H,.39,holes,'honey')
    aperture(p,.514,7.964,17.502,19.422,vary(lab,depth=.217,mull=10,frame='alloy',tall=False,lips=False),'aqua',14652)
    for i in (0,1,3,4,6):
        l=.514+.745*i
        for j in range(5):
            a=l+.083+.112*j
            p.panel(a,a+.079,.182,17.596,18.792,'blind' if (i+2*j)%3 else 'lightGlass')
    p.box(.02,-.164,17.36,.55,.354,19.866,'ivory')
    p.box(-.36,-.739,19.563,8.778,.221,19.823,'ivory',cap='coping')
    p.box(-.36,-.718,19.537,8.778,-.69,19.571,'iron')
    p.box(-.142,-.12,20.005,D+.08,.13,20.276,'ivory')
    # 东墙竖排。照片可见“杨鸿”，下两字按校方的楼名续写。
    r=p.related('W11EastID','杨鸿耀楼 · 东墙铜色深字与门牌',kind='detail',src='sw01+swnew07')
    letters(r,'杨鸿耀楼',2.617,-.021,11.463,1.425,'jet','coffee','simkai',1.386,True,.065)
    for i in range(4):
        z=14.426-1.975*i
        for x in (2.346,2.78):r.block(x,-.024,z-.081,.045,.071,.093,'iron')
    r.block(16.681,-.064,13.889,.925,.119,.807,'alloy')
    r.block(16.681,-.124,13.926,.863,.037,.74,'cobalt')
    # 门牌大号数字不清，不填推测楼号。
    r.panel(16.344,17.013,-.144,14.108,14.135,'white')
    for x in (16.312,17.05):
        for z in (13.97,14.611):r.block(x,-.147,z,.028,.019,.031,'chrome')
def high_window(p,x,y,z0,z1,w):
    # 楼梯平台的通高玻璃。楼层线后方保留深色背衬与斜向梯段。
    p.box(x,y+.167,z0,x+w,y+.286,z1,'navy')
    for i in range(5):
        z=FLOOR*i+.714
        p.beam((x+.071,y+.097,z),(x+w-.084,y+.097,z+1.819),.136,.128,'slate')
        p.box(x,y+.068,z+1.764,x+w,y+.158,z+1.924,'concrete')
    glazed(p,x,x+w,y,z0,z1,1,12,'metal',.093,.087,('smoked','blue','night','navy'),1,0)
def thin(p,x1,x2,z,w,h,open_leaf=False):
    # SWNEW06 的最下排推窗左扇外翻。
    glazed(p,x1,x2,.151,z,z+h,w,1,'grayframe',.082,.051,('aqua','greenGlass','gshade','glass'),1,0.)
    p.box(x1-.03,-.039,z-.057,x2+.025,.251,z+.01,'coping')
    if open_leaf:
        a=x1+.05;b=x1+(x2-x1)/w-.04
        p.panel(a,b,.077,z+.018,z+h-.021,'night')
        p.quad((a,-.282,z+.242),(b,-.282,z+.242),(b,.039,z+h-.029),(a,.039,z+h-.029),'reflecting')
        for t in (a,b):p.beam((t,-.288,z+.228),(t,.034,z+h-.018),.038,.042,'iron')
        p.block(.5*(a+b),-.279,z+.219,b-a,.062,.039,'alloy')
def landing(p):
    # p 基点在东北角，向西为 +X。白墙厚度单独控制，窗框退入 15 cm。
    p=p.at(0,-.438)
    a=7.782;b=13.239
    holes=[]
    for j in range(5):
        for k in (0,1):
            z=.902+FLOOR*j+k*1.148
            holes.append((9.034,11.98,z,z+.534))
            thin(p,9.034,11.98,z,3,.534,(j,k)==(1,0))
    for j in (0,1):
        for i in (0,1):
            x=9.787+i*.883;z=20.853+j*.756
            holes.append((x,x+.532,z,z+.523))
            thin(p,x,x+.532,z,1,.523)
    veneer(p,a,b,.178,23.376,.482,holes,'ivory')
    for k in range(1,6):
        z=k*FLOOR
        p.panel(a,b,-.009,z-.014,z+.015,'ash')
    for x in (9.206,11.753):p.panel(x-.009,x+.009,-.012,20.416,22.596,'ash')
    for z in (20.416,22.596):p.panel(9.197,11.762,-.012,z-.008,z+.008,'ash')
    high_window(p,6.857,.054,.48,23.332,.924)
    p.box(6.809,.055,.401,6.889,.419,23.381,'metal')
    p.box(b-.061,.022,.16,b,.79,23.246,'ivory')
    p.box(6.79,.406,.34,b,.901,20.236,'steel')
def north(p,lab):
    # 面朝邵武楼的北侧。楼梯间右手为连续排风管，其两侧保留分体外机。
    landing(p)
    for a,b,n in [(0,6.841,2),(13.205,W,8)]:
        edge=.302
        bt=vary(lab,edge=edge,pitch=(b-a-2*edge)/n,hood=0.,ac=0.,ratio=.89,
                mull=4,frame='sash',floorband=0.,tall=False,lips=False,depth=.189,sill=.74,head=.48)
        q=p.at(a,0)
        for j in range(5):
            z=j*FLOOR
            window_row(q,b-a,FLOOR,z,bt,n,seed=j+172)
            for i in range(n):
                mid=edge+(i+.5)*bt.pitch
                x=mid+(.129 if (j+3*i)%4==1 else -.18)
                if (a and ((i,j)in {(2,1),(4,3),(5,2),(7,4),(6,2),(1,1)})) or (not a and (i,j)in {(1,4),(0,3),(0,1)}):continue
                if a and i==0 and j!=1:x-=.436
                if not a and j==1:x+=.544
                if (i+2*j)%3!=0:
                    u=mid+.311*bt.pitch
                    louvre(q,u,.071,z+.814,.637,.569,7,'alloy')
                v=z+.135
                condenser(q,x,v)
                for u in (-.307,.304):bracket(q,x+u,v-.035)
                q.rod((x-.389,-.191,v+.141),(x-.544,.03,v+.068),.024,'pipe',6)
        for i in range(n+1):
            x=edge+bt.pitch*i
            if i in (0,n):continue
            if i%3==1:
                for j in (0,1,3,4):
                    q.block(x,-.025,FLOOR*j+.669,.172,.074,2.983,'slab')
        if n>3:
            for i in (3,7):riser(q,edge+bt.pitch*i)
    p.box(-.111,-.576,19.641,6.848,.134,19.864,'ivory',cap='coping')
    p.box(13.202,-.562,19.655,W+.121,.128,19.86,'porcelain',cap='coping')
    flue(p,13.205+.302+(W-13.205-.604)/8.)
def riser(p,x):
    p.tube(x,-.135,.41,20.276,.069,'pipe',9,cap=False)
    for z in np.arange(.941,20.49,2.187):
        p.block(x,-.062,z,.184,.147,.076,'metal')
        p.tube(x,-.135,z-.004,z+.065,.087,'iron',10,cap=False)
    duct(p,[(x,-.135,.483),(x,-.206,.301),(x,-.348,.202)],.07,'pipe')
    p.block(x,-.352,.008,.32,.48,.134,'vent')
    for i in range(6):p.flat(x-.128,-.538+.071*i,x+.126,-.519+.071*i,.145,'black')
def flue(p,x):
    # 方排风立管，变径段、管箍与挑出女儿墙的咬口弯头。两侧上弯均接到设备。
    p.block(x,-.444,10.724,.589,.578,11.109,'ac')
    p.beam((x,-.119,10.256),(x,-.451,10.774),.581,.591,'alloy')
    p.block(x,-.039,10.155,.615,.214,.509,'pipe')
    for i,z in enumerate(np.linspace(10.842,21.661,10)):
        p.block(x,-.442,z,.645,.651,.058,'metal')
        p.box(x-.374,-.199,z-.053,x+.368,.041,z+.068,'grayframe')
        if i in (2,6):
            for u in (-.321,.321):p.rod((x+u,-.686,z),(x+u,-.232,z+.682),.018,'steel',6)
    # 弯头在女儿墙上表面以上，终端标高为屋面上 1.99 m。
    p.beam((x,-.442,21.628),(x,.012,22.223),.588,.59,'ac')
    p.block(x,.887,21.913,.579,1.985,.601,'pipe')
    for y in (.224,1.411):p.block(x,y,21.895,.622,.054,.656,'iron')

def staircap(s):
    # 屋面梯屋。东窗在两张航拍上约 8 至 9 米，门与后壁为推测。
    x0=W-13.239;x1=W-6.857;y0=9.618;y1=D+.438
    s.box(x0,y0,.074,x1-.178,D-.027,3.076,'cloud',cap='roofdark')
    s.box(x0-.179,y0-.188,2.974,x1+.163,y1+.094,3.254,'ivory',cap='roof')
    parapet(s,x0-.067,y0-.051,x1+.064,y1,.0+3.231,'ivory',.169,.119)
    x=s.at(x1,y0,90)
    x.box(0,-.017,.074,y1-y0,.341,1.506,'ivory',cap='coping')
    glazed(x,.158,y1-y0-.121,.094,1.502,3.033,8,1,'alloy',.116,.091,('night','blue','smoked','navy'),1,0)
    for y in (.031,y1-y0-.238):x.block(y+.039,.133,1.38,.226,.372,1.699,'ivory')
    # 深檐两侧有玻璃横带。留检修门、门顶出挑和检修小平台。
    x=s.at(x0,y0)
    x.box(.477,-.141,.09,1.643,.072,2.307,'vent')
    for i in range(2):louvre(x,.794+i*.527,-.164,.199,.512,1.772,14,'metal')
    x.box(.18,-.936,2.338,2.083,.041,2.523,'coping')
    x.box(.356,-1.229,.079,1.964,.214,.22,'concrete',cap='step')
    x.box(2.044,-.045,1.562,6.179,.065,2.911,'metal')
    glazed(x,2.089,6.124,-.061,1.619,2.874,5,1,'alloy',.075,.054,('blue','smoked','petrol'),1,0)
    for y in (y0+.252,y1-.73):s.tube(x0-.083,y,.118,3.304,.052,'pipe',9)
    for y in (y0+.303,y1-.281):s.box(x0+.127,y,3.242,x1-.055,y+.14,3.305,'roofdark')
    s.flat(x0+1.184,y0+.337,x1-1.596,y0+.894,3.258,'roofdark')
def blower(g,x,y,a,n,special=False):
    # 分列的蓝绿色洗涤筒、蜗壳、检修环与电机。照片只支持轮廓和分布。
    s=g.at(x,y,a)
    rng=random.Random(851+n)
    m=('bike','mint','cobalt','bike','bike','cobalt','bike','mint')[n%8]
    trim='filter' if n%2 else 'iron'
    ht=rng.uniform(1.817,2.523)
    r=rng.uniform(.324,.422)
    s.block(0,.24,.074,1.396,2.366,.182,'concrete',cap='rooflight')
    for xx in (-.457,.458):
        s.block(xx,.147,.242,.115,2.211,.107,'iron')
        for yy in (-.789,.987):s.tube(xx,yy,.331,.399,.039,'jet',6)
    s.block(0,.053,.328,1.05,.863,.718,m)
    s.tube(0,-.113,.918,ht,r,m,16)
    for z in [1.048,ht-.41,ht-.009]:
        s.tube(0,-.113,z,z+.062,r+.042,trim,16)
        s.tube(0,-.113,z+.056,z+.081,r+.027,'alloy',16,cap=False)
    s.tube(0,-.113,ht+.043,ht+.361,r,m,16,.232)
    if n%3:
        s.tube(0,-.113,ht+.35,ht+.719,.217,m,12)
        s.tube(0,-.113,ht+.616,ht+.727,.266,'metal',14)
        s.tube(0,-.113,ht+.724,ht+.735,.214,'jet',14)
    else:
        for a0 in (0,120,240):
            t=s.at(0,-.113,a0)
            t.block(.207,0,ht+.257,.035,.036,.387,'vent')
        s.tube(0,-.113,ht+.583,ht+.788,r+.104,'pipe',16,.071)
    for dx in (-.236,.24):
        s.rod((dx,-.407,1.513),(dx*1.855,-.745,.337),.024,'metal')
    s.rod((0,.061,.842),(0,1.131,.842),.312,m,14)
    for yy in (.496,1.063):s.rod((0,yy,.842),(0,yy+.066,.842),.353,'filter',14)
    s.rod((-.537,.89,.867),(.481,.89,.867),.506,('filter' if n%4==0 else m),16)
    s.rod((-.546,.89,.867),(-.647,.89,.867),.247,'metal',14)
    s.rod((.461,.89,.867),(.613,.89,.867),.285,'iron',14)
    for xx in (-.646,.612):s.rod((xx,.89,.867),(xx+.029,.89,.867),.189,'ink',12)
    s.box(-.274,.907,.729,.259,1.423,1.502,m)
    s.block(0,1.161,1.471,.575,.584,.077,'alloy')
    # 其余管组接近的下弯段有挡水台。
    if not special:
        s.block(0,1.748,.103,.826,.838,.291,'roofdark')
        s.block(0,1.716,.381,.544,.579,.837,'alloy')
        s.beam((0,1.163,1.326),(0,1.736,1.126),.548,.531,'pipe')
        s.block(0,1.721,.417,.594,.608,.046,'iron')
    s.block(-.444,-.446,.398,.244,.218,.584,'alloy')
    louvre(s,-.444,-.556,.486,.207,.281,5,'metal')
    duct(s,[(-.451,-.485,.454),(-.5,-.726,.371),(-.68,-.737,.311),(-.7,-.734,.114)],.027,'ink')
def equipment(s):
    # SWNEW07 中的两条设备带和中央架空检修线路。
    entries=[(4.681,2.628,0),(8.1,2.874,0),(11.37,5.391,180),(13.236,5.631,180),
             (17.658,2.295,0),(20.728,3.36,0),(22.62,2.874,0),(27.586,5.729,180),
             (30.041,2.517,0),(32.382,2.719,0),(34.374,3.884,0),(36.148,4.069,0),
             (4.813,14.732,180),(8.433,11.228,0),(11.913,14.733,180),
             (17.088,11.649,0),(19.481,11.789,0),(22.69,11.371,0),(24.6065,D-2.874,180)]
    for n,(x,y,a) in enumerate(entries):
        special=n in (1,6,18)
        blower(s,x,y,a,n,special)
        if special:
            q=s.at(x,y,a)
            q.block(0,-.864,1.688,.578,1.005,.59,'alloy')
            q.block(0,-.605,1.644,.625,.059,.674,'iron')
            q.block(0,1.144,1.487,.502,.5,.236,'filter')
    # 留出梯间通道。检修线路有托架、线盘、两级细管、软管分支。
    for x in np.linspace(1.113,W-1.273,18):
        s.block(x,7.747,.078,.307,1.245,.245,'concrete')
        for y in (7.233,8.304):
            s.block(x,y,.311,.058,.057,1.295,'steel')
            s.block(x,y,.319,.127,.104,.042,'iron')
        for z in (.612,1.386):s.block(x,7.774,z,.098,1.219,.069,'metal')
    for z in (.672,1.444):
        for y in (7.219,7.801,8.271):
            s.box(.821,y-.033,z,W-.563,y+.041,z+.081,'coffee')
    for i in range(6):
        y=7.318+i*.162
        z=.764+(.799 if i%3==0 else 0)
        s.rod((.839,y,z),(W-.732,y,z),.055 if i%3 else .081,['metal','pipe','steel','pipe','vent','iron'][i],7)
        for x in np.linspace(3.241,38.576,7):
            s.rod((x,y,z),(x+.087,y,z),.091,'iron',7)
    for n,(x,y,a) in enumerate(entries):
        if n in (1,6,18):continue
        pos=1 if y<7 else -1
        xx=x+(-.707 if a==0 else .712)
        v=7.269 if pos==1 else 8.289
        duct(s,[(xx,y,.243),(xx,v-pos*.303,.17),(xx,v,.389),(xx,v,.794)],.031,'coffee' if n%3 else 'metal')
    # 机座旁的灰箱与检修板块。
    for i,(x,y) in enumerate([(2.19,2.014),(2.459,12.253),(15.738,5.55),(25.36,4.473),(38.417,2.32),(38.74,13.52),(37.12,15.174)]):
        roofplant(s,x,y,.092,.843+.03*(i%4),3,i%2*180)
    for x in [1.03,7.1,13.641,20.307,27.08,34.049,40.027]:
        s.flat(x-.019,.337,x+.021,D-.376,.097,'roofdark')
    for j in range(62):
        x=.724+j*.647
        s.flat(x,6.298,x+.631,6.876,.101,'rooflight' if j%13==7 else 'stoneGrey')
    for i,y in enumerate([.892,D-.932]):
        s.box(.327,y-.209,.086,W-.329,y+.203,.0975,'roofdark')
        for j in [1,4,9,12,15]:
            x=1.387+2.46*j
            s.block(x,y,.094,.314,.331,.025,'iron')
            for k in range(5):s.flat(x-.136+k*.051,y-.142,x-.115+k*.051,y+.139,.127,'black')
    return entries
def build(g,lab,ash,rows):
    s=g.at(52.57,81.21)
    s.footprint(rect(-W/2,-D/2,W/2,D/2),'东侧主楼',5,H,True)
    t=lab.depth+.09
    s.box(-W/2+t,-D/2+t,0,W/2-t,D/2-t,H,'plinth',cap='roof')
    s.box(-W/2-.082,-D/2-.082,-.22,W/2+.082,D/2+.082,.44,'plinth')
    (a,w),(b,d),(c,_),(e,_)=sides(s,W,D)
    facade(a,w,5,H,rows[0],drains=True,custom=lambda j:rows[j])
    east(b,lab)
    north(c,lab)
    facade(e,d,5,H,ash)
    s.box(-W/2-.196,-D/2-.196,H-.127,W/2+.196,D/2+.196,H+.087,'ivory',cap='roof')
    parapet(s,-W/2,-D/2,W/2,D/2,H+.06,'ivory',1.251,.255)
    coping(s,W,D,H,1.251,random.Random(1701))
    a.box(-.042,-.52,H-.33,w+.206,.111,H-.111,'ivory',cap='coping')
    a.box(-.021,-.498,H-.347,w+.201,-.444,H-.315,'metal')
    r=s.related('W11Roof','杨鸿耀楼 · 梯屋、排风筒和检修线架',kind='detail',src='sw01+swnew05+swnew06+swnew07')
    p=r.at(-W/2,-D/2,z=H)
    staircap(p)
    units=equipment(p)
    g.scene.info['yanglou']=dict(参考=['sw01','swnew05','swnew06','swnew07'],外墙基准=[31.765,72.29,W,D,H],
        东侧竖窗=[9.442,11.122],东侧横窗=[.514,7.964],北梯间=[6.857,13.239],屋面机组=units,
        说明='图签和照片定比。楼名后半、下窗、梯屋深度、洗涤筒数、设备尺寸及管路走向推算。')

