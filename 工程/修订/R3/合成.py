"""F2 最后一道合成入口。旧工程、原片和各补摄批次单独保留。"""
from 窗序 import old,render3,stage,check,source,BASE,c,QA,ROOT,MODEL,REPORT,read,save,sha,sys,Path,w,np,cv2
from PIL import Image,ImageDraw,ImageFont
from 院落合片 import 合片
import 取用
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'R4'))
import 园路摄影 as fourth
import 通行检查 as choice
import 东窗
import 幕墙
mx=幕墙.batch('MXA')
NEAR='益清湖至机院_F2'
A,B=2676,3996
previous=old.restore
base_install=stage.install
def source_version(i,kind='原幅'):
    return mx.NAME if kind=='原幅' and mx.use(i,kind) else choice.version(i,kind)
def raw_restore(rgb,i,kind='原幅',verify=True):
    if kind=='原幅' and mx.use(i,kind):return mx.restore(rgb,i,kind,verify)
    if choice.take(i,kind):return fourth.film.restore(rgb,i,kind,verify)
    if 取用.use(i,kind):return render3.restore(rgb,i,kind,verify)
    return previous(rgb,i,kind,verify)
def restore(rgb,i,kind='原幅',verify=True):
    out=raw_restore(rgb,i,kind,verify)
    return 东窗.trim(out,i) if kind=='原幅' else out
def install(quick=False):
    mxinfo=幕墙.proof(mx)
    new=check(quick)
    fourth_id=fourth.checked(quick)
    latest=choice.table() if quick else choice.confirm()
    use_table=取用.spec() if quick else 取用.checked()
    old.restore=restore
    key=base_install(quick)
    c.STILLS=c.STILLS+['2800','3184','2874','3734']
    ready=合片.prepare
    def prepare(label,ed=None,mode='trial'):
        layers=ready(label,ed,mode)
        layers['R3']=dict(签名=new,覆盖=key,新版模型=sha(MODEL),摄影记录=c.rel(render3.CAMERA),
            程序=sha(Path(__file__)),取用=use_table,取用程序=sha(Path(取用.__file__)),
            定位='按取用表从同格 R3S、W09R2 与原片中选择一帧。侧幅同理。')
        layers['R4']=dict(机院近景=mxinfo,签名=fourth_id,新版模型=sha(fourth.MODEL),摄影记录=c.rel(fourth.film.CAMERA),
            取用=latest,取用程序=sha(Path(choice.__file__)),玻璃=东窗.info(),程序=sha(Path(__file__)),
            定位='机院近景原幅直接取 MXA。其余先取 R4，否则按上版表取 R3S、W09R2 或原片。原幅玻璃反射调整放在取底片以后。')
        return layers
    合片.prepare=prepare
    return key
def apply():
    stage.install=install
def run(mode,*args):
    apply()
    if mode=='定帧':
        import 园路定帧
        园路定帧.proof(sys.modules[__name__])
        return
    if mode=='连拍':
        assert all(not render3.use(i)for i in range(810,1134))
        stage.QA=fourth.QA
        mux=c.mux
        def credit(folder,pic,dst,start,end,title,rate,note):
            return mux(folder,pic,dst,start,end,title,rate,note.replace('嘉锡楼后翼修订 W09R2','益清湖、63 号楼、紫金楼及机院幕墙 R4 / MXA'))
        c.mux=credit
        stage.clip(NEAR,A,B,True)
        return
    if mode=='实墙':
        import 小院回读
        小院回读.capture(False);return
    if mode=='净片核对':
        import 净片点检
        check();old.restore=restore
        净片点检.inspect(*args);return
    if mode not in ('clean','assemble','sound','check','中轴','短片'):raise ValueError(mode)
    stage.run(mode,*args)
if __name__=='__main__':run(*sys.argv[1:])
