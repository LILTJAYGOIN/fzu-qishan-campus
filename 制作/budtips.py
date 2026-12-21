"""日晷四座花坛的修剪面。由矮丛枝架补生散梢和单叶。
阴处有稀疏的新枝和细长杂草。暖红和嫩黄区按 hg02、bird_02 估计。
"""
from geo import *
from grow import grow,shift

def leaf(g,v,d,pitch,length,width,roll,mat):
    ca,sa=cos(d),sin(d)
    mid=shift(v,length*.49*cos(pitch),d,length*.49*sin(pitch)+.0049)
    tip=shift(v,length*cos(pitch),d+.027,length*sin(pitch)-.005)
    def edge(q,w):
        x,y,z=lerp(v,tip,q)
        return (x-sa*w*cos(roll),y+ca*w*cos(roll),z+.0013+w*sin(roll))
    for s in (-1.,1.):
        p0=edge(.265,s*width*.406)
        p1=edge(.701,s*width*.374)
        if s>0:
            g.tri(v,mid,p0,mat);g.tri(mid,p1,p0,mat);g.tri(mid,tip,p1,mat)
        else:
            g.tri(v,p0,mid,mat);g.tri(mid,p0,p1,mat);g.tri(mid,p1,tip,mat)
def templates(sc,zone):
    for j in range(15):
        g=sc.new('BudTips%02d'%j,zone,('红花檵木 · 暗叶与新梢 ' if j<7 else '小叶绿篱 · 伸长枝 ')+str(j+1),
                template=True,style=23,plant='shrub')
        r=random.Random(52713+294*j);u=r.uniform
        red=j<7
        height=u(.341,.547)
        foot=(0.,0.,-.019)
        elbow=shift(foot,u(.019,.071),j*2.634,height*.389)
        grow(g,[foot,elbow],[.0094,.0067],'bark5',4)
        for a in range(r.randrange(4,7)):
            d=a*2.397+u(-.316,.493)
            out=u(.055,.209)
            high=height+u(-.101,.073)
            if a==2 and j%3==1:high+=.098
            p=shift(elbow,.741*out,d+.366,high*.337)
            q=shift(foot,out,d,high)
            t=shift(q,u(.009,.041),d-.166,u(.014,.076))
            grow(g,[elbow,p,q,t],[.0041,.0027,.0019,.0008],'mossbark' if j%2 else 'bark4',3,d)
            base=['kermes','kermes','kermes','kermes','ficus','russet'] if red else ['bough2','ficus2','manga','laurel','leaf3']
            top=['kermes','kermes','kermes','russet']if red else ['greenbud','shoot','bough6','low','laurel2']
            if j in [0,1,3,6]:base+=['manga2','ficus','leaf3','kermes']
            count=r.randrange(8,14)
            for idx in range(count):
                w=(idx+.53)/count
                m=lerp(p,q,w/.711) if w<.711 else lerp(q,t,(w-.711)/.289)
                ang=d+idx*(2.42 if red else 3.121)+u(-.29,.267)
                tilt=u(-.56,.31)+w*.727
                k=r.choice(top if w>.601 else base)
                size=u(.038,.084)*(1.-.47*max(0.,w-.63))
                leaf(g,m,ang,tilt,size,size*u(.411,.654),u(-.894,.89),k)
            if j in (2,5) and a%3==0:
                # 少量残留的细丝状花，不把夏季花坛铺满。
                for h in range(8):
                    d0=d+h*.79
                    tip=shift(t,u(.009,.024),d0,u(.004,.021))
                    g.rod(t,tip,u(.0013,.0023),r.choice(['flower','flower','blossom','flower2']),3,.0008)
        g.mesh.bake()

def detail(s,soil,inner,sx,sy,age):
    r=random.Random(stable(('返长斑',sx,sy)));u=r.uniform
    patch=inner.buffer(-.011)
    edge=soil.buffer(-.102)
    sh.prepare(patch);sh.prepare(edge)
    x0,y0,x1,y1=edge.bounds
    n=[0,0]
    for j in range(round(edge.area*4.961)):
        cx=u(x0,x1);cy=u(y0,y1)
        if not sh.contains_xy(edge,cx,cy):continue
        trend=.43*cos(2.514*cx-.714*cy+age)+.246*sin(3.764*cy+cx)+.324*sin(1.52*cx-2.131*cy)
        if trend<u(-.817,.81):continue
        for b in range(r.randrange(4,10)):
            x=cx+r.gauss(.0,.137);y=cy+r.gauss(.0,.169)
            if not sh.contains_xy(edge,x,y):continue
            light=sh.contains_xy(patch,x,y)
            idx=r.randrange(7,15) if light else r.randrange(7)
            h=u(.649,.993)+.172*trend
            if b==1 and j%3==0:h+=.187
            s.instance('BudTips%02d'%idx,x,y,.321,u(.0,360.),(u(.673,1.061),u(.644,1.148),h),u(.1,41.))
            n[int(light)]+=1
    s.scene.info.setdefault('parterreTips',[]).append([sx,sy,*n])

