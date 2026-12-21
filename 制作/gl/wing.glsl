// 旗山公共教学区。四段跨院廊及三栋翼楼坐标见 teaching_passage 和 teaching_wings。
vec2 wingLocal(vec2 d,vec2 a){return vec2(dot(d,a),dot(d,vec2(-a.y,a.x)));}
void galleryFaces(vec3 p,float lod,float px,float drip,float stripes,float id,inout vec3 al,inout float rough){
    if(p.x< -216.47||p.x> -163.33||p.y< -39.9||p.y>150.03||p.z>18.41)return;
    vec4 line=p.y<.0?vec4(-188.7397,-35.2616,-.1537878,.9881039):
        p.y<48.?vec4(-193.616,9.6861,.0910673,.9958447):
        p.y<104.?vec4(-213.0882,59.9966,.3214392,.9469302):vec4(-184.2133,124.4615,.6187728,.78557);
    vec2 b=wingLocal(p.xy-line.xy,line.zw);
    float len=p.y<.0?27.966:p.y<48.?27.8832:p.y<104.?29.1317:29.1729;
    if(abs(b.y)>2.137||b.x<.013||b.x>len-.03)return;
    float span=len/(p.y<48.?4.:5.);
    float z=mod(4.599-p.z,4.5);
    float panel=abs(mod(b.x+.5*span,span)-.5*span);
    float joint=abs(mod(b.x+.749,1.498)-.749);
    float taper=1.-smoothstep(.0,.93,z);
    float tail=.081+.153*drip+.046*taper;
    float stain=1.-smoothstep(.025,tail,joint);
    float fade=smoothstep(.02,.18,abs(panel-.22));
    float seam=1.-smoothstep(.008,.026+px,joint);
    float salt=fb(vec2(b.x*1.27,p.z*.27),lod);
    float dark=smoothstep(.438,.718,.554*salt+.446*stripes);
    float wet=.50*taper*(stain*.629+.91*(1.-fade)+.71*dark)+.083*dark;
    if(id==18.)wet+=.384*(1.-smoothstep(.071,.736,p.z))+.106*dark;
    if(id==20.)wet+=.178*seam/(1.+px*7.);
    al*=mix(vec3(.861,.865,.857),vec3(.972,.956,.941),stripes)*max(.44,1.-wet);
    al+=vec3(.0197,.0176,.0145)*smoothstep(.41,.762,taper*drip)*(1.-dark);
    rough=clamp(rough-.247*wet+.08*drip,.184,.877);
}
// 一扇教室的窗帘跨越多格。入射视线在距窗面约 25cm 的布面和后墙两层采样。
void stairsGlass(vec3 p,vec3 n,vec3 v,float px,float ao,float fre,float dst,
                 inout vec3 inside,inout vec3 pal,inout float coat){
    if(dst>424.||p.x< -266.||p.x> -116.||p.y< -76.||p.y>197.||p.z<.69||p.z>23.047||abs(n.z)>.31)return;
    vec2 ctr=vec2(-207.13,110.72);
    vec2 axis=vec2(.882291226,-.470703932);
    vec2 mid=wingLocal(p.xy-ctr,axis);
    float cell,level,loc,wallDepth;
    vec2 d;
    bool stair=abs(mid.x+25.24)<.524&&(mid.y> -23.801&&mid.y< -8.079||mid.y>12.179&&mid.y<27.931)&&p.z>3.08;
    if(stair){
        d=-vec2(-axis.y,axis.x);
        float width=mid.y<0.?15.72:15.75;
        loc=(mid.y<0.?-8.08:27.93)-mid.y;
        cell=width/3.;
        float rise=(23.37-3.486-3.09)*.25;
        level=(p.z-3.09)/rise;level=4.5*floor(level)+mod(level,1.)*4.5;
        wallDepth=.247;
    }else{
        vec4 a=p.y< -24.?vec4(-214.43,-51.48,.9613098,.2754696):
          p.y<23.?vec4(-220.16,.02,.9994268,.0338529):
          p.y<89.?vec4(-216.61,52.74,.9776367,-.2103011):vec4(-161.86,154.16,.7183692,-.6956621);
        vec2 r=wingLocal(p.xy-a.xy,a.zw);
        if(abs(r.x)>42.5||abs(r.y)>12.61)return;
        if(abs(r.x)>35.286&&abs(dot(n.xy,a.zw))>.84){
            if(p.z<4.51||abs(r.y)<.659)return;
            loc=r.y+9.03;cell=4.515;
            d=vec2(-a.w,a.z);
        }else if(abs(r.y)>4.452&&abs(r.y)<11.614&&abs(dot(n.xy,a.zw))<.33){
            loc=r.x+42.178;cell=7.038;
            d=a.zw;
        }else return;
        level=p.z;
        wallDepth=.28;
    }
    vec2 roomid=floor(vec2(loc/cell,level/4.5))+(p.y< -24.?-19.:p.y<23.?.0:p.y<89.?19.:57.);
    if(stair)roomid=floor(vec2(loc/cell,level/4.5))+vec2(17.,mid.y>0.?34.:11.);
    float pos=mod(loc,cell);
    float row=mod(level,4.5);
    float bias=max(.123,-dot(n,v));
    float blur=clamp(px/bias,.009,.559);
    float value=hash(roomid+1.796);
    float warm=hash(roomid.yx*21.21+11.91);
    float use=hash(roomid*3.418-18.227);
    float pulled=hash(roomid+57.);
    vec2 ray=vec2(dot(v.xy,d),v.z)/max(.16,bias);
    vec2 ab=vec2(pos,row)+ray*(wallDepth+.079*warm);
    float x=ab.x/cell;
    float y=ab.y;
    float border=blur/cell;
    float angle=.086*sin(1.27*y+9.12*use);
    float left=.143+.392*pulled+.071*angle;
    float right=.964-.332*value+.167*angle;
    float curtain=max(1.-smoothstep(left-border,left+border,x),smoothstep(right-border,right+border,x));
    curtain*=smoothstep(.771-blur,1.054+blur,y);
    float depth=1.86+.584*value;
    float phi=27.2*ab.x+.16*y+.767*sin(ab.x*6.91+use*4.76)+.7*sin(2.376*y+warm);
    float fabric=.716+.271*cos(phi)*(1.-smoothstep(.029,.137,blur))+.092*warm;
    if(use<.244){
        float drop=1.113+2.348*pulled;
        curtain=smoothstep(drop-blur,drop+blur,y);
        fabric=.734+.181*cos(109.7*y)*(1.-smoothstep(.012,.047,blur))-.36*exp(-abs(y-drop)*14.);
    }
    if(use>.765)curtain*=.067;
    vec3 dye=mix(vec3(.134,.161,.182),vec3(.214,.192,.151),warm);
    vec2 rear=vec2(pos,row)+ray*depth;
    float table=1.-smoothstep(.641,.984,rear.y);
    float ceiling=smoothstep(3.65,4.37,rear.y);
    float endWall=smoothstep(.24,.62,abs(rear.x/cell-.5));
    float bulb=smoothstep(.77,.971,warm);
    vec3 ambient=mix(vec3(.022,.032,.046),vec3(.073,.062,.042),value);
    ambient*=.682+.664*ceiling-.44*table+.504*endWall;
    ambient+=vec3(.126,.098,.071)*bulb*(.488+.586*ceiling);
    float edge=mix(.738,1.,smoothstep(-.1,.19,min(x,1.-x)));
    vec3 roomLit=mix(mix(inside,ambient,.589),fabric*dye,.912*curtain);
    if(stair){
        // 校内侧光较强，白色窗套向帘面投射次级暖光。暗面仍保留室内物体。
        float alb=.611+.389*warm;
        vec3 white=mix(vec3(.241,.274,.283),vec3(.361,.319,.236),warm);
        vec3 veil=white*(.369+.641*fabric)*alb;
        float body=.119+.874*curtain;
        if(use>.736)body*=.264;
        roomLit=mix(mix(roomLit,ambient,.361),veil,body);
        roomLit+=vec3(.027,.029,.032)*(.637+.782*value);
    }
    float f=(stair?.911:.845)*(1.-smoothstep(327.,424.,dst));
    inside=mix(inside,roomLit*edge*(.62+.38*ao),f);
    pal=mix(pal,pal*vec3(.991,1.017,1.048),f);
    coat=mix(coat,clamp((.212+.088*value+.724*fre),.18,.924),f*.842);
}
// midA05 投影中的两处浅洼以图纸米制坐标定位。天空反光随角度和开口变化。
float runoffWing(vec3 p,float lod,float px){
    vec2 q=wingLocal(p.xy-vec2(-220.16,.02),vec2(.999426826,.033852918));
    if(q.y< -2.007||q.y>6.71||q.x< -16.07||q.x>13.81)return .0;
    vec2 uv=q.x< -2.?vec2((q.x+10.19)/4.271,(q.y+.14)/1.532):vec2((q.x-6.612)/5.719,(q.y-2.391)/3.181);
    float dist=length(uv);
    vec2 unit=uv/max(.06,dist);
    float delta=dist-.941+unit.x*unit.y*.234;
    if(q.x> -2.){
        delta=min(delta,length((q-vec2(4.792,5.198))/vec2(1.518,1.112))-.819);
        delta=min(delta,length((q-vec2(9.913,.348))/vec2(1.15,1.32))-.869);
        delta=max(delta,.761-length((q-vec2(8.12,5.222))/vec2(.841,1.121)));
        delta=max(delta,.825-length((q-vec2(5.851,3.676))/vec2(.482,.797)));
    }
    else {
        delta+=.187*(unit.y+unit.x*unit.x);
        delta=min(delta,length((q-vec2(-8.16,-1.339))/vec2(1.614,.671))-.941);
    }
    float spread=fb(vec2(.069,.045)*q,max(1.76,lod+.83))-.507;
    float edge=fb(q*.34,max(1.16,lod+.761))-.46;
    float fine=fb(q*.025,max(.88,lod+.11))-.5;
    float ragged=max(delta-.496*spread-.222*edge-.334*fine,(-1.914-q.y)*1.481);
    float w=.023+.313*px;
    float pool=1.-smoothstep(-w,w,ragged);
    float shallow=1.-smoothstep(-.071,.453,ragged);
    return .831*pool+.169*shallow;
}


// 东南书库和东北书库。两面基准来自 landmarks.library_screen 和 northstacks.detail。
// b.x 沿跨向右，b.y 向室内。以窗平面为反射基准，帘、书柜及灯留在不同进深。
bool bookBlock(vec2 p,out vec2 b,out vec2 along,out bool north){
    north=false;
    along=vec2(.473575875,.880753025);
    b=wingLocal(p-vec2(27.341217112,-64.28340975),along);
    if(b.x>=-.07&&b.x<91.817&&b.y>=-3.388&&b.y<=1.72)return true;
    north=true;
    along=vec2(-.880683368,.473705400);
    b=wingLocal(p-vec2(44.98502015,27.960214221),along);
    return b.x>-.236&&b.x<60.38&&b.y>=-3.447&&b.y<=1.61;
}
