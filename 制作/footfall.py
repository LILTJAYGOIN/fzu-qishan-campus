"""近地小尺度遮蔽。根据步相的最低鞋底顶点与车轮轮底逐帧更新。"""
import numpy as np
from math import cos,sin,floor
class Footprints:
    def __init__(self,ctx,enabled,actors,meta):
        self.N=2048 if enabled else 4
        # 第二通道存覆盖率加权高度。半精度让高台边的淡接触影不随 8 位高度量化断续。
        self.hd=ctx.texture((self.N,self.N),2,dtype='f2')
        self.hd.repeat_x=self.hd.repeat_y=False
        self.indoor=[]
        hall=meta.get('N02',{})
        if hall.get('lobby_qg'):
            for x,y,z,w,c,s,h,d in hall['hall_lighting']:
                self.indoor.append((x,y,c,s))
        self.poses={}
        self.types={}
        self.actors=[]
        self.ts=-1000
        if not enabled:return
        from render import SHAPE
        path=SHAPE/'步态.npz'
        with np.load(path)as data:
            for batch in actors:
                code=meta[batch.key].get('pose')
                if not code or code not in data:continue
                src=data[code][:,:,:3]
                cycle=batch.style==11
                centers=[]
                walk=code+'s' in data
                if walk:src=np.concatenate((src,data[code+'s'][None,:,:3]))
                # 足跟、足弓和前掌分别追踪同一批鞋底顶点。摆动状态不能改用新的一组最低点，
                # 否则脚离地的瞬间暗斑会换位。先按全周期最低高度找出鞋底候选。
                base=np.asarray(src,dtype=np.float32)
                if not cycle:
                    ground=base[:,:,2].min(0)
                    groups=[]
                    for side in (1.,-1.):
                        sole=(side*np.mean(base[:,:,1],axis=0)>.002)&(ground<.036)
                        ids=np.flatnonzero(sole)
                        if len(ids)<6:continue
                        # 脚掌以最低高度差最小的时刻作为平放参考。横截面的主轴反映外八角度。
                        shoes=base[:,ids]
                        flat=shoes[np.argmin(np.percentile(shoes[:,:,2],85,axis=1))]
                        xy=flat[:,:2]
                        _,_,axis=np.linalg.svd(xy-xy.mean(0),full_matrices=False)
                        depth=xy@axis[0]
                        a,b=np.min(depth),np.max(depth)
                        v=(depth-a)/max(.04,b-a)
                        for lo,hi in ((0.,.357),(.258,.712),(.613,1.)):
                            keep=ids[(v>=lo)&(v<=hi)]
                            if len(keep)>0:groups.append(keep)
                for frame in base:
                    probe=[]
                    if cycle:
                        low=frame[frame[:,2]<.26]
                        for side in [1,-1]:
                            b=low[side*low[:,0]>0.]
                            if not len(b):probe.append((0,0,1));continue
                            h=b[:,2].min()
                            xy=b[b[:,2]<h+.043,:2]
                            x,y=(xy.min(axis=0)+xy.max(axis=0))*.5
                            probe.append((x,y,h))
                    else:
                        for keep in groups:
                            q=frame[keep]
                            x,y=(q[:,:2].min(0)+q[:,:2].max(0))*.5
                            probe.append((x,y,q[:,2].min()))
                        if not groups:probe=[(0,0,1)]
                    centers.append(probe)
                self.actors.append((batch,np.asarray(centers),cycle,walk))
    def update(self,t,pos):
        if self.ts==t and pos==self.pos:return
        self.ts=t;self.pos=pos
        N=self.N
        width=1./pos[2]
        scale=N/width
        m=np.zeros((N,N,2),np.float16)
        def printfoot(ux,uy,z,c,s,w,h,p):
            a=(ux-pos[0])*scale+N*.5-.5
            b=(uy-pos[1])*scale+N*.5-.5
            w=(w*w+(.514/scale)**2)**.5
            h=(h*h+(.532/scale)**2)**.5
            R=int(1.+scale*1.966*max(w,h))
            l=max(0,int(a)-R);r=min(N,int(a)+R+1)
            low=max(0,int(b)-R);high=min(N,int(b)+R+1)
            if l>=r or low>=high:return
            U=(np.arange(l,r)-a)[None,:]/scale
            V=(np.arange(low,high)-b)[:,None]/scale
            d=((U*c+V*s)/w)**2+((V*c-U*s)/h)**2
            cover=np.exp(-d)*p
            region=m[low:high,l:r,:]
            idx=cover>region[:,:,0]
            region[idx,0]=cover[idx]
            region[idx,1]=cover[idx]*max(0.,min(.999,(z+.5)/16.5))
        for batch,steps,cycle,walk in self.actors:
            batch.advance(t)
            pts=batch.inst
            inside=(np.abs(pts[:,0]-pos[0])<width*.5+3.)&(np.abs(pts[:,1]-pos[1])<width*.5+3.)
            for x,y,z,a,sx,sy,sz,phase in pts[inside].astype(float):
                c=cos(a);s=sin(a)
                if batch.style==16:phase+=t/batch.acting[1]
                count=len(steps)-int(walk)
                tt=(phase%1.)*count
                k=floor(tt);r=tt-k
                feet=steps[k]*(1.-r)+steps[(k+1)%count]*r
                if walk:
                    wait=floor(phase/64)/63.
                    feet=feet*(1.-wait)+steps[-1]*wait
                printfoot(x,y,z,c,s,.733 if cycle else .492,.251 if cycle else .382,.456 if cycle else .206)
                if not cycle:
                    # 稀薄的半影随躯干水平偏移，鞋下遮蔽单独取最大值。
                    printfoot(x+.101*c,y+.101*s,z,c,s,.614,.414,.136)
                lamps=[]
                if not cycle and .166<z<.187:
                    for X0,Y0,ex,ey in self.indoor:
                        bx=-ey*(x-X0)+ex*(y-Y0)+4.974
                        by=-ex*(x-X0)-ey*(y-Y0)-.368
                        if abs(bx)>5.12 or abs(by)>7.08:continue
                        # 六盏筒灯的扩散影。低处鞋底、高处衣身投在不同的水平距离。
                        for lx in (-2.66,2.375):
                            for ly in (-4.293,.033,4.347):
                                dx=bx-lx;dy=by-ly;D=(dx*dx+dy*dy)**.5
                                if D>5.41:continue
                                a=-ey*dx-ex*dy;b=ex*dx-ey*dy
                                ux,uy=(a/D,b/D) if D>.015 else (c,s)
                                power=.274/(1.+(D/2.41)**2.84)
                                printfoot(x+a*.297,y+b*.297,z,ux,uy,.468+.241*D,.268+.051*D,power)
                                lamps.append((a,b,power))
                for xx,yy,h in feet:
                    X=x+c*xx*sx-s*yy*sy;Y=y+s*xx*sx+c*yy*sy
                    if cycle:
                        printfoot(X,Y,z,c,s,.177,.091,.741*(1.-min(1.,max(.0,h-.009)*5.4)))
                    elif h<.205:
                        lift=max(0.,h*sz-.004)
                        # 高度约 2 cm 时已开始变软，悬空脚垂直下方不生成同等黑度的实接触。
                        cover=.985/(1.+(lift/.043)**1.71)
                        padW=min(.126,.091*sx+.375*lift)
                        padH=min(.122,.061*sy+.415*lift)
                        if lamps:
                            padW*=1.102;padH*=1.168
                            for a,b,power in lamps:
                                k=(.099+lift)/(2.55-lift)
                                printfoot(X+k*a,Y+k*b,z,c,s,padW*1.57,padH*1.74,power*2.16/(1.+lift*6.))
                        printfoot(X,Y,z,c,s,padW,padH,cover)
                        printfoot(X,Y,z,c,s,padW*1.722,padH*1.829,.407/(1.+(lift/.08)**1.51))
        self.hd.write(m.tobytes(),alignment=1)
        self.hd.build_mipmaps(max_level=4)

