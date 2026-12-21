"""材料为 sRGB 标称反照率，类别由离线着色器和 Blender 共同解释。"""
colors={}
material_table=[]
def color(name,code,kind=0,rough=.68,metal=0):
    colors[name]=len(material_table)
    material_table.append([name,*list(bytes.fromhex(code)),kind,rough,metal])
def batch(src,k=0,r=.68,m=0):
    for row in src.split():
        n,c=row.split('=')
        color(n,c,k,r,m)
# 1 小砖、2 干挂、3 窗、4 涂装金属、5 道路、6 草地、7 水、8 混凝土、9 树叶、10 远山
batch('sand=c7966c honey=bc9364 terra=a6724d khaki=b99e80 beige=c9b498 dusk=93654f straw=cfb179 stone=c9ae91 latte=ceb989 buff=b8865e apricot=d59e71 amber=b97945',1,.69)
batch('granite=b49483 cascade=646761 slab=d0ab92 lib=d1b9a5 libshadow=917566 new=f2eee6 ivory=e0dccc cloud=d5d5ce porcelain=e3e4dc silver=bdc7cc ash=968e82 jxstone=d7c4aa',2,.52)
batch('atrium=517078',3,.131,.146)
batch('charcoal=3f4243 pale=bfb8aa',2,.52)
batch('glass=425d68 aqua=4d6f76 petrol=345461 blue=3b596f smoked=233846 night=17262f reflecting=6c8790 greenGlass=456361 lightGlass=7b9394 gshade=384650 teal=356b72 navy=253342 blind=8b9593 skyroof=557783',3,.16,.16)
batch('metal=60686d steel=414a4a dark=2d3131 black=1d2524 iron=555c5c alloy=a5afaf whiteframe=e6e6e2 grayframe=858b83 topframe=5e6461 ac=cccac1 vent=596365 sash=c9c9c2 cobalt=427b9a eave=737878',4,.42,.33)
batch('road=51555a road2=65686a trail=9b5450 gravel=989288',5,.75)
batch('lawn=608340 ground=526e37 lawn2=718747 hedges=485f2f soil=6e6443 grassdark=384c2d',6,.89)
batch('water=346060',7,.095)
batch('curb=aea9a0 plinth=776d61 roof=83817b roofdark=636360 rooflight=afaca5 step=bdb1a0 pavement=a9a497 paver=9c968a tile=cbc0ad plaza=beb4a7 concrete=b9b5ab retaining=7e7b72 mooring=7c6952 slate=757573 stoneGrey=888680',8,.64)
batch('leaf=577833 leaf2=5c753e leaf3=345833 leaf4=74954a leaf5=3e683d leaf6=618744 leaf7=58743a leaf8=8c9a43 leaf9=536839 leafa=657742 palm=577e48 willow=6b8f51 hedge=628038 swamp=75843a camphor=4d6f36',9,.84)
batch('mount=52644d forest=375836 rock=676458',10,.92)
batch('sign=bc3227 scarlet=c92819 vermilion=e03a2c orange=e58036 tangerine=cd6a32 red=ae3629 garnet=702723 rusty=924031 peach=e09364 navyblue=203851 cream=e1d3b8 ink=272d2e winter=d6dacb white=e1e1da frond=526c49 linen=c5bfb5 frond2=729356 coffee=554134 chalk=f5f4e9 green=3d653e frond3=8a9f55 yellow=e8bb53 deepblue=255276 silvergrey=adb0aa')
batch('gold=e0ad54 brass=b88a49 bronze=795840 patina=6b705b',4,.34,.56)
batch('warmglass=bc9671 lit=efb675 warmbulb=ffd28a light=efe1bd halogen=fcdea1',11,.3)
batch('topsoil=76674e bark=594c3c bark2=544939 bark3=61503b wood=a37753 deck=a5764e',12,.81)
batch('track=b74f40 track2=aa433a courts=39735e fine=65905b field=538549 field2=55804d edge=4f6262 bluecourt=487589',13,.79)
batch('distant=bdb7a8 distant2=aea697 distant3=bbb7af distant4=d3caba distant5=9f9285 dorm=c9b59d dorm2=c8b1a1',14,.65)
batch('paint=eee8da lines=f5eee2 traffic=f2c33c',15,.64)
batch('jet=212725 mint=6da79e car1=dadcdd car2=c7cac4 car3=465057 car4=736d68 car5=943337 car6=203948 car7=af946f bike=558e90 chrome=bec8c5',4,.29,.41)
batch('skin=bb8064 hair=2a2421 fabric=565b5b shirt=eeeeea denim=526075 bag=704737 pinkshirt=c58072 top=9daba7 cloth=495060 flower=ad5474 flower2=bf4965 blossom=dba096 lotus=508145 pebble=938675',0,.8)
batch('cityglass=667683',16,.35)
batch('ripple=92a9ad',17,.27)
batch('windshield=1e2c31',21,.103,.17)
batch('surfaceRGB=ffffff',22,.41,.16)
batch('tread=222423',23,.88)
batch('fabricRGB=ffffff',24,.84)
batch('sandstone=aa9a87 buffgrey=ae9c84',0,.65)

batch('leafgreen=598441 pine=3b602f pine2=4d6a38',6,.64)
batch('tea=7e8c26 goldleaf=a8ae2e maroon=573243 boxwood=5d7327 yellowgreen=a9ad39 brickpaver=ab766c',6,.69)
batch('camphorf=355b38',10,.74)
# 植被专色。叶簇图集的区域与户外程序材质在代码中使用相同编号。
batch('laurel=4d793f laurel2=719646 russet=776941 ficus=426234 ficus2=5b803a manga=436741 manga2=506939 shoot=7e8e42 autumn=699449 autumn2=6e8d41 spring=94a551 fineleaf=558043 fineleaf2=416b34 greenbud=699338',9,.61)
batch('bough=46662c bough2=557726 bough3=62853f bough4=4c732e bough5=697d37 bough6=8c8f47 lobes=5d8239 droop=72934e droop2=82984e',9,.58)
batch('wetbark=493f31 bark4=685b49 bark5=4d483b mossbark=505039',12,.71)
batch('fallen=91613b fallen2=c29846 slip=90816e sprout=9f9059 mulch=50473a',12,.78)
batch('low=5c7e3d upright=677f35 bog=599147 limegrass=8b9442 weed=717949 kermes=7c3932 butter=97ae37',9,.66)
batch('natural=303f24 wetedge=5c603d piece=5a573e',6,.78)
# 与 Blender 一致，索引对应 20 个区段表面
def leafmap(i):
    if i in (91,92):return i-89
    if i in (199,200,201,211,212):return 16 if i in (199,201,211)else 17
    if i in (207,208,209,210):return (8,1,7,8)[i-207]
    if i in (202,203):return i-188
    if i in (204,205,206):return 18+(i%2)
    if 213<=i<=218:return (9,10,12,13,10,9)[i-213]
    if i==219:return 11
    if i in (220,221):return 3
    if 231<=i<=237:return [8,1,11,9,12,4,0][i-231]
    return i%2
batch('gneiss=997455',18,.82)
batch('gilt=ffbf32 brassLetters=ddac52',19,.24,.74)
batch('vern=eb3222 seal=d93628',19,.29,.34)
batch('filter=627371 coping=adb1aa bridgeCoat=899ebc',4,.49,.21)
batch('terrace=d2a67f asphaltlight=67676c fiber=948f85',8,.67)
batch('pipe=b4aea5 slateblue=44526b',4,.44,.21)
batch('balustrade=89a1a3',20,.102,.012)
# 既有材质索引保持固定，空缺的槽位留给局部构件。
colors['dialGranite']=colors.pop('rusty')
material_table[colors['dialGranite']]=['dialGranite',201,195,186,8,.635,.0]

# 从未分配给实体的旧名中腾出连续版本可识别的色槽，不平移其他材质编号。
def reserve(old,new,hexcolor,kind,rough):
    k=colors.pop(old)
    colors[new]=k
    material_table[k]=[new,*bytes.fromhex(hexcolor),kind,rough,.0]
reserve('rock','lotusWax','527837',25,.399)
reserve('edge','lotusBlue','427346',25,.427)
reserve('bluecourt','lotusLime','709539',25,.378)
reserve('fine','lotusPetal','f8b7b8',26,.51)

