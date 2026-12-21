"""P 39158、39246、39310、39435、39461、39467、40818。第一学科群各翼。"""
from modules import *
from jiaxi import blue_number,lab_end
def deck(s,x0,x1,y0,y1,h,r=.0,mat='porcelain'):
    if r:
        hole=Point((x0+x1)/2+.093,(y0+y1)/2-.27).buffer(r,quad_segs=14)
        s.prism(rect(x0,y0,x1,y1)-hole,h-.294,h+.161,mat,cap='roof',bottom=True)
        s.prism(hole.buffer(.175)-hole,h+.106,h+.61,'ivory',cap='coping')
        s.polygon(hole.buffer(.031),h+.59,'skyroof')
    else:s.box(x0,y0,h-.25,x1,y1,h+.106,mat,cap='roof' if h>14 else 'step')
def staircase(s,x,y,z,h,w):
    # 双跑。内外栏杆、上端空隙和转折平台均留在建筑实体以外。
    t=s.at(x,y,180,z)
    b=(w-.26)*.5
    count=12;stride=.288;length=stride*count
    for q in [0,1]:
        p=t.at(-(b+.179)*.5 if not q else (b+.179)*.5,0 if not q else length,180*q,h*.5*q)
        for j in range(count):
            p.box(-b*.5,j*stride,h*.5*j/count-.147,b*.5,(j+1)*stride+.004,h*.5*(j+1)/count,'pavement',cap='step')
        for u in [-1,1]:
            xx=u*(b*.5-.101)
            p.beam((xx,-.027,-.079),(xx,length,-.079+h*.5),.216,.269,'plinth')
            handrail(p,[(xx,.041,.097),(xx,length-.035,h*.5+.061)],.931,1.,'grayframe')
    t.box(-w*.5,length,-.283+h*.5,w*.5,length+1.415,h*.5,'ivory',cap='step')
    handrail(t,[(-w*.5,length+1.336,h*.5),(w*.5,length+1.336,h*.5)],.974,1.1,'steel')
    for sign in [-1,1]:t.block(sign*(w/2-.113),length+1.247,-z if z<1 else .0,.316,.36,h+.064,'ivory')
def openhall(s,xc,y0,bottom,top,n,roof,white='cloud',middle=True):
    """两侧廊台、中心楼梯、后廊。朝南的开敞部分与楼层高差分开处理。"""
    xa=xc-bottom*.5;xb=xc+bottom*.5
    y1=y0+8.375
    a=xc-3.66;b=xc+3.66
    s.footprint(rect(xa,y0,xb,y1),'架空门廊',n,top,False)
    H=top/n
    for j in range(n):
        z=j*H+.268
        if not j:
            s.box(xa,y0-.07,.019,xb,y1+.19,z,'pavement',cap='plaza')
            s.box(xa,y0-.394,.018,xb,y0+.01,.154,'stoneGrey',cap='step')
        else:
            s.box(xa,y0,z-.407,a,y1,z,white,cap='step')
            s.box(b,y0,z-.407,xb,y1,z,white,cap='step')
            s.box(a,y0,z-.407,b,y0+1.627,z,white,cap='step')
            s.box(a,y0+6.541,z-.407,b,y1+.18,z,white,cap='step')
            for u,v in [(xa,a),(a,b),(b,xb)]:
                s.box(u,y0-.086,z-.431,v,y0+.205,z+.168,white)
                handrail(s,[(u,y0+.164,z+.167),(v,y0+.164,z+.167)],.912,1.21,'grayframe')
        if j<n-1:staircase(s,xc,y0+6.578,z,H,5.341)
        for x in [xa+.416,a+.27,b-.27,xb-.416]:
            for y in [y0+.31,y0+7.464]:s.block(x,y,z-.251,.53,.51,H+.09,white)
        if middle:
            for xx in [xa+.35,xb-1.031]:
                s.block(xx,y0+4.056,z+H-.452,.283,8.114,.446,white)
        for x in [xc-2.848,xc+2.848]:
            s.block(x,y0+4.474,z+H-.387,.271,7.602,.391,white)
    deck(s,xa-.16,xb+.173,y0-.2,y1+.19,top,1.775 if roof else 0.,white)
    parapet(s,xa,y0,xb,y1,top+.122,white,.48)
    for xx in [a,b]:
        s.block(xx,y0+.031,.061,.397,.495,top+.503,white)
    if roof:
        for j in [-1,1]:
            s.block(xc+2.74*j,y0+4.07,top+.211,.36,6.88,.11,'coping')
def across_group(sc,zone,f,sand,band,pale):
    wings=[('W01','35号楼 · 环资实验南楼',-142.36,3,4,'beige'),
           ('W02','34号楼 · 环资实验北楼',-99.76,4,5,'jxstone'),
           ('W03','33号楼 · 生工北楼',-57.054,4,5,'khaki')]
    for idx,(key,name,y,n1,n2,color) in enumerate(wings):
        g=sc.building(key,zone,name,f.at(0,y),'P+M+O+B1+JX4+JX5+WNum','P 图西翼%d层、东部%d层、南侧4层。层高约3.94 m'%(n1,n2),
                  '平面进退、开敞廊与楼梯边窗。照片未覆盖部分的空调与设备为推算。','B' if idx==2 else 'C')
        H=n2*3.94;hl=n1*3.94
        b=vary(sand,body=color,trim='jxstone',ac=[.32,.21,.412][idx],ratio=.834,depth=.234,sill=.998,head=.806,frame='sash',floorband=.042,hood=.074,edge=.312)
        be=vary(b,ratio=.567,ac=.078,edge=.764,pitch=3.841)
        for x0,x1,y0,label,blank in [(-61.255,-35.031,-8.889,'西翼',(1,)),(-35.055,-24.127,2.256,'西内廊',(3,))]:
            blockhouse(g,(x0+x1)/2,(y0+8.792)/2,x1-x0,8.792-y0,n1,hl,b,label=label,ends=be,blank=blank,plant=2,trim=.55)
        if idx!=0:
            blockhouse(g,-57.075,-11.94,8.46,6.337,2 if idx==1 else 1,8.36 if idx==1 else 4.52,
                       vary(b,ratio=.69,ac=.045),label='西南低跨',ends=vary(be,ratio=.361),blank=(2,),plant=0)
        for x0,x1,y0,label,blank in [(-5.847,16.58,-8.827,'东翼',(1,)),(16.58,24.418,-5.196,'东端退台',(1,3)),(-16.802,-5.829,2.273,'东内廊',(1,))]:
            h=3.94*4
            blockhouse(g,(x0+x1)/2,(y0+8.912)/2,x1-x0,8.912-y0,4,h,vary(b,ac=b.ac*.81,body='jxstone' if idx==2 else color),
                       label=label,ends=be,blank=blank,plant=2 if idx==0 else 0,cap=idx==0,trim=.606)
            if idx:
                g.box(x0-.042,y0-.087,h-.092,x1+.048,8.939,h+.082,'ivory',cap='rooflight')
                if y0<-.925:
                    g.box(x0,y0,h,x1,y0+.241,h+.531,'ivory',cap='coping')
                    for xx in [x0,x1-.224]:g.box(xx,y0,h,xx+.239,-.529,h+.536,'ivory',cap='coping')
        if idx:
            blockhouse(g,9.012,4.029,30.812,9.723,1,H,vary(pale,ratio=.915,body='jxstone',sill=1.07,head=.64,ac=.019),
                       z=15.76,label='后退的第五层',ends=be,plant=2,ground=False,roof='rooflight',trim=.55)
            blockhouse(g,-11.632,5.573,10.527,6.726,1,H,b,z=15.76,label='五层通廊',plant=0,ground=False,blank=(1,),trim=.55)
        # 端墙内退，东侧连廊与白色楼梯板相交。每半层一排横窗。
        w=8.603
        blockhouse(g,28.702,4.037,w,9.731,4,15.759,vary(b,ratio=.692,ac=.048),ends=vary(be,ac=0.),label='东侧四层',plant=0,blank=(2,3),trim=.684)
        p=g.at(32.99,8.94,180)
        for k in range(4):
            for j in range(2):
                z=3.936*k+2.038+j*.801
                for x in [1.837,4.477,7.066]:
                    glazed(p,x-1.169,x+1.169,-.03,z,z+.493,3,1,'metal',.057,.051,('night','aqua','blue'),1,.0)
                    if j==0 and stable((x,j,idx,k))%4==2:condenser(p.at(0,-.111),x+.317,z-.792)
        p=g.at(33.035,2.153,90)
        from westcourt import stair_wall,annex
        stair_wall(p,n2,H)
        if idx==0:
            from westcourt import southport
            southport(g.at(0,-y),b)
        if idx==1:
            annex(g,b)
            g.mesh.meta['src']+='+E34'
            g.mesh.meta['ht']+='。南部附跨依 P159744、B1 屋顶范围。两层为估计'
            g.mesh.meta['check']+=' 附跨门窗及室内功能未核。'
        glazed(p,3.018,4.931,-.065,.487,H+.173,1,n2*2,'steel',.083,.093,('navy','blue','petrol'),1,.0)
        p.block(3.972,.697,15.743,1.999,1.372,H-15.501,'dark',cap='eave')
        # 转角玻璃槽收住楼梯间的退台，右上角向北有四个小通气孔
        p.box(4.95,-.201,.02,5.126,4.221,H+.234,'porcelain')
        p.box(2.937,.447,15.721,5.125,4.234,H+.163,'cloud',cap='roof')
        p.box(-3.22,-.357,H+.171,5.195,4.282,H+.348,'jxstone',cap='coping')
        p.tube(-3.19,-.191,.107,H+.192,.058,'pipe',9)
        for j in range(n2):
            p.box(-3.257,-.195,3.943*j+.247,-3.138,.132,3.943*j+.31,'metal')
        from fittings import roof_end
        roof_end(g,idx,H)
        blue_number(p,35-idx,-2.137,-.092,11.748 if idx else 10.925)
        # 外廊进深约8.4米，两侧翼以窄后廊联接。地面仍可穿行。
        openhall(g,-20.469,-8.802,29.274,15.762,4,True)
        corridor(g,(-24.34,6.492),(-16.57,6.492),4.413,3.73,15.69,False,3,'ivory','roof',0)
        if idx==0:portals(g.at(-20.439,2.82),6.574,.214,3.138,'',False,'cloud')
    return
def labs(sc,zone,f,sand):
    for k,name,y,refs,m in [('W05','32号楼 · 材料科学楼',-4.048,'JX4+CL2+WNum','khaki'),
                          ('W06','化学化工实验南翼',38.56,'S42','stone'),
                          ('W07','化学化工实验北翼',81.194,'S42+JX6','beige')]:
        g=sc.building(k,zone,name,f.at(0,y),'P+M+O+B1+'+refs,'5层。P 局部限高 H2 21.6 m，标高按层线推算',
                      '南侧大开口、通廊、外机、台阶与端牌。材料学院木平台的具体开间待核。','B' if k=='W05' else 'C')
        bt=vary(sand,body=m,trim='jxstone',frame='sash',head=.742,sill=.971,hood=.082,pitch=3.439,ratio=.855,ac=.526 if k=='W07' else .281,edge=.321,floorband=.0)
        b2=vary(bt,ratio=.625,ac=.116,style=3,edge=.45)
        xmin=-61.63
        blockhouse(g,-48.437,-.19,26.444,17.671,5,19.966,bt,label='西区实验室',ends=b2,blank=(1,),plant=3,roof='roofdark')
        blockhouse(g,-25.,4.013,20.382,9.726,5,19.966,vary(bt,ac=.21),label='后区实验室',ends=b2,blank=(1,3),plant=1,roof='roofdark')
        blockhouse(g,-.659,-.032,28.314,17.811,5,19.966,bt,label='东区实验室',ends=b2,blank=(1,3),plant=3,roof='roofdark')
        blockhouse(g,16.166,2.065,5.403,13.604,5,19.97,vary(bt,pitch=4.907,ac=.084),label='东侧连廊',ends=vary(b2,ac=.0),blank=(3,),plant=0,roof='roofdark')
        # 朝西、朝东实验翼的侧墙留窗。架空层和楼梯顶留洞。
        for s in [g.at(-35.168,-8.893,90),g.at(-14.892,-.563,-90)]:
            for j in range(5):window_row(s,8.342,3.985,j*3.985,b2,2,seed=j)
        openhall(g,-25.02,-8.819,20.471,19.966,5,True)
        if k=='W05':lab_end(g,y)
        elif k=='W07':
            # 总图 P39834、39415。北翼末跨一直到东廊，宽约 7.1 m。
            blockhouse(g,22.399,-4.975,7.122,7.704,5,19.941,vary(bt,ac=.043,pitch=3.77,edge=.603),label='东南转折跨',ends=b2,blank=(1,2,3),plant=0,trim=.41,roof='roofdark')
            g.mesh.meta['ht']+='。东南转角按 P39834、39415 接东廊'

        if k!='W05':g.block(-64.023,2.621,.0,6.92,6.817,5.09,'beige',cap='rooflight')

