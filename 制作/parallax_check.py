"""根据真实画面的深度缓冲分离机位造成的移动。独立于视频特征匹配，可复核重复窗格和细路缘。
测的是摄影机引起的像面速度。另用 optic_check 对成片做前后向角点跟踪以保留物体自身运动。
"""
import sys,csv,json
import numpy as np
from skyway import MASTER,at_frame,Shots,FPS,ROOT
from render import look,perspective,sequence
def viewport(t):
    a,b,f=MASTER.look(t)
    return perspective(f,16/9)@look(a,b)
def geometry(width,height,spp):
    j=sequence(spp)[-1]
    # 当前深度来自该帧最后一个亚像素，回到未加像素偏置的齐次坐标
    row,col=np.mgrid[4:height:9,4:width:9]
    uv=np.column_stack(((col.ravel()+.5-j[1])*2/width-1,1.-(row.ravel()+.5+j[2])*2/height))
    side=(abs(uv[:,0])>.67)|(uv[:,1]<-.516)
    center=(abs(uv[:,0])<.42)&(abs(uv[:,1])<.51)
    return uv,side,center,j[0]*.46/FPS
def percent(x,q):
    if len(x)==0:return ''
    return round(float(np.percentile(x,q)),5)
class Monitor:
    def __init__(self,width,height,spp,labels):
        self.left,self.edge,self.middle,self.delay=geometry(width,height,spp)
        self.uv=np.column_stack([self.left,np.ones((len(self.left),2))])
        self.library=np.isin(labels,['L01','L02','L03','L04'])
        self.entry=labels=='L03'
        self.tower=labels=='L04'
        self.bridge=labels=='E02'
        self.pos=np.column_stack([50.+self.left[:,0]*50.,50.-self.left[:,1]*50.])
        self.left_rim=self.left[:,0]<-.67
        self.right_rim=self.left[:,0]>.67
        self.rock=labels=='J03'
        self.rows=[]
    def record(self,f,d,idx):
        z=d[4::9,4::9].ravel()
        ids=idx.reshape(d.shape)[4::9,4::9].ravel()
        t=(f+.5)/FPS+self.delay
        valid=(z<17380.)&(z>=1.12)
        # 线性深度恢复到 OpenGL 投影。选择对称的 +/- 半帧减小转向点估计偏差。
        self.uv[:,2]=(17420.+1.12-2.*1.12*17420./z)/(17420.-1.12)
        ray=self.uv@np.linalg.inv(viewport(t)).T
        def reproject(v):
            q=ray@viewport(v).T
            return q[:,:2]/q[:,3:4]
        u,v=reproject(t-.5/FPS),reproject(t+.5/FPS)
        speed=np.linalg.norm((v-u)*[240.,135.],axis=1)
        ed=speed[self.edge&valid];center=speed[self.middle&valid]
        lib=self.library[ids]
        def ctr(mask):
            if not mask.any():return ['','']
            return (50.+self.left[mask].mean(0)*[50.,-50.]).round(4).tolist()
        def extent(mask):
            if not mask.any():return ['']*4
            q=self.pos[mask]
            return np.r_[q.min(0),q.max(0)].round(4).tolist()
        fast=(valid&(speed>12.))
        self.rows.append([f,round((f+.5)/FPS,5),at_frame(f).id,percent(z[valid],1),percent(center,50),percent(center,95),
            percent(ed,90),percent(ed,99),percent(ed,100),round(float(lib.mean()*100.),5),*ctr(lib),*ctr(self.entry[ids]),
            *ctr(self.bridge[ids]),*ctr(self.rock[ids]),
            *extent(lib),*extent(self.entry[ids]),*extent(self.tower[ids]),*extent(self.bridge[ids]),
            percent(speed[self.left_rim&valid],90),percent(speed[self.right_rim&valid],90),
            round(float(fast.mean()*100.),5),round(float((fast&self.middle).mean()*100.),5)])
    def save(self,log):
        with (log/'像面复核.csv').open('w',encoding='utf-8-sig',newline='')as fd:
            w=csv.writer(fd)
            w.writerow('全局帧 时间秒 段落 近深度P01 中央P50 中央P95 边缘P90 边缘P99 边缘峰值 四馆体占比 四馆体x 四馆体y 门厅x 门厅y 双桥x 双桥y 东门x 东门y 四馆左 四馆上 四馆右 四馆下 门厅左 门厅上 门厅右 门厅下 钟塔左 钟塔上 钟塔右 钟塔下 双桥左 双桥上 双桥右 双桥下 左侧P90 右侧P90 快动百分比 中央快动占全画百分比'.split())
            w.writerows(self.rows)
def join(folder,sources,total):
    allrows=[]
    for path in sources:
        with (path/'像面复核.csv').open(encoding='utf-8-sig') as f:
            reader=csv.reader(f)
            if allrows:assert next(reader)==allrows[0]
            allrows+=list(reader)
    assert [int(r[0])for r in allrows[1:]]==list(range(total))
    with (folder/'像面复核.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(allrows)
def analyse(folder):
    fields=['中央P50','边缘P90','边缘P99','四馆体占比','四馆体x','门厅x','双桥x','左侧P90','右侧P90','快动百分比','中央快动占全画百分比']
    p=ROOT/'核验/运动预演'/folder
    with (p/'像面复核.csv').open(encoding='utf-8-sig')as f:rows=list(csv.DictReader(f))
    d=dict(说明='深度缓冲每九像素取一个点，换算为宽480像素时每帧像素位移。只测机位。占比和质心使用可见面，按百分比。快动为宽480时超过12像素/帧，左右各取外侧16.5%区域。四馆指图书馆南馆、北馆、门厅和钟塔。',样本数=len(rows),各段={})
    for s in Shots:
        a=[r for r in rows if r['段落']==s.id]
        if not a:continue
        assert len(a)==s.length
        data=d['各段'][s.id]={}
        for k in fields:
            v=np.array([float(r[k])if r[k]else np.nan for r in a])
            if not np.isfinite(v).any():continue
            n=np.nanargmax(v)
            data[k]={'最小·中位·P95·最大':np.nanpercentile(v,[0,50,95,100]).round(5).tolist(),'峰值时刻':float(a[n]['时间秒'])}
    (p/'像面复核.json').write_text(json.dumps(d,ensure_ascii=False,indent=1),'utf8')
    print(len(rows),max((float(r['边缘P90']),r['时间秒']) for r in rows if r['边缘P90']))
if __name__=='__main__':analyse(sys.argv[1])
