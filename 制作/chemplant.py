"""化院入口两侧的机电。以 P42_641 和 jxgE01 约束窗下棚架和南墙排风立管。
具体机型、支架和管路走向为近景推断。与普通外机共用壳体及风扇。
"""
from geo import *
from building_detail import ac_proto,duct
def taller(sc):
    from building_detail import fan,GEAR
    s=sc.new('ChemAC6',GEAR,'化院 · 双层风机换热器',template=True)
    s.box(-.457,-.488,.028,.461,-.082,1.239,'cloud',cap='ac')
    s.box(-.476,-.505,1.228,.476,-.066,1.26,'ac',cap='silvergrey')
    for x in [-.304,.317]:
        s.box(x-.049,-.438,-.012,x+.049,-.123,.036,'black')
    for z in [.33,.932]:
        fan(s,-.101,-.497,z,.277,True,'iron',1,24)
        for k in range(15):
            u=(k-7)*.037
            w=sqrt(.277**2-u**2)
            s.box(-.101+u-.003,-.524,z-w,-.101+u+.003,-.517,z+w,'grayframe')
    for i in range(15):
        s.box(-.465,-.427,.073+i*.074,-.451,-.173,.107+i*.074,'steel')
    s.box(.19,-.494,.068,.205,-.481,1.211,'metal')
    s.box(.314,-.498,1.045,.394,-.484,1.113,'cobalt')
    s.box(.429,-.361,.109,.488,-.198,.433,'grayframe')
    for i in range(8):s.box(.291,-.497,.728+i*.024,.407,-.485,.739+i*.024,'grayframe')
def mounting(p,x,z,sx,sy,sz,ground,kind,variant,rng):
    # 角钢、墙栓、减振垫。只有落地安装才设水泥墩。
    metal=['iron','metal','alloy','grayframe','metal','metal','slate'][variant%7]
    y=-.016
    for t in (-.304,.317):
        cx=x+t*sx;top=z-.012*sz
        if ground:
            p.box(cx-.072,-.521,.113,cx+.072,-.092,top-.013,'concrete',cap='plinth')
            p.block(cx,-.309,top-.013,.143,.411,.013,'metal')
            continue
        front=y-sy*(.514+.032*(variant%3))
        bottom=top-.25-.062*(variant%3)
        p.box(cx-.032,front-.022,top-.048,cx+.032,.024,top,metal)
        p.box(cx-.046,-.081,bottom-.073,cx+.046,.015,top+.149,metal)
        p.box(cx-.028,-.094,bottom-.054,cx+.033,-.078,top+.133,'grayframe')
        if kind==6 or variant%5==1:
            # 部分重型机组加深角钢和背板，不改变机脚的标高。
            p.beam((cx,front+.032,top-.042),(cx,-.066,bottom-.249),.047,.04,metal)
            p.box(cx-.043,-.069,bottom-.342,cx+.043,.008,bottom+.043,metal)
            for h in (bottom-.29,bottom-.153):p.rod((cx,.0,h),(cx,-.09,h),.027,'iron',7)
        elif variant%3!=1:p.beam((cx,front+.019,top-.031),(cx,-.034,bottom),.028,.027,metal)
        else:p.beam((cx,front+.089,top-.042),(cx,-.044,bottom),.033,.038,metal)
        for h in (top+.081,bottom):
            p.rod((cx,-.081,h),(cx,-.106,h),.021,'silver',8)
            p.rod((cx,-.106,h),(cx,-.119,h),.013,'jet',6)
            if rng.random()<.319:
                # 仅沿接触墙面留下细痕，避开墙体水平线脚。
                tail=rng.uniform(.049,.143)
                p.tri((cx-.017,-.0017,h),(cx+.013,-.0017,h),(cx+.001,-.0017,h-tail),'slip')
        if variant%4==2:
            p.box(cx-.011,front-.024,top-.037,cx+.012,front-.021,top-.016,'fallen')
    # 服务阀位于机身右后侧。铜管保温套穿入窗下实墙，平头盖压住穿墙接缝。
    xp=x+.462*sx
    u=rng.uniform
    d=xp+u(.084,.225)
    wall=z+u(.313,.563)
    by=y-.257*sy
    bp=z+.244*sz
    if kind!=6 and variant%6 in (0,1):
        p.box(x-.473*sx,y-.515*sy,z+.697*sz,x+.479*sx,y-.081*sy,z+.726*sz,'alloy',cap='steel')
    lining=['linen','pipe','ivory','ac','silvergrey','slip','pale'][kind]
    style=variant%3
    if style==0:
        line=[(xp,by,bp),(d-.024,by-.012,bp-.035),(d+.035,by+.023,bp+.044),(d+.055,-.164,wall-.019),(d+.026,.039,wall)]
    elif style==1:
        line=[(xp,by,bp),(d+.034,by,bp+.033),(d+.073,-.199,wall-.104),(d+.093,-.113,wall),(d+.047,.04,wall+.005)]
    else:
        line=[(xp,by,bp),(d,by-.015,bp),(d+.063,by+.007,bp-.03),(d+.054,-.143,wall-.136),(d,-.096,wall-.097),(d,.025,wall-.084)]
    if variant%5==3:
        # 成卷余管背靠墙体，两个抱箍跨过回转段。
        loop=[(d+.035+(1.-cos(v))*.093,-.158-.041*sin(v),bp+.135+.151*sin(v))for v in np.linspace(-1.46,4.46,13)]
        line=[line[0],line[1],*loop,(d+.135,-.096,wall),(d+.11,.022,wall)]
        for ix in (3,10):
            p.rod(loop[ix],lerp(loop[ix],loop[ix+1],.389),.038,'iron',8)
    elif variant%5==4:
        line=[line[0],(d,-.281,bp),(d+.035,-.233,bp-.047),(d+.034,-.189,bp-.033),(d+.035,-.079,wall-.041),(d,.012,wall)]
    if kind==6:
        line=[(a,b,h+.147*i/(len(line)-1))for i,(a,b,h) in enumerate(line)]
    duct(p,line,.033,lining,9)
    t=line[-1]
    p.rod((t[0],-.024,t[2]),(t[0],.011,t[2]),.064,'plinth',10)
    for q in (.264,.728):
        p.rod(lerp(line[-2],line[-1],q),lerp(line[-2],line[-1],q+.064),.037,'slate',7)
    duct(p,[(a,b-.018,h+.032) for a,b,h in line],.008,'ink',5)
def assembly(s,frame,side):
    sc=s.scene
    right=side=='W11'
    rng=random.Random(8207 if right else 7507)
    u=rng.uniform
    high=4.046 if right else 4.012
    pitch=3.63 if right else (40.84-1.68)/12.
    offset=.698 if right else .84
    stacks=[offset+pitch*v for v in ([1,3,4,5,7,8,10] if right else [])]
    # 复用程序生成的外机位置，排除已被外置楼梯间包住的位置以及花池。
    rows=[];skipped=[]
    for j in range(6):
        mesh=sc.mesh.get('ExtAC%d'%j)
        if not mesh:continue
        keep=[]
        for a in mesh.inst:
            X,Y,z,az,sx,sy,sz,seed=a
            x,y=frame.local(X,Y)
            if not(.27<x<41.1 and abs(y+.016)<.0021 and abs(sin(radians(az-frame.a)))<.002 and z<20.3):
                keep.append(a);continue
            if (not right and x<8.611)or(right and 28.3<x<34.737 and z<1.5):
                skipped.append([x,z]);continue
            rows.append((x,z,j,sx,sy,sz,seed))
        mesh.inst=keep
    if not right:
        # 左翼已改成四层实墙。主外机见 jxgE01，低处另一个位置依据窗墙和管井估计。
        assert not rows
        rows=[(2.024,8.171,2,1.08,1.,.966,26.),(6.982,4.128,0,1.,.943,.91,73.)]
    units=[];pipes=[]
    for n,(raw,h0,j,sx,sy,sz,seed) in enumerate(sorted(rows)):
        tier=round(h0/high)
        bay=round((raw-offset)/pitch)-1
        pier=offset+pitch*(bay+1)
        variant=rng.randrange(19)
        # 实拍中部分外机靠左、少量紧贴窗台，尺寸由窗宽约束。
        if variant in (2,6,13,17):
            gap=u(1.454,2.631)
        else:
            gap=u(.847,1.111)
        x=pier-gap
        if not right:x=raw
        if right and bay in (1,5):x=min(x,pier-1.243)
        ground=(tier==0 and right)
        if ground:
            z=u(.211,.26)
        elif tier==0:z=.539
        else:z=tier*high+min(.889-.701*sz,u(.109,.225))
        if right and (bay+1,tier+1) in ((7,3),(9,2)):
            j=6;sx,sy,sz=1.048,1.061,.931
            z=tier*high-.368
        elif right and bay+1 in (8,9,10,11) and tier:
            # 庭院南侧分批安装，薄壳和机身宽度有细小差异。
            sx*=.941+.076*cos(2.8*variant)
            sy*=.982+.103*sin(.86*variant)
        k='ChemAC%d'%j
        if k not in sc.mesh:
            if j==6:taller(sc)
            else:ac_proto(sc,j,True)
        frame.instance(k,x,-.016,z,0.,(sx,sy,sz),seed)
        mounting(frame,x,z,sx,sy,sz,ground,j,variant,rng)
        diff=[abs(x-r)-.465*sx-.068 for r in stacks]
        if right:
            diff.extend(abs(x-r)-.465*sx-.347 for r in [offset+v*pitch for v in (2,6)] if z>9.5)
        clearance=min(diff,default=99.)
        assert clearance>.032,(n,clearance)
        units.append(dict(index=n,bay=bay+1,level=tier+1,x=x,z=z,unit=j,ground=ground,scale=[sx,sy,sz],
                          shaftClear_m=clearance if right else None))
    if right:
        # 竖管按实际窗间实墙定位，间距允许错列。混合抱箍和双螺栓固定。避开横向罩板。
        for q,x in enumerate(stacks):
            dy=-.262+u(-.023,.007)
            mat=rng.choice(['pipe','silvergrey','pale'])
            duct(frame,[(x-.159,.021,.282),(x-.125,-.169,.308),(x,dy,.507),(x,dy,20.205),(x+.075,dy,20.409),(x+.121,.158,20.447)],.048,mat,9)
            for i in range(5):
                h=i*high+u(.415,.547)
                for t in (h,h+u(1.463,1.83),h+u(3.214,3.306)):
                    frame.block(x,dy*.49,t,.047,-dy+.016,.023,'iron')
                    frame.tube(x,dy,t-.023,t+.023,.06,'grayframe',9)
                    frame.tube(x,dy,t+.026,t+.093,.057,mat,9)
                    frame.block(x+.051,dy,t-.014,.056,.038,.032,'alloy')
            # 支管只连接同跨确有室外机的楼层。沿窗下实墙入管，取消半空折返。
            bay=round((x-offset)/pitch)
            for u0 in units:
                if u0['bay']!=bay or u0['level']==1:continue
                cx=u0['x'];z=u0['z'];sx,sy,sz=u0['scale']
                start=(cx+.431*sx,-.285*sy,z+.123*sz)
                low=z+.041
                rise=(x-cx)*.039
                end=(x,dy,low-rise)
                path=[start,(cx+.542*sx,-.282*sy,z+.091),(cx+.587*sx,dy,low),(x-.088,dy,low-rise+.008),end]
                duct(frame,path,.017,rng.choice(['pipe','pale','slip','silvergrey']),7)
                frame.tube(x,dy,low-rise-.054,low-rise+.04,.061,mat,9)
                if x-cx>1.361:
                    frame.rod((x-.352,dy,low-rise+.017),(x-.352,.014,low-rise+.017),.011,'alloy',5)
                pipes.append([u0['index'],q,start,end])
    return dict(units=units,ties=pipes,stacks=stacks,withheld=skipped)
def connect(s,p):
    sc=s.scene
    ref=s.at(-13.214,-18.196,90)
    left=sc.new('W10Drains',sc.mesh['W10'].zone,'化学院入口西壁 · 外机托架与保温管',ref,kind='detail',src='P42_641+jxgE01')
    right=sc.new('W11Drains',s.mesh.zone,'化学院入口东壁 · 外机托架、立管和冷凝水支管',p,kind='detail',src='P42_641+jxgE01')
    sc.info['chemAC']={'W10':assembly(s,left,'W10'),'W11':assembly(s,right,'W11')}

