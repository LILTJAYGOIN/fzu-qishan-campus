"""文科两院横向楼梯和北端梯厅。P43276、43570、43446 给出外包。
踏级、玻璃和开口推定。楼层节奏跟随原轴廊。
"""
from modules import *
from building_detail import louvre
def bounds():
    # 朝西凸出轴廊的两个转角。北面的 P159402 图示庭园填充压到了楼角。
    return [(24.334,49.42,29.997,54.331,23.807,50.406,53.316),(24.653,6.11,30.253,11.089,24.119,7.137,10.003)]
def well(g,box,n,name):
    x0,y0,x1,y1,tip,ya,yb=box
    d=y1-y0
    length=x1-x0
    g.footprint(union([rect(x0,y0,x1,y1),rect(tip,ya,x0+.01,yb)]),name,n,16.7)
    s=g.at(x0,y0)
    s.box(.0,.0,-.093,length,d,.178,'plinth',cap='pavement')
    land=[.178]+[4.54+i*(16.57-4.19)/3. for i in range(4)]
    for i in range(n):
        z=land[i]
        delta=land[i+1]-z
        half=z+delta*.5
        parapet_top=16.663 if i==n-1 else land[i+1]
        for sign in (-1,1):
            y=.0 if sign<0 else d-.177
            s.box(.009,y,z-.073,length,y+.177,parapet_top+.01,'beige' if sign<0 else 'buff')
            s.box(0,y-.037,parapet_top-.188,length,y+.213,parapet_top+.012,'porcelain')
            s.box(.0,y-.024,parapet_top-.232,length,y+.204,parapet_top-.178,'slab')
        # 休息平台和高窗。两侧保留不透视的窗间墙。
        t=g.at(tip,yb,-90.)
        w=yb-ya
        t.box(-.149,.0,z-.052,w+.149,.42,z+2.678,'lib')
        t.box(-.149,-.046,z+2.588,w+.149,.52,z+2.691,'stoneGrey')
        glazed(t,.122,w-.122,.144,z+2.69,parapet_top-.102,3,2,'grayframe',.093,.058,('gshade','petrol','teal'),1,.0)
        for x in [.0,w]:
            t.block(x,.356,z-.03,.29,.712,parapet_top-z+.033,'porcelain')
        for low,high in [(.0,ya-y0),(yb-y0,d)]:s.box(-.047,low,z-.041,.221,high,parapet_top,'beige')
        if i!=n-1:s.box(.108,.176,half-.237,1.413,d-.178,half,'stoneGrey',cap='paver')
        s.box(length-1.198,.158,z-.162,max(length+.064,30.192-x0) if i==0 else 29.985-x0,d-.16,z,'stoneGrey',cap='paver')
        if i==n-1:continue
        for j in (0,1):
            w0=(d-.745)*.5
            rise=delta/26.
            pitch=(length-1.198-1.412)/13.
            Y=.192 if j==0 else d-.188-w0
            for m in range(13):
                x=length-1.198-(m+1)*pitch if j==0 else 1.412+m*pitch
                h=z+(j*13+m+1)*rise
                s.box(x,Y,h-.267,x+pitch+.001,Y+w0,h,'stoneGrey',cap='step')
            x0a=length-1.196 if not j else 1.412
            x1a=1.412 if not j else length-1.196
            edge=Y+w0-.073 if not j else Y+.069
            handrail(s,[(x0a,edge,z+j*delta*.5+.123),(x1a,edge,z+(j+1)*delta*.5)],.99,.614,'steel')
    s.box(tip-x0-.13,-.107,16.429,length+.18,d+.126,16.711,'cloud',cap='roof')
    parapet(s,tip-x0-.112,-.094,length+.137,d+.101,16.686,'ivory',.436,.133)
    s.tube(.233,-.115,.139,16.781,.068,'pipe',7)
    for z in np.arange(.86,16.7,1.517):s.tube(.233,-.115,z,z+.053,.084,'metal',7)
def add(g):
    r=g.related('H12w','文科院落 · 西侧梯间、北端梯厅',kind='environment',src='P43276+43570+43446+43560',check='两处西凸平面和北端 5F 符号。层高、用途、内侧栏杆、洞口推断。')
    for b,name in zip(bounds(),('北庭梯间','南庭梯间')):well(r,b,4,name)
    # 北端在 Y=80.5 转入正交的第五层，端头的小体块与两院共用轴廊。
    s=r.at(29.584,79.346)
    w=6.401;d=5.966
    s.footprint(rect(0.,.0,w,d),'北端梯厅',5,20.678)
    s.box(.113,.0,-.036,w-.113,d-.354,20.579,'buff',cap='rooflight')
    t=s.at(w,d,180.)
    for i in range(5):
        z=.063+i*4.11
        t.box(.0,-.009,z,w,.387,z+.92,'ivory')
        for x in [0,w-1.111]:
            t.box(x,.0,z,x+1.111,.427,z+4.111,'beige')
        glazed(t,1.11,w-1.11,.173,z+.917,z+3.822,4,2,'steel',.104,.068,('teal','navy','petrol'),1,.0)
        t.box(.0,-.021,z+3.799,w,.436,z+4.112,'cloud')
        t.box(.96,-.231,z+.849,w-.96,.276,z+.947,'porcelain')
    s.box(-.078,-.113,20.523,w+.048,d+.058,20.733,'porcelain',cap='rooflight')
    parapet(s,.0,.0,w,d,20.701,'ivory',.541,.147)
    for i in range(2):
        v=s.at(.116 if i==0 else w-.112,d*.5,-90 if i==0 else 90)
        louvre(v,.0,-.047,17.32,1.093,1.932,15,'iron')
