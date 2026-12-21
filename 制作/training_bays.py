"""工程实践中心和实验高跨。沿现有檐口、脊线和厂房跨数做细部。
外墙双层高窗参考 nlabC02、06。屋面采光罩、泛水和开启方式为同类做法推定。
"""
from geo import *

def clerestory(s,w,d,H):
    key=s.mesh.key
    ar=list(np.arange(-.37*w,.4*w,6.85))
    rng=random.Random(stable((key,'厂房',round(w,1),round(d,2))))
    u=rng.uniform
    if len(ar)==1:ar=[0.]
    # 不让末座悬出，小跨偏心调整不动女儿墙和柱网
    ar=[min(w*.5-2.512,max(-w*.5+2.512,x))for x in ar]
    for i,px in enumerate(ar):
        center=s.at(px,0.,0,H)
        b=1.966 if key!='N10' else 1.687
        l=d*(.157 if key=='N06' else .141)
        z=.0+1.428+(.092 if key=='N07'else 0)
        h=z+(.428 if key=='N06' else .386)
        # 找平基座，端面百叶，下口翻边，横向分格
        center.box(-b-.013,-l-.02,.82,b+.013,l+.02,z-.18,'alloy',cap='gshade')
        center.box(-b-.079,-l-.092,.835,b+.079,l+.092,1.039,'coping',cap='metal')
        center.box(-b,-l,z-.23,b,l,z-.024,'steel',cap='slateblue')
        for side in (1,-1):
            g=center if side>0 else center.at(0,0,180)
            g.block(.0,-l-.032,z-.31,2*b+.073,.131,.097,'silvergrey')
            for j in range(2):
                g.block(0.,-l-.06,z-.175+.077*j,2*b,.103,.024,'alloy')
            g.block(0,-l-.087,z-.034,2*b+.184,.122,.082,'ivory')
            for p in np.linspace(-b,b,5):g.block(p,-l-.067,z-.191,.064,.062,.201,'silvergrey')
            # 端头不封成一块玻璃。三角挡板内有铝百叶。
            for sign in (-1.,1.):
                x=sign*b
                g.tri((x,-l,z),(x,0,z),(x,0,h),'slateblue')
                for k in range(4):
                    a=(k+.6)/4
                    g.block(x,(-l+l*a)*.5,z+(h-z)*a,.092,(1.-a)*l,.029,'alloy')
            for j in range(4):
                x0=-b+j*b*.5;x1=x0+b*.5
                opening=(side>0 and w>20 and i%3==1 and j==1) or (side<0 and i%4==2 and j==2)
                gutter=z+(.242 if opening else .001)
                m=rng.choice(('petrol','skyroof','aqua','skyroof','greenGlass','gshade'))
                g.quad((x0,-l,gutter),(x1,-l,gutter),(x1,0,h),(x0,0,h),m)
                for t in (.34,.683):
                    g.block((x0+x1)*.5,-l*(1-t),lerp1(gutter,h,t)+.015,x1-x0+.013,.049,.044,'grayframe')
                g.beam((x0,-l,gutter+.024),(x0,0,h+.024),.088,.103,'alloy')
                if opening:
                    g.beam((x1,-l,gutter+.024),(x1,0,h+.024),.087,.082,'silvergrey')
                    for a in [x0+.038,x1-.038]:
                        g.rod((a,-l+.091,z),(a,-l+.027,gutter),.026,'steel')
                    g.block((x1+x0)*.5,-l,gutter-.036,x1-x0,.075,.071,'alloy')
            g.beam((b,-l,z+.024),(b,0,h+.024),.089,.092,'alloy')
            for a in (-b,b):
                g.rod((a,-l+.04,z-.139),(a,-l-.531,.926),.031,'metal')
        center.block(.0,.0,h+.016,b*2+.177,.167,.112,'silvergrey')
        # 两块金属维修踏板，边上有带卡箍的电气线管
        if i%3==0 and w>19:
            for side in (-1,1):
                g=center.at(b+.61,side*.61)
                for j in range(6):
                    g.block(0.,j*.21-.573,1.259,.684,.151,.046,'alloy')
                for x in (-.285,.285):g.block(x,0,1.123,.059,1.337,.141,'metal')
    for side in (-1,1):
        g=s if side>0 else s.at(0,0,180)
        # 内檐沟被厂房矮女儿墙遮挡，多个落水斗接竖向雨水管
        g.box(-w*.5+.18,-d*.5+.21,H+.383,w*.5-.18,-d*.5+.675,H+.651,'coping',cap='slateblue')
        for k in [-.5*d+.193,-.5*d+.641]:
            g.block(.0,k,H+.624,w-.428,.073,.126,'alloy')
        for x in np.linspace(-w*.5+1.24,w*.5-1.24,2+int(w>29)):
            g.box(x-.147,-d*.5+.262,H+.637,x+.147,-d*.5+.618,H+.682,'steel')
            for j in range(4):g.block(x+j*.068-.094,-d*.5+.449,H+.682,.028,.293,.015,'alloy')
        # 纵向细肋在采光罩下方连续。屋面留有纵向污染带。
        for j in range(round(w/.839)):
            x=-w*.5+(j+.5)*w/round(w/.839)
            g.beam((x,-d*.5+.712,H+.528),(x,-.051,H+1.167),.046,.067,'alloy')
        if side>0:g.block(.0,.0,H+1.127,w-.436,.236,.112,'metal')
        # 山墙三角形收口
        g.tri((w*.5-.051,-d*.45,H+.48),(w*.5-.051,0.,H+.48),(w*.5-.051,0.,H+1.14),'cloud')
        g.tri((-w*.5+.051,-d*.45,H+.48),(-w*.5+.051,0.,H+.48),(-w*.5+.051,0.,H+1.14),'cloud')
    if w>15.4:
        # 雨水立管靠近长跨的两端，不穿主出入口和卷帘门
        for x in (-w*.5+.63,w*.5-.63):
            y=-d*.5-.144
            g=s.at(x,y)
            g.tube(0.,0.,.383,H+.683,.071,'alloy',9)
            g.rod((.0,.0,H+.65),(.0,.481,H+.65),.071,'coping',9)
            g.rod((0.,0.,.437),(0.,-.19,.229),.076,'metal',9,.093)
            for k in np.arange(.66,H+.3,2.31):
                g.block(.0,.086,k,.183,.251,.053,'metal')

def lerp1(a,b,t):
    return a+t*(b-a)

def court(g):
    q=g.at(17.34,64.25)
    rng=random.Random(3467)
    for j in range(52):
        a0,a1=[(j+f)*tau/52 for f in (.026,.969)]
        def p(a,r,z):return r*cos(a),r*sin(a),z
        top=.713+.0025*sin(j*3.03)
        q.quad(p(a0,4.524,top),p(a0,4.981,top),p(a1,4.981,top),p(a1,4.524,top),'paver' if j%7 else 'pale')
        q.quad(p(a0,4.981,.626),p(a0,4.981,top),p(a1,4.981,top),p(a1,4.981,.626),'slab')
        q.quad(p(a0,4.524,.711),p(a0,4.524,.916),p(a1,4.524,.916),p(a1,4.524,.711),'wetedge')
    if 'Bush'in g.scene.mesh:
        # 院内绿岛保留低植被，混植两圈灌木。原型、位置、季相皆可编辑。
        for r,count in [(.0,1),(.96,6),(2.06,13),(3.61,23)]:
            for j in range(count):
                a=tau*j/count+rng.uniform(-.045,.051)+r
                d=r+rng.uniform(-.091,.089)
                size=(.653 if r>3 else .771)*rng.uniform(.86,1.112)
                key='Garden' if (j+int(r))%4==0 else 'Bush'
                q.instance(key,cos(a)*d,sin(a)*d,.913,rng.uniform(0,360),(size,size,size*(1.36-.139*r)),rng.uniform(0.,41.))
    for j in range(4):
        a=q.at(0,0,90.*j)
        for k in (-1.,1.):
            a.flat(k*4.98,-.038,k*7.4,.038,.129,'wetedge')
        a.box(-.44,5.061,.123,.44,5.442,.136,'steel')
        for i in range(9):a.block((i-4)*.091,5.25,.136,.029,.32,.014,'alloy')

