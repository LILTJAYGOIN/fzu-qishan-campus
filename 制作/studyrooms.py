"""N01 上层临窗一进。室内长帘、金属栏和座椅参照 zhome66190、zqsb05。
照片不能证明是哪一间，房间用途、布局、帘开合和灯光是场景推定。
"""
from modules import *
def armchair(s,x,d,z,a):
    p=s.at(x,d,a,z)
    for t in [-1,1]:
        for u in [-1,1]:p.tube(t*.277,u*.272,.0,.185,.021,'steel',7)
        p.block(t*.313,.047,.173,.109,.634,.376,'jet')
    p.block(0,0,.118,.553,.592,.206,'tread')
    p.block(0,-.056,.303,.574,.521,.104,'dark')
    p.beam((.0,.254,.335),(.0,.329,.857),.589,.128,'tread')
    p.block(.0,.321,.824,.564,.132,.054,'charcoal')
def leafpot(s,x,y,z,rng,tall):
    p=s.at(x,y,z=z)
    p.tube(0.,0.,.0,.167,.059+tall*.035,rng.choice(('ivory','slab','coffee')),12,.136)
    p.tube(0.,0.,.165,.17,.131,'topsoil',12)
    for k in range(14 if tall>1. else 8):
        d=p.at(0.,.0,k*137.508)
        h=.173+tall*rng.uniform(.114,.376);w=rng.uniform(.057,.129) if tall>1.13 else rng.uniform(.103,.206)
        m=rng.choice(('tea','boxwood','frond','frond3'))
        d.rod((0.,.0,.173),(.478*w,.0,h-.026),.004,'frond',4)
        for sign in [-1.,1.]:
            d.quad((w*.47,.0,h-.03),(.886*w,.041*sign,h+.028),(w*1.381,.0,h-.097),(.842*w,.0,h),m)
def slats(s,l,r,z,top,y,qty,mat):
    # 顶槽、两根收缆和偏转叶片，侧光可以穿过叶片缝。
    a=(l+r)/2.
    s.block(a,y,top-.078,r-l,.068,.065,'silvergrey')
    h=top-.111
    low=h-(top-z)*qty
    n=max(1,round((h-low)/.047))
    for i in range(n):
        u=h-(h-low)/n*i
        s.quad((l,y-.021,u-.017),(r,y-.021,u-.017),(r,y+.021,u+.017),(l,y+.021,u+.017),mat)
    for x in (l+.226,r-.226):s.tube(x,y,low,h+.064,.004,'linen',5)
    s.block(a,y,low,r-l,.033,.017,'grayframe')
def alcove(s,l,r,y,z,top,i,j,kind,screen):
    from northlight import drape
    rng=random.Random(8900+17*i+307*j)
    c=(l+r)*.5
    base=z-.721
    # 后墙、窗套、非镜面内窗台，窗扇和帘之间留出儿童护栏空间
    s.panel(l-.415,r+.415,2.742,base,top+.419,rng.choice(['ash','cloud','porcelain','silvergrey']))
    s.box(l-.03,y+.084,z-.246,r+.026,.776,z+.01,'plinth',cap='concrete')
    s.box(l-.372,.408,base-.201,r+.368,2.807,base,'wood',cap='dark')
    s.box(l-.02,.398,top,r+.02,2.779,top+.09,'silvergrey')
    for x in [l-.056,r+.056]:s.block(x,1.571,base,.111,2.374,top+.061-base,'cloud')
    # 参照交流照中窗下护栏，三处细柱，间隔 0.13 m 的栏条
    for j0,x in enumerate(np.linspace(l+.061,r-.061,21)):
        s.tube(x,.467,z,z+.419,.018 if j0%10==0 else .011,'iron',5)
    for h0 in [.053,.417]:
        s.rod((l,.467,z+h0),(r,.467,z+h0),.019 if h0<.1 else .026,'steel',7)
    if screen:
        mat=rng.choice(('linen','winter','silvergrey','linen','ivory','top'))
        drape(s,l+.009,r-.009,.895,z-.085,top,mat,rng,*screen)
    if kind==1:slats(s,l+.027,r-.027,z,top,.617,.448 if i==2 else .742,'ivory' if i==2 else 'silvergrey')
    if kind==2:
        # 沙发与黑色茶几。仅靠窗一小部分可见。
        armchair(s,c-.722,1.387,base,151)
        armchair(s,c+.811,1.395,base,222)
        s.block(c,2.259,base+.026,.607,.414,.356,'coffee')
        s.block(c,2.259,base+.371,.741,.588,.041,'dark')
        for x in (c-.22,c+.153):s.tube(x,2.25,base+.412,base+.511,.049,'cloud',8)
    if kind==3:
        # 办公桌和显示器背面。桌上简洁文件架，颜色依房间调整。
        q=s.at(c+rng.uniform(-.337,.114),1.413,rng.uniform(-5.,4.),base)
        for x in [-.824,.824]:q.block(x,0,0,.055,.727,.704,'iron')
        q.block(0,0,.703,1.738,.789,.046,'wood')
        q.block(0,-.371,.281,1.725,.037,.453,'coffee')
        m=q.at(-.295,.035,rng.uniform(-13.,11.),.748)
        m.block(.0,0,0,.167,.229,.022,'tread')
        m.block(.0,0,.015,.074,.037,.31,'jet')
        m.block(.0,0,.154,.59,.055,.353,'charcoal')
        m.block(.0,-.039,.211,.259,.057,.214,'black')
        for k in range(4):
            q.block(.381+.07*k,-.183,.747,.065,.234,rng.uniform(.264,.367),rng.choice(('deepblue','cloud','cream','slateblue','linen')))
        armchair(s,c+.189,2.318,base,7.)
    if kind==4:
        # 置物架
        q=s.at(c,1.405,0,base)
        for x in [-.91,.91]:q.block(x,0,0,.042,.412,1.834,'ash')
        for j0 in range(5):
            h0=.116+j0*.422
            q.block(.0,0,h0,1.817,.417,.024,'concrete')
            for k in range(7):
                if rng.random()<.313:continue
                q.block(-.721+.246*k,0,h0+.024,.214,.366,rng.uniform(.09,.337),rng.choice(('slab','ash','linen','steel','coffee')))
    # 窗台深度 31 cm。摆件和护栏、外扇的开启范围错开。
    greens={(7,0):(-.859,.814),(4,0):(.586,1.323),(9,0):(-.318,.974),(3,1):(-.633,1.168),(1,1):(.912,.659)}
    if (i,j) in greens:
        dx,h=greens[i,j]
        leafpot(s,c+np.clip(dx,-(r-l)*.5+.312,(r-l)*.5-.312),.628,z+.011,rng,h)
    if (i,j)==(4,1):
        book=s.at(c-.683,.64,-4.,z+.011)
        for k in range(5):
            height=[.26,.29,.225,.309,.25][k]
            book.block(k*.061,.0,.0,.056,.207,height,['linen','dark','slateblue','deepblue','cream'][k])
            book.block(k*.061,-.105,height-.086,.042,.004,.067,'cloud')
    # 天花布灯依会议室照片。多数房间不开灯，只留灯盘和风口。
    for dx in [-.663,.663]:
        s.block(c+dx,1.901,top-.038,.347,.897,.037,'grayframe')
        s.block(c+dx,1.901,top-.045,.314,.854,.01,'light' if (i,j)in ((4,0),(7,1))else 'silvergrey')

