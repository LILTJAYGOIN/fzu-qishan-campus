"""第二、第三学科群的转折。总图给出平面，照片和卫星图只能约束部分立面。
X 朝实验楼东端，Y 朝新楚楼。雨落管、窗洞、幕墙和设备的分布按同院估计。
"""
from modules import *
def return_gallery(g):
    # 新楚楼两列之间西厅，P38515 与 P38526。V 字开口对院心圆台。
    # 仅补齐厅后缘，保留斜撑、两座端梯、门楼及照片能看到的前厅。
    v=[(-30.12,96.271),(-21.871,96.274),(-21.873,98.413),(-22.51,98.44),(-22.62,104.73),
       (-19.55,107.98),(-22.67,111.19),(-22.63,117.35),(-21.965,117.348),(-21.956,118.763),(-30.12,118.74)]
    p=Polygon(v)
    g.footprint(p,'西厅内院折角',4,17.61)
    g.mesh.meta['check']+=' 院心折面按 P38515 修补。朝内层数、饰面推断。'
    g.prism(p.buffer(-.383,join_style='mitre'),-.155,17.29,'slate','roof')
    g.prism(p,-.083,.28,'plinth')
    b=Bay('beige','ivory','sash',('gshade','glass','aqua','blue','petrol'),3.48,.841,.922,.692,.193,3,.0,.048,.214,.468,True,2,.007,True)
    for k,(a,c) in enumerate(zip(v[3:7],v[4:8])):
        L=dist(a,c)
        s=g.at(*a,direction(a,c))
        for j in range(4):
            if k in (1,2):
                z=.28+j*4.244
                s.box(0.,.0,z,L,.314,z+.559,'pale')
                s.box(0.,.0,z+3.516,L,.327,z+4.244,'beige')
                glazed(s,.055,L-.067,.154,z+.528,z+3.561,4,2,'grayframe',.117,.054,
                       ('gshade','blue','teal','navy','glass','aqua'),2,.009)
                ledge(s,.0,L,.0,z+.543,.19,.064,'cloud')
                for x in (.031,L-.031):s.block(x,.133,z+.52,.093,.26,3.11,'silver')
            else:window_row(s,L,4.244,.28+j*4.244,b,2,seed=151+j)
        s.block(.01,.111,.12,.226,.294,17.31,'stone')
        if k in (0,3):
            x=.258 if k==0 else L-.29
            s.tube(x,-.31,.211,17.56,.066,'pipe')
            for z in np.arange(.759,17.21,2.632):
                s.rod((x,-.312,z),(x,.046,z),.019,'metal',6)
                s.tube(x,-.31,z-.024,z+.022,.084,'steel',8,cap=False)
    g.block(-29.94,107.586,.277,.564,22.41,16.838,'beige')
    roof=p.buffer(.06,join_style='mitre')
    g.prism(roof,17.241,17.616,'ivory','roof')
    rim=roof.difference(roof.buffer(-.193,join_style='mitre')).intersection(rect(-28.52,98.28,-15.,117.52))
    g.prism(rim,17.603,18.017,'beige','eave')
    g.prism(rim.buffer(.029,join_style='mitre'),17.993,18.074,'porcelain','coping')
    for x in [-28.26,-27.07,-25.89,-24.719,-23.542]:
        g.flat(x,98.93,x+.018,117.01,17.621,'roofdark')
    for y in [101.34,112.685]:
        louvre(g.at(-23.006,y,90),.0,.0,17.601,2.061,.69,8)
        g.block(-23.841,y,17.607,1.619,2.228,.677,'metal',cap='silver')
        g.block(-23.834,y,18.241,1.684,2.327,.092,'silver',cap='rooflight')
    # 圆台外壁的座沿和内圈篱面。外轮廓直径与实铺尺寸同取自 P38516。
    s=g.at(-10.84,107.84)
    for j in range(36):
        ring=arc(0,0,6.77,j*10+.077,(j+1)*10-.077,4)+arc(0,0,6.138,(j+1)*10-.077,j*10+.077,4)
        s.prism(ring,.535,.637,'curb','pavement')
    r=random.Random(264129)
    for i in range(214):
        d=r.uniform(4.81,5.977)
        x,y=polar(d,i*137.513)
        if 'Bush' in g.scene.mesh:
            s.instance(r.choice(['Bush','Garden']),x,y,.679,r.uniform(-180,180),r.uniform(.332,.602),r.uniform(0.,21.))
# 每排的南、北面错跨。由东及西的起点和长边来自下列 P 折线，取门窗可施工的平行段。
# (南面转折点x1,x2,退入段y,主段y,端档y) + 北侧相同顺序 + 东墙x。
LINES=[
 ((20.8,36.49,35.56,32.875,35.889),(20.72,41.61,49.33,52.921,49.525),47.58,'43459'),
 ((21.45,41.78,-9.18,-12.105,-8.976),(20.76,41.06,4.985,8.04,8.04),47.92,'43460、43509'),
 ((21.56,37.24,-50.284,-57.148,-54.175),(21.419,42.345,-42.762,-35.809,-40.579),48.306,'42881'),
 ((22.18,42.52,-96.647,-102.122,-98.934),(22.077,41.788,-89.136,-82.064,-82.064),48.628,'43512、43513、42827'),
 ((22.226,37.858,-144.446,-147.152,-144.225),(22.07,43.02,-130.77,-125.82,-130.547),49.006,'43536'),
 ((22.875,43.189,-189.235,-192.098,-188.95),(22.175,42.46,-175.02,-171.98,-171.98),49.273,'40923、42700')]
def stepped_wing(g,i,joint,b,end):
    s,n,e,num=LINES[i]
    def chain(q):
        a,c,y0,y1,y2=q
        return [(joint,y0),(a,y0),(a,y1),(c,y1)]+([(c,y2)]if abs(y1-y2)>.001 else [])+[(e,y2)]
    south=chain(s);north=chain(n)
    p=Polygon(south+north[::-1])
    g.footprint(p,'五层错跨实验翼',5,20.56)
    g.mesh.meta['ht']+='。东五层进退按 P'+num+'，屋顶层次据 B1'
    cover='rooflight' if i%2 else ('roof' if not i else 'roofdark')
    g.prism(p.buffer(-.413,join_style='mitre'),-.18,20.556,'plinth',cover)
    g.prism(p.buffer(.064,join_style='mitre'),-.16,.448,'plinth')
    # 放样外墙。折角在窗口之前落一段实墙，雨水管布置在窄边。
    back=vary(end,body=b.body,ratio=.455,ac=.0,hood=.0,screen=False,edge=.71)
    for k,(a,c) in enumerate(zip(list(p.exterior.coords),list(p.exterior.coords)[1:])):
        L=dist(a,c)
        q=g.at(*a,direction(a,c))
        if abs(a[0]-joint)<.05 and abs(c[0]-joint)<.05:continue
        if abs(c[1]-a[1])<.065 and L>9.1:
            block=vary(b,edge=.565,quality=2,hood=.151 if i<4 else .093,screen=i in (1,2,3),mull=4 if i>1 else 3)
            facade(q,L,5,20.56,block,n=(5 if L>18. else 4),drains=True)
        elif L>5.23:
            facade(q,L,5,20.56,back,n=2)
        else:
            q.box(0.,.0,.411,L,.491,20.561,b.body)
            for z in np.arange(4.112,20.563,4.112):ledge(q,.0,L,.0,z-.082,.063,.087,b.trim)
        # 形成窗框侧面的封口与端部竖缝，不让折角见天。
        q.block(.004,.181,.42,.149,.448,20.116,b.body)
        if abs(c[0]-a[0])<.1 and L<7.321:
            q.tube(.328,-.212,.166,20.735,.055,'pipe',9)
            for j in range(5):
                z=.539+j*4.112
                q.tube(.328,-.212,z,z+.048,.069,'metal',9,cap=False)
                q.rod((.328,-.213,z+.021),(.328,.03,z+.021),.016,'alloy',6)
    roof=p.buffer(.137,join_style='mitre')
    g.prism(roof,20.512,20.682,b.trim,cover)
    rim=roof.difference(roof.buffer(-.247,join_style='mitre'))
    g.prism(rim,20.667,21.252,b.trim,cap='slate')
    g.prism(rim.buffer(.041,join_style='mitre'),21.246,21.339,'eave','coping')
    # 位于完整进深上的风机与低机房，检修口不跨越凹角。
    x0,x1=max(s[0],n[0])+.417,min(s[1],n[1])-.438
    cy=(n[3]+s[3])*.5
    roofworks(g.at((x0+x1)*.5,cy),x1-x0,n[3]-s[3]-.797,20.619,b,1,0,.0,'五层错跨实验翼',cover)
    for a in np.arange(x0,x1,.964):
        g.flat(a,s[3]+.34,a+.018,n[3]-.362,20.686,'roof' if cover!='roof' else 'asphaltlight')
    return e,s[4],n[4]

