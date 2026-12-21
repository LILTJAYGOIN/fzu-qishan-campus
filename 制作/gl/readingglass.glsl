// 窗洞按整跨分配。书架、阅览长桌和卷帘在玻璃后方，采样方向取经过窗面进入室内的光线。
// 室内陈设和亮灯只按场景估计。东西向过厅、门阶以及外挑的窗扇继续使用真实网格。
void stackGlass(vec3 p,vec3 n,vec3 v,float px,float ao,float fre,float dst,int id,inout vec3 inside,inout vec3 pal,inout float coat){
    if(abs(p.y)>82.||abs(p.x-22.)>61.||p.z<.451||p.z>23.04||abs(n.z)>.39||dst>370.)return;
    vec2 b,along;bool north;
    if(!bookBlock(p.xy,b,along,north))return;
    vec2 inward=vec2(-along.y,along.x);
    float normal=dot(v.xy,inward);
    float glass=north?-1.575:-1.225;
    if(abs(b.y-glass)>.377||normal<.107||abs(dot(n.xy,inward))<.75)return;
    float row=floor((p.z-.42)/4.52);
    float edge=north?7.511:15.794503;
    if(b.x<=edge||b.x>=edge+(north?45.04414:60.128))return;
    if(north&&(row<1.||row>=4.))return;
    float pitch=north?7.50696:7.516;
    float x=b.x-edge;
    float span=floor(x/pitch);
    float left=span*pitch;
    if(north){
        const float cuts[7]=float[7](.0,7.498,15.022,22.489,29.975,37.519,45.04414);
        int bay=clamp(int(span),0,5);
        if(x<cuts[bay])bay=max(bay-1,0);
        if(x>cuts[bay+1])bay=min(bay+1,5);
        left=cuts[bay];pitch=cuts[bay+1]-left;
        span=float(bay);
    }
    float side=step(pitch*.5,x-left);
    vec2 unitKey=vec2(9.611*span+(north?31.42:6.67),row+42.);
    float use=hash(unitKey);
    float lamp=hash(unitKey*1.371);
    float windowKey=hash(unitKey+vec2(.532+side*3.12,.934));
    float rolled=hash(unitKey*.4+vec2(6.317,side+.12));
    vec2 stride=vec2(dot(v.xy,along),v.z)/max(.104,normal);
    vec2 local=vec2(x-left,p.z-.42-4.52*row);
    float width=clamp(px/max(.21,normal),.014,.57);
    // 统一到世界米，站在窗外斜看时，邻接的窄扇与固定窗共用同一房间。
    vec2 cloth=local+stride*(.182+.059*rolled+glass-b.y);
    vec2 hit=local+stride*(2.33+.547*use+glass-b.y);
    float ceiling=smoothstep(3.938-width,4.156+width,hit.y);
    float high=step(1.42,hit.y);
    float lightOn=smoothstep(.716,.867,lamp);
    float table=interval(hit.y,.941,1.098,.087+width);
    float sideView=smoothstep(-.57,.169,hit.x)*(1.-smoothstep(pitch-.169,pitch+.57,hit.x));
    float shelfPos=hit.x+.53*use;
    float longRow=interval(hit.y,.127,2.535+.378*windowKey,.115+width);
    float bookGap=interval(fract(shelfPos*.203+.71),.128,.93,.11*width);
    float rowGap=interval(fract(hit.y*2.714),.13,.87,clamp(.676*width,.023,.37));
    float paper=hash(floor(vec2(shelfPos*9.95,hit.y*2.714))+unitKey);
    float fine=1.-smoothstep(.035,.137,width);
    float stacks=longRow*bookGap*(.274+.692*use);
    vec3 color=mix(vec3(.049,.058,.069),vec3(.117,.132,.143),lamp*.67+.22*ceiling);
    color*=.624+.376*sideView;
    vec3 shelf=mix(vec3(.056,.037,.021),vec3(.071,.087,.094),windowKey)*(.241+rowGap*(.479+.517*mix(.5,paper,fine)));
    color=mix(color,shelf,.897*stacks);
    color+=table*vec3(.068,.049,.039);
    // 靠窗日光、成排条灯和收起的局部灰白卷帘。亮度随房间与天花交点变化。
    vec2 roof=vec2(local.x,.0)+vec2(stride.x,1.)*clamp((4.029-local.y)/max(.071,stride.y),.0,17.);
    float strips=interval(fract(roof.y*.309+.037),.27,.341,.042+.15*width);
    float diff=abs(mod(roof.x+.45,2.47)-1.236);
    float luminaire=(1.-smoothstep(.492-width,.693+width,diff))*strips*ceiling;
    luminaire*=smoothstep(.077,.21,stride.y)*(1.-smoothstep(5.72,7.35,roof.y));
    vec3 bulb=mix(vec3(1.,.717,.526),vec3(.765,.852,1.),.154+.704*use);
    color+=bulb*lightOn*(.048+luminaire*.97);
    float hem=.946+2.072*rolled+.021*sin(2.766*cloth.x);
    float panel=cloth.x-side*pitch*.5;
    float drop=interval(panel,.289,pitch*.5-.312,.041+width)*smoothstep(hem-width,hem+width,cloth.y);
    float stop=1.-smoothstep(.009,.057+width,abs(cloth.y-hem));
    float yarn=.742+.116*windowKey-.284*stop+.047*cos(61.3*cloth.y)*fine;
    vec3 clothTone=mix(vec3(.207,.198,.161),vec3(.157,.188,.195),rolled);
    float useShade=smoothstep(.48,.731,windowKey);
    color=mix(color,clothTone*yarn*(.713+.62*lightOn),drop*useShade);
    float amount=(1.-smoothstep(241.,370.,dst))*smoothstep(.107,.36,normal);
    float film=1.-smoothstep(.141,.39,abs(glass-b.y));
    float r=.821*amount*film;
    inside=mix(inside,color*(.481+.519*ao)*(.613+.304*use),r);
    pal*=mix(vec3(1.),mix(vec3(.95,.966,.913),vec3(1.07,1.031,.963),lamp),amount);
    coat=mix(coat,clamp(coat*.794+.028+.077*fre+.023*windowKey,.119,.899),amount);
}
