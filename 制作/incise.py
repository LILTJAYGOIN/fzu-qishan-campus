"""卧龙桥两端石栏。ENV01 可读出八角浅凹、方帽、花枝浅浮雕。
本地重新绘制花形。花种和刻槽深度未见测量。"""
from geo import *
def frame(g,x,y,z,W,H,w,h,depth):
    def plate(w,h,k):
        a=x-w/2;b=x+w/2;u=z-h/2;v=z+h/2
        return [(a+k,u),(b-k,u),(b,u+k),(b,v-k),(b-k,v),(a+k,v),(a,v-k),(a,u+k)]
    A=plate(W,H,.001);B=plate(w,h,.024);C=plate(w-.029,h-.036,.018)
    for j in range(8):
        for (t,l),(u,v) in [((A,y),(B,y)),((B,y),(C,y+depth))]:
            P=[(p[a][0],r,p[a][1]) for p,r,a in [(t,l,j-1),(t,l,j),(u,v,j),(u,v,j-1)]]
            g.quad(*P,'tile')
    for i in range(1,7):
        P=[(C[j][0],y+depth,C[j][1])for j in [0,i,i+1]]
        g.tri(*P,'step')
def pier(g,x):
    for a in [0.,90.,180.,270.]:
        s=g.at(x,.0,a)
        frame(s,0.,-.113,.717,.225,.743,.153,.642,.024)
        frame(s,0.,-.133,1.223,.264,.193,.184,.128,.021)
def stoneleaf(g,p,q,b,width,base,deep,n=8):
    # 浮雕沿曲线从底石缓慢起伏。主叶脉顺中线挑出，避免贴一张花纹。
    c=np.array((p,q,b))
    curve=lambda t:(1.-t)**2*c[0]+2*t*(1.-t)*c[1]+t*t*c[2]
    for j in range(n+1):
        t=j/n
        x,z=curve(t)
        dx,dz=curve(t+.01)-curve(t-.01)
        inv=1./hypot(dx,dz)
        w=width*(.019+sin(pi*t)**.745)
        amp=deep*(.074+.926*sin(pi*t))**.591
        B=[(x+a*dz*inv*w,base-amp*h,z-a*dx*inv*w) for a,h in [(-1.,.063),(-.271,.641),(.132,1.),(1.,.0)]]
        if j:
            for i in range(3):g.quad(A[i],A[i+1],B[i+1],B[i],'step')
        A=B
def frieze(g,x,span):
    s=g.at(x,.0,0,.684)
    w=(span-.49)/2
    for sign in (-1.,1.):
        if sign<0:s=s.at(0,0,180)
        for hand in [-1,1]:
            def P(u,v):return (u*w*hand,v)
            def leaf(A,B,C,r=.026,h=.023):stoneleaf(s,P(*A),P(*B),P(*C),r,-.062,h,7)
            # 花心向上翻开，侧叶与连枝平行转折
            leaf((0.,-.118),(.12,-.01),(.001,.093),.042,.024)
            leaf((0.,-.112),(.21,-.078),(.187,.084),.039,.021)
            leaf((0.,-.115),(.139,-.132),(.327,-.019),.033,.017)
            leaf((.258,-.072),(.562,-.151),(.879,.004),.012,.013)
            leaf((.294,-.081),(.421,.116),(.347,.095),.03,.021)
            leaf((.411,-.076),(.572,-.013),(.57,.133),.043,.021)
            leaf((.518,.016),(.616,.114),(.694,.094),.029,.024)
            leaf((.606,-.05),(.764,.014),(.797,.105),.036,.022)
            leaf((.646,-.039),(.788,-.075),(.811,-.13),.025,.021)
            leaf((.81,-.008),(.942,-.05),(.941,.111),.033,.018)
            leaf((.079,.026),(.214,.17),(.262,.057),.024,.014)
            leaf((.333,-.106),(.386,-.052),(.458,-.133),.021,.019)
        s.rod((0,-.064,.091),(0,-.082,.091),.028,'step',11,.013)
        if sign<0:s=s.at(0,0,180)

