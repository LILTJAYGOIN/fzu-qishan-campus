"""福万广场能看见的端墙和西北回廊。参见 LS06、fuWanA01、C01。局部轴沿墙向右。
三扇窄窗在北翼内侧，四扇在南翼靠西的楼梯间。窗间距和开启方式按可见比例估算。
"""
from geo import *
from modules import glazed
def lancets(s,w,count,center,levels,step,top,shift=0.):
    # 砌体面前凸，反衬退窗。贯通横缝在洞口止住。
    centers=[center+(j-(count-1)*.5)*step for j in range(count)]
    spans=[(x-.433,x+.433) for x in centers]
    base=.139
    prev=0.
    for x0,x1 in spans+[(w,w)]:
        if x0>prev:s.box(prev,-.438,base,x0,.091,top,'lib',cap='granite')
        prev=x1
    for j,(a,b) in enumerate(spans):
        last=base
        for k in range(levels):
            h=.421+k*4.52+shift
            lo=h+1.044;hi=h+3.791
            s.box(a,-.438,last,b,.091,lo,'lib',cap='plinth')
            s.box(a,-.111,lo,b,.032,hi,'iron')
            glazed(s,a+.027,b-.027,-.136,lo+.046,hi-.044,1,2,'metal',.064,.051,('smoked','night','petrol'),2,.019)
            for x in [a,b]:
                s.block(x,-.294,lo,.043,.301,hi-lo,'libshadow')
            s.box(a-.148,-.597,lo-.151,b+.148,-.083,lo+.049,'libshadow',cap='granite')
            s.box(a-.072,-.506,hi-.041,b+.079,-.241,hi+.052,'coping',cap='paver')
            last=hi
        s.box(a,-.438,last,b,.089,top,'lib',cap='granite')
    for i in range(1,6*levels+1):
        z=.418+.753*i+shift
        if z+.061>=top:continue
        if i%6==0:
            s.box(.0,-.475,z-.065,w,-.394,z+.034,'libshadow',cap='slate')
        else:
            prev=0.
            for a,b in spans+[(w,w)]:
                s.panel(prev,a,-.446,z-.012,z+.008,'libshadow')
                prev=b
    for x in np.arange(.749,w,1.092):
        if min(abs(u-x)for u in centers)<.589:continue
        s.panel(x,x+.016,-.452,.24,top,'libshadow')
    s.box(0.,-.523,.031,w,-.349,.573,'plinth',cap='slate')
    s.box(-.061,-.513,top-.068,w+.058,.263,top+.134,'granite',cap='coping')
def south(g,a,b):
    s=g.at(*a,direction(a,b))
    width=dist(a,b)
    v=width-22.53
    lancets(s.at(v,.0),22.514,4,8.248,5,2.114,23.312)
    for x in (v+3.231,width-.72):
        s.tube(x,-.534,.582,23.45,.075,'plinth',8)
        for j in range(13):s.tube(x,-.53,1.261+j*1.76,1.327+j*1.76,.09,'libshadow',7)
    # 外转角的大门和石材踢脚。叠层条石与背景墙连在一起。
    s.box(v-.041,-.521,.338,width-.007,-.473,1.137,'slate')
    s.box(v+3.79,-.511,.047,v+12.708,-.437,3.12,'dark')
    glazed(s,v+4.23,v+12.27,-.578,.233,2.907,6,2,'grayframe',.091,.076,('night','teal','smoked'),1,.0)
    s.box(v+3.645,-1.338,3.041,v+12.978,-.292,3.249,'lib',cap='coping')
    for x in (v+3.801,v+12.838):
        s.block(x,-.621,.039,.385,.367,3.083,'granite')
def north(s):
    # 照片上钟塔的梯厅到第一列大窗之间露出三道窄窗，上下层之间无外走廊。
    lancets(s,26.081,3,21.364,4,1.981,18.638)
    s.box(-.215,-.486,8.801,26.183,.254,9.086,'slab',cap='metal')
    for y in (-.58,-.761):
        s.box(13.841,y,18.572,26.177,y+.438,18.726,'lib',cap='coping')
def gallery(g):
    # 北阶梯与中庭之间凸出的两扇转角。两条短边均保持内院可通行净宽。
    a=(-19.17,16.026);b=(-12.844,22.831)
    for p,q in [(b,a),(a,(-19.214,9.153))]:
        s=g.at(*p,direction(p,q));w=dist(p,q)
        for z in (4.554,9.079):
            s.box(-.039,-.081,z,w+.065,.031,z+4.394,'granite')
            glazed(s,.181,w-.188,-.13,z+.726,z+3.868,round(w/1.464),2,'metal',.136,.087,('smoked','night','teal','petrol'),2,.05)
            for x in np.linspace(.16,w-.16,3):
                s.block(x,-.239,z,.336,.648,4.381,'lib')
            s.box(-.055,-.364,z+.497,w+.06,.087,z+.782,'granite',cap='slate')
            s.box(-.022,-.563,z+3.813,w+.045,.165,z+4.258,'lib',cap='paver')
        s.box(-.137,-.437,13.541,w+.083,.114,14.162,'slab',cap='coping')
        s.box(-.135,-.473,13.749,w+.096,.135,13.812,'libshadow')

