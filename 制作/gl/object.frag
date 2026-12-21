#version 430
in vec3 vpos;
in vec3 itemRGB;
in vec3 vn;
in vec3 localpos;
in vec3 canopyN;
in float crown;
flat in uint vm;
flat in float tint;
flat in float leafRandom;
flat in float leafFade;
in vec2 leafUV;
uniform sampler2DArray foliage;
uniform sampler2DArray garment;
uniform sampler2D palette;
uniform vec3 eye;
uniform int subsample;
uniform int style;
uniform uint batchId;
uniform int separateGlass;
layout(location=0) out vec4 surface;
layout(location=1) out vec4 normalRaw;
layout(location=2) out vec2 basis;
layout(location=3) out vec2 objId;
float rand(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
vec4 mask(vec2 tc,uint id){
   float ch=texelFetch(palette,ivec2(int(vm),1),0).b;
   vec3 uvx=vec3(tc,ch);
   // 掠射时沿长轴增加两次采样，避免叶列退化成一条过亮细线。
   vec2 u=dFdx(tc),v=dFdy(tc);
   float px=dot(u,u),py=dot(v,v);
   float aspect=max(px,py)/max(1.e-14,min(px,py));
   vec4 q=texture(foliage,uvx,-.42);
   if(ch>=14. && aspect>4.1 && max(px,py)<.135){
       vec2 ray=px>py?u:v;
       vec2 a=px>py?u*.441:u;
       vec2 b=px>py?v:v*.441;
       vec4 left=textureGrad(foliage,uvx-vec3(ray*.234,.0),a,b);
       vec4 right=textureGrad(foliage,uvx+vec3(ray*.234,.0),a,b);
       q=mix(q,.5*(left+right),smoothstep(4.1,15.,aspect)*(1.-smoothstep(.09,.135,max(px,py))));
   }
   float pix=max(length(dFdx(tc)*512.),length(dFdy(tc)*512.));
   float blur=smoothstep(.82,22.,pix);
   float coeff=ch==2.||ch==3.?1.08:1.;
   float remain=leafFade*clamp(mix(smoothstep(.26,.71,q.a),q.a*coeff,blur),0.,1.);
   float d=fract(rand(gl_FragCoord.xy)+float(subsample)*.6180339887+leafRandom);
   if(remain<=d)discard;
   return q;
}
void main(){
  vec4 a=texelFetch(palette,ivec2(int(vm),0),0);
  uint k=uint(a.a+.5);
  vec3 n=normalize(vn);
  if(dot(n,eye-vpos)<0.&&vm!=96u)n=-n;
  vec3 albedo=a.rgb;
  if((style==1||style==2||style==3)&&((vm>=133u&&vm<=135u)||(vm>=222u&&vm<=225u))&&vpos.z<1.51){
    vec2 delta=vpos.xy-vec2(-459.25,-180.298);
    vec2 st=vec2(dot(delta,vec2(.95853,.285)),dot(delta,vec2(-.285,.95853)));
    float wet=fract(tint*.8831);
    bool inRow=st.x>-.3&&st.x<323.&&abs(abs(st.y)-(st.x<204.?16.57:11.01))<1.46;
    if(inRow&&wet<.379){
      float line=1.055+.22*fract(tint*8.832)+.018*sin(37.*vpos.x+31.*vpos.y)+.009*sin(121.*vpos.x-68.*vpos.y);
      float peel=.5+.25*sin(vpos.x*93.+133.*vpos.y+18.*vpos.z)+.25*cos(vpos.z*12.+vpos.x*42.-31.*vpos.y);
      float value=(1.-smoothstep(line-.013,line+.014,vpos.z))*((.434+.316*fract(tint*14.317))-.498*smoothstep(.662,.96,peel))*smoothstep(.075,.216,vpos.z);
      albedo=mix(albedo,vec3(.557,.592,.574)*(.912+.15*wet),max(.0,value));
    }
  }
  if(k==22u||k==24u)albedo=itemRGB;
  float fabric=.5;
  if(k==24u&&itemRGB.z<-.5){
    albedo=texture(garment,vec3(itemRGB.xy,-itemRGB.z-1.),-.25).rgb;
    int cloth=int(round(-itemRGB.z));
    vec3 r=albedo;
    float threshold=max(r.r-r.g,r.r-r.b);
    float skin=smoothstep(.052,.147,r.r-r.g)*smoothstep(.084,.202,r.r-r.b)*smoothstep(.243,.489,r.g);
    float scalp=smoothstep((cloth==2||cloth==4||cloth==7)?1.39:1.461,1.602,localpos.z);
    float hairBase=(1.-smoothstep(.21,.386,r.g))*scalp;
    if(cloth==4)hairBase=max(hairBase,smoothstep(1.526,1.593,localpos.z)*(1.-smoothstep(.388,.537,r.b)));
    if(cloth==6)skin*=smoothstep(.052,.194,r.g-r.b)*smoothstep(1.28,1.523,localpos.z);
    if(cloth==3)skin*=1.-smoothstep(.224,.417,localpos.z)*(1.-smoothstep(.786,1.04,localpos.z))*(1.-smoothstep(.171,.221,abs(localpos.y)));
    float skinShade=mix(.947,1.041,fract(tint*.9741+.354));
    albedo*=mix(vec3(1.),vec3(1.014,1.006,.998)*skinShade,skin);
    fabric=mix(.5,.029,skin);
    float neutral=1.-smoothstep(.015,.119,threshold);
    float dyeable=neutral*smoothstep(.737,.88,localpos.z)*(1.-smoothstep(1.459,1.514,localpos.z));
    float choice=fract(tint*11.829+.167);
    vec3 dye=choice<.22?vec3(.372,.52,.59):choice<.4?vec3(.737,.514,.391):choice<.62?vec3(.905,.945,.982):choice<.81?vec3(.442,.541,.497):vec3(.944,.847,.704);
    if(cloth==2||cloth==5)dye=mix(dye,vec3(1.),.49);
    if(cloth==3&&style==16)dye=vec3(.394,.519,.564);
    if(cloth==1&&style==16)dye=vec3(.915,.932,.936);
    if(cloth==5&&style==10)dye=mix(vec3(.954,.987,.946),dye,.186);
    if(cloth==3&&style==16){
        float chino=smoothstep(.052,.198,r.r-r.b)*(1.-smoothstep(.635,.759,r.b))*smoothstep(.357,.569,localpos.z)*(1.-smoothstep(.885,1.02,localpos.z));
        chino*=1.-smoothstep(.207,.249,abs(localpos.y));
        albedo=mix(albedo,vec3(.563,.595,.521)*max(.223,r.r),.651*chino);
    }
    albedo*=mix(vec3(1.),dye,dyeable);
    // 雨天鞋底和鞋帮。保留鞋面明亮区，落地边缘吸收较多天光。
    float shoe=(1.-smoothstep(.119,.183,localpos.z))*smoothstep(.32,.713,r.g);
    if(shoe>.0){
        float lone=fract(tint*12.674+.482);
        vec3 trim=mix(vec3(.71,.716,.684),vec3(.936,.935,.919),lone);
        float wear=smoothstep(.021,.058,localpos.z);
        albedo*=mix(vec3(1.),trim*(.714+.267*wear),shoe);
    }
    if(cloth==3||cloth==4||cloth==6){
        // 深色头发，留住头顶发梢亮度和肤色。按网格局部位置区分额头、鬓角和背包。
        float hair=0.;
        if(cloth==3)hair=(1.-smoothstep(.417,.522,r.g))*smoothstep(1.548,1.614,localpos.z);
        if(cloth==4)hair=smoothstep(.043,.175,r.r-r.g)*(1.-smoothstep(.276,.458,r.b))*smoothstep(1.192,1.279,localpos.z);
        if(cloth==6){
           hair=(1.-smoothstep(.124,.204,r.r-r.g))*(1.-smoothstep(.53,.65,r.g))*smoothstep(1.531,1.59,localpos.z);
           hair=max(hair,(1.-smoothstep(.171,.233,r.r-r.g))*smoothstep(1.635,1.698,localpos.z));
           float pack=smoothstep(.237,.398,r.r-r.g)*(1.-smoothstep(.076,.161,r.g-r.b))*(1.-smoothstep(1.482,1.516,localpos.z));
           // 帆布包由纯红改为带斜纹的灰褐织物。边带留原有明暗与缝线。
           float seam=1.-.41*smoothstep(.753,1.,cos(62.*(localpos.z+.14*localpos.y)))*smoothstep(.15,.221,-localpos.x);
           vec3 bag=vec3(.563,.521,.482)*(.82*r.r+.48*r.g);
           albedo=mix(albedo,bag*(.927+.073*seam),pack);
           albedo*=mix(vec3(1.),vec3(.86,.779,.692),.79*smoothstep(.083,.227,r.b-r.r));
        }
        float l=dot(r,vec3(.34,.47,.19));
        vec3 fibre=vec3(.217,.197,.192)*l+vec3(.008);
        if(cloth==4){
            // 保留原扫描的发色明暗关系。深棕的发尾随入射天光保留适量暖反光。
            fibre=vec3(.173,.134,.119)*pow(max(.035,l/.536),1.59)+vec3(.023,.022,.021);
            fibre*=.941+.154*smoothstep(1.336,1.619,localpos.z);
        }
        albedo=mix(albedo,fibre,hair);
        hairBase=max(hairBase,hair);
    }
    fabric=mix(fabric,.998,hairBase);
    if(cloth==5&&style==10){
        // 校园衬衣和背包。仅给蓝色外衣换染，绕开背带、白色内搭和五官。
        float jacket=smoothstep(.034,.149,r.b-r.r)*smoothstep(.262,.491,r.g);
        jacket*=smoothstep(.643,.791,localpos.z)*(1.-smoothstep(1.432,1.539,localpos.z));
        float gr=fract(11.335*tint+.7119);
        vec3 change=gr<.245?vec3(.918,.924,.958):gr<.557?vec3(.921,.923,.771):gr<.813?vec3(.527,.618,.681):vec3(.794,.656,.697);
        float cuff=smoothstep(.074,.188,abs(localpos.y));
        float folds=sin(71.*localpos.z+11.*localpos.y+7.*sin(19.*localpos.x+3.94*localpos.z));
        float grain=.989+.019*folds+(.021+.026*cuff)*sin(28.*localpos.z-4.17*folds+17.*localpos.x);
        grain=mix(1.,grain,1.-smoothstep(.013,.054,length(fwidth(localpos))));
        albedo*=mix(vec3(1.),change*grain,jacket);
        float seat=1.-smoothstep(.032,.239,abs(localpos.z-.913-.107*localpos.y));
        albedo*=1.-seat*.197*jacket;
        float forehead=smoothstep(1.365,1.605,localpos.z);
        albedo*=mix(vec3(1.),vec3(.981,.958,.944),forehead*skin);
    }
    if(cloth==2){
        // 裙摆窄褶接近地面的部分颜色略深，布料在小幅转身时仍沿原始经纬方向变化。
        float hem=(1.-smoothstep(.71,.874,localpos.z))*smoothstep(.17,.29,localpos.z);
        float damp=1.-smoothstep(.238,.321,localpos.z);
        float ridge=.951+.049*cos(atan(localpos.y,localpos.x+.136)*24.);
        vec3 skirt=mix(vec3(.764,.916,.92),vec3(.91,.918,1.02),fract(.549+3.817*tint));
        albedo*=mix(vec3(1.),skirt*ridge*(1.-.134*damp),hem);
    }
    // 皮肤、头发和织物保存在同一张 UV 图中。分开给光照阶段读取。
    if(cloth==1||cloth==5||cloth==7){
        float jacket=(1.-smoothstep(.221,.529,r.g))*smoothstep(.688,.81,localpos.z)*(1.-smoothstep(1.354,1.476,localpos.z));
        albedo*=mix(vec3(1.),mix(vec3(.94,1.03,1.06),vec3(1.24,1.13,1.045),fract(.217+2.42*tint)),jacket);
    }
  }
  if(vm>=158u&&vm<=164u)albedo*=mix(vec3(.924,.954,.974),vec3(1.061,1.033,1.005),fract(tint*17.13));
  float extra=k==6u?min(.978,leafRandom):leafRandom;
  if(k==24u)extra=fabric;
  if(style==20&&k==6u){
     // 草茎比一个像素窄，使用一簇叶的法线。叶背同时接受朝上散射和侧向透光。
     float top=smoothstep(-.008,.113,localpos.z);
     n=normalize(vec3(.527*n.xy,.776+.211*abs(n.z))+.135*n);
     vec3 tintGrass=mix(vec3(.339,.437,.213),vec3(.483,.573,.258),top);
     albedo=mix(albedo,tintGrass,.737)*(.933+.16*leafRandom);
     extra=1.;
  }
  basis=leafUV;
  if(k==25u||k==26u){
    basis=itemRGB.xy;
    extra=clamp(itemRGB.z*.926+.073*fract(tint*.8191),.0,1.);
    if(k==25u){
       // 叶面正反随网格法向，翻转之前保留相机所在一侧。号段不与花瓣共用。
       if(dot(vn,eye-vpos)<.0)basis.y+=2.;
       extra=itemRGB.z;
       float weight=smoothstep(.2,1.,itemRGB.z);
       float shift=fract(tint*.264+itemRGB.z*1.876);
       albedo*=mix(vec3(.731,.913,1.196),vec3(1.104,1.082,.923),shift);
       albedo*=.863+.247*weight;
       albedo=mix(albedo,vec3(.441,.536,.364),.147*(1.-shift));
    }
  }
  if(style==3&&(vm==113u||vm==115u||vm==119u)){
      float tail=smoothstep(.716,2.348,length(localpos.xy));
      float yellow=fract(.373*tint+.17*sin(3.71*localpos.x+2.*localpos.y));
      albedo*=mix(vec3(.731,.823,.733),vec3(1.229,1.16,1.083),.69*tail+.31*yellow);
      albedo*=mix(vec3(.951,1.,1.022),vec3(1.08,1.03,.896),yellow);
  }
  if(style==4&&vm==118u)albedo=mix(vec3(.329,.424,.184),vec3(.456,.517,.262),fract(.6113*tint));
  objId=vec2(batchId%256u,batchId/256u)/255.;
  if((style==14||style==15)&&k!=9u && leafFade<=fract(rand(gl_FragCoord.xy)+float(subsample)*.6180339887+leafRandom))discard;
  if(k==21u&&style==17){
    // 只为带有真实座舱的汽车透过玻璃观察。与顶棚、立柱、后车窗按实际深度相交。
    float ca=abs(dot(normalize(eye-vpos),n));
    float tau=clamp(.388+.112*ca+.091*fract(.347*tint)-.21*pow(1.-ca,3.),.095,.61);
    float sampleID=fract(rand(gl_FragCoord.xy+vec2(.375,18.31))+float(subsample)*.6180339887+leafRandom);
    if(sampleID<tau)discard;
  }
  if(k==20u){
    if(separateGlass!=0)discard;
    float fr=pow(1.-abs(dot(normalize(eye-vpos),n)),4.);
    // 玻璃面上按像素换相，避免密集覆盖率相近的整窗出现周期性格点。
    uvec2 g=uvec2(gl_FragCoord.xy);
    uint z=(g.x*17317u+g.y*13997u)^0xa78293efu;
    z^=z>>16;z*=0x7feb352du;z^=z>>15;z*=0x846ca68bu;z^=z>>16;
    float xi=fract(float(z&65535u)/65536.+float(subsample)*.6180339887+leafRandom);
    float density=abs(vpos.x+318.5)<7.8&&abs(vpos.y-57.)<11.1&&abs(n.z)<.41?.302:.23;
    if(abs(vpos.x+16.59)<16.8&&abs(vpos.y-519.68)<6.85&&vpos.z>8.18&&vpos.z<9.22&&abs(n.z)<.2)density=.349;
    if(abs(vpos.x+16.59)<29.4&&abs(vpos.y-519.68)<14.82&&vpos.z>4.881){
       vec2 rel=vpos.xy-vec2(-16.59271,519.6767);
       float x=dot(rel,vec2(.95980529,.28066671));
       float y=dot(rel,vec2(-.28066671,.95980529));
       if(y>-5.11&&y< -3.84&&((x>5.43&&x<8.93&&vpos.z<11.54)||(x> -18.89&&x<26.822&&vpos.z>12.385&&vpos.z<20.68)))
           density=vpos.z<12.385?.403:(.229+.135*fract(sin(dot(floor(vec2((x+18.11)/3.65,(vpos.z-12.235)/4.07)),vec2(37.619,113.776)))*21661.13));
    }
    if(xi>density+.78*fr)discard;
  }
  if(k==9u&&style==23){
    float sprout=smoothstep(.19,.523,localpos.z);
    float age=fract(tint*.1634);
    n=normalize(n+.221*vec3(localpos.xy,.661));
    albedo*=mix(vec3(.854,.937,.819),vec3(1.235,1.065,.934),age)*(.736+.344*sprout);
    if(vm==236u)albedo*=mix(vec3(.731,.701,.781),vec3(1.116,.992,1.171),sprout);
    extra=.536+sprout*.41;
  }else if(k==9u){
    // 使用叶柄方向和横向构造局部切平面。随每片梢叶偏转，抑制整棵同向泛光。
    vec2 Dx=dFdx(leafUV),Dy=dFdy(leafUV);
    vec3 px=dFdx(vpos),py=dFdy(vpos);
    float hand=Dx.x*Dy.y-Dx.y*Dy.x;
    vec3 across=px*Dy.y-py*Dx.y;
    vec3 along=py*Dx.x-px*Dy.x;
    vec4 leaf=mask(leafUV,vm);
    vec2 bias=leaf.gb-vec2(.5);
    vec3 outer=normalize(canopyN);
    float angle=leafRandom*6.283;
    float sideVar=sin(angle+tint);
    float randomUp=cos(angle+tint*.941);
    vec3 twist=vec3(vec2(sideVar,randomUp),.48*sin(19.7*leafRandom));
    vec3 coarse=vn*(dot(vn,outer)>.0?1.:-1.);
    n=normalize(coarse*.22+.47*outer+twist*.291+vec3(bias*2.79,(bias.x-bias.y)*1.48+.338));
    bool joint=vm>=199u&&vm<=206u||vm==211u||vm==212u;
    if(joint){
        float s=hand<.0?-1.:1.;
        vec3 U=s*across*inversesqrt(max(1.e-20,dot(across,across)));
        vec3 V=s*along*inversesqrt(max(1.e-20,dot(along,along)));
        vec3 roll=2.19*(U*bias.x+V*bias.y);
        float lightSlope=vm==204u||vm==205u||vm==206u?.67:.859;
        // 单叶上面与下面共同接受环境光。上梢曲率比冠内的下垂枝更缓。
        vec3 plate=vn*(vn.z+.133*dot(vn,outer)<.0?-1.:1.);
        vec3 leafN=normalize(.4*plate+.25*outer+vec3(.0,.0,.34*lightSlope)+roll+.177*twist);
        float res=1.-smoothstep(.173,.37,max(length(Dx),length(Dy)));
        n=normalize(mix(n,leafN,.65+.28*res));
    }
    float factor=clamp(leaf.r*1.24-.14,.01,.97);
    albedo*=mix(vec3(.653,.701,.732),vec3(1.391,1.25,1.03),factor);
    float v=fract(tint*4.912);
    float variation=fract(tint*.711);
    albedo*=mix(vec3(.834,.887,.988),vec3(1.15,1.08,.834),v)*mix(.835,1.125,variation);
    albedo*=.364+.648*sqrt(crown);
    albedo*=.947+.15*leafRandom;
    extra=clamp(.76*crown+.14*outer.z+.21*leaf.r,0.,1.);
    if(joint||vm>=213u&&vm<=219u){
        // 同一树的背光部位偏蓝绿。新叶只在少数外梢成枝出现。
        float heat=fract(.413+tint*.94673);
        float humidity=fract(.83+tint*.3173);
        float flush=smoothstep(.21,.77, .116+.296*leafRandom+.362*heat);
        float clumpLight=clamp(.513+.157*sin(localpos.x*2.23+localpos.z+tint)+.13*cos(localpos.y*2.92-.74*localpos.z),.0,1.);
        float top=smoothstep(.43,1.,crown)*.76+.24*clumpLight;
        float bud=top*mix(.038,.329,flush)*step(.42,leafUV.y);
        vec3 chlor=mix(vec3(.768,.901,1.12),vec3(.977,.951,1.097),heat);
        if(vm==204u||vm==205u||vm==206u)chlor*=vec3(.892,.94,1.04);
        if(vm==202u||vm==203u)chlor*=vec3(.948,.988,1.071);
        chlor*=mix(.891,1.108,humidity);
        // 同一模板的不同实例有不同色相。沿叶脉不产生硬边。
        float newLeaf=bud*smoothstep(.42,.88,leafUV.y)*smoothstep(.34,.86,leaf.r);
        albedo*=mix(chlor,vec3(1.167,1.061,.824),newLeaf);
        albedo*=.893+.19*clumpLight+.074*(leaf.r-.37);
        extra=clamp(extra*(.76+.075*humidity+.295*clumpLight),.17,1.);
    }
    // 仅嘉锡大道的三色修剪花带，控制远近色阶。中缝、阴面与仰光叶不同。
    if(style==15){
        float budTop=smoothstep(-.031,.14,localpos.z);
        float warm=fract(.617*tint+.141);
        vec3 colour=tint>180.?mix(vec3(.422,.488,.181),vec3(.637,.668,.305),warm):
                   (tint>80.?mix(vec3(.248,.132,.166),vec3(.483,.219,.219),warm):
                              mix(vec3(.238,.356,.152),vec3(.463,.526,.195),warm));
        albedo=colour*(.568+.361*budTop+.194*factor)*(.916+.163*leafRandom);
        vec3 tip=vn*(vn.z>0.?1.:-1.);
        n=normalize(.354*n+.44*tip+vec3(bias*.918,.214));
        extra=clamp(.34+.47*budTop+.092*factor,.2,.891);
    }
    if(style==14&&(vm==93u||vm==236u||vm==237u)){
        // 侧翼也有少量其他城市花篱。由位置限于中轴花带。
        vec2 delta=vpos.xy-vec2(99.774234,32.13108);
        float along=dot(delta,vec2(.956915,.290368));
        float across=dot(delta,vec2(-.290368,.956915));
        if(along>51.71&&along<266.881&&abs(across)<7.49){
            float block=.5+.27*sin(along*.831+across*.31)+.226*sin(across*2.71-along*1.09);
            float crown=smoothstep(.0,.119,localpos.z);
            vec3 m=vm==236u?vec3(.716,.672,.819):(vm==237u?vec3(.813,.838,.984):vec3(.935,.941,.947));
            albedo*=m*(.756+.188*block+.132*crown);
            extra*=.65+.21*crown;
            n=normalize(.674*n+vec3(.0,.0,.586));
        }
    }
  }
  if(k==14u)albedo*=.90+.19*fract(tint*5.7);
  surface=vec4(albedo,float(vm)/255.);
  normalRaw=vec4(n*.5+.5,extra);
}
