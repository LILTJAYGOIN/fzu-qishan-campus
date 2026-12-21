uniform int cityIndex;
// 预烘焙的两级三维辐射场，无屏外取样断裂。漫射用四个广锥，玻璃用窄锥。
uniform sampler3D farField,nearField;
uniform vec4 farCorner,nearCorner;
uniform vec3 farScale,nearScale;
uniform int probeMode;
float boxMargin(vec3 coord){
 vec3 p=min(coord,1.-coord);
 return min(min(p.x,p.y),p.z);
}
bool detailed(vec3 pos){
 vec3 a=(pos-nearCorner.xyz)*nearScale;
 return probeMode==2&&min(min(a.x,1.-a.x),min(a.y,1.-a.y))>.024&&a.z<.973&&a.z>.006;
}
vec4 radiance(vec3 pos,float width,bool fine){
 vec4 fr=fine?nearCorner:farCorner;
 vec3 scale=fine?nearScale:farScale;
 vec3 uvw=(pos-fr.xyz)*scale;
 if(fine&&boxMargin(uvw)<.008){
   uvw=(pos-farCorner.xyz)*farScale;
   fr=farCorner;fine=false;
 }
 if(boxMargin(uvw)<.0)return vec4(.0);
 float lod=clamp(log2(max(.01,width/fr.w)),.0,4.89);
 vec4 z=fine?textureLod(nearField,uvw,lod):textureLod(farField,uvw,lod);
 vec3 color=z.bgr/max(.012,z.a);
 return vec4(color*color*2.174,z.a);
}
vec4 spread(vec3 pos,vec3 dir,float width,bool fine,int level){
 vec4 lit=vec4(0.);
 float dist=width*.781;
 float reach=width;
 for(int i=0;i<level;i++){
    vec4 s=radiance(pos+dist*dir,reach,fine);
    float alpha=min(1.,s.a*1.67);
    float w=alpha*(1.-lit.a);
    lit.rgb+=w*s.rgb;
    lit.a+=w;
    dist+=reach*.831;
    reach=width+.72*dist;
 }
 return lit;
}
vec4 diffuseBounce(vec3 pos,vec3 n, float dst){
 if(probeMode==0||mirrorPass==1||isOrtho==1||dst>681.)return vec4(0.);
 vec3 uvw=(pos-farCorner.xyz)*farScale;
 if(boxMargin(uvw)<.0013)return vec4(0.);
 bool fine=detailed(pos);
 float step0=fine?nearCorner.w:farCorner.w;
 vec3 start=pos+n*step0*1.38;
 vec3 a=normalize(cross(n,abs(n.z)>.8?vec3(.65,.76,.0):vec3(.0,.0,1.)));
 vec3 b=cross(n,a);
 vec3 axis=n*.59;
 int ncones=dst<261.?7:5;
 vec4 c=spread(start,axis+a*.8074,step0,fine,ncones);
 c+=spread(start,axis-a*.8074,step0,fine,ncones);
 c+=spread(start,axis+b*.8074,step0,fine,ncones);
 c+=spread(start,axis-b*.8074,step0,fine,ncones);
 return c*.25*(1.-smoothstep(476.,683.,dst));
}
vec3 traceGlass(vec3 p,vec3 n,vec3 dir,float dst,float micro,float floorLevel){
 float h=dir.z;
 vec3 bg=env(dir,2.91+micro*1.31);
 float sunward=max(0.,dot(sun,dir));
 vec3 horizon=vec3(.265,.314,.392)+vec3(.233,.153,.071)*pow(sunward,3.);
 bg=mix(horizon,bg,smoothstep(.017,.148,h));
 bg=mix(vec3(.056,.066,.061),bg,smoothstep(-.101,.031,h));
 if(probeMode==0||isOrtho==1||dst>1300.)return bg;
 bool fine=detailed(p)&&dst<613.;
 float step0=fine?nearCorner.w:farCorner.w;
 vec3 from=p+n*step0*1.669;
 vec4 c=vec4(.0);
 float reach=step0;
 float d=.22*step0;
 int N=mirrorPass==1?24:69;
 for(int i=0;i<N;i++){
    vec3 q=from+d*dir;
    if(q.z>115.||q.z< -2.51||c.a>.981)break;
    if(fine&&d>27.&&d*micro>.273)fine=false;
    float s=fine?nearCorner.w:farCorner.w;
    reach=max(s*.871,(.036+.026*micro)*d);
    vec4 local=radiance(q,reach,fine);
    float opacity=min(1.,local.a*1.492);
    float coverage=opacity*(1.-c.a);
    c.rgb+=local.rgb*coverage;
    c.a+=coverage;
    d+=reach*.824;
 }
 return c.rgb+bg*(1.-c.a);
}
float interval(float v,float a,float b,float s){
 return smoothstep(a-s,a+s,v)-smoothstep(b-s,b+s,v);
}
// 玻璃之内按照视线求与室内的第一个交点。窗帘、侧墙、书柜和灯有各自的进深。
vec3 room(vec2 st,vec3 v,vec3 n,vec3 alb,float seed,float px,int id,bool lit,float skyaccess){
 float a=fract(seed*7.773);float b=fract(seed*6.371);float c=fract(seed*19.231);
 float bias=clamp(.018+px*.63,.018,.27);
 float normV=max(.08,-dot(v,n));
 vec3 tangent=normalize(vec3(-n.y,n.x,.0001));
 vec3 s=vec3(st,0.);
 vec3 d=vec3(.55*dot(v,tangent),.42*v.z,.26*normV);
 d+=mix(vec3(-.0001),vec3(.0001),step(.0,d));
 vec3 ts=(step(.0,d)-s)/d;
 float t=min(min(ts.x,ts.y),ts.z);
 vec3 hit=s+d*t;
 vec3 wall=vec3(.061,.069,.074)*(.219+1.244*a);
 float luma=.64+.25*c;
 vec3 bulb=mix(vec3(.963,.538,.279),vec3(.72,.791,.816),.74*smoothstep(.47,.52,c));
 if(lit)wall=bulb*(.27+.19*c);
 float above=step(.992,hit.y);
 float behind=step(.992,hit.z);
 float floor1=1.-step(.007,hit.y);
 vec2 shelf=fract(vec2(hit.x*4.+a,hit.y*5.));
 float fA=interval(hit.y,.02,.47+.08*c,bias)*behind*step(.33,b);
 wall*=1.-fA*(.65+.27*interval(shelf.x,.19,.72,bias));
 wall*=1.-.58*floor1;
 wall*=1.-.33*behind;
 wall*=1.-.389*hit.z;
 wall*=.72+.28*interval(hit.x,.07,.93,.12);
 if(lit){
    float tube=above*interval(hit.x,.168,.853,bias)*interval(fract(hit.z*3.),.33,.58,bias);
    float high=interval(st.y,.822,.911,bias)*interval(st.x,.15,.79,bias);
    wall+=bulb*(tube*1.49+.14*high);
 }else wall+=.084*alb*skyaccess;
 // 卷帘和软帘稍退入窗格，随镜头有轻微视差
 vec2 blind=s.xy+d.xy*(.037/d.z);
 float pleats=.577+.28*cos(53.2*blind.x+sin(blind.x*19.4))+.066*cos(141.*blind.x);
 pleats=mix(pleats,.644,smoothstep(.019,.123,px));
 float curtain=(1.-smoothstep(.0,bias,blind.x-.09-a*.36))+(smoothstep(.0,bias,blind.x-.97+.24*c));
 float blindY=.61*b+.24;
 float slats=mix(.707,.71+.105*cos((175.+41.*b)*blind.y+6.*a),1.-smoothstep(.009,.064,px));
 if((id==39&&c>.407)||a>.921)curtain=smoothstep(blindY-bias,blindY+bias,blind.y)*.94;
 else if(b<.51)curtain*=.09;
 vec3 tone=mix(vec3(.293,.236,.183),vec3(.144,.203,.241),c);
 if(id==39)tone*=1.105+.295*c;
 if(id==cityIndex)tone*=vec3(.273,.449,.553);
 if(lit)tone=bulb*(.671+.15*a);
 wall=mix(wall,tone*((a>.921||(id==39&&c>.407))?slats:pleats),sat(curtain));
 vec2 e=min(st,1.-st);
 float rim=smoothstep(.0,.108+px,min(e.x,e.y));
 wall*=mix(.48,1.,rim);
 return wall;
}
#include "panes.glsl"
#include "readingglass.glsl"
vec3 glazing(vec3 p,vec3 n,vec3 v,vec3 albedo,vec2 st,float seed,int id,float px,float dst,
         float ao,float shade,float fre,float rough,float vis,float lr,bool lit){
 vec3 pal=mix(vec3(.671,.849,.983),vec3(.926,.976,.971),lr);
 float sunFacing=max(.0,dot(n,sun));
 vec3 N=n;
 vec3 tangent=normalize(vec3(-n.y,n.x,.0001));
 float bow=(.0025+.0087*fract(seed*9.936));
 if(id==cityIndex)bow*=1.62;
 vec2 offset=bow*(st-.5)+.0046*(vec2(fract(seed*4.72),fract(seed*23.97))-.5);
 N=normalize(N+tangent*offset.x+vec3(.0,.0,offset.y));
 vec3 dir=reflect(v,N);
 vec4 planar=planeLight(p,n,dir,px,seed,dst);
 vec3 ref;
 if(planar.a>.985)ref=planar.rgb;
 else ref=mix(traceGlass(p,N,dir,dst,.364+.55*seed,p.z),planar.rgb,planar.a);
 if(id==cityIndex){
   pal*=vec3(.306,.683,1.131);
   ref=mix(ref,ref*(vec3(.802,.972,1.033)+.077*lr),.61);
 }
 bool clear=id==32||id==38||id==31;
 float coat=.121+.106*seed+(clear?.023:.094);
 if(id==33||id==40||id==35)coat+=.137;
 coat=clamp(coat+.768*fre,.0,.89);
 if(id==24)coat=.446+.47*fre+.051*seed;
 if(id==cityIndex)coat=.216+.623*fre+.142*seed;
 float refLight=dot(ref,vec3(.21,.72,.07));
 vec3 inside;
 if(dst<432.&&abs(n.z)<.356)inside=room(st,v,n,albedo,seed,px,id,lit,vis);
 else inside=lit?albedo*vec3(.37,.255,.124):albedo*.243;
 if(id==24){
    float rim=smoothstep(.0,.055+px,min(min(st.x,st.y),min(1.-st.x,1.-st.y)));
    float bar=.5+.5*cos((p.z+.82*dir.z+.093*dir.x)*4.7);
    inside=vec3(.042,.046,.055)*(.18+.21*bar+.23*seed+.47*rim);
 }
 inside*=clear?.62:1.;
 if(!lit)inside=(inside+.088*albedo)*(.334+.666*ao);
 // 庭院右墙。窗帘在玻璃后方约 20 cm，按房间连续穿过各窗扇，玻璃的反射独立计算。
 if(distance(p.xy,vec2(-343.29397,128.06105))<31.7&&p.z<20.67){
    vec2 off=p.xy-vec2(-343.29397,128.06105);
    vec2 into=vec2(-.28451734,.95867089);
    vec2 along=vec2(.95867089,.28451734);
    float wall=dot(off,into);
    float row=dot(off,along)+22.243;
    if(wall>10.624&&wall<12.14&&row>.08&&row<39.951&&abs(n.z)<.35){
        vec2 bay=floor(vec2(row/3.630,p.z/4.046));
        float q=hash(bay+vec2(18.021,27.162));
        float roomLight=hash(bay.yx-.371);
        float opening=hash(bay+vec2(-19.3,11.44));
        float type=hash(3.871*bay.yx+1.224);
        float linen=hash(17.23+bay*4.612);
        float depth=clamp((11.76+.125*roomLight-wall)/max(.148,dot(v.xy,into)),.0,1.83);
        float x=row-3.630*bay.x+dot(v.xy,along)*depth;
        float y=p.z-4.046*bay.y+v.z*depth;
        float blur=clamp(px/max(.34,dot(v.xy,into)),.017,.432);
        float full=1.-smoothstep(.04,.22,opening);
        float pull=.092+.392*q+.086*sin(y*1.461+type*7.125);
        float left=mix(.101+pull,1.81+.368*q,full)+.531*pow(q,4.);
        float right=mix(3.335-.38*opening,1.871-.41*opening,full)-.572*hash(bay+17.47);
        float l=1.-smoothstep(left-blur,left+blur,x);
        float r=smoothstep(right-blur,right+blur,x);
        float closed=max(l,r);
        float hem=.944+.166*type+.034*sin(4.32*x+13.*opening);
        closed*=smoothstep(hem-blur,hem+blur,y);
        float freq=mix(20.8,41.35,linen);
        float phi=freq*(x+.058*sin(2.57*x+2.239*opening)+.017*sin(3.62*y+q*7.91))+.866*sin(x*8.661)+type*15.;
        float anti=1.-smoothstep(.71,3.76,blur*freq);
        float fold=.668+anti*(.227*cos(phi)+.054*sin(phi*1.87))+.053*lr;
        vec3 vellum=mix(vec3(.152,.132,.097),vec3(.154,.207,.226),roomLight);
        float strength=.74+.336*linen;
        if(type<.286){
            // 卷帘和横百叶。各房间帘脚高度不同。
            float level=1.195+1.832*opening;
            closed=smoothstep(level-blur,level+blur,y);
            float bar=1.-smoothstep(.0,.064+blur,abs(y-level));
            fold=.714+.13*cos((86.+52.*q)*y+q*8.)*(1.-smoothstep(.012,.038,blur))-.315*bar;
            vellum=mix(vec3(.179,.181,.166),vec3(.088,.144,.176),linen);
        }else if(type>.762){
            // 部分实验室敞窗，从庭院见到较暗的背柜、台面和零星器物。
            closed*=.087;
            strength=.637+.51*opening;
        }
        float depth2=clamp(depth+1.37/max(.142,dot(v.xy,into)),.0,5.82);
        vec2 farhit=vec2(row,p.z)+depth2*vec2(dot(v.xy,along),v.z);
        float level=farhit.y-4.046*bay.y;
        float u=hash(vec2(floor(farhit.x*2.713),bay.y));
        float shelf=1.-smoothstep(1.152+u*.58-blur,1.261+u*.573+blur,level);
        float ceiling=smoothstep(3.384,3.89,level);
        float baseLight=.037+.073*roomLight+.064*(lit?1.:.0);
        vec3 base=mix(inside,vec3(.761,.871,.983)*baseLight*(.472+.441*ceiling-.344*shelf),.73);
        base*=.693+.66*roomLight;
        float strip=interval(fract(farhit.x*.219),.38,.661,min(.081,.22*blur))*ceiling;
        if(roomLight>.79)base+=vec3(.079,.093,.096)*strip;
        float insideEdge=smoothstep(-.16,.26,x)*(1.-smoothstep(3.363,3.811,x));
        inside=mix(base,vellum*fold*strength*(.419+.581*ao),.868*closed);
        inside*=.61+.39*insideEdge;
        coat=clamp(coat*(.822+.227*q)+.061*fre,.102,.941);
        pal*=mix(vec3(.854,.933,1.016),vec3(1.105,1.105,1.034),linen);
    }
 }
 stairsGlass(p,n,v,px,ao,fre,dst,inside,pal,coat);
 stackGlass(p,n,v,px,ao,fre,dst,id,inside,pal,coat);
 vec3 color=inside*(1.-coat)+ref*pal*coat*(.61+.39*ao);
 if(id==cityIndex)color+=vec3(.0023,.028,.083)*(.679+.62*shade)*(.633+.367*vis)*(.53+.583*lr+.37*seed);
 vec3 mistT=vec3(.891,.956,1.02);
 float wide=dFdx(st.x);
 float waviness=smoothstep(.216,.767,lr)*(.07+.042*seed);
 float bead=mix(.186,.573,seed);
 color+=mistT*waviness*(.116+.296*vis)*(.331+.636*ao)*bead;
 if(p.z>10.113&&distance(p.xy,vec2(359.45,257.39))<89.2&&id!=cityIndex){
     // 铝板外皮反入深窗洞。雨后阴天一侧较冷，贴近窗台的影响更大。
     float sill=1.-smoothstep(.0,.328,st.y);
     float crown=smoothstep(.716,.99,st.y);
     float rim=max(sill,.716*crown);
     color+=vec3(.036,.052,.078)*(.41+.663*vis)*(.29+1.24*seed)*(.577+.94*rim);
     // 氧化铝窗套反射较暖。窗边的灰色地面入射和天空冷光比例不同。
     color+=vec3(.018,.015,.008)*sill*(.137+.92*lr)*ao;
     color*=mix(vec3(.824,.917,1.012),vec3(1.189,1.087,1.023),seed);
 }
 // 图书馆采光顶，夹胶玻璃下透出的支承格架。透射位置随观察方向变化。
 if(id==40&&n.z>.966&&p.z>24.6&&p.z<25.58&&length(p.xy)<39.){
   vec2 center=vec2(5.65109438,-3.02258361);
   mat2 axes=mat2(.88060684,.47384765,-.47384765,.88060684);
   vec2 uv=axes*(p.xy-center);
   vec2 pitch=vec2(1.974,1.835);
   vec2 cell=(uv+vec2(19.74,18.35))/pitch;
   vec2 grid=fract(cell);
   float tint=hash(floor(cell)*2.7995);
   vec2 deep=uv+.869*axes*v.xy/max(.31,abs(v.z));
   vec2 delta=abs(fract((deep+vec2(17.536,12.862))/vec2(7.5,7.5)+.5)-.5);
   float steel=1.-smoothstep(.09,.153+px,min(delta.x,delta.y)*7.5);
   float cloud=smoothstep(.304,.694,fb(uv*.26+vec2(-29.1,.4),max(.0,log2(px*1.7+.25))));
   vec3 low=vec3(.062,.078,.071)*(.56+cloud*.76+.53*lr+.29*tint);
   low+=steel*vec3(.098,.093,.079)*(.61+.483*shade);
   vec3 top=mix(ref*vec3(.826,.902,.943),vec3(.32,.383,.408),.182);
   color=mix(low,top,.263+.075*tint+.522*fre)+(.18+.292*cloud)*sunFacing*shade*vec3(.41,.355,.267);
   float edge=min(min(grid.x,1.-grid.x),min(grid.y,1.-grid.y));
   color*=.89+.11*smoothstep(.013,.164+px*.45,edge);
 }
 float glint=max(0.,dot(dir,sun));
 color+=vec3(1.2,.774,.378)*shade*sunFacing*(.66*pow(glint,2144.)+.115*pow(glint,318.));
 // 灰尘和残留水膜在掠射方向尤其明显
 float soil=(1.-smoothstep(0.,.087,st.y))*(.15+.91*lr);
 color+=soil*vec3(.013,.016,.014);
 return color;
}
