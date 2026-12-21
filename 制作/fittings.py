"""西院外露的给排水与机电，由照片沿可辨开间放置。"""
from modules import *
from building_detail import trunk
def labsupply(s):
    # 右侧实验长窗墙在 s.x=11.396 m，面东的观察者看到其南外墙
    p=s.at(11.397,22.941,-90)
    from chemplant import connect
    connect(s,p)
    # 原两道排风竖管。肘弯贴跨女儿墙并接屋顶机座。
    from yanglou import flue
    for x in (7.958,22.478):flue(p,x)
    for w in [-1.,1.]:
        # 两个投放口均朝通道。留出风帽下的暗空腔，不写入未考证标语。
        p=s.at(10.142*w,-17.749,(-90.7 if w>0 else 84.15))
        for x in (-.341,.341):
            p.block(x,0,.162,.092,.376,.117,'iron')
            p.block(x,.012,.171,.141,.432,.036,'slate')
        p.block(0,0,.235,.826,.439,.581,'steel')
        p.block(0,0,.244,.851,.454,.051,'metal')
        p.block(0,0,.791,.836,.457,.052,'silvergrey')
        for j,x in enumerate((-.207,.207)):
            p.block(x,0,.831,.322,.327,.028,'ink')
            m='slateblue' if j==0 else 'grayframe'
            for a in [0,180]:
                u=p.at(x,0,a)
                u.block(.0,-.222,.311,.381,.017,.454,m)
                u.block(.0,-.237,.663,.129,.02,.022,'alloy')
                u.block(.0,-.242,.681,.084,.02,.008,'iron')
                u.block(.0,-.233,.486,.118,.021,.103,'silvergrey')
                u.panel(-.061,.062,-.248,.531,.57,m)
                for z in (.427,.452):u.panel(-.096,.099,-.238,z,z+.013,'alloy')
                for z in (.373,.701):u.block(-.175,-.234,z,.019,.013,.044,'grayframe')
        for j,x in enumerate((-.39,.0,.39)):
            p.block(x,.0,.825,.047,.381,.193,'metal' if j==1 else 'alloy')
            for k in (-1,1):p.block(x,.196*k,.837,.058,.051,.195,'sash')
        for x in (-.417,.417):
            p.block(x,.0,.31,.018,.381,.451,'slate')
            for z in (.596,.658,.718):p.block(1.019*x,.0,z,.012,.226,.018,'iron')
            p.block(x,.0,.839,.021,.428,.16,'iron')
        p.block(0,0,.986,.914,.538,.048,'metal',cap='slate')
        for k in (-1,1):
            p.beam((0,k*.248,1.038),(0,0,1.07),.916,.047,'alloy')
            p.block(0,k*.257,1.011,.929,.023,.048,'silvergrey')
def roof_end(g,idx,H):
    # P 三栋院楼东侧退台，排风、立管、检修口与设备遮雨板按比例搭配
    n=idx
    s=g.at(9.36,-6.76,z=15.838)
    rng=random.Random(291+idx)
    if idx==0:
        t=g.at(4.324,4.947,z=15.932)
    else:t=s.at(-5.82 if n==1 else 1.338,1.176)
    trunk(t,-4.021,3.44,.964,.277,.371,.267,True,'silvergrey')
    for x in [-3.87,-1.07,1.821,3.247]:
        t.tube(x,.963,.412,.857,.161,'metal',12)
        q=.649 if rng.random()<.6 else .425
        t.tube(x,.963,.826,1.271+q,.145,'filter',10)
        t.tube(x,.963,1.17+q,1.237+q,.213,'metal',12)
        t.tube(x,.963,1.248+q,1.407+q,.281,'coping',12,.057)
    for y in [-.183,.084]:
        duct(t,[(-5.99,y,.172),(-4.139,y,.173),(-3.929,y,.299),(2.471,y,.329),(2.583,y,.192),(4.317,y,.192),(4.397,2.137,.194)],.054,'pipe',7)
    for x in np.arange(-5.576,4.061,1.372):
        t.block(x,-.054,.0,.175,.61,.129 if x< -4.05 or x>2.49 else .269,'concrete')
    # 首层木纹踢脚以外的一层围护，低枝、树坛和泄水口按地面条件布置
    if idx==0:
        for x,w in [(-45.43,17.721),(4.431,17.341),(20.312,5.84),(25.483,3.681)]:
            y=-9.963 if x<16 else (-6.247 if x<23.342 else -1.838)
            g.block(x,y,.014,w,1.162,.214,'curb',cap='mulch')
            for t0 in np.arange(-w*.49,w*.49,.594):
                if 'Garden' in g.scene.mesh:g.instance(rng.choice(['Garden','Bush','Garden']),x+t0,y+rng.uniform(-.21,.21),.259,rng.random()*360,rng.uniform(.319,.786),rng.random())
        for xx in [-54.687,-36.041,15.539]:
            g.block(xx,-9.226,.073,.352,.297,.531,'concrete')
            g.block(xx,-9.327,.593,.308,.266,.074,'slate')
            g.panel(xx-.123,xx+.123,-9.39,.181,.556,'steel')

