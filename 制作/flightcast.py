"""把已验过的步相和出场位置对准单一摄影主线。沿途行人按经过地点安排到场。
不改变时间倍率。路程与动作均连续。保留旧镜表作对话、举手和交会的参照。
"""
from collections import defaultdict
from math import degrees,hypot
from skyway import CUTS,ARCHIVE,TOTAL,FPS
from motion import Paths
def delay(k):
    def mark(q,t=0):return CUTS[q].t0+t-ARCHIVE[q].t0
    if k.startswith('卧龙桥'):return mark('8a')
    if k.startswith('院内步行·'):
        a=k.split('·')[1]
        if a=='日晷':return mark('8a')
        # 从日晷到正门之间现在有约十秒进场，门厅和外廊的通行顺着镜头先后展开。
        if a in ('外廊','进馆','出馆','过厅'):
            return CUTS['8f'].t0+{'外廊':4.6,'进馆':8.8,'出馆':10.25,'过厅':8.2}[a]-162.56
        if '紫金'in a:return mark('5b')
        if '经管'in a:return CUTS['6c'].t0+1.3-121.
        if '晋江'in a:return mark('6f',5.1)
        if a=='泉港过厅':return CUTS['5a'].t0+4.14-29.1
        if a=='西二进楼' or a=='西一转角':return CUTS['3a'].t0+6.-29.1
        if a.startswith(('教廊','中楼')):return mark('3a')
        if '化学'in a:return mark('2e',3.24)
        if '嘉锡'in a:return mark('2g',1.86)
        if a in ('讲堂','归宿','出门','过廊'):return mark('2c')
        raise KeyError(a)
    if k.startswith('嘉锡步行'):return mark('7d')
    if k.startswith('田径道'):return mark('9c')
    if k.startswith('弧道'):return 0.
    for name,qn in [('文源','1a'),('qJ','6e'),('north2','5b'),('north','4d'),('core3','6a'),('armW','2g'),('wfront','2a'),('inner','3a'),('tail','9b'),('nmx','5c')]:
        if k.startswith(name):return mark(qn)
    raise KeyError(k)
def retime(mesh,meta):
    if 'continuousCast'in meta:raise ValueError('场景已按连续轨迹重排')
    plan=Paths(meta['motion'])
    grouped=defaultdict(list)
    for m in mesh.values():
        for i,a in m.anim:grouped[a[0]].append(a)
    trace={}
    for k,rows in grouped.items():
        dt=delay(k)
        trace[k]=round(dt,5)
        for a in rows:a[2]-=dt*a[1]
        if k=='qJ骑行':
            # 校道边的候车点后退，给弧道人行横穿线留净距。
            for a in rows:a[5]-=2.17
        if k.startswith('弧道'):
            # 长片末段不把全路骑行者同时停在一个路口。分散到达位置。
            ride='骑行'in k
            items=sorted(rows,key=lambda a:a[2])
            n=len(rows)
            for i,a in enumerate(items):
                a[5]-=(n-1-i)*(5.43 if ride else 3.928)
                if ride:
                    a[1]=2.96-.762*i/(n-1)+.015*(i%2)
                else:
                    a[1]=1.061+.013*(i%3)-.004*(i%2)
    # 东门口在绝对时刻 259 至 264 秒经过。原先所有最前方骑手已到同一终点并排停下。
    # 不改变路面轨迹和出发点。按米制站距分开 13 位骑手，在主镜经过时只留一位驶入前坪。
    road=sorted(grouped['弧道骑行1'],key=lambda a:a[2])
    assert len(road)==13
    # 只互换同向行程。每人沿自己的车和骨架播放，避免把同一种黄衣车连续排在前面。
    for x,y in [(11,6),(10,4),(8,1)]:
        prev=road[x][:]
        road[x][:]=road[y][:]
        road[y][:]=prev
    road.sort(key=lambda a:a[2])
    approach=(625.6,663.1,679.7,701.6,750.1,766.7,807.1,844.7,868.9,892.1,924.5,951.4,984.7)
    finish=(666.2,691.6,705.8,731.,771.5,794.7,835.2,857.3,887.8,909.6,935.1,966.2,991.27)
    for a,p,r in zip(road,approach,finish):
        a[1]=(p-a[2])/261.
        a[5]=r
    walk=sorted(grouped['弧道人行1'],key=lambda a:a[2])
    for a,t in zip(walk[-2:],(975.1,981.6)):
        a[1]=(t-a[2])/261.
    # 相同步行线有慢行者时，避免在终点前追上。
    meta['eastCrossing']={'t':261.,'ride':list(approach),'last':list(finish),'walk':[975.1,981.6]}
    # 日晷两人的手势要在画底之前完成。把原有指认动作取到同一参考时刻，
    # 再共用周期。各自循环会让手机与指向它的手在第二次看到两人时失步。
    paired={}
    meet_old=(ARCHIVE['8a'].start+138.5)/FPS
    meet_new=(CUTS['8a'].start+106.5)/FPS
    together=5.72
    for k,m in mesh.items():
        for i,a in m.anim:
            x,y,z,b=plan.pose(a,0.)
            m.inst[i]=(x,y,z,degrees(b),*m.inst[i][4:])
        if k in ('Student0','Student7','StudentRain1','Student1'):
            from baseplan import JAX
            for i,a in enumerate(m.inst):
                x,y=JAX.local(a[0],a[1])
                if k in ('Student0','Student7'):
                    assert len(m.inst)==1
                    previous=m.meta['stride']
                    m.inst[i]=(*a[:7],(float(a[7])+meet_old/previous-meet_new/together)%1.)
                    m.meta=dict(m.meta,stride=together)
                    paired[k]=dict(previous=previous,now=together,from_sec=meet_old,to_sec=meet_new)
                elif hypot(x-4.681,y+13.937)<.38:
                    m.inst[i]=(*a[:7],(a[7]-delay('卧龙桥北')/m.meta['stride'])%1.)
    assert set(paired)=={'Student0','Student7'}
    meta['continuousCast']={'flight_frames':TOTAL,'fps':FPS,'delay_s':trace,'talk':paired}
def reference(source,dest):
    """保留 AV9 的几何、纹理和贴图，独立试演新的摄影与出场。"""
    from types import SimpleNamespace
    import json,io,zipfile,numpy as np,shutil
    dest.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(source/'qishan.zip')as z,zipfile.ZipFile(dest/'qishan.zip','x',zipfile.ZIP_DEFLATED,compresslevel=2)as out:
        doc=json.loads(z.read('scene.json'))
        mesh={}
        for item in doc['objects']:
            k=item['key']
            if item['anim']or k in ('Student0','Student7','StudentRain1','Student1'):
                v=np.load(io.BytesIO(z.read(k+'_i.npy')))
                mesh[k]=SimpleNamespace(inst=v.tolist(),anim=item['anim'],meta=item['props'])
        retime(mesh,doc['info'])
        for item in doc['objects']:
            if item['key'] in mesh:item['props']=mesh[item['key']].meta
        for n in z.namelist():
            if n=='scene.json':data=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
            elif n.endswith('_i.npy')and n[:-6]in mesh:
                b=io.BytesIO()
                np.save(b,np.asarray(mesh[n[:-6]].inst,dtype='f'))
                data=b.getvalue()
            else:data=z.read(n)
            out.writestr(n,data)
    print('节拍已调整',len(mesh),TOTAL)
if __name__=='__main__':
    import sys
    from geo import OUTPUT,CACHE
    reference(OUTPUT,CACHE/sys.argv[1])
