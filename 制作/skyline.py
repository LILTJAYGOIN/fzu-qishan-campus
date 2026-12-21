"""画面外缘居民区与城郊树带。按视距分配外轮廓、阳台进退、屋面与枝冠的面数。"""
from geo import *
from grow import blade,shift,bent
EN='17 外围补景'
def facade_template(sc,key,N,q,close):
    rng=random.Random(stable(key));u=rng.uniform
    g=sc.new(key,EN,'居住区 · '+['浅框阳台','连续竖窗','赭石与浅色端墙','双单元塔式','基座与退台','暖灰面砖'][q]+f' {N} 层',template=True,nocast=not close)
    w=36 if N>10 else 43;d=17;H=N*3.24
    m=['distant4','distant3','dorm2','distant','distant2','distant5'][q]
    c=['pale','ivory','libshadow','cloud','stoneGrey','concrete'][q]
    b=['slate','steel','ash','vent','libshadow','topframe'][q]
    # 两侧都有深窗，转角阳台，底层深色组，中部留出纵向电梯芯
    g.block(0,0,-4.22,w,d,H+4.22,m,cap='roof')
    g.block(w*.052,d*.15,H-.31,8.44,7.17,2.91,m,cap='roofdark')
    g.block(w*.049,d*.147,H+2.56,8.76,7.7,.32,'alloy',cap='roof')
    g.block(-w*.28,d*.17,H+.08,4.22,5.73,1.714,b,cap='pavement')
    g.block(-w*.348,d*.16,H,1.67,1.83,2.13,c,cap='rooflight')
    if q in [0,2,4] and N>7:g.block(0,0,H-.27,w+.87,d+.63,.581,c,cap='rooflight')
    elif close:
        for k in [-1,1]:
            g.block(0,k*(d/2-.16),H-.113,w,.35,.814,c)
            g.block(k*(w/2-.16),0,H-.127,.35,d,.793,c)
    if close:
        g.block(0,0,-3.78,w+1.87,d+.68,6.935,'plinth',cap='roofdark')
        for k in [-1,1]:
            for j in range(3):
                g.block(k*(w/2+.365),d*(j-1)*.31,-3.56,.93,1.541,H+4.16,c)
        if q in (2,3,4):
            for j in [-1,1]:
                g.block(w*.37*j,0,H-.08,3.518,5.91,1.63,'pale',cap='rooflight')
                g.tube(w*.37*j,.78,H+1.55,H+2.31,.497,'alloy',6)
    for side in (0.,180.):
        s=g.at(0,0,side).at(0,-d/2)
        if q in [1,2,3,5] or side:
            s.block(0,-.703,-3.71,w*.158,1.52,H+5.12,'distant3' if side else c,cap='paver')
            s.block(.045*w,-1.509,.01,1.15,.28,H,b)
        for sign in (-1,1):
            depth=1.89 if side==0. else .932
            x=sign*w*(.32 if q not in [1,3] else .226)
            bw=7.48 if q in [0,4] else (5.62 if N<14 else 4.86)
            s.block(x,-.39,-3.73,bw,.85,H+4.71,b,cap='roof')
            for dx in [-bw*.468,bw*.468]:
                s.block(x+dx,-depth*.49,-2.3,.45,depth+.44,H+3.43,c,cap='pavement')
            if not close and q%2==1:
                s.block(x+.29,-.93,.13,bw*.356,.27,H-.2,m)
            s.block(x,-depth*.5,H-.23,bw+.49,depth+.64,.62,'ivory' if q<3 else c)
            if not close and N>16:
                s.panel(x-.81,x+.67,-.845,.2,H-.79,'grayframe')
            for i in range(N):
                z=i*3.24+.36
                if close:
                    s.box(x-bw*.54,-depth-.21,z-.058,x+bw*.54,.02,z+.234,c,(0,1,3,4,5))
                    s.panel(x-.421*bw,x+.417*bw,-.879,z+.416,z+2.84,rng.choice(['steel','vent','dark','topframe','metal','iron','filter','slateblue']))
                    if side==0:
                        s.box(x-.442*bw,-depth-.16,z+.22,x+.442*bw,-depth,z+.73,b if q==3 else c,(0,4))
                        s.panel(x-.45*bw,x+.45*bw,-depth-.11,z+1.048,z+1.14,'alloy')
                        if rng.random()<.319:
                            x0=x+sign*rng.uniform(-.381,.265)*bw
                            s.panel(x0-.324,x0+.64,-depth+.218,z+.388,z+1.749,rng.choice(['ac','red','white','linen','fabric','denim','slateblue','khaki','peach','winter','black']))
                    if i%3==0 or (q==3 and i>7):
                        s.box(x-.43*bw,-depth-.05,z+2.13,x-.43*bw+.79,-.804,z+2.79,'ac',(0,1,4,3))
                elif i%2==0 or q in [2,4]:
                    s.panel(x-bw*.473,x+bw*.473,-depth-.14,z+.23,z+.86,c)
            if close:
                s.block(x+.063,-1.125,.17,.157,.43,H-.32,'grayframe')
                for dx in (-w*.479,-w*.461):
                    s.block(dx*sign,-.21,-3.79,.231,.59,H+4.64,c)
                    s.block(dx*sign,-.15,H,.1,.29,u(.57,2.69),'alloy')
        for i in range(N):
            if (q in [1,2,5] and i%4==0)or (i==N-1):
                s.box(-w/2-.05,-.553,3.24*i+.04,w/2+.06,.034,3.24*i+.42,c,(0,4))
    return g
def tower(b,w,d,h,n,r,style,m,seed):
    # 按街廓选择面色与单元类型，沿深度方向变化两侧日照
    idx=stable((round(b.x/183),round(b.y/151),int(n*.57)))
    q=(idx+(1 if seed%5==4 else 0))%6
    close=r<1390 or (n>15 and r<1640)
    if r<1085 and b.x< -120 and 435<b.y<921 and n>=10:
        # 林带以西零星医教及生活用楼。按 bird_06，近圈低层为主
        n=max(6,round(n*.645));h*=.655;d*=1.02
    n0=min([5,7,10,13,17,20,24,28],key=lambda y:abs(y-n))
    key='Cn%d_%d_%d'%(int(close),q,n0)
    if key not in b.scene.mesh:facade_template(b.scene,key,n0,q,close)
    b.instance(key,0,0,0,0,(w/(36 if n0>10 else 43),d/17,h/(3.24*n0)),seed*.2136)
def canopy(sc,zone):
    for i in range(9):
        key='Crown'+str(i)
        g=sc.new(key,zone,'盆地街廓绿荫 '+str(i+1),template=True,nocast=True,bulk='distant',style=1)
        rng=random.Random(4512+i);u=rng.uniform
        for t in range(4):
            z=u(8.24,15.55);r=u(5.64,9.5);x=u(-9.,9.);y=u(-8.,8.)
            stem=(x+.37,y+.71,z*.431)
            g.rod((x-.55,y+.11,-1.97),stem,.67,'wetbark',6,.32)
            col=rng.choice([['laurel','manga','leaf4','leaf5'],['ficus','laurel','leaf','russet'],['manga2','manga','laurel2','manga'],['leaf','leaf7','camphor','camphor']])
            for v in range(8):
                a=v*2.39
                tip=shift(stem,u(.38,.74)*r*(1-v*.095),a,z*(.14+v*.031))
                g.rod(stem,tip,.281,'bark2',5,.11)
                for j in range(4):
                    q=shift(tip,r*u(.01,.327),j*2.4+a,u(-.151,.14)*z)
                    for m in range(5):
                        blade(g,q,r*u(.394,.917),r*u(.431,.691),m*2.411+a,u(-.94,1.264),u(-1.641,1.53),rng.choice(col))
            for j in range(53):
                d=j*2.4;pt=shift(stem,u(.01,.481)*r,d,z*u(.08,.411))
                blade(g,pt,r*u(.51,.896),r*u(.346,.736),d+.51,u(-.69,1.29),u(-1.57,1.57),rng.choice(col))

