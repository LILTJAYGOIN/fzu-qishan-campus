"""思勤湖东入口日晷。俯视、斜视和近摄共用同一斜面，石圈与刻槽为真实三维轮廓。
参考 HG03 的两道椭圆、斜针和字符。另用 HG02 推倾角，用 BIRD02 估基座范围。
"""
from geo import *
from nameplate import inscription
R=3.66
SLOPE=.222
H=1.322
def raised(g,r,b,t,w,p,q,m):
    # 带下口收边的石环
    for i in range(160):
        a=i*tau/160;a1=(i+1)*tau/160
        def p0(a,r,z):return r*cos(a),r*sin(a),z
        for (d,z),(e,wz) in zip([(r,b),(r,t-.018),(r-.018,t),(w+.019,p)],[(r,t-.018),(r-.018,t),(w+.019,p),(w,q)]):
            g.quad(p0(a,d,z),p0(a1,d,z),p0(a1,e,wz),p0(a,e,wz),m)
def charpoly(s,c):
    return union([Polygon(t)for t in glyph(s,c)]).buffer(0.)
def around(p,deg,r,size):
    x,y,u,v=p.bounds
    w=size/max(u-x,v-y)
    a=radians(deg)
    c=cos(a);s=sin(a)
    return affine_transform(p,[-w*s,-w*c,w*c,-w*s,c*(r+w*(v+y)/2)+w*s*(x+u)/2,s*(r+w*(v+y)/2)-w*c*(x+u)/2])
def numeral(c):
    # HG03 的 1 有横脚，9 的字尾近方形。沿石槽中心线倒圆角。
    strokes={
        '1':[[(.17,.835),(.41,.876),(.54,.957),(.54,.066)],[(.197,.063),(.846,.063)]],
        '9':[[(.094,.196),(.127,.105),(.254,.063),(.785,.063),(.901,.125),(.919,.829),(.856,.927),(.708,.944),(.207,.944),(.084,.873),(.084,.581),(.163,.507),(.916,.507)]],
        '5':[[(.884,.939),(.114,.939),(.11,.557),(.728,.557),(.848,.511),(.912,.401),(.907,.174),(.807,.09),(.689,.06),(.209,.063),(.097,.128),(.068,.209)]],
        '8':[[(.209,.504),(.091,.405),(.091,.19),(.145,.091),(.248,.061),(.707,.061),(.892,.157),(.884,.389),(.811,.481),(.674,.504),(.209,.504),(.082,.623),(.084,.799),(.158,.903),(.285,.94),(.694,.94),(.858,.878),(.911,.753),(.909,.648),(.81,.539),(.673,.504)]]}
    return union([LineString([(.716*x,y)for x,y in l]).buffer(.063,quad_segs=3,cap_style='square',join_style='round') for l in strokes[c]])
def dial(g):
    # 上圈朝西抬升，东侧有踏步和圆弧踏脚。斜度、分圈和字距为比例估算。
    g.tube(0,0,.102,.347,3.748,'curb',160,3.692)
    for k in range(2):
        out=4.365-k*.236
        poly=Point(0,0).buffer(out,quad_segs=40).intersection(rect(.31,-4.7,4.7,4.7))
        poly=poly.union(rect(2.644,-1.751,out+.501,1.751))
        g.prism(poly,.102,.259+.098*k,'curb','dialGranite')
    g.box(4.709,-1.731,.101,5.116,1.731,.193,'plinth',cap='dialGranite')
    for j in range(5):
        for k in range(3):
            a=j*.694-.694*2;b=4.711-k*.236
            g.flat(b-.201,a-.003,b,a+.003,.194 if k==0 else .26 if k==1 else .36,'slate')
    # 临时局部几何在写回时施加同一倾角，确保立体字、嵌缝和环面一起倾斜。
    trial=Scene()
    t=trial.new('Top','日晷','刻面')
    ring=Point(0,0).buffer(R,quad_segs=40)
    mark=2.832
    dot=Point(0,0)
    arcs=dot.buffer(mark+.006,quad_segs=40)
    # 按近照排复原题名的四字及 1958，刻槽周围保留同材质窄斜面。
    name=inscription()
    forms=[]
    for j,(a,b)in enumerate([(-.51,-.234),(-.234,.04),(.04,.275),(.275,.51)]):
        item=name.intersection(rect(a,-.27,b,.27))
        forms.append(around(item,[-25.7,-12.98,13.93,25.37][j],3.224,[.411,.395,.431,.398][j]))
    for j,c in enumerate('1958'):
        forms.append(around(numeral(c),[-5.289,-1.79,1.704,5.211][j],3.285,.222))
    engraving=union(forms).buffer(.0021,quad_segs=1)
    face=ring.difference(arcs).difference(engraving)
    # 直接三角化含洞的面。以深层石色表现凹槽内积水。
    t.tube(0,0,-.15,-.045,R+.004,'dialGranite',160)
    t.prism(face,-.026,.0,'plinth','dialGranite')
    t.prism(engraving,-.038,-.009,'slate','dialGranite')
    raised(t,R+.049,-.153,.082,3.527,.082,.0,'dialGranite')
    t.tube(0,0,-.095,.077,mark+.025,'dialGranite',160)
    raised(t,mark+.029,-.02,.142,2.697,.147,.071,'dialGranite')
    raised(t,2.097,.077,.099,2.041,.104,.073,'paver')
    t.tube(0,0,.075,.097,2.043,'dialGranite',160)
    t.tube(0,0,.074,.161,.397,'dialGranite',64,.372)
    # HG03 能看清酉、申、未。其余按投影方向和时辰顺序布置，背面字型暂估。
    hours=[-106.3,-120.8,-149.7,-196.1,-234.3,-261.2,-278.1,-314.,-347.5,-396.5,-425.,-439.]
    for j,(char,a)in enumerate(zip('子丑寅卯辰巳午未申酉戌亥',hours)):
        aa=-466. if j==11 else hours[j+1]
        s=t.at(0,0,(a+aa)/2)
        s.box(.336,-.011,.079,2.702,.011,.113,'stoneGrey',cap='paver')
        s.box(2.702,-.009,.122,2.862,.009,.145,'stoneGrey')
        p=around(charpoly('simkai',char),a,2.384,.314)
        t.prism(p.buffer(.004),.075,.114,'plinth','step')
        t.prism(p,.113,.124,'step','dialGranite')
    for i in range(12):
        p=t.at(0,0,-7.+i*30)
        joint=.0043+.00093*cos(i*1.453)
        p.flat(2.863,-joint,3.527,joint,.0013,'plinth')
        p.flat(3.531,-joint,R+.03,joint,.0833,'stoneGrey')
        p.box(R+.041,-joint*1.24,-.137,R+.052,joint*1.24,.067,'slate')
        for a,h,lo,hi in [(-.07,.142,2.707,2.851)]:
            q=t.at(0,0,-7.+i*30.+a)
            q.box(lo,-joint,.138,hi,joint,.15,'slate')
            q.box(2.857,-joint,.0,2.866,joint,h,'stoneGrey')
    # 晷针与真北近似平行，水平投影 2.62 m。针的朝向和长度可在同一处修订。
    for i in range(144):
        a0=i*tau/144;a1=(i+1)*tau/144
        X,Y=3.61*cos(a0),3.61*sin(a0)
        x,y=3.61*cos(a1),3.61*sin(a1)
        g.quad((X,Y,.212),(x,y,.212),(x,y,H-.094-x*SLOPE),(X,Y,H-.094-X*SLOPE),'dialGranite')
        if i%6==0:
            g.block(1.001*X,1.001*Y,.244,.012,.012,H-.349-X*SLOPE,'plinth')
    v,m=t.mesh.asarray()
    x=v[:,:,0].copy();y=v[:,:,1].copy()
    v[:,:,2]+=H+g.z-SLOPE*x
    v[:,:,0]=g.x+x*g.c-y*g.s
    v[:,:,1]=g.y+x*g.s+y*g.c
    g.mesh.arr.append((v,m))
    a=(.0,.0,H+.124)
    b=(.761,2.508,H+1.445)
    g.rod(a,b,.077,'iron',28,.047)
    g.rod(lerp(a,b,.003),lerp(a,b,.049),.112,'stoneGrey',24,.087)
    g.rod(lerp(a,b,.992),b,.048,'alloy',24,.044)
    for i in range(24):
        t=g.at(0,0,15*i)
        t.flat(4.101,-.006,8.063,.006,.141,'stoneGrey')
    for r in [5.371,6.874,7.867]:
        g.strip([(*w,.141)for w in circle(0.,0.,r,160)],.022,.009,'paver',True)
