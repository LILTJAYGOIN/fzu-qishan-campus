"""建筑之外的区域装配。"""
from streets import *
from edges import admin,gates
from terrain import mountains,coast
class Site:
    def __init__(self,sc):
        self.site=SITE
        self.built=union(sc.blocks)
        self.track=sh.from_wkt(sc.info['track_area'])
        self.lakes=union(list(waters().values())).buffer(0)
        self.paving=[];self.custom=[];self.park=[];self.pad=[]
        self.trees=[];self.greens=[];self.rings=[];self.moves={}
        self.pockets=[];self.foreground=[]
def grounds(sc,stage='full'):
    gates(sc);admin(sc)
    st=Site(sc)
    pave(sc,st)
    coast(sc,st)
    mountains(sc,st)
    from edges import districts
    districts(sc,st)
    from gardens import gardenwalk
    gardenwalk(sc,st)
    import life
    life.templates(sc)
    life.lots(sc,st)
    life.animate(sc,st)
    if stage!='terrain':
        from botany import scatter
        scatter(sc,st)
        from anchors import keep,increment
        keep(sc,st)
        from grounds_registry import apply
        apply(sc,st,increment())
        from weststacks import landing
        landing(sc,st)
        import northstacks
        northstacks.landing(sc,st)
        import fuwansquare
        fuwansquare.plant(sc,st)
        from verge import cover
        cover(sc,st)
        from shoretrees import stand
        stand(sc)
        import arcfront
        arcfront.finish(sc,st)
        from stepclear import adjust
        adjust(sc,st)
        import midcourt
        midcourt.court_tree(sc,st)
        from shade_garden import plant
        plant(sc,st)
        from avenue import row
        row(sc,st)
        from publicrealm import pits
        pits(sc,st)
        from wetland import damp
        damp(sc,st,st.plants)
        sc.note('图书馆两侧草岸',sc.info['libraryVerge'])
    from placement import settle
    settle(sc)
    if stage!='terrain':
        from talk import separate
        separate(sc)
        from circulation import adapt
        adapt(sc)
        from limnology import fields
        fields(sc,st)
    sc.note('环境用地')
    return st

