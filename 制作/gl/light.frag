#version 430
in vec2 uv;
uniform sampler2D col;
uniform sampler2D normalTex;
uniform sampler2D depth;
uniform sampler2D palette;
uniform sampler2D sky;
uniform sampler2D noiseTex;
uniform sampler2D refl;
uniform sampler2DShadow sh0;
uniform sampler2DShadow sh1;
uniform sampler2D heightTex;
uniform sampler2DArray skyVis;
uniform int domeSize;
uniform mat4 skyMat[9];
uniform mat4 inverseVP, sm0, sm1;
uniform vec3 sun, eye;
uniform vec2 texel;
uniform vec2 viewparam;
uniform vec4 config; // exposure, haze, shadow width, near width
uniform float time;
uniform int mirrorPass;
uniform int occlusion;
uniform int isOrtho;
uniform int samples;
uniform float lakeZ;
layout(location=0) out vec4 frag;
#include "environment.glsl"
const vec2 disk[12]=vec2[](
 vec2(.148,.019),vec2(-.248,.227),vec2(.047,-.42),vec2(.329,.434),
 vec2(-.608,-.102),vec2(.572,-.363),vec2(-.189,.66),vec2(-.366,-.67),
 vec2(.784,.298),vec2(-.831,.311),vec2(.376,-.846),vec2(.31,.94));
float pcf(sampler2DShadow shadowMap,vec3 st,float size,int count){
 float f=0.;
 for(int i=0;i<count;i++)f+=texture(shadowMap,vec3(st.xy+disk[i]*size,st.z));
 return f/float(count);
}
uniform sampler2D trackOcclusion;
uniform sampler2D stepsMap;
uniform sampler2DShadow actorShadow;
uniform sampler2DShadow localShadow;
uniform sampler2D localDepth;
uniform mat4 actorVP;
uniform vec4 contactPos;
uniform vec4 footPos;
#include "solar.glsl"

// 以投影深度估计光线从最先碰到的叶层穿到当前叶片的路程。间隔过大时视作遮阴。
// 只对枝梢和叶层启用。没有太阳深度的区域退回漫射，不让对楼背光处发亮。
float throughCrown(vec3 p){
    if(config.w<1.)return 0.;
    vec3 a=(sm1*vec4(p,1.)).xyz*.5+.5;
    float side=max(abs(a.x-.5),abs(a.y-.5));
    if(side>.493)return 0.;
    float tex=1./float(textureSize(shadowDepth,0).x);
    float stepN=config.w*tex;
    float flux=0.;
    float total=0.;
    for(int j=0;j<6;++j){
        vec2 t=disk[j]*clamp(.146/stepN,1.16,6.1);
        vec2 st=a.xy+tex*t;
        float h=textureLod(shadowDepth,st,0.).r;
        float diff=(a.z-h)*6200.;
        float w=j==0?1.23:.81;
        // 背景空隙仅贡献邻叶反射，真正穿过上层叶片的光随厚度衰减。
        float layer=smoothstep(-.062,.138,diff);
        float tau=exp(-.438*max(.0,diff-.096));
        flux+=w*mix(.071,1.,layer)*tau*(1.-smoothstep(3.62,6.3,diff));
        total+=w;
    }
    return flux/total*(1.-smoothstep(.386,.493,side));
}
float shadows(vec3 p,vec3 n,float ndl){
 float b=.25+.77*sqrt(max(0.,1.-ndl*ndl));
 float pixelSize=config.z/float(textureSize(sh0,0).x);
 vec3 q=(sm0*vec4(p+pixelSize*(n*b+sun*.36),1.)).xyz*.5+.5;
 float sh=1.;
 if(max(abs(q.x-.5),abs(q.y-.5))<.499)
     sh=pcf(sh0,q,1.51/float(textureSize(sh0,0).x),mirrorPass==1?4:8);
 if(config.w<1.)return sh;
 float stepN=config.w/float(textureSize(sh1,0).x);
 vec3 s=(sm1*vec4(p+stepN*(n*b+sun*.43),1.)).xyz*.5+.5;
 float m=max(abs(s.x-.5),abs(s.y-.5));
 if(m<.498){
    float f=mirrorPass==1?pcf(sh1,s,2.1/float(textureSize(sh1,0).x),5):soften(s,n,ndl,stepN);
    if(contactPos.z>.0 && p.z<6.12 && f>.003 && mirrorPass==0){
      vec3 sa=(sm1*vec4(p+.041*n+.05*sun,1.)).xyz*.5+.5;
      float farFig=pcf(actorShadow,sa,.754/float(textureSize(actorShadow,0).x),4);
      vec3 sb=(actorVP*vec4(p+.0092*n+.006*sun,1.)).xyz*.5+.5;
      float lim=max(abs(sb.x-.5),abs(sb.y-.5));
      if(lim<.494 && sb.z>.001 && sb.z<.998){
         float tex=1./float(textureSize(localShadow,0).x);
         float dd=textureLod(localDepth,sb.xy,0.).r;
         float delta=max(0.,(sb.z-dd)*248.);
         float K=clamp(.0049*delta/(66.*tex),.55,2.7);
         float occ=pcf(localShadow,sb,tex*K,8);
         farFig=mix(occ,farFig,smoothstep(.456,.494,lim));
      }
      f*=farFig;
    }
    sh=mix(f,sh,smoothstep(.394,.497,m));
 }
 return sh;
}
float nearAO(vec3 p,vec3 n,float dst){
 if(occlusion==0||mirrorPass==1||isOrtho==1)return 1.;
 float phi=6.2831853*hash(gl_FragCoord.xy+float(samples)*.574);
 vec2 dir=vec2(cos(phi),sin(phi));
 float sc=clamp(4.48/max(.001,dst*viewparam.x),5.,102.);
 float block=0.;
 int N=occlusion;
 for(int i=0;i<N;i++){
    float f=float(i+.8)/float(N);
    float r=1.3+sc*f*f;
    vec2 a=uv+texel*r*dir;
    dir=mat2(-.73737,.67549,-.67549,-.73737)*dir;
    float z=textureLod(depth,a,0.).r;
    vec3 ray=position(a,z)-p;
    float r2=dot(ray,ray);
    float dp=dot(ray,n)*inversesqrt(r2+.0001);
    block+=max(0.,dp-.08)*max(0.,1.-r2/28.)/(1.+r2*.24);
 }
 return max(.205,exp(-5.24*block/float(N)));
}
float largeAO(vec3 p,vec3 n){
 vec2 h=vec2(p.x,p.y-210.)/1850.+.5;
 if(max(abs(h.x-.5),abs(h.y-.5))>.496)return 1.;
 float a=0.;
 for(int i=0;i<6;i++){
   vec2 x=disk[i+4]*14.+n.xy*5.;
   float high=(.5-textureLod(heightTex,h+x/1850.,0.).r)*1600.+50.;
   a+=smoothstep(.0,12.,high-p.z)*(.65+.35*n.z);
 }
 return 1.-a*.081;
}
float openness(vec3 pos,vec3 n){
 if(domeSize==0||isOrtho==1)return 1.;
 float depth=0.;
 float sum=0.;
 float dz=1830./float(domeSize);
 for(int j=0;j<9;j++){
   mat4 S=skyMat[j];
   vec3 d=normalize(vec3(-S[0][2],-S[1][2],-S[2][2]));
   float weight=max(.04,dot(d,n));
   if(weight<.055)continue;
   vec3 loc=(S*vec4(pos+n*(.16+dz*.72)+d*dz*.71,1.)).xyz*.5+.5;
   if(max(abs(loc.x-.5),abs(loc.y-.5))>.495)continue;
   vec2 t=loc.xy*float(domeSize)-.5;
   ivec2 p=ivec2(floor(t));
   vec2 f=fract(t);
   vec4 vis=vec4(texelFetch(skyVis,ivec3(p,j),0).r,texelFetch(skyVis,ivec3(p+ivec2(1,0),j),0).r,
       texelFetch(skyVis,ivec3(p+ivec2(0,1),j),0).r,texelFetch(skyVis,ivec3(p+ivec2(1,1),j),0).r);
   vec4 block=smoothstep(vec4(.04),vec4(1.3),4250.*(loc.z-vis));
   float factor=mix(mix(block.x,block.y,f.x),mix(block.z,block.w,f.x),f.y);
   sum+=weight;
   depth+=factor*weight;
 }
 return 1.-depth/max(sum,.03);
}
float grid(float c,float halfwidth,float px){
 float d=abs(fract(c+.5)-.5);
 return (1.-smoothstep(max(0.,halfwidth-px*.5),halfwidth+px*.5,d))*min(1.,halfwidth*2./max(.00001,px))*(1.-smoothstep(.41,.96,px));
}
#include "wing.glsl"
#include "surfaces.glsl"
#include "bounce.glsl"
#include "weather.glsl"
#include "hillside.glsl"
#include "waves.glsl"
#include "lotus.glsl"
#include "foyers.glsl"
#include "lobby.glsl"
#include "vestibule.glsl"
void main(){
 float z=textureLod(depth,uv,0.).r;
 vec3 p=position(uv,z);
 vec3 v=normalize(p-eye);
 if(z>=.99999999) {
   frag=vec4(env(v,.8),1.);
   return;
 }
 vec4 normalSample=textureLod(normalTex,uv,0.);
 vec3 n=normalize(normalSample.xyz*2.-1.);
 float fill=normalSample.w;
 vec4 surface=textureLod(col,uv,0.);
 int id=int(surface.a*255.+.5);
 vec4 m=texelFetch(palette,ivec2(id,0),0);
 int k=int(m.a+.5);
 vec2 rm=texelFetch(palette,ivec2(id,1),0).rg;
 vec3 alb=pow(max(vec3(.001),surface.rgb),vec3(2.16));
 float dst=length(p-eye);
 float px=isOrtho==1?viewparam.x:dst*viewparam.x;
 float lod=clamp(log2(max(.001,px)*128.),0.,9.);
 float facing=max(.0,-dot(n,v));
 vec2 walls=vec2(dot(p.xy,normalize(vec2(-n.y,n.x)+.000001)),p.z);
 if(abs(n.z)>.7)walls=p.xy;
 if(id==96)walls=p.xy+vec2(.193,.372)*p.z;
 // 大直径拱肋和弧形石盘用固定原点，避免光滑法线沿曲面转动时把纹理挤成直条。
 if(id==248)walls=p.xy-vec2(131.48,42.19)+vec2(.413,.819)*p.z;
 if(id==106)walls=p.xy-vec2(99.77423,32.13108)+vec2(.521,.681)*p.z;
 if(id==60||id==239||id==240)walls=p.xy+vec2(.261,-.172)*p.z;
 if(k==18||id==242){
   vec2 st=p.xy-vec2(478.10398,147.53832);
   walls=vec2(dot(st,vec2(-.2903682,.956915)),p.z);
 }
 float ao=nearAO(p,n,dst);
 float vis=1.;
 if(k!=7 && k!=10){
    if(domeSize>0 && isOrtho==0){
       vis=openness(p,n);
       ao*=mix(.29,1.06,vis)*(.83+.17*largeAO(p,n));
    }else ao*=largeAO(p,n);
 }
 float rough=rm.x;float metal=rm.y;
 float nl=max(0.,dot(n,sun));float wet=0.;
 vec2 loc=p.xy;
 vec3 rnd=noise3(walls/8.,lod);
 float lr=fb(walls/21.,max(.0,lod-1.2));
 vec2 face=textureLod(surfaceUV,uv,0.).rg;
 float film;
 vec3 Ng=n;
 float veinDensity=.0;
 if(k==25||k==26){ lotusLeaf(k,p,face,fill,alb,n,rough,facing,px,veinDensity);film=.0; }
 else if(k!=3&&k!=7&&k!=9&&k!=11&&k!=14&&k!=16&&k!=24)surfaceDetail(p,alb,n,rough,wet,film,ao,id,k,px,lod,v,walls,face,rnd,lr);
 else film=0.;
 if(id==248 || (k==8 && p.z<.4 && p.z>-1.32)){
    // 钢管采用喷漆表面。湿锈沿重力方向下行，靠近拱脚有水位线和藻迹。
    vec2 pq=p.xy-vec2(131.48,42.19);
    vec2 bridgeLocal=vec2(dot(pq,vec2(.956915,.290368)),dot(pq,vec2(-.290368,.956915)));
    if(id==248 || (abs(bridgeLocal.x)<21.&&abs(bridgeLocal.y)<22.)){
        vec2 coarse=vec2(bridgeLocal.x+bridgeLocal.y*.874,p.z-.011*bridgeLocal.y);
        float dirt=gnoise(coarse/vec2(2.4,18.61),lod-.45);
        float run=fb((coarse+34.67)/vec2(7.,31.),lod-.88);
        float wetBase=1.-smoothstep(-1.151,-.846,p.z+.35*(dirt-.513)+.27*(run-.51));
        vec2 zt=vec2(dot(bridgeLocal,vec2(.973,.787))-.016*p.z,p.z);
        float drips=fb(zt/vec2(1.814,52.),max(0.,lod-.54));
        float cloud=gnoise((zt+13.6)/vec2(18.5,31.),max(0.,lod-.964));
        float streaks=smoothstep(.518,.782,drips*.517+run*.324+cloud*.263);
        if(id==248){
           vec2 projectSteel=bridgeLocal+vec2(.37,.691)*p.z;
           float salt=fb(projectSteel*.069,max(.0,lod-.38));
           float rust=fb(coarse/vec2(3.841,16.17),max(.0,lod-.735));
           float age=smoothstep(.42,.713,rust*.54+.46*salt);
           alb*=vec3(.847,.816,.765)*(.855+.121*lr+.085*run+.076*cloud);
           float baseDrip=smoothstep(.171,.793,-n.z)*smoothstep(.162,.665,drips);
           float seam=fb(coarse*vec2(.28,.293),max(.0,lod-.417));
           vec3 enamel=mix(vec3(.969,1.,1.068),vec3(.591,.527,.486),streaks*.458+baseDrip*.277);
           alb*=enamel*(.903+.131*seam+.11*(salt-.421));
           alb=mix(alb,alb*vec3(.782,.697,.584),age*.371*smoothstep(.05,.75,-n.z));
           alb=mix(alb,vec3(.095,.061,.043),smoothstep(.65,.853,drips*.41+seam*.21+cloud*.38)*.487);
           alb=mix(alb,alb*vec3(.73,.705,.653),smoothstep(.628,.872,dirt+.219*run)*.32);
           float drop=gnoise(coarse/vec2(4.3,12.11),lod);
           rough=clamp(.214+.197*streaks+.079*drop+.128*(1.-n.z),.194,.68);
           float runout=smoothstep(.528,.729,drips+.09*(salt-.45))*(.89-.41*n.z);
           alb=mix(alb,alb*vec3(.692,.727,.764),runout*.59);
           rough*=1.-.38*runout;
           n=normalize(n+.0086*(rnd-.5));
        }else{
           alb*=mix(vec3(1.),vec3(.783,.751,.698),smoothstep(.53,.789,.62*dirt+.324*run)*.825);
           alb*=.797+.39*lr;
           float edge=1.-smoothstep(.018,.184,min(abs(p.z+.31),abs(p.z-.022))+.077*(drips-.54));
           float patina=min(1.,.321*streaks+.28*edge*cloud+.59*streaks*edge);
           alb*=mix(vec3(1.),vec3(.479,.428,.3),patina*smoothstep(.01,.47,1.-n.z));
           alb*=mix(1.,.632+.288*cloud,1.-smoothstep(-1.21,-.394,p.z));
           float height1=p.z+(cloud-.5)*.218+.056*(drips-.627);
           float line1=1.-smoothstep(.021,.089,abs(height1+1.054));
           alb=mix(alb,vec3(.036,.049,.024),line1*.73);
        }
        alb=mix(alb,alb*vec3(.44,.572,.342),wetBase);
    }
 }
 // 环形石材及晷针。用真实针杆的距离、立体角和指向补足小构件近距离的天光遮蔽。
 vec2 disp=p.xy-vec2(99.77423,32.13108);
 float rho=length(disp);
 if(rho<4.783 && p.z<2.58 && p.z>.109 && k==8){
    vec3 locP=vec3(dot(disp,vec2(.956915,.290368)),dot(disp,vec2(-.290368,.956915)),p.z-1.322);
    float h=locP.z+.222*locP.x;
    vec3 startP=vec3(.0,.0,.141);
    vec3 rayP=vec3(.761,2.508,1.304);
    vec3 delta=locP-startP;
    float tip=sat(dot(delta,rayP)/dot(rayP,rayP));
    vec3 occ=rayP*tip-delta;
    float l=max(.0,length(occ)-.073);
    float base=1.-smoothstep(.091,.246,length(delta));
    float shadePin=min(.698,.518*exp(-l*8.65)+.301*base+.105*exp(-l*1.68));
    float stoneRing=1.-smoothstep(.001,.089,min(abs(rho-.39),min(abs(rho-2.024),min(abs(rho-2.865),abs(rho-3.498)))));
    float ledge=1.-smoothstep(.022,.175,min(abs(rho-3.741),abs(rho-3.64)));
    float tab=.066*(1.-smoothstep(.006,.093,abs(h-.114)));
    float under=min(.62,.273*stoneRing+.48*ledge+tab);
    ao*=max(.21,1.-under-shadePin);
    alb*=1.-.23*under-.177*shadePin;
    if(id==106){
       vec2 xy=locP.xy;
       float ang=atan(xy.y,xy.x+1.e-6);
       vec2 mapped=mix(xy,vec2(ang*rho,h),1.-smoothstep(.37,.815,n.z));
       // HG03 中的浅灰色芝麻粒、粉灰石英，位于物体坐标内，移动时不游走。
       float width=px*(1.+.24/max(.17,facing));
       vec3 fine=noise3(mapped*.233,max(0.,log2(163.*width)));
       float cloud=fb(.027*mapped+.78,lod);
       float stainVar=fb(.353*mapped+.233,lod);
       float flecks=.56*(fine.b-.5)+.42*(fine.g-.5)+.31*(fine.r-.5);
       float flakes=1.-smoothstep(.072,.354,fine.b+.068*(fine.g-.5));
       float crystal=fb(.117*mapped+vec2(.041,.31),max(0.,lod-.667));
       float eroded=.53*cloud+.47*crystal;
       float grains=clamp(1.+(.544+.716*smoothstep(.29,.731,eroded))*flecks-.167*flakes+.189*(cloud-.5),.482,1.419);
       float joint=abs(fract((ang+.122173)*1.90986+.5)-.5)*.523599*rho;
       float rim=(1.-smoothstep(.023,.103,abs(h-.078)))*smoothstep(3.46,3.546,rho);
       float weld=(1.-smoothstep(.0031,.049+.079*stainVar,joint))*smoothstep(2.633,2.79,rho);
       float blacken=1.-smoothstep(.017,.105+.083*stainVar,min(abs(rho-2.857),abs(rho-3.524)));
       float worn=weld*(.033+.394*smoothstep(.271,.686,stainVar))+.32*blacken*(.31+stainVar);
       float sector=floor((ang+.122173)*1.909859);
       float tile=hash(vec2(sector,step(2.831,rho)));
       float diffuse=.687+.391*cloud+.174*crystal+.119*tile;
       alb=mix(alb,vec3(.478,.414,.396)*diffuse,.687);
       float flake=smoothstep(.482,.796,stainVar+.134*(cloud-.423));
       alb*=mix(vec3(.982,.973,.991),vec3(1.051,1.019,.973),flake);
       alb*=mix(1.,.887,weld*(.32+.68*tile));
       alb*=vec3(.986,1.,1.044)*grains*(1.-min(.472,worn));
       alb=mix(alb,alb*vec3(.869,.873,.885),rim);
       rough=clamp(.631-.24*stainVar+.127*fine.g-.08*blacken,.292,.748);
       n=normalize(n+(fine-.5)*.078*(1.-smoothstep(.007,.027,width)));
       // 斜面文字阴刻底部。低端更易积水，干处露灰白麻石。轮廓由真实字槽决定。
       if(rho>2.869 && rho<3.527 && h<-.0045 && h>-.026){
          float arc=rho-3.217;
          float wetInk=smoothstep(.009,.128,arc+.041*(cloud-.52)+.096*(stainVar-.456)+.021*sin(79.*ang));
          ao=mix(ao,.937,(1.-wetInk)*.834);
          alb=mix(alb*vec3(.982,.943,.932),vec3(.115,.077,.063)*grains,wetInk*.923);
          rough=mix(rough,.194,wetInk);
          ao=mix(ao,.334,wetInk*.673);
          wet=.0;
       }
    }
 }
 nl=max(.0,dot(sun,n));
 if(k==14)apartment(alb,n,id,walls,face,px,p,nl);
 float horizon=1.;
 if(k==10&&id==96){
    hillside(alb,n,ao,p,px,horizon);
    nl=max(.0,dot(n,sun));
 }
 vec3 R=reflect(v,n);
 vec3 H=normalize(sun-v);
 float nh=sat(dot(n,H));
 float fresnel=.036+.964*pow(sat(1.-facing),5.);
 if(id==113||id==115||id==119){k=9;fill=.812;rough=.592;}
 float shade=1.;
 if(nl>.0||k==9||k==25||k==26||k==24)shade=shadows(p,Ng,nl);
 float soft=max(0.,.48+.53*n.z);
 vec3 amb=mix(vec3(.232,.181,.151),vec3(.413,.591,.784),soft);
 vec3 sunshine=vec3(3.52,2.138,1.101)*cloudshade(p);
 vec3 direct=sunshine*nl*shade;
 if(k==9){
   float nd=dot(n,sun);
   // 薄叶双面透射并保留枝芯自身遮挡和叶表反光。逆光透射随视线和太阳夹角变化。
   float backlit=pow(max(.0,dot(sun,v)),3.);
   float dl=.19+.635*sat(.65*nd+.4);
   float trans=(.1+1.43*backlit)*sat(.22-.75*nd);
   vec3 through=vec3(1.07,1.46,.56)*trans;
   direct=sunshine*shade*(vec3(.91,.96,.93)*dl+through)*(.55+.57*fill);
   amb=mix(vec3(.125,.144,.103),vec3(.449,.624,.751),.61+.3*n.z)*(.69+.44*fill);
   alb*=vec3(.864,.736,.665)*(.71+.52*lr);
   ao=mix(ao,.692,.252);
   if(id>=213&&id<=219)ao=mix(ao,.91,.17);
   if(id>=199&&id<=221){
       float seep=throughCrown(p);
       float tip=smoothstep(.37,.96,fill);
       float young=id>=213&&id<=219?.866:.513;
       float leafage=fb(p.xy*.48+vec2(.126,-.208)*p.z,max(.0,lod-.98));
       float scattering=seep*(1.-.721*shade)*(.46+.54*tip)*(.321+.817*backlit);
       direct+=sunshine*vec3(.714,1.57,.424)*scattering*(.314+.241*young+.22*leafage);
       amb*=mix(vec3(1.09,1.042,1.093),vec3(1.342,1.169,1.088),tip);
       alb*=mix(vec3(.962,.997,1.035),vec3(1.206,1.059,.871),smoothstep(.392,.796,leafage+.127*young));
       ao=mix(ao,.751,.064+.083*tip);
       if(id<=206||id>=211&&id<=219){
           // 湿暗冠心从侧向接收天空反射。叶片在空隙处有小面积斜阳，不整团抬黄。
           float low=sat((.924-fill)*1.13);
           float edge=smoothstep(.48,.944,fill);
           vec3 returning=mix(vec3(.107,.132,.188),vec3(.152,.168,.184),shade);
           amb+=returning*(.231+.694*low+.294*vis);
           direct*=mix(vec3(.911,.951,.995),vec3(1.076,1.034,1.092),edge);
           alb*=vec3(.977,1.062,1.027);
       }
       if(id==220||id==221){
           // 柳叶下层朝水面，接受天光与水面反射
           float skyReturn=.5+.5*sat(-n.z);
           float lower=smoothstep(-.348,1.64,p.z)*(1.-smoothstep(2.5,7.89,p.z));
           amb+=vec3(.096,.126,.103)*skyReturn*(.454+.786*lower);
           ao=mix(ao,.801,.106+.207*lower);
       }
   }
   if(id==113||id==115||id==119){
      float skim=pow(sat(dot(v,sun)),2.);
      float back=sat(-nd+.152);
      float dotL=.145+.193*back+.074*skim;
      direct+=sunshine*shade*back*vec3(.521,.884,.166)*dotL;
      ao=mix(ao,.766,.28);
      amb*=vec3(1.168,1.173,1.065);
      float lightEdge=pow(1.-clamp(facing,.0,1.),1.8);
      float blades=smoothstep(2.5,5.6,p.z)*(1.-smoothstep(11.,15.,p.z));
      float tipSeep=throughCrown(p)*blades;
      amb+=vec3(.084,.127,.128)*blades;
      direct+=sunshine*vec3(.388,.653,.233)*(.169+.287*skim+.121*lightEdge)*tipSeep;
      ao=mix(ao,.851,.168*blades);
   }
 }
 if(k==25||k==26){
   float back=pow(max(.0,dot(sun,v)),3.);
   float trans=(.353+.769*back)*max(.0,-dot(n,sun))*(1.-veinDensity);
   vec3 scatter=k==25?vec3(1.025,1.183,.522):vec3(1.127,.848,.672);
   direct=sunshine*shade*(vec3(.021+.759*nl)+scatter*trans)*(k==26?.817:.943);
   amb=mix(vec3(.168,.212,.137),vec3(.455,.637,.765),.59+.34*n.z);
   if(k==25&&face.y>1.3)amb+=vec3(.043,.051,.031)*(1.-veinDensity);
   ao=mix(ao,.732,.177);
 }
 if(id==118 && p.z<.265){
    float turn=pow(max(.0,dot(sun,v)),2.);
    amb=mix(amb,vec3(.353,.449,.323),.7);
    float wetStem=1.-smoothstep(-1.249,-1.184,p.z);
    alb*=mix(vec3(.978,.95,.871),vec3(.448,.521,.368),wetStem);
    rough=mix(.611,.242,wetStem);
    direct=sunshine*shade*(.102+.429*nl+.152*turn);
    ao=mix(ao,.663,.431);
 }
 vec4 gather=vec4(.0);
 if(k!=7&&k!=10&&k!=14&&k!=3&&k!=11)gather=diffuseBounce(p,Ng,dst);
 vec3 skyBounce=amb*(.925*ao+.107)*(1.-.344*gather.w);
 vec3 objBounce=gather.rgb*mix(.42,.81,ao)*.564;
 if(k==9){
    objBounce*=.417;
    skyBounce*=.882;
    if(id==236){
       if(distance(p.xy,vec2(99.77423,32.13108))<14.632&&p.z<1.381){
           // 日晷花池的暗酒红色木本叶缘。蜡质厚、叶背比薄叶少透光。
           float vigor=fb(p.xy*.081,max(.0,lod-.981));
           alb*=mix(vec3(.341,.779,.817),vec3(.727,.963,1.127),vigor);
           direct*=.723;
           skyBounce*=vec3(1.029,1.18,1.045);
       }else{
           alb*=vec3(1.54,1.35,1.316);
           skyBounce*=1.24;
       }
    }
    // 校门花池的深色不是同一层红。下部叶龄更长，叶背偏紫褐，上缘新梢反光。
    if(id==236&&distance(p.xy,vec2(-343.29397,128.06105))<22.8){
        vec2 delta=p.xy-vec2(-343.29397,128.06105);
        vec2 bed=vec2(dot(delta,vec2(-.28451734,.95867089)),dot(delta,vec2(-.95867089,-.28451734)));
        float edge=smoothstep(.885,1.609,p.z);
        float bud=fb(p.xy*.288+.046*p.z,max(.0,lod-.619));
        float red=smoothstep(.421,.661,.258*lr+.68*bud+.095*edge);
        vec3 violet=mix(vec3(.331,.577,.946),vec3(.713,.933,1.18),red);
        alb*=mix(violet,mix(vec3(.424,.912,1.156),vec3(.964,1.175,1.145),red),edge);
        direct*=.831;
    }
    if(id==237){
       float wetHedge=fb(p.xy/23.,max(0.,lod-1.97));
       float amount=clamp(.41+.936*wetHedge+.24*(lr-.52),.25,1.);
       alb*=vec3(.63,.854,1.289)*(.61+.54*amount);
       skyBounce*=1.18;
       objBounce*=1.077;
    }
    direct*=.818;
 }
 if(k==6&&fill>.9999&&p.z<.62&&id!=60){
    float scatter=clamp(.29+.721*ao,.0,1.);
    skyBounce=mix(skyBounce,vec3(.453,.606,.733)*(.547+.54*scatter),.714);
    direct=direct*.79+sunshine*vec3(.231,.351,.114)*max(.0,-dot(sun,v))*shade;
 }
 // 水边的开阔天空。湖边约 20 m 的树下侧光按实际空旷水域、坡向、入射余弦衰减。
 // 五个方向由水面距离场取样，岸线改动后跟随变化。树根和枝杈接触遮蔽继续参与。
 if((k==9||k==6||k==12||id==80)&&p.z<10.2&&p.z>-1.24&&distance(p.xy,vec2(99.77423,32.13108))<86.){
    vec2 to=(p.xy-vec2(.0,205.))/1536.+.5;
    vec2 ray=vec2(.962,-.273);
    float clarity=.0;float openwater=.0;
    for(int i=0;i<5;i++){
        vec2 farPair=textureLod(basin,to+ray*(21.5/1536.),0.).rg;
        float nearby=textureLod(basin,to+ray*(8.7/1536.),0.).r;
        float weight=(.783*nearby+.747*farPair.x)*smoothstep(.0,.411,farPair.y);
        float diffuse=max(.0,dot(n,vec3(.917*ray,.398)));
        clarity+=weight*(.28+.72*diffuse);
        openwater+=weight;
        ray=mat2(.309017,.951057,-.951057,.309017)*ray;
    }
    float access=smoothstep(.049,1.697,openwater)*(1.-smoothstep(5.006,10.137,p.z));
    vec3 side=mix(vec3(.113,.154,.186),vec3(.268,.233,.164),max(.0,dot(n,sun)));
    skyBounce+=access*side*(.27+.836*clarity)*(.167+.833*ao);
    if(k==9){
        vec3 thru=vec3(.191,.227,.094)*(.358+.67*lr);
        objBounce+=access*thru*max(.0,-dot(n,v))*sat(.31+.724*ao);
    }
 }
 vec3 light=alb*(skyBounce+objBounce+direct*mix(.78,1.,ao));
 if(k==24){
    float skin=1.-smoothstep(.079,.481,fill);
    float hair=smoothstep(.54,.939,fill);
    float cloth=1.-skin-hair;
    float edge=pow(1.-clamp(facing,.0,1.),3.7);
    // 保留贴图上的五官、发缝和衣褶。明暗交界的皮下散射只作用于暖色皮肤区域。
    float nd=dot(n,sun);
    float diffus=max(.0,(nd+.27)/1.27);
    float transmitted=pow(sat(dot(v,sun)),2.14)*max(.0,-nd);
    vec3 bounce=vec3(.135,.101,.068)*(.671-.449*n.z)*(.44+.56*ao);
    vec3 baseSkin=alb*(skyBounce+objBounce+bounce+sunshine*shade*mix(vec3(nl),vec3(diffus),vec3(.68,.43,.31))*(.791+.21*ao));
    baseSkin+=sunshine*shade*(vec3(.082,.036,.018)*transmitted*.718+.028*pow(nh,38.)*sat(nl*4.));
    baseSkin+=vec3(.008,.011,.014)*(.15+.87*max(n.z,.0))*ao;
    light=mix(light,baseSkin,skin*.92);
    // 湿发高光沿发丝切向拉长，背光边缘保持低亮度。
    vec3 aim=normalize(vec3(.183,.096,1.)-n*dot(n,vec3(.183,.096,1.))+vec3(.00011));
    float lobe=pow(sat(1.-abs(dot(aim,H)-.109)),8.5)*pow(nh,7.);
    vec3 hairLight=(.021*skyBounce+.011*vec3(1.,.894,.812)*max(n.z,.0))*(.598+.402*ao);
    hairLight+=(.029*lobe+.013*pow(nh,23.)+.006*edge)*shade*sunshine;
    light+=hair*hairLight;
    light+=cloth*(alb*bounce*.266+.0096*edge*(skyBounce+objBounce)+.0041*pow(nh,9.)*shade*sunshine);
 }
 if(id==17&&p.z>10.&&distance(p.xy,vec2(359.45,257.39))<92.||
    id==100&&p.z>88.&&distance(p.xy,vec2(359.45,257.39))<21.){
    // 乳白烤漆板和红色表层的微弱环境反射。受光面上方的天光偏冷，底部映到林带。
    float optic=.017+.142*fresnel;
    float L=max(.0,nl);
    float sheen=pow(nh,53.)*.189;
    vec3 topColor=min(vec3(1.71),env(R,5.1));
    topColor=mix(vec3(.119,.163,.132),topColor,smoothstep(-.31,.142,R.z));
    light+=topColor*optic*ao+sheen*sunshine*(.26+.61*L)*shade;
 }
 float shiny=pow(nh,mix(240.,5.,rough))*(1.-rough)*(k==9?.054:.092);
 if(k==12&&p.z>.11&&p.z<9.23&&((id>=133&&id<=135)||(id>=222&&id<=225))){
    float barkView=smoothstep(.022,.619,1.-nl*shade);
    float wetgrain=fb(walls*vec2(.763,.096),max(.0,lod-1.41));
    float bounce= (.122+.17*wetgrain)*(.242+.758*ao);
    light+=alb*vec3(1.037,1.181,1.26)*bounce*barkView;
    light+=vec3(.004,.0049,.0061)*wetgrain*smoothstep(.0,1.86,p.z)*(1.-facing*.71);
 }
 if(k==9){
    float w=pow(sat(dot(reflect(v,n),sun)),41.);
    light+=vec3(.021,.025,.021)*shade*w*(.82+lr);
    light+=vec3(.012,.017,.023)*fresnel*fill*ao;
    if(id>=199&&id<=221){
        float wetWax=smoothstep(.344,.71,lr*.577+fill*.398);
        float exposure=sat(.269+.766*R.z);
        float amount=(.008+.028*fresnel)*(.168+.621*wetWax)*exposure*ao;
        light+=min(vec3(.841,.947,1.023),env(R,3.251))*amount;
        float gloss=pow(sat(dot(R,sun)),133.);
        float scatterWax=pow(sat(dot(R,sun)),20.);
        light+=sunshine*shade*(.093*gloss+.0135*scatterWax)*wetWax;
        light+=min(vec3(.7,.78,.86),env(R,2.632))*.012*wetWax*exposure*fill*ao;
    }
 }
 light+=shiny*shade*sunshine*sat(nl*3.);
 if(k==10&&id==96){
    vec3 skyFill=vec3(.29,.423,.611)*(.525+.44*n.z);
    light=alb*(skyFill*ao+sunshine*nl*horizon*.947);
 }
 if((k==9||k==14)&&dst>562.)beyond(p,dst,alb,k,id,light);
 if(k==14){light*=vec3(.814,.864,.954)*(.85+.19*lr);}
 if(k==3||k==16||id==127||id==128){
   light=glazing(p,n,v,alb,face,fill,id,px,dst,ao,shade,fresnel,rough,vis,lr,k==11);
 }else if(k==21 || (id>=158&&id<=164)){
   vec3 world=traceGlass(p,n,R,dst,.21,.0);
   vec3 optical=min(vec3(2.12),world)*(.79+.21*vis);
   if(k==21){
     // 热反射膜随掠射角变亮，保留暗部，不调用建筑室内贴面
     light=light*.284+optical*(.171+.596*fresnel)*vec3(.764,.902,1.);
   }else{
     light=light*.854+optical*(.046+.292*fresnel)*(.576+.424*ao);
   }
   light+=sunshine*shade*pow(max(.0,dot(R,sun)),644.)*.53;
 }else if(k==22){
   light+=mix(vec3(.047,.057,.056),min(vec3(1.72),env(R,4.12)),smoothstep(-.19,.21,R.z))*(.021+.093*fresnel)*ao;
 }else if(k==20){
    vec3 envGlass=mix(vec3(.076,.114,.122),min(vec3(.852),env(R,2.47)),smoothstep(-.05,.21,R.z));
    light=mix(light*.41,envGlass*(.58+.25*ao),.56+.384*fresnel);
 }else if(k==17){
    vec2 rel=p.xy-vec2(452.7419,139.23629);
    float across=dot(rel,vec2(-.290368,.956915));
    float ahead=dot(rel,vec2(.956915,.290368));
    float slide=1.179*p.z-.376*ahead;
    float wetline=fb(vec2(.036*across,.016*slide),lod-1.21);
    float flow=fb(vec2(.104*across,.062*(slide+1.49*time)),lod-.861);
    float glare=gnoise(vec2(.193*across,.226*(slide+.814*time)),lod-.684);
    vec3 water=normalize(vec3(.9569,.29037,.491)+vec3(glare-.5,wetline-.49,flow-.5)*.716);
    vec3 shiny=reflect(v,water);
    vec3 cloud=min(vec3(2.14),env(shiny,3.891))*smoothstep(-.21,.46,shiny.z);
    float luster=pow(.71*flow+.29*wetline,4.)*(.727+.321*glare);
    float banded=.908+.17*cos((p.z-.336)*127.707);
    float chain=.47*flow+.371*glare+.32*wetline;
    light=(vec3(.013,.015,.013)*(.88+.33*wetline)*(.46+.72*ao)+(.233+.31*shade)*luster*.066*min(cloud,vec3(1.64)))*banded;
    light+=vec3(.118,.141,.147)*smoothstep(.596,.84,glare*.741+flow*.26)*smoothstep(.263,.646,wetline);
    light+=vec3(.042,.053,.051)*smoothstep(.531,.91,chain)*smoothstep(.25,.821,flow);
    light+=vec3(.024,.028,.027)*smoothstep(.205,.289,flow)*smoothstep(.978,1.032,n.z)*(.67+.53*glare);
    light+=max(vec3(0.),sunshine)*pow(max(0.,dot(shiny,sun)),46.)*shade*.451;
    if(p.z>2.647&&abs(across)<8.53&&ahead<-.017&&ahead> -1.58){
       // 镜头掠过檐口时可见两列小水帽。水帘在落点断开，反光随法向。
       float crest=smoothstep(2.647,2.931,p.z);
       vec3 rearSky=min(vec3(1.46),env(reflect(v,n),3.32));
       vec3 foam=vec3(.473,.571,.603)*(.146+.223*glare+.116*shade);
       float fres=pow(1.-abs(dot(v,n)),3.);
       light=mix(light,foam+rearSky*(.097+.218*fres),.43+.397*crest);
       light+=.031*wetline+.034*sin(14.67*time+19.*p.z+across)*sin(12.4*ahead);
    }
    if(n.z>.98 && p.z<.31)light+=mix(vec3(.027,.031,.028),min(vec3(.514),env(R,2.92)),.36+.14*glare)*(.378+.341*ao);
 }else if(k==19){
   vec3 dir=reflect(v,n);
   vec3 skyLight=mix(vec3(.55,.61,.654),env(dir,4.71),.34);
   float under=clamp(.1+.96*ao,.0,1.);
   if(id==242){
      // 金箔有冷暖分区。散射和高光跟随环境、笔画朝向及其前方遮蔽。
      vec3 normalAxis=vec3(.956915,.29036818,.0);
      float turn=sat(dot(n,normalAxis));
      float wav=fb(walls*vec2(.31,.47),lod);
      float t=dir.z+(.158*(wav-.5))+.077*(lr-.5);
      vec3 high=mix(vec3(.198,.186,.14),min(vec3(1.67),env(dir,3.88)),smoothstep(-.18,.046,t));
      float burnish=.8+.17*wav+.117*lr;
      vec3 alloy=vec3(.889,.534,.172);
      light=light*.352+alloy*burnish*(vec3(.362,.255,.115)+high*.632)*(.77+.29*under)*mix(.37,1.24,turn);
      light+=vec3(.412,.173,.021)*(.136+.649*wav)*turn*under;
      light*=.72+.48*wav+.11*(rnd.x-.5);
   }else if(id<244){
     light=alb*(vec3(.762,.68,.491)+.94*skyLight)*(.884+.29*lr)*(.62+.38*under)+.49*light;
     if(distance(p.xy,vec2(452.7419,139.23629))<20.7)light*=(.274+.207*lr)*(.673+.37*max(dot(n,vec3(.956915,.290368,.0)),.0));
   }
   else if(id==244&&distance(p.xy,vec2(-16.59271,519.67670))<5.2&&abs(p.z-7.61)<.58){
      // 入口室外屏。低频亮度来自箱体小差别，高频模组缝在远景按像素足迹衰减。
      vec2 st=vec2(dot(p.xy-vec2(-16.59271,519.67670),vec2(.95980529,.28066671))+2.788,p.z-7.129);
      vec2 tile=st/vec2(.791,.32);
      float seam=max(grid(tile.x,.009,px/.791),grid(tile.y,.011,px/.32));
      float panel=hash(floor(tile));
      float lit=mix(.873,1.097,panel)*(.756+.319*smoothstep(.0,.57,st.y));
      vec3 led=alb*vec3(.864,.413,.193)*(.891+.211*sat(abs(dot(n,v))))*lit*(1.-.503*seam);
      light=led+light*.216+skyLight*vec3(.056,.027,.023)*(.55+.56*lr)*under;
   }
   else light=alb*(vec3(.675,.32,.135)+.52*skyLight)*(.76+.24*under)+.375*light;
 }else if(k==25||k==26){
   vec3 filmLight=mix(vec3(.054,.081,.062),min(vec3(1.238),env(R,4.315)),smoothstep(-.31,.36,R.z));
   float gloss=clamp(.022+.187*fresnel+.062*(1.-rough),.0,.32);
   light+=filmLight*gloss*ao*(k==25?(face.y>1.3?.189:.472):.121);
   light+=vec3(1.,.989,.937)*shade*sunshine*pow(nh,mix(270.,29.,rough))*.17;
 }else if(id==248){
   vec3 cavity=vec3(.117,.144,.173)*(.66+.33*ao);
   float gliding=.84+.16*fb(p.xy/9.86+vec2(.067,.273)*p.z,lod);
   vec3 skyPaint=min(vec3(1.92),env(R,1.42+rough*3.17));
   float warm=smoothstep(-.88,-.372,R.z);
   vec3 underside=mix(vec3(.237,.188,.107),vec3(.044,.076,.05),warm);
   vec3 bright=mix(underside,cavity,smoothstep(-.081,.001,R.z));
   vec3 horizon=mix(bright,skyPaint,smoothstep(-.018,.146,R.z));
   float seam=smoothstep(.323,.84,rough);
   light+=mix(horizon,min(vec3(.651),env(R,4.18)),.067+.511*seam)*(.039+.185*fresnel)*ao*gliding;
   light+=shade*sunshine*(pow(nh,542.)*.131+pow(nh,91.)*.017);
 }else if(k==4){
   light+=mix(vec3(.121,.138,.126),env(R,5.1),smoothstep(-.32,.09,R.z))*mix(.026,.157,metal)*ao*(.42+.84*fresnel);
 }else if(k==11){
   light=id==131?alb*vec3(.694,.581,.383)*(.682+.391*abs(dot(v,n)))+light*.448:alb*vec3(.82,.692,.436)*(.69+.44*lr)+light*.23;
 }else if(k==7&&mirrorPass==0&&isOrtho==0){
   light=lakeView(p,v,px,dst,ao,shade,sunshine);
 }else if(wet>.005){
   float F=.014+.147*fresnel;
   vec3 spec=env(R,4.65)*.59;
   float pool=film;
   if(abs(p.z-22.526)<.004&&(id==69||id==68)&&film>.39&&p.x< -200.&&p.x> -238.&&abs(p.y)<9.){
       float a=smoothstep(.386,.861,film);
       vec3 cloud=min(vec3(2.441),env(reflect(v,vec3(0.,0.,1.)),2.72));
       spec=mix(spec,cloud,a);
       F=mix(F,.037+.827*pow(1.-max(.0,-v.z),4.351),a);
   }
   if(mirrorPass==0&&isOrtho==0&&abs(p.z)<.35){
     vec4 source=streetVP*vec4(p,1.);
     vec2 asphaltUV=lockProjection==1?source.xy/max(.001,source.w)*.5+.5:uv;
     vec2 wav=asphaltUV+(.024*(rnd.xy-.5)+n.xy*.13)*(1.-pool*.86);
     vec3 real=textureLod(gloss,clamp(wav,.002,.998),mix(4.48,.95,pool)).rgb;
     // 化院石材缝边的水膜。低洼处保留廊柱和玻璃的实景反射线。
     if(p.z>.124&&p.z<.182&&distance(p.xy,vec2(-343.29397,128.06105))<29.7&&pool>.184&&Ng.z>.93){
         vec2 uv2=asphaltUV+(.0051*(rnd.xy-.5)+n.xy*.076)*(1.-pool*.651);
         float coverage=smoothstep(.217,.74,pool);
         real=mix(real,textureLod(gloss,clamp(uv2,.002,.998),mix(2.287,.481,coverage)).rgb,coverage);
         F=(.045+.303*fresnel)+pool*(.066+.597*fresnel);
         spec=mix(spec,real,.968);
     }else{
     spec=mix(spec,real,.87);
     F=(.032+.257*fresnel)+pool*(.047+.443*fresnel);
     }
   }
   light=light*(1.-wet*.24)+spec*wet*F*mix(.48,1.,ao);
   light+=sunshine*shade*wet*.39*pow(nh,146.);
 }
 foyer_lighting(p,Ng,alb,k,id,ao,lr,R,fresnel,px,dst,light);
 lobby(p,Ng,alb,k,id,ao,lr,R,fresnel,px,dst,light);
 interiorLight(p,Ng,alb,k,id,ao,dst,px,light);
 if(contactPos.z>.0&&p.z>-.31&&p.z<15.98&&(k==5||k==8||k==15||k==13||k==6||k==2||k==23||k==12)){
    vec2 st=(p.xy-contactPos.xy)*contactPos.z;
    float fade=1.-smoothstep(.46,.498,max(abs(st.x),abs(st.y)));
    if(fade>.0){
       float cover=textureLod(trackOcclusion,st+.5,clamp(log2(max(.01,px/contactPos.w)),.0,5.5)).r;
       cover*=1.-smoothstep(.176,.348,p.z);
       light*=1.-cover*(.975-.154*shade)*fade;
    }
    vec2 fs=(p.xy-footPos.xy)*footPos.z;
    float fFade=1.-smoothstep(.397,.49,max(abs(fs.x),abs(fs.y)));
    if(fFade>.0&&footPos.z>.0){
       vec2 foot=textureLod(stepsMap,fs+.5,clamp(log2(max(.021,.862*px/footPos.w)),.0,3.92)).rg;
       float contactZ=foot.g*16.5/max(.007,foot.r)-.5;
       float fadeZ=1.-smoothstep(.069,.149,abs(p.z-contactZ));
       float movingContact=pow(foot.r,.807)*fadeZ*smoothstep(.21,.764,n.z);
       light*=1.-movingContact*(.939-.067*shade)*fFade;
    }
 }
 if(isOrtho==0)light=atmosphere(light,v,dst,max(0.,p.z));
 frag=vec4(max(vec3(.0),light),1.);
}
