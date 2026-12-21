"""多辆车共用结构的变化。拆分坐垫后方原有尾箱，补装载物架、头盔和座椅。"""
import numpy as np
from math import cos,sin,tau,sqrt,pi
def coachwork(k,i,name,m,p,n,c):
    if k!='motor-scooter':return p,n,c
    # 原车附带浅色顶箱。两辆裸架、一辆保持原色、一辆深灰箱。行驶用车不套用停放姿态。
    if i in (0,2):
        if name.startswith('lid'):return p[:0],n[:0],None
        if name=='body' or name=='fittings':
            trunk=(np.max(p[:,:,0],axis=1)<-.596)&(np.min(p[:,:,2],axis=1)>.841)
            if name=='fittings':trunk=(np.min(p[:,:,2],axis=1)>.862)&(np.max(p[:,:,0],axis=1)<-.793)
            p=p[~trunk];n=n[~trunk];c=c[~trunk]if c is not None else None
    elif i==6 and c is not None:
        trunk=(p[:,:,0]<-.61)&(p[:,:,2]>.882)
        tone=np.clip(c.astype('f4')*np.array([.241,.286,.34]),14.,208.)
        c=np.where(trunk[:,:,None],tone,c)
    return p,n,c
def luggage(g,i):
    steel='alloy' if i==0 else 'jet'
    for j in [-1,1]:
        g.rod((-.396,.127*j,.714),(-.704,.149*j,.872),.014,steel,7)
        g.rod((-.618,.138*j,.646),(-.785,.146*j,.862),.014,steel,7)
        g.rod((-.558,.151*j,.867),(-.887,.141*j,.867),.014,steel,7)
        g.rod((-.882,.139*j,.867),(-.913,.12*j,.894),.014,steel,7)
        g.rod((-.817,.114*j,.845),(-.854,.122*j,.712),.008,'jet',6)
    for x in [-.626,-.716,-.809,-.868]:
        g.rod((x,-.137,.868),(x,.137,.868),.009,steel,7)
    g.rod((-.914,.12,.894),(-.914,-.12,.894),.014,steel,7)
    g.block(-.876,0.,.712,.019,.233,.082,'navyblue' if i else 'traffic')
    g.block(-.889,.013,.726,.006,.141,.019,'white')
    g.block(-.888,-.006,.703,.006,.192,.008,'white')
    if i==0:
        for sign in (-1,1):
            g.rod((-.582,.152*sign,.877),(-.856,-.135*sign,.883),.009,'ink',6)
        return
    # 放在后座的半盔。遮檐伸向车把，边缘另有胶条与铆点
    s=g.at(-.486,.003,-24)
    def arc(j,r,z):
        a=tau*j/18
        return (cos(a)*.163*r,sin(a)*.124*r,z)
    for j in range(18):
        for z,r,Z,R,m in [(.885,.96,.901,1.,'black'),(.901,1.,.994,1.04,'winter'),(.994,1.04,1.046,.857,'winter'),
                (1.046,.857,1.086,.456,'winter'),(1.086,.456,1.094,0.,'winter')]:
            s.quad(arc(j,r,z),arc(j+1,r,z),arc(j+1,R,Z),arc(j,R,Z),m)
        if -4<=j-18<=0 or j<4:
            s.quad(arc(j,1.031,.975),arc(j,1.256,.926),arc(j+1,1.256,.926),arc(j+1,1.031,.975),'windshield')
    s.rod((.049,-.132,.97),(.049,.132,.97),.014,'iron',7)
    s.rod((.105,-.087,.892),(.084,-.139,.732),.009,'black',6)
def cabin(g,index,k,sc):
    if k=='family-minivan':return
    # 头枕落在导入车座上边缘，后排、前风挡内后视镜与手套箱按车型区分。
    Z={'suv':1.244,'family-sedan':1.102}.get(k,1.123)*sc
    X={'suv':-.541,'family-sedan':-.691}.get(k,-.58)*sc
    material='coffee' if index in (1,3) else 'ink'
    for y in [-.369,.369]:
        for dy in [-.061,.061]:g.rod((X,y+dy,Z-.042),(X-.014,y+dy,Z+.102),.008,'steel')
        g.block(X-.014,y,Z+.078,.109,.214,.143,material)
        g.block(X-.011,y,Z+.085,.091,.242,.1,material)
        g.block(X-.006,y,Z+.092,.097,.179,.149,material)
        r=-1.36*sc if k!='family-sedan' else -1.226*sc
        g.block(r,y,Z-.213,.141,.65,.465,material)
        g.block(r-.038,y,Z+.031,.12,.226,.135,material)
    g.block(.084,.0,Z+.123,.051,.236,.066,'jet')
    g.rod((.089,0.,Z+.123),(.049,.0,Z+.234),.012,'black')
    if k!='family-sedan':
        for i in range(16):
            def loop(j):
                u=tau*j/16.
                return (.014-.044*cos(u),.352+.166*sin(u),Z-.176+.141*cos(u))
            g.rod(loop(i),loop(i+1),.018,'jet',6)
        g.block(.043,.358,Z-.171,.11,.174,.117,'ink')
    # 停在教学楼旁少量车内有遮阳板或浅色纸巾盒
    if index in (0,5):g.block(.377,-.318,Z-.068,.141,.248,.081,'linen')
    if index in (0,4):g.block(.131,.321,Z+.141,.06,.37,.163,'coffee')
def stance(g,i,angle):
    m=g.mesh
    p,ids=m.asarray()
    R=np.array([[1.,0.,0.],[0.,cos(angle),-sin(angle)],[0.,sin(angle),cos(angle)]])
    q=p@R.T
    axle=(np.array(m.meta['wheels'])@R.T)
    if len(axle)==2:
        # 车把转动使前轮接地点稍高。以两处胎底定纵坡，将侧支架较长的部分收在支点处。
        high,low=axle[np.argsort(-axle[:,0]),0]
        z0,z1=[q[:,:,2][abs(q[:,:,0]-x)<.14].min()for x in (low,high)]
        level=lambda x:z0+(z1-z0)*(x-low)/(high-low)
        q[:,:,2]=np.maximum(.0,q[:,:,2]-level(q[:,:,0]))
        axle[:,2]-=level(axle[:,0])
    else:q[:,:,2]-=q[:,:,2].min()
    m.arr=[(q.astype('f4'),ids)]
    n=m.attributes[:,:,:3]
    n[:]=np.clip(np.round(((n.astype(float)-127.5)@R.T)+127.5),0,255)
    m.meta['wheels']=axle.round(4).tolist()

