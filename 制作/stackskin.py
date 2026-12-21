"""图书馆东南、东北两片书库外廊的收边。只在绘制整窗和端墙时附加。
分格沿 HG02、HG03 和 IMG02。收口厚度、窗五金及上悬开启程度均属估计。
"""
from geo import *
def slit(s,l,r,y,a,b,inset):
    # 石窗台外沿挑出后下垂，雨水向外排。窗底垫层、框下泄水孔及两侧石材回折。
    L,R=l-.031,r+.031
    top=a+.016;front=y-.076;back=y+inset-.027
    s.quad((L,front,top),(R,front,top),(R,back,top+.022),(L,back,top+.022),'granite')
    s.panel(L,R,front,top-.042,top,'lib')
    s.flat(L,front+.018,R,y+.014,top-.042,'slab')
    s.box(L,front+.018,top-.052,R,front+.033,top-.041,'libshadow')
    for u in [L,R]:
        s.quad((u,front,top-.042),(u,back,top-.042),(u,back,top+.022),(u,front,top),'granite')
    # 有效窗高不足时压缩竖向收边。
    if b-a<=.18:return
    for sign,key in [(1,l),(-1,r)]:
        x=key+sign*.043
        s.block(x,y+inset-.054,a+.046,.034,.048,b-a-.091,'grayframe')
        x=key+sign*.022
        s.block(x,y+.042,a+.026,.046,.047,b-a-.063,'lib')
        center=key+sign*.125
        s.panel(center-.038,center+.038,y+inset-.081,a+.059,a+.078,'black')
        for z in np.arange(.422+ceil((a-.422+.133)/.753)*.753,b-.072,.753):
            s.box(x-.025,y-.005,z-.008,x+.025,y+inset-.045,z+.005,'libshadow')
    s.box(l-.007,y-.013,b-.064,r+.007,y+.011,b-.048,'plinth')
    s.box(l+.04,back-.033,b-.107,r-.04,back-.011,b-.073,'steel')
def post(s,x,d,h,H,i):
    # 两侧可见的板材返边按正面标高连续排到挑檐。垂直明缝只留在转折处。
    for side in (-1.,1.):
        xx=x+.475*side
        s.block(xx,-d-.28,.32,.013,.135,H-.476,'lib')
        s.block(x+.486*side,-d+.096,.347,.013,.023,h+.024,'libshadow')
        for j in range(1,round((h-.453)/.753)+1):
            z=.42+.753*j
            if z>=h+.33:break
            # 立柱侧面转折分为带明缝的四段短面
            s.box(xx-.004,-d-.365,z-.009,xx+.004,-d-.297,z+.003,'libshadow')
            s.box(x+.483*side-.004,-d-.261,z-.009,x+.483*side+.004,-d+.616,z+.004,'libshadow')
        s.block(x+.452*side,-d-.37,.3,.029,.021,H-.48,'granite')
    # 清洗边沟和端部托板。细杆仍用实际圆柱截面。
    s.block(x,-d-.102,h+.417,.89,.811,.119,'granite',cap='paver')
    s.block(x,-d-.08,H-.851,.802,.72,.135,'metal',cap='steel')
    if i%2==0:
        s.block(x,-d+.497,1.12,.088,.16,h-1.12,'steel')
def sash(s,xa,xb,xx,y,z,left,j,b):
    # 竖框的内压线不重复画整块玻璃。开启扇的执手偏向通风一侧。
    u=xa+.071 if left else xb-.071
    if j>0:
        s.box(xa+.068,y-.197,z+.97,xb-.068,y-.043,z+1.046,'topframe',cap='alloy')
    for mid in [xa+.055,xx-.05,xx+.051,xb-.054]:
        s.block(mid,y-.057,z+1.091,.016,.073,1.963,'topframe')
    s.block(u,y-.107,z+2.127,.047,.081,.138,'steel')
    direction=1 if left else -1
    s.block(u+.058*direction,y-.151,z+2.197,.141,.041,.031,'alloy')
    # 下口积水排出缝。极细网格在远处由像面积分。
    for x in [xa+.179,xb-.173]:
        s.panel(x-.041,x+.041,y-.214,z+.137,z+.165,'black')
    s.box(xa,y-.611,z+.116,xb,y-.419,z+.149,'slate',cap='granite')
    s.box(xa,y-.635,z+.112,xb,y-.59,z+.163,'metal',cap='alloy')
    for k in range(3):
        u=xa+(k+.5)*(xb-xa)/3.
        s.block(u,y-.476,z+3.204,.022,.028,.825,'steel')
        s.block(u,y-.412,z+3.102,.082,.221,.065,'iron')

