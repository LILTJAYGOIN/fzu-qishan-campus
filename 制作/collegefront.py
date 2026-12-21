"""黄廷方楼的临湖侧、新楚楼西门。总图给外轮廓，透视照片只用于分格及高差推算。"""
from modules import *

def raised(s,text,x,y,z,h,m,face='simhei',pitch=1.04,vertical=False,depth=.055,side='coffee',bold=.0):
    """将字形外轮廓和内洞沿墙面法线挤出，底端留安装间隙。"""
    for j,ch in enumerate(text):
        if ch==' ':continue
        a=h*(j-(len(text)-1)*.5)*pitch
        base=s.at(x+(.0 if vertical else a)-h*.5,y,z=z-(a if vertical else .0)-h*.5)
        cells=glyph(face,ch)
        if not len(cells):continue
        p=sh.union_all(sh.polygons(cells*h))
        if bold:p=p.buffer(h*bold,quad_segs=1,join_style='mitre',mitre_limit=1.3)
        for part in polygons(p):
            for rr in rings(part):
                r=list(rr.coords)
                for (l,b),(u,v) in zip(r,r[1:]):
                    base.quad((l,0,b),(u,0,v),(u,-depth,v),(l,-depth,b),side)
            for ts in triangles(part):
                for tri in ts:base.tri(*[(u,-depth,v)for u,v in tri],m)

def inset_header(s):
    # A1、A2。中间三樘玻璃较浅，两侧十六樘有侧壁和分段防护杆。
    F=-.431
    s.box(-27.,F,16.64,27.,15.61,17.473,'honey')
    s.box(-27.,F,20.62,27.,15.61,21.57,'honey',cap='roof')
    s.box(-27.,.475,17.471,27.,15.61,20.625,'honey')
    left=-27.
    for j in range(19):
        x=(j-9)*1.769-.43
        l=x-.354;r=x+.354
        s.box(left,F,17.473,l,.48,20.62,'honey',faces=(0,1,3))
        left=r
        y=F+.163 if 8<=j<=10 else .349
        t=s.at(x,y)
        glazed(t,-.354,.354,0,17.466,20.63,1,2,'steel',.105,.055,('night','gshade','navy','petrol')if abs(j-9)>1 else ('lightGlass','reflecting'),1,0)
        t.block(0,-.102,20.443,.71,.208,.18,'silver')
        if abs(j-9)>1:
            for z in [17.672,17.944,18.209]:s.rod((l,F+.094,z),(r,F+.094,z),.024,'grayframe')
            s.block(x,F+.409,17.489,.701,.819,.052,'iron')
        s.block(x,F+.329,17.416,.827,.881,.077,'pale')
    s.box(left,F,17.473,27.,.48,20.62,'honey',faces=(0,1,3))
    s.block(-.44,-.301,16.574,32.11,.45,.102,'metal')
    t=s.related('C06ID','临湖山墙中英文题名',src='A1+A2',kind='environment')
    raised(t,'建筑与城乡规划学院',-21.767,-.462,19.009,.852,'ink',pitch=1.13,bold=.008)
    raised(t,'SCHOOL OF ARCHITECTURE AND URBAN PLANNING',-21.767,-.457,18.284,.318,'ink','arial',.72,depth=.032,bold=.005)
    raised(t,'黄廷方楼',21.11,-.466,19.447,1.33,'brassLetters','simhei',1.046,depth=.093,bold=.009)
    raised(t,'NG TENG FONG BUILDING',21.11,-.463,18.132,.421,'brassLetters','arial',.703,depth=.036,bold=.008)

def studio_windows(s):
    # 中跨的阴影由侧墙、百叶、框边和阳台实际投射。上层帘路不通长。
    for x in [-16.4,-10.77,-5.3,4.97,10.13,15.85]:
        s.block(x,.913,4.212,.663,2.877,12.52,'straw')
    for j,(a,b) in enumerate([(-16.086,-11.055),(-10.51,-5.58),(-5.,4.668),(5.27,9.815),(10.415,15.567)]):
        y=1.902 if j in (1,2,3) else .256
        if j in (0,4):
            u=a+1.534 if j==0 else a
            v=b if not j else b-1.675
            x1,x2=(a,u) if j==0 else (v,b)
            for z,Z in [(4.23,8.158),(8.16,12.366),(12.367,16.612)]:
                glazed(s,x1,x2,y,z,Z,2,4,'iron',.104,.076,('night','teal','aqua','smoked','gshade'),1,.0)
                s.panel(u,v,y,z,Z,'mint')
                for i in range(4):
                    x=u+(v-u)*i*.25
                    s.block(x,y-.043,z,.046,.162,Z-z,'silver')
                    s.panel(x+.06,x+.145,y-.01,z,Z,'lightGlass')
                s.block(v,y-.057,z,.067,.167,Z-z,'alloy')
                s.box(a,y-.261,z-.108,b,y+.14,z+.15,'porcelain')
            for i in [1,4,7]:
                x=x1+.14;z=4.39+i*1.046
                s.quad((x,y-.365,z),(x2-.14,y-.365,z),(x2-.14,y-.055,z+.86),(x,y-.055,z+.86),'reflecting')
                s.block((x+x2-.14)*.5,y-.365,z-.031,x2-.14-x,.048,.061,'alloy')
        else:
            n=4 if j!=2 else 8
            for i,(z,Z) in enumerate([(4.224,7.773),(8.235,12.117),(12.738,16.47)]):
                glazed(s,a,b,y,z,Z,n,4 if i==1 else 2,'metal',.131,.073,('night','smoked','navy','gshade'),1,.004)
                for u in np.linspace(a,b,n//2+1):
                    s.block(u,y-.152,z,.122,.192,Z-z,'alloy')
                s.box(a,y-.237,Z-.03,b,y+.458,Z+.247,'steel',cap='pale')
                if i==2:
                    for k in range(n):
                        if (k+2*j)%7==1:continue
                        w=(b-a)/n
                        x=a+w*k
                        low=13.14+.097*sin(k*11+j)
                        s.panel(x+.079,x+w-.079,y-.041,low,16.02,'blind')
                        for p in range(6):
                            xx=x+.12+(w-.18)*(p+.5)/6
                            s.block(xx,y-.066,low,.029,.027,16.02-low,'vent')
                    for zz in (12.82,13.235):s.block((a+b)*.5,y-.232,zz,b-a,.166,.099,'silver')
                    for k in np.arange(a+.034,b,.144):s.block(k,y-.192,12.84,.023,.027,.441,'grayframe')
                else:
                    for k in range(n):
                        x=a+(b-a)*k/n
                        s.panel(x+.042,x+(b-a)/n-.042,y-.022,Z+.199,Z+.592,'gshade'if k%3 else'silver')
            for z in [8.157,12.611]:
                s.box(a,.975,z-.107,b,2.51,z+.074,'alloy',cap='plinth')
    for a in [-1,1]:
        s.box(2.86*a,-1.61,4.077,3.27*a,2.273,7.129,'garnet')
        s.box(3.015*a,-1.627,4.077,3.081*a,2.28,7.103,'red')
    s.box(-3.273,-1.608,6.935,3.273,2.307,7.366,'garnet',cap='iron')
    s.box(-2.914,-.769,6.922,2.876,1.937,6.966,'cloud')
    glazed(s,-2.841,2.841,.211,4.172,6.982,6,1,'grayframe',.094,.066,('navy','night','smoked'),1,.0)
    for x in [-.119,.119]:s.block(x,.046,5.057,.035,.095,.739,'silver')
    s.block(0,-.182,4.16,2.333,.901,.018,'vent')

def plate(s):
    p=[(-20.19,.03),(-16.876,-12.703),(12.68,-.887),(12.419,.135)]
    s.footprint(Polygon(p),'临湖三角形基座',1,4.18)
    s.prism(p,.014,4.136,'porcelain','tile')
    s.prism(Polygon(p).buffer(.187,join_style=2),3.813,4.169,'porcelain','plaza',True)
    t=s.at(*p[1],direction(*p[1:3]))
    W=dist(*p[1:3])
    for i in range(19):
        x=(i+.5)*W/19
        s0=t.at(x,0)
        s0.panel(-.552,.552,-.019,.587,3.56,'night' if i%3 else 'smoked')
        for y in np.arange(-.516,.549,.129):s0.block(y,-.098,.516,.028,.037,3.089,'silvergrey')
        for z in [.544,1.17,2.272,3.537]:s0.block(0,-.09,z,1.132,.075,.059,'grayframe')
        s0.block(.802,-.047,.116,.018,.055,3.71,'pale')
        s0.block(0,-.113,.478,1.24,.261,.082,'plinth')
        s0.block(0,-.188,3.838,.015,.023,.309,'buffgrey')
    handrail(t,[(.01,.092,4.17),(W,.092,4.17)],1.065,1.68,'alloy',False)
    for x in np.linspace(.03,W,20)[:-1]:
        t.panel(x,x+W/19-.041,.084,4.279,5.167,'balustrade')
        t.block(x+W/38,.081,4.234,W/19,.064,.069,'alloy')
    # 楼梯两跑在总图上分布在同一直线上，中间休息平台。
    c=lerp(p[0],p[1],.579)
    t=s.at(*c,direction(p[0],p[1]))
    # y+=局部沿西至东。由横向梯顶踏步回推底点。
    t.stairs(0,-12.682,7.25,12,.162,.452,.104,'step',False)
    t.box(-3.625,-7.271,.017,3.625,-5.47,2.048,'plinth',cap='step')
    t.stairs(0,-5.48,7.25,13,.163,.434,2.048,'step',False)
    t.box(-3.6,-5.53,.011,3.6,.18,1.953,'stoneGrey')
    for x in [-3.666,3.666]:
        path=[(x,-12.68,.211),(x,-7.266,2.117),(x,-5.469,2.117),(x,.143,4.235)]
        t.strip(path,.163,.193,'plinth')
        handrail(t,path,.968,1.502,'alloy')
    handrail(t,[(-5.41,.201,4.17),(-3.656,.201,4.17)],1.02,1.46,'alloy')
    s.footprint(Polygon([s.local(*t.p(x,y))for x,y in rect(-3.7,-12.65,3.7,.12).exterior.coords]),'南侧双跑直梯',0,4.17)
    t.flat(-4.197,-15.257,4.201,-12.67,.11,'paver')

def trellis(s):
    # 图中湖边双点为支座。平面微斜的花架从主楼伸向湖面，挑檐端设排水。
    t=s.at(15.89,.21,16.14)
    t.footprint(rect(-1.319,-10.256,1.319,-.1),'临湖高架花槽',1,9.46,False)
    t.box(-1.332,-10.04,.089,1.332,.49,.235,'pavement',cap='tile')
    for y in [-8.442,-1.987]:
        t.block(0,y,.08,1.108,1.152,7.922,'porcelain')
        t.block(0,y,.11,1.144,1.21,.332,'plinth')
        t.block(0,y,7.65,1.61,1.51,.438,'cloud')
        t.tube(.586,y+.149,.142,8.113,.065,'pipe')
    # 靠墙部分加厚并与主楼相连。两道短墙之间留出下方过道。
    s.box(13.1,-2.64,.014,15.986,.366,8.177,'straw',cap='plaza')
    s.box(14.917,-3.242,.135,17.075,-2.488,8.127,'honey')
    t.box(-1.224,-9.017,4.211,1.132,-7.842,8.003,'cloud')
    t.box(-1.211,-9.25,4.211,.111,-8.877,8.114,'straw')
    t.box(-1.189,-8.139,4.203,1.068,-1.32,4.525,'pale',cap='plaza')
    t.box(-1.049,-10.176,8.422,-.923,-8.119,9.7,'cloud')
    t.box(-1.38,-10.216,7.994,1.387,.261,8.439,'porcelain',cap='soil')
    t.box(-1.382,-10.235,8.425,1.389,-10.042,8.747,'pale',cap='cloud')
    for a in [-1,1]:
        t.block(a*1.265,-4.986,8.363,.271,10.498,1.36,'cloud',cap='porcelain')
        for j in range(6):t.block(a*1.406,-9.971+j*1.822,8.462,.032,.031,1.25,'silver')
        t.block(a*1.324,-5.067,9.693,.225,10.364,.077,'plinth')
    for x in [-.86,.86]:
        for z in [8.62,8.71]:t.rod((x,-10.264,z),(x,-10.317,z),.052,'metal')
    if 'Bush' in s.scene.mesh:
        for j in range(16):
            t.instance('Bush'if j%4 else'Garden',.492*cos(j*2.87),-9.548+j*.59,8.477,j*63.1,1.08+.21*sin(j*3.),1.56*j)
        for k,x,y,sz in [('mango2',.43,-5.542,.437),('broad1',-.457,-8.8,.275),('camphor3',.392,-1.76,.36)]:
            t.instance(k,x,y,8.445,109*x+26*y,(sz*1.283,sz,sz*.811),53)
def architect(s):
    inset_header(s)
    studio_windows(s)
    plate(s)
    trellis(s)

def power_stairs(s):
    s.box(-11.865,-3.964,.027,11.868,7.42,.861,'step',cap='stoneGrey')
    s.stairs(0,-6.256,23.564,5,.143,.471,.146,'stoneGrey',False)
    for j in range(5):
        s.block(0,-6.201+j*.471,.29+j*.143,23.5,.076,.003,'pale')
    s.box(-11.78,7.38,.03,11.78,12.24,17.437,'khaki',cap='roof')
    s.box(-11.78,2.441,5.968,11.78,7.387,17.437,'khaki',cap='roof')
    for a in [-1,1]:
        s.block(a*2.879,4.87,.781,.41,5.39,3.366,'beige')
        s.block(a*1.611,5.427,.885,.191,.479,3.051,'porcelain')
        for j in range(3):
            s.block(a*1.147,2.989+j*1.967,3.517,1.434,.241,.068,'light')
    s.box(-2.561,2.214,3.62,2.555,7.486,3.969,'pale')
    s.panel(-2.33,2.33,7.263,1.117,3.252,'cityglass')
    # 西立面底层从廊底退进，立柱背后投掠影。
    for i in range(15):
        x=-11.716+i*1.5621
        t=s.at(x,2.302)
        for j in range(4):
            z=.853+1.388*j
            if i not in [6,7,8] or j>1:t.panel(0.,1.563,0,z,z+1.391,'atrium')
            if (j,i) in [(3,9),(2,10),(3,6)]:
                t.panel(0,1.55,-.021,z,z+1.379,'night')
                t.quad((.031,-.261,z+.33),(1.533,-.261,z+.33),(1.538,-.028,z+1.371),(.037,-.028,z+1.371),'reflecting')
        t.block(0,-.043,.85,.041,.115,5.61,'steel')
    for z in np.arange(.869,6.59,1.388):s.block(0,2.217,z,23.479,.076,.04,'steel')
    # 门两侧金属面，地簧玻璃扇及窄腰线
    for side in [-1,1]:
        s.block(2.96*side,1.887,.85,.458,.942,3.472,'silver')
        s.block(2.667*side,1.912,.85,.138,.319,3.109,'metal')
    s.box(-3.188,1.423,3.964,3.188,2.318,4.387,'silver')
    glazed(s,-2.647,2.645,1.943,.889,3.956,4,1,'topframe',.109,.067,('balustrade',),1,.0)
    for x in [-1.455,-1.17,-.15,.149,1.188,1.46]:s.block(x,1.785,1.605,.039,.066,1.276,'chrome')
    s.block(0,1.863,2.123,5.2,.037,.132,'sign')
    s.block(0,.731,.861,4.32,1.631,.028,'iron')
    s.block(0,-.992,.864,2.106,.147,.635,'sign')
    s.write('福州大学电气工程与自动化学院',0,-1.073,1.18,.131,'cream')
    # 退进的大厅两壁铭牌：数量与分布只在单侧有照片。
    for side in [-1,1]:
        q=s.at(11.902*side,-.953,-90*side)
        q.box(-3.59,.011,.84,3.51,.63,6.812,'khaki')
        if side<0:
            for j in range(4):
                for k in range(4-(1 if j==0 else 0)):
                    q.block(-2.158+1.239*k,-.061,1.96+j*.723,1.16,.077,.616,'buffgrey'if (k+j)%5==0 else'silver')
                    for z in [.3,.376]:q.block(-2.162+1.239*k,-.108,1.96+j*.723+z,.827,.023,.026,'metal')

def walkglass(s):
    # xd305 显示中央廊底至少六道肋，双向斜撑下部保持净空。
    s.box(-11.94,-3.471,6.39,11.928,4.932,6.77,'metal',cap='pale')
    for x in np.linspace(-11.39,11.39,9):
        s.block(x,-.28,5.988,.247,6.38,.464,'cloud')
        s.block(x,-3.473,6.46,.423,.166,.216,'steel')
        for dx in [-.127,.128]:
            s.rod((x+dx,-3.571,6.561),(x+dx,-3.629,6.561),.033,'silver',6)
    for y in [-2.49,-.15,1.627]:
        s.block(0,y,6.363,23.697,.087,.038,'jet')
        for x in np.linspace(-9.961,9.961,8):
            s.block(x,y,6.336,.893,.167,.048,'light')
    s.box(-11.951,-3.534,11.468,11.945,4.072,11.782,'steel')
    for j in range(16):
        x=-11.91+j*1.48875
        for i in range(5):
            z=6.686+i*.965
            s.panel(x,x+1.489,-3.216,z,z+.967,'atrium')
        s.block(x,-3.283,6.699,.032,.164,4.813,'steel')
    for z in np.arange(6.688,11.544,.965):
        s.block(0,-3.286,z,23.844,.114,.036,'jet')
    for j in range(4):
        x=-11.916+j*5.959
        a=(x,-3.473,11.449-j%2*4.751);b=(x+5.96,-3.473,6.698+j%2*4.751)
        s.beam(a,b,.182,.177,'topframe')
        for z in [-.07,.068]:
            s.beam((a[0],a[1]-.093,a[2]+z),(b[0],b[1]-.093,b[2]+z),.031,.066,'alloy')
        s.block(x,-3.441,6.599,.125,.288,4.916,'grayframe')
    # D1 与 xd305 同见临时横幅，正片保留红色通栏，换作片内通用欢迎词。
    s.box(-11.596,-3.485,11.741,11.652,-3.391,13.025,'scarlet')
    for x in np.linspace(-11.633,11.638,12):
        s.block(x,-3.276,11.521,.069,.09,1.575,'steel')
        s.beam((x,-3.29,12.829),(x,-1.853,11.722),.079,.084,'iron')
    s.write('福 州 大 学 电 气 工 程 与 自 动 化 学 院 欢 迎 您',0,-3.518,12.38,.804,'yellow','simhei',.805)
    glazed(s,-11.874,11.879,.524,11.625,15.891,20,2,'metal',.085,.063,('navy','teal','smoked','gshade','blind'),2,.014)
    for i in range(20):
        x=-11.736+i*1.235
        s.block(x,-.511,15.428,.136,4.047,.225,'cloud')
        s.block(x,-2.244,15.15,.118,.561,.291,'alloy')
    s.block(0,-.865,15.648,23.846,3.733,.11,'pale',cap='rooflight')
    s.box(-11.895,.641,15.649,11.891,3.002,17.431,'khaki',cap='rooflight')
    s.box(-11.961,.453,17.423,11.961,13.397,17.652,'plinth',cap='roof')
    for j in range(2):
        y=1.261+j*5.255
        for x in [-10.34,-5.2,0,5.22,10.33]:
            s.block(x,y+.446,17.648,.133,.153,.289,'metal')
            s.block(x,y+4.044,17.648,.131,.142,.939,'metal')
        skin_roof(s,-10.591,y,10.591,y+4.479,17.859,18.724,'skyroof','grayframe',13,4)
        # 背光侧屋面板的边压条和暗色板芯。
        for i in range(13):
            x=-10.491+i*1.626
            for j in range(4):
                Y=y+.094+j*1.11975;h=17.981+.21625*j
                s.quad((x,Y,h),(x+1.485,Y,h),(x+1.485,Y+.911,h+.1759),(x,Y+.911,h+.1759),'navyblue' if (i+j)%4 else 'charcoal')

def stairwells(s):
    # P 两翼端部有分缝，靠门厅一端留出竖向观察带。
    for a in [-1,1]:
        s.block(a*23.177,-.078,.033,10.19,1.836,17.442,'khaki',cap='roof')
        s.block(a*23.177,-.111,17.443,10.217,1.895,.124,'pale',cap='eave')
        s.block(14.029*a,-.903,.096,4.618,4.847,18.863,'porcelain',cap='eave')
        s.block(14.029*a,6.509,.108,4.633,10.371,18.963,'beige',cap='roofdark')
        for z in [.16,4.27,8.31,12.289,16.563,18.744]:
            s.block(a*14.028,-3.317,z,4.64,.066,.054,'pale')
            s.block(a*14.028,-3.321,z+.074,4.652,.082,.043,'ivory')
        s.block(14.029*a,3.626,18.944,4.92,14.363,.161,'cloud',cap='rooflight')
        s.block(14.029*a,-3.446,19.043,4.992,.233,.198,'eave')
        s.block(14.029*a,-3.469,19.235,5.034,.264,.062,'silver')
        for z in [1.102,4.902,8.702,12.502,16.302]:
            t=s.at(11.705*a,-1.053,-90*a)
            glazed(t,-1.93,1.943,-.036,z,z+1.917,4,2,'grayframe',.097,.061,('gshade','smoked','navy'),1,0)
        for j in range(4):
            z=4.214*j
            u=s.at(17.197*a,-.868)
            glazed(u,-1.12,1.127,0,z+.98,z+3.652,3,2,'metal',.121,.072,('night','smoked','glass'),1,.0)
            u.block(0,-.239,z+3.652,2.421,.802,.197,'pale')
            u.block(0,-.195,z+.431,2.421,.665,.645,'khaki')
            for i in range(6):u.block(0,-.636,z+3.885+.079*i,2.291,.068,.035,'cloud')
            if (j==1 and a>0) or (j==2 and a<0):condenser(u.at(0,-.181),0,z+1.002)
        s.block(a*16.371,-1.804,.122,.163,2.975,17.724,'beige')
        s.block(23.178*a,-1.011,.218,10.242,.138,.217,'plinth')
        s.tube(a*18.196,-1.174,.138,17.529,.063,'pipe')
    t=s.related('RID','新楚楼西侧立体字',src='D1+D3',kind='environment')
    raised(t,'电气工程与自动化学院',14.162,-3.405,10.536,1.238,'ink','simkai',1.227,True,.064,'coffee',.011)
    raised(t,'新楚楼',24.065,-1.078,12.181,.986,'ink','simkai',1.947,True,.078,'coffee',.012)
    s.block(-21.29,-1.043,13.14,.975,.094,1.072,'cobalt')
    s.write('3',-21.29,-1.101,13.672,.49,'white')

def urn(s,x,y,z,r=.553):
    v=s.at(x,y,z=z)
    for a,b,c,d in [(0,.079,.591,.609),(.078,.137,.548,.534),(.137,.359,.533,.332),(.359,.418,.325,.382),(.418,.582,.423,1.012),(.582,.654,1.01,1.),(.654,.71,.98,1.056),(.71,.759,1.056,1.045)]:
        v.tube(0,0,a,b,c*r,'step' if a!=.582 else 'slab',24,top=r*d)
    for j in range(20):
        a,b=polar(.64*r,j*18)
        v.rod((a*.755,b*.755,.453),(a*1.562,b*1.562,.599),.022,'ivory',5)
    v.tube(0,0,.739,.762,.963*r,'topsoil',24)
    if 'Bush' in s.scene.mesh:
        v.instance('Bush',0,0,.752,x*374.,(.512,.447,.848),abs(x*75))
        v.instance('Bush',.021,.015,.855,x*21.,(.374,.356,.872),abs(x*11))

def forecourt(s):
    # 方格条石嵌入灰色地面。接缝留阴线，深浅色条在路缘与台阶处截止。
    s.box(-14.06,-20.34,.023,14.06,-3.87,.142,'plinth',cap='pavement')
    for x in [-10.652,-5.323,0.,5.323,10.652]:
        s.flat(x-.489,-20.188,x+.489,-6.211,.149,'slate')
        s.flat(x+.487,-20.24,x+.523,-6.24,.151,'plinth')
    for y in [-9.39,-14.692,-19.996]:
        s.flat(-13.92,y-.386,13.92,y+.387,.153,'slate')
        s.flat(-13.92,y+.387,13.92,y+.429,.156,'stoneGrey')
    for x in [-8.241,-3.051,3.039,8.231]:urn(s,x,-17.59,.149)
    # 可移分隔栏和中央短柱，保留步行进出及手推车通道
    for a in [-1,1]:
        for i in range(4):
            t=s.at(a*(3.326+2.306*i),-19.729)
            t.block(0,0,.855,2.218,.076,.064,'alloy')
            t.block(0,0,.336,2.238,.078,.046,'metal')
            for x in np.arange(-1.068,1.099,.213):t.block(x,0,.339,.039,.048,.557,'grayframe')
            for x in [-1.092,1.092]:
                t.block(x,0,.162,.057,.061,.732,'steel')
                t.block(x,0,.144,.122,.542,.083,'topframe')
        for i in range(2):
            x=a*(.571+1.055*i)
            s.tube(x,-19.74,.152,.938,.082,'steel',10)
            for z in [.67,.816]:s.tube(x,-19.74,z,z+.059,.088,'traffic')
        t=s.at(16.257*a,-12.361)
        # 两侧绿地从硬质面中升起。乔木、林下灌木同一位置，不再占用门厅前的净空。
        t.box(-3.286,-7.516,.006,3.286,7.719,.324,'curb',cap='plinth')
        t.box(-3.119,-7.348,.223,3.119,7.552,.336,'topsoil',cap='natural')
        for b in [-1,1]:
            for i in range(13):t.block(3.227*b,-6.888+i*1.162,.22,.16,1.15,.157,'step')
        if 'Bush' in s.scene.mesh:
            for key,x,y,k,r in [('banyan3'if a<0 else'broad3',1.244*a,4.782,1.049,-31*a),('camphor2'if a>0 else'mango0',-1.328*a,-1.034,1.197,41*a),('mango2'if a<0 else'banyan5',1.6*a,-5.48,.924,141*a)]:
                if a>0:
                    x,y,k={'broad3':(2.166,4.076,.761),'camphor2':(1.387,-1.051,.791),'banyan5':(1.228,-5.702,.792)}[key]
                t.instance(key,x,y,.309,r,k,74.103*x+11.171)
            rng=random.Random(377+a)
            for j in range(65):
                t.instance('Garden'if j in [8,19,22,34,42,57] else'Bush',rng.uniform(-2.593,2.59),rng.uniform(-6.881,6.94),.301,338*rng.random(),rng.uniform(.456,1.041),j*11.94+a)
def electric(s):
    power_stairs(s)
    walkglass(s)
    stairwells(s)
    forecourt(s)

