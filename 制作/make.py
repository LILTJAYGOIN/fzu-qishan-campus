"""统一米制场景生成入口。"""
from geo import *
from landmarks import library,jiaxi,jinjiang,east_gate
from west import west,teaching
from campus import civil,north,humanities,eastern
from sport import track,sutuo
def main(stage='full'):
    sc=Scene()
    if stage not in ['blocks','terrain']:
        from botany import templates
        templates(sc)
    track(sc);sutuo(sc);west(sc);teaching(sc);sc.note('田径场、素拓、学院与教学区')
    civil(sc);north(sc);humanities(sc);eastern(sc);sc.note('土建、北区和东部')
    library(sc);jiaxi(sc);jinjiang(sc);east_gate(sc);sc.note('馆、桥、塔与校门')
    if stage=='blocks':
        g=sc.new('test','试景','地面');g.flat(-1500,-1500,1500,1500,-.4,'ground')
        return sc.save('迭代/blocks')
    from landscape import grounds
    grounds(sc,stage)
    if stage=='terrain':return sc.save('迭代/terrain')
    from flightcast import retime
    retime(sc.mesh,sc.info)
    return sc.save('qishan')
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else 'full')

