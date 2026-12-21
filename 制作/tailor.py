"""近机位同学。将骨骼步态重定向到服装网格。
分别贴合踝、膝、髋与袖口的中心。弧长相位与实际步幅相联。米制，+X 向前。
"""
from cadence import normalise,rotation,shortest,rig,N
from classmates import *
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),.0,1.)
    return t*t*(3.-2.*t)
def turn(a,v,Q):
    return (v-a)@Q.T+a
def apply(P,N,f,Q,a,b):
    # 输出平展块，避免不相关的顶点随关节移动
    m=f>0.
    t=f[m,None]
    m0=P[m];n0=N[m]
    P[m]=m0+t*((m0-a)@Q.T+b-m0)
    N[m]=n0+t*(n0@Q.T-n0)
def sleeves(p,f,index):
    from scipy.sparse import coo_matrix,diags
    from scipy.sparse.csgraph import connected_components
    key,rev=np.unique(np.rint(p*1.e5).astype(int),axis=0,return_inverse=True)
    rev=rev.ravel();v=key*1.e-5
    tri=rev[f]
    x,y,z=v.T
    th=[1.18,.86,1.176,.997,1.185,.965,.88][index]
    def graph(q):
        i=q.ravel();j=np.roll(q,1,1).ravel()
        w=1./np.maximum(.009,np.linalg.norm(v[i]-v[j],axis=1))
        A=coo_matrix((w,(i,j)),shape=(len(v),len(v))).tocsr()
        return A+A.T
    A=graph(tri)
    _,cc=connected_components(graph(tri[z[tri].max(1)<th]),directed=False)
    ids=cc[z<.436]
    leg=(cc==np.bincount(ids).argmax())
    hand=(np.bincount(cc)[cc]>80)&(z<th)&~leg&(abs(y)>.091)
    w=smooth(.147,.235,abs(y))*smooth(.608,.737,z)
    lock=np.where(z<th,.967,np.where(z<th+.173,.061,.448))
    fix=np.where(hand,1.,np.where(leg,.0,w))
    k=diags(1./np.maximum(.001,np.array(A.sum(1)).ravel()))@A
    for _ in range(43):w=(1.-lock)*(k@w)+lock*fix
    return w[rev]
class Costume:
    def __init__(self,index):
        self.i=i=index
        p,n,self.tri,uv,img=model(FILES[i])
        self.female=i in (1,3,6)
        self.H=p[:,2].max()
        self.scale=self.H/1.779
        self.d=1.28*self.scale
        self.center=np.median(p[(p[:,2]>.85*self.scale)&(p[:,2]<1.04*self.scale)&(abs(p[:,1])<.158)],0)
        # 网格正面的衣褶、背包会偏移顶点中位数。用裤腿上缘横截面估计髋中心。
        section=p[(abs(p[:,2]-.71*self.scale)<.052*self.scale)&(abs(p[:,1])<.13),0]
        if i!=1:self.center[0]=.5*sum(np.percentile(section,[4.,96.]))-.016*self.scale
        self.center[1]=.0
        self.center[2]=.918*self.scale
        self.hip=self.center.copy()
        self.P=p-self.hip*np.array([1,1,0])
        self.N=n.copy()
        self.legs=[]
        self.upper=[]
        self.hip[0]=.0
        p=self.P
        x,y,z=p.T
        arm=sleeves(p,self.tri,self.i)
        for sign in (-1.,1.):
            an='R' if sign<0 else 'L'
            axis=sign*y
            def mid(h,l=.0,r=.17):
                band=(abs(z-h*self.scale)<.029)&(axis>l)&(axis<r)
                if band.sum()<5:band=(abs(z-h*self.scale)<.078)&(axis>l)&(axis<r)
                assert band.any(),(i,h,l,r)
                return np.array([np.median(p[band,0]),sign*.5*(np.percentile(axis[band],3)+np.percentile(axis[band],97)),h*self.scale])
            A=mid(.108)
            A[2]=.081*self.scale
            if i==6:A[0]=np.percentile(p[(z<.115)&(axis>.021),0],2)+.079
            K=mid(.491)
            C=mid(.708)
            C[2]=.885*self.scale
            C[1]=sign*.089*self.scale
            C[0]=.0
            # 鞋跟间隙只有 4 mm，各自整片随对应踝关节，不能在中轴插值。
            hold=smooth(.547,.691,z/self.scale)
            side=(axis>0.)*(1.-hold)+hold*smooth(-.009,.009,axis)
            boot=side*(1.-smooth(.074,.194,z/self.scale))
            calf=side*(1.-smooth(.389,.621,z/self.scale))-boot
            central=smooth(.564,.813,z/self.scale)
            start=.664 if i in (4,5,6) else .714
            lateral=smooth(-.049,.069,axis)
            waist=side+central*(lateral-side)
            hip=waist*(1.-smooth(start,.926,z/self.scale))-boot-calf
            arm2=arm*smooth(-.018,.139,axis)
            hip=np.maximum(0.,hip)*(1.-arm2)
            self.legs.append((sign,an,C,K,A,[hip,calf,boot]))
            arm2*=1.-smooth(1.338,1.561,z/self.scale)
            if i in (0,4,6):
                # 近腰的衣料只作小幅转折。部分袖口和衣身共点
                arm2*=({0:1.,4:1.,6:.875}[i])
            if i==5:arm2*=.522 if sign>0 else .0
            s=mid(1.403,.135,.278)
            midelbow=mid(1.156,.163,.318)
            elbowmask=(1.-smooth(1.061,1.224,z/self.scale))*arm2
            self.upper.append((sign,an,s,midelbow,arm2,elbowmask))
        self.rest,self.weld=np.unique(np.round(self.P,6),axis=0,return_inverse=True)
        self.weld=self.weld.ravel()
        nodes=self.weld[self.tri].astype(int)
        pairs=np.stack((nodes.ravel(),np.roll(nodes,1,1).ravel()),1)
        edges=np.unique(np.sort(pairs,axis=1),axis=0)
        active=(self.rest[edges,2].min(1)>.399)&(self.rest[edges,2].max(1)<1.39)
        self.a,self.b=edges[active].T
        self.limit=np.minimum(1.41*np.linalg.norm(self.rest[self.a]-self.rest[self.b],axis=1)+.009,
                             np.linalg.norm(self.rest[self.a]-self.rest[self.b],axis=1)+.026)
        self.body=1.-np.clip(sum(sum(w)for *_,w in self.legs),0.,1.)
        self.face=smooth(1.393,1.567,z/self.scale)
        self.bodyTwist=smooth(.826,1.286,z/self.scale)
    def stride(self,u,pack=False,roll=False,plaza=False,greeting=None):
        # 5 号学生左手有书、右手扶带。将原有书包的受力纳入同一套负重步行。
        if self.i==5:pack=True
        guide=rig('casual-walker')
        key=guide.sample('walk',u)
        delta=guide.pos(key,'hips')-guide.pos(guide.rest,'hips')
        center=self.hip
        f=self.scale
        q=u*tau
        yaw=(.137*cos(q-.154)+.016*sin(2.*q+.443)) if pack else .097*cos(q-.176)+.021*sin(q*2.+.59) if self.i==6 else .041*sin(q-.559)
        # 负重步行。胸廓与落脚侧髋部反向旋转，换重时有小幅的俯仰与侧倾。
        lean=.084+.019*cos(2.*q-.793)-.006*cos(q+.338) if pack else .039
        bank=.049*sin(q+.429)+.014*sin(2.*q-.732) if pack else .035*sin(q+.658) if self.i==6 else .0
        shift=np.array([.0,delta[1]*f,delta[2]*f])
        if plaza:
            # 中段承重腿接近伸直，髋部随脚下移交稍稍升高。摆手侧肩部朝前。
            shift[2]+=f*(.002+.0124*(.5-.5*cos(2.*q-.584)))
            shift[1]+=.0081*f*sin(q+.211)
            yaw+=.042*cos(q-.399)
            lean+=.037+.023*cos(q*2.-1.12)
            bank+=.019*sin(q+.513)
        # 头部对肩的惯性补偿，上身轻微前倾
        P=self.P.copy()+shift
        V=self.N.copy()
        apply(P,V,self.bodyTwist,rotation([1.,.0,.0],bank)@rotation([0.,1.,.0],lean)@rotation([0,0,1],yaw),center+shift,center+shift)
        apply(P,V,self.face,rotation([1.,0.,0.],-.67*bank)@rotation([0,0,1],-.76*yaw+(.026 if pack else .084)*cos(q+.321*self.i))@rotation([0,1.,.0],.059-lean),center+shift+[0.,0.,.589*f],center+shift+[0.,0.,.589*f])
        # 上肢按肩与肘的次序摆动，保持肩带与手提物连接
        for side,an,root,elbow,m,n in self.upper:
            w=(cos(q-.196)+.064*sin(2.*q-.171) if pack else cos(q-.232))*side
            W=rotation([0,1.,0],(.377 if pack else .251 if self.i in (2,3) else (.343 if side<0. else .246) if self.i==6 else .211)*w+(.144+.017*side if pack else -.019))
            if self.i==5:W=rotation([0,1.,0],.259*w+.058)
            if self.i==6:W=rotation([1.,0.,.0],.106 if side>0 else -.018)@W
            if greeting is not None and side>0:
                from greeting import response
                response(P,V,self,greeting,shift,root,elbow,m,n,w)
                continue
            wrist=elbow+shift
            apply(P,V,n,rotation([0,1.,0.],-.282+.09*w-.044*sin(q-.282)*side if pack else -.124*(.76-.41*w)),wrist,wrist)
            axis=root+shift
            if pack:
                W=rotation([0.,0.,1.],-.11*w*side)@rotation([1.,0.,0.],.033*side)@W
            apply(P,V,m,W,axis,axis)
        p=P*self.body[:,None]
        normals=V*self.body[:,None]
        for sign,an,C,K,A,groups in self.legs:
            get=lambda i:guide.pos(key,i+'_'+an)
            upper=shortest(K-C,get('calf')-get('thigh'))
            lower=shortest(A-K,get('foot')-get('calf'))
            # 鞋底沿源动画中足跟到足尖的转角弯折
            v=get('toe')-get('foot')
            av=-atan2(v[2],v[0])-.418
            Q=rotation([0.,1.,0.],min(.879,max(-.311,av)))
            c=C+shift+[(get('thigh')[0]+.009)*f,.0,.0]
            b=c+upper@(K-C)
            a=b+lower@(A-K)
            sole=groups[2]>.62
            xmin=np.min(((self.P[sole]-A)@Q.T)[:,2])
            dh=max(.0,min(get('toe')[2]-.025,get('foot')[2]-.082)*f)
            # 负重者落脚后由滚动的前掌送出。离地前脚尖应锁在铺面，
            # 避免把源步态的小腿回收整段投在地面，像鞋底往前蹭。
            follow=.0
            if pack or roll:
                lane=(u*32.+(16. if sign<.0 else .0))%32.
                relief=([17.,18.,19.,20.,21.,22.,23.,24.,25.,26.,27.],
                        [0.,.0,.003,.019,.036,.027,.016,.009,.003,.0,.0],
                        [0.,.001,.002,-.031,-.052,-.049,-.031,-.016,-.007,-.002,.0])
                dh+=f*np.interp(lane,relief[0],relief[1])
                follow=f*np.interp(lane,relief[0],relief[2])
            target=(.001 if pack or roll else .003)+dh-xmin
            # 双脚接触相位高度由实际鞋底确定；摆动相位保留抬脚幅度
            corr=target-a[2]
            a[2]+=corr
            b[2]+=corr*.38
            a[0]=a[0]*.38+.62*get('foot')[0]*f+follow
            b[0]+=follow*.35
            if plaza:
                # 由实际校准脚踝和髋关节定义屈曲轴。保留足尖滚动轨迹，只在承重段回收过深的膝弯。
                phase=(u*32.+(16. if sign<.0 else .0))%32.
                ab=a-c
                knee=c+ab*(np.dot(b-c,ab)/max(1.e-7,np.dot(ab,ab)))
                w0=smooth(1.5,5.38,phase)*(1.-smooth(12.26,17.7,phase))
                w1=smooth(19.1,22.63,phase)*(1.-smooth(27.72,32.,phase))
                flex=.407*w0+.064*w1
                b=b+(knee-b)*flex
                upper=shortest(K-C,b-c)
                lower=shortest(A-K,a-b)
            for w,R,B,U in zip(groups,(upper,lower,Q),(C,K,A),(c,b,a)):
                m=w>1.e-7
                if not m.any():continue
                p[m]+=((self.P[m]-B)@R.T+U)*w[m,None]
                normals[m]+=(self.N[m]@R.T)*w[m,None]
        if pack:
            # 衣摆跟随大腿前伸和包体换向，后片滞后，肩与袖口单独处理。
            x,y,z=self.P.T
            field=smooth(.728,.817,z)*(1.-smooth(.828,1.047,z))*(1.-smooth(.148,.181,abs(y)))
            face=smooth(.09,.141,x)
            side=smooth(-.074,.075,y)*2.-1.
            edge=field*(face+(1.-smooth(-.133,-.073,x))*.712)
            flap=.011*cos(2.*q+.451)+.012*side*sin(q-.348)
            p[:,0]+=edge*flap
            p[:,1]+=edge*.012*sin(q-1.049)
            p[:,2]+=edge*(.008*cos(2.*q-.881)-.012*side*cos(q+.448))
            if self.i==5:
                lower=smooth(.108,.204,-x)*smooth(.871,.994,z)*(1.-smooth(1.154,1.403,z))
                p[:,0]+=lower*(-.009+.012*sin(2.*q-1.071))
                p[:,1]+=lower*.019*sin(q-.748)
                p[:,2]+=lower*(.018*cos(2.*q-.317)+.003*sin(q+.57))
        return self.drape(p,normals)
    def drape(self,p,normals):
        # 对衣料共边做局部长度约束，缝合贴图切口两边的同位点。
        a,b=self.a,self.b
        q=np.empty_like(self.rest)
        q[self.weld]=p
        for k in range(8):
            d=q[a]-q[b]
            L=np.linalg.norm(d,axis=1)
            mask=L>self.limit
            if not np.any(mask):break
            correction=d[mask]*((L[mask]-self.limit[mask])/L[mask])[:,None]
            count=np.zeros(len(q),dtype=float)
            v=np.zeros_like(q)
            for idx,s in [(a[mask],-1.),(b[mask],1.)]:
                np.add.at(v,idx,correction*s)
                np.add.at(count,idx,1.)
            q+=.46*v/np.maximum(count[:,None],1.)
        p=q[self.weld]
        # 重算变形后的面切线，保留原三角网已有的平滑法线与接缝
        m=self.tri
        dp=np.cross(p[m[:,1]]-p[m[:,0]],p[m[:,2]]-p[m[:,0]])
        n2=np.zeros_like(normals)
        for j in range(3):np.add.at(n2,m[:,j],dp)
        n2=normalise(n2)
        n2*=(2.*((n2*normals).sum(-1)>0)-1.)[:,None]
        V=normalise(.675*normals+.325*n2)
        return np.column_stack([p,V]).astype('f4')
    def stand(self,variant):
        p=self.P.copy();n=self.N.copy();x,y,z=p.T
        a=variant+1
        ctr=self.hip
        apply(p,n,smooth(.493,1.414,z),rotation([1.,.0,.0],.049*cos(3.64*a))@rotation([0,0,1],sin(a*1.791)*.176),ctr,ctr)
        apply(p,n,self.face,rotation([.0,1.,0.],.13*cos(.611*a))@rotation([0,0,1],.326*sin(3.696*a)),ctr+[0.,0.,.568*self.scale],ctr+[0.,0.,.568*self.scale])
        if self.i not in (1,5):
            for side,an,root,elbow,m,v in self.upper:
                apply(p,n,v,rotation([0,1.,0.],-.112-.136*sin(side+variant*.94)),elbow,elbow)
                apply(p,n,m,rotation([0,1.,0.],.083*cos(2.113*a+side)),root,root)
        return np.column_stack([p,n])
def clothe(sc,zone,key,index,store):
    h=Costume(index)
    def gear(g,frames,faces,rgb):
        from automotive import finish,finalize
        tri=faces[len(h.tri):]
        added=finish(g,'fabricRGB',frames[0,tri,:3],frames[0,tri,3:],rgb[:,:3]*255.)
        finalize(g,[g.mesh.attributes,added])
        g.mesh.outfit=np.concatenate([g.mesh.outfit,rgb])
    if key=='StudentRain1':
        from parasol import play
        mov='rain1'
        frames,faces,rgb=play(h)
        period=6.52
        g=marker(sc,key,index,'日晷南侧 · 手提收伞',zone,frames[0,:len(h.P)],bulk='person',style=16,pose=mov,stride=period,nocast=True)
        gear(g,frames,faces,rgb)
        store[mov]=frames.astype('<f2')
        store[mov+'i']=faces.astype('<u4')
        store[mov+'d']=np.asarray([period],np.float32)
    elif key.startswith('StudentStand'):
        from talk import wait
        mov='standing'+key[-1]
        i=0 if index==0 else 7
        period=5.821 if i==0 else 6.129
        frames=np.array([wait(h,i,j/N)for j in range(N)],'<f4')
        marker(sc,key,index,'停步 · '+str(i+1),zone,frames[0],bulk='person',style=16,pose=mov,stride=period,nocast=True)
        store[mov]=frames.astype('<f2')
        store[mov+'i']=h.tri.astype('<u4')
        store[mov+'d']=np.asarray([period],np.float32)
    elif key.startswith('Student'):
        i=int(key[7:])
        from talk import change,wait,satchel
        mov='chat'+str(i)
        period=[5.475,6.52,6.72,5.38,7.14,6.33,5.18,4.703,6.79][i]
        act=change if i in (0,7) else wait
        samples=96 if i in (0,7) else N
        frames=np.array([act(h,i,j/samples)for j in range(samples)],'<f4')
        faces=h.tri
        g=marker(sc,key,index,('交谈 · ' if i in (0,7) else '等候 · ')+str(i+1),zone,frames[0],bulk='person',style=16,pose=mov,stride=period,nocast=True)
        if i==7:
            frames,faces,rgb=satchel(h,i,frames)
            gear(g,frames,faces,rgb)
        store[mov]=frames.astype('<f2')
        store[mov+'i']=faces.astype('<u4')
        store[mov+'d']=np.asarray([period],np.float32)
    elif key=='Walk9':
        import greeting
        mov='acknowledge'
        stride=h.d*greeting.CYCLES
        store[mov]=np.asarray(list(greeting.frames(h,N)),dtype='<f2')
        store[mov+'i']=h.tri.astype('<u4')
        store[mov+'d']=np.asarray([stride],np.float32)
        store[mov+'s']=np.column_stack((h.P,h.N)).astype('<f2')
        marker(sc,key,index,'卧龙桥南 · 抬手问候',zone,store[mov][0].astype('f4'),style=10,pose=mov,stride=stride,nocast=True)
    elif key=='Walk8':
        from courtwalk import generate,CYCLES
        mov='courtyard'
        from locks import hair
        frames,rest,faces,rgb=hair(h,np.array(list(generate(h,N)),dtype='<f4'))
        store[mov]=frames.astype('<f2')
        store[mov+'i']=faces.astype('<u4')
        store[mov+'d']=np.asarray([h.d*CYCLES],np.float32)
        store[mov+'s']=rest.astype('<f2')
        g=marker(sc,key,index,'化学学院 · 庭前经过',zone,frames[0],style=10,pose=mov,stride=h.d*CYCLES,nocast=True)
        gear(g,frames,faces,rgb)
    elif key=='Walk7':
        # 专用上身表演。其余路段仍使用共享行走原型，避免把预转头的动作带到直路。
        from turnwalk import frames as lean_into_turn,CYCLES
        mov='doorway'
        base=np.array([h.stride(i/N)for i in range(N)],'<f4')
        store[mov]=np.array(list(lean_into_turn(h,base)),dtype='<f2')
        store[mov+'i']=h.tri.astype('<u4')
        store[mov+'d']=np.asarray([h.d*CYCLES],np.float32)
        store[mov+'s']=np.column_stack((h.P,h.N)).astype('<f2')
        marker(sc,key,index,'紫金楼 · 出门转向',zone,base[0],style=10,pose=mov,stride=h.d*CYCLES,nocast=True)
    elif key=='Walk6':
        from daypack import pack
        mov='daypack'
        base=np.array([h.stride(i/N,True,plaza=True)for i in range(N)]+[np.column_stack([h.P,h.N])],'<f4')
        frames,faces,rgb=pack(h,base)
        g=marker(sc,key,index,'图书馆 · 过路同学',zone,frames[0][:len(h.P)],style=10,pose=mov,stride=h.d,nocast=True)
        gear(g,frames,faces,rgb)
        store[mov]=frames[:-1].astype('<f2')
        store[mov+'i']=faces.astype('<u4')
        store[mov+'d']=np.asarray([h.d],np.float32)
        store[mov+'s']=frames[-1].astype('<f2')
    else:
        mov='town'+str(index)
        if mov not in store:
            store[mov]=np.array([h.stride(i/N,plaza=key=='Walk3')for i in range(N)],'<f2')
            store[mov+'i']=h.tri.astype('<u4')
            store[mov+'d']=np.asarray([h.d],np.float32)
            store[mov+'s']=np.column_stack((h.P,h.N)).astype('<f2')
        marker(sc,key,index,'同学步行 · '+str(int(key[4:])+1),zone,store[mov][0].astype('f4'),style=10,pose=mov,stride=h.d,nocast=True)

