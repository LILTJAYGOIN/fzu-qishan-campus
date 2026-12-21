#version 430
// XY metres, +Z up. Instanced assets keep local geometry.
layout(location=0) in vec3 pos;
layout(location=1) in vec3 encoded;
layout(location=2) in uint mat;
layout(location=3) in vec4 place; // xyz, angle
layout(location=4) in vec4 scl; // xyz, colour seed
layout(location=5) in vec3 finish;
out vec3 itemRGB;
uniform mat4 mvp;
uniform float time;
uniform int style;
uniform float period;
uniform vec4 cutPlane;
out vec3 vpos;
out vec3 vn;
out vec3 localpos;
flat out uint vm;
flat out float tint;
out float crown;
out vec2 leafUV;
flat out float leafRandom;
out vec3 canopyN;
flat out float leafFade;
uniform vec3 realEye;
vec2 turn(vec2 a,float angle){
 float c=cos(angle),s=sin(angle);
 return mat2(c,s,-s,c)*a;
}
layout(std430,binding=6) readonly buffer PoseBlock {
 uint poseData[];
};
void readPose(uint id,out vec3 p,out vec3 nl){
 vec2 a=unpackHalf2x16(poseData[id]);
 vec2 b=unpackHalf2x16(poseData[id+1u]);
 vec2 c=unpackHalf2x16(poseData[id+2u]);
 p=vec3(a,b.x);
 nl=vec3(b.y,c);
}
void main(){
 const vec2 tc[4]=vec2[4](vec2(0.),vec2(1.,0.),vec2(1.),vec2(.0,1.));
 leafUV=tc[gl_VertexID&3];
 itemRGB=finish;
 vec3 p=pos*scl.xyz;
 vec3 N=encoded*2.-1.;
 float pause=(style==10?floor(scl.w/64.)/63.:.0);
 float tempo=mod(floor(scl.w),64.);
 if((style==10||style==11||style==16)&&poseData[2]!=0u){
    uint index=poseData[4u+uint(gl_VertexID)];
    float playback=style==16?time/period:.0;
    float x=fract(scl.w+playback)*float(poseData[2]);
    uint base=uint(x);
    vec3 a0,a1,n0,n1;
    readPose(poseData[0]+(poseData[1]*base+index)*3u,a0,n0);
    readPose(poseData[0]+(poseData[1]*((base+1u)%poseData[2])+index)*3u,a1,n1);
    p=mix(a0,a1,fract(x))*scl.xyz;
    N=mix(n0,n1,fract(x));
    if(pause>.0 && poseData[3]!=0u){
        readPose(poseData[0]+(poseData[1]*poseData[2]+index)*3u,a0,n0);
        p=mix(p,a0*scl.xyz,pause);
        N=mix(N,n0,pause);
    }
 }else
 if(style==10){
    float t=time*(5.61+.68*fract(scl.w*6.8))+scl.w*7.;
    float a=sin(t)*sign(pos.y);
    float leg=1.-smoothstep(.16,.195,abs(pos.y));
    float arm=1.-leg;
    float w=smoothstep(.0,.78,.94-pos.z);
    p.x+=a*w*leg*.32-a*arm*smoothstep(.0,.53,1.31-pos.z)*.18;
    p.z+=.043*a*a*w*leg+.018*(1.-a*a)+.061*max(a,0.)*w;
 }
 if(style==23){
    float tip=smoothstep(.121,.593,pos.z);
    float wave=sin(time*2.871+dot(place.xy,vec2(.981,.487))+pos.x*7.61);
    p.xy+=vec2(.0103,.00614)*tip*wave;
    p.z+=.0037*tip*sin(time*3.429+pos.y*11.74+scl.w);
 }
 if(style==22){
    float reach=clamp(pos.x/2.83,.0,1.);
    float wave=3.19*pos.x-.412*pos.z-time*3.731;
    float ripple=6.12*pos.x+.927*pos.z-time*5.91;
    float pressure=.792+.202*sin(time*1.142+.41);
    float sway=.176*sin(wave)+.047*sin(ripple)+.143*sin(time*1.48+pos.x*1.111);
    p.y+=pressure*reach*sway;
    p.z+=reach*(.081*cos(wave)+.037*sin(ripple)+.122*sin(time*1.184));
    p.x-=reach*reach*.064*(.5+.5*sin(time*2.13));
    N.x-=N.y*pressure*(sway/2.83+reach*(.56*cos(wave)+.288*cos(ripple)+.159*cos(time*1.48+pos.x*1.111)));
    N=normalize(N);
 }
 if(style==7)p.x+=.047*sin(time*3.2+pos.z+pos.y+scl.w*4.)*pos.y;
 if(style==10){

    float height=smoothstep(.62,1.41,pos.z);
    float angle=(.138*sin(.832*time+tempo)+.083*cos(1.391*time+1.515*tempo))*smoothstep(1.297,1.509,pos.z);
    p.xy=turn(p.xy,angle);
    N.xy=turn(N.xy,angle);
    float foot=6.283185*fract(scl.w);
    p.z+=height*(.0084*cos(2.*foot+.21)*(1.-pause)+.0036*sin(time*1.64+tempo))+.011*sin(foot-.23)*p.y*height*(1.-pause);
    p.y+=height*mix(.0081*cos(foot-1.43),.0116*cos(time*.86+tempo),pause);
 }
 vec3 n=N/scl.xyz;
 float r=place.w;
 p.xy=turn(p.xy,r);
 n.xy=turn(n.xy,r);
 vec3 anchor=place.xyz;
 float seed=style==10||style==11?fract(.46013+tempo*.276983):scl.w;
 crown=1.0;
 leafFade=1.;
 leafRandom=fract(0.75487767*float(gl_VertexID>>2)+seed*.7931);
 canopyN=vec3(.0,.0,1.);
 if(style==14)leafFade=1.-smoothstep(144.,207.,length(anchor-realEye));
 if(style==20){
   // 远处草芯沉入同材质坡面，绝不在画面中心突然消失。
   float travel=length(anchor-realEye);
   float lift=leafUV.y*.0021*sin(2.51*time+.361*anchor.x+.642*anchor.y+leafRandom*.561);
   p.xy+=vec2(lift,lift*.328);
   p.z-=.128*smoothstep(24.0,51.,travel);
 }
 if(style==15)leafFade=1.-smoothstep(52.,91.,length(anchor-realEye));
 if(style==13)leafFade=1.-smoothstep(71.,146.,length(anchor-realEye));
 if(style==1 || style==2 || style==3 || style==13 || style==14) {
   float h=max(.0,pos.z);
   float flow=dot(anchor.xy,vec2(.141,.079));
   float vigorA=fract(seed*.42678);
   // 低频主枝偏转加更快的末梢扭动。风向随高度与邻近树冠连续，局部相位按单株变化。
   float rootWind=dot(anchor.xy,vec2(.107,.071));
   float exposed=smoothstep(2.02,9.341,h)*(.68+.32*vigorA);
   float wave=1.113*time+rootWind-.087*h+vigorA;
   float push=.041*sin(wave)+.028*cos(.417*time+rootWind*.573);
   float flutter=.016*sin(2.393*time+rootWind*2.47+.731*pos.y-.29*h);
   p.xy+=vec2(.94,.341)*(push+flutter)*exposed;
   p.xy+=vec2(-.006,.011)*cos(1.671*time+rootWind+pos.x*.69)*exposed;
   if((mat>=81u&&mat<=95u)||(mat>=199u&&mat<=221u)||(mat>=231u&&mat<=237u)){
     float gust=sin((2.374+.835*vigorA)*time+.88*seed+h*1.372+pos.x*.92+push*6.41);
     float reach=leafUV.y*(.612+.388*smoothstep(.26,4.21,h));
     p.xy+=reach*(vec2(.023,.011)*gust+.009*vec2(sin(time*4.32+p.y+h),cos(time*2.14+p.y+h)));
     p.z+=reach*(.015*gust+.008*sin(3.41*time+leafRandom*17.));
     // 垂柳细枝从悬点弯下，梢部有较大的惯性和相位差
     if(style==2&&(mat==220u||mat==221u)){
        float pulse=.58+.42*sin(.587*time+.6*flow+anchor.y*.031);
        float tip=leafUV.y*smoothstep(.41,2.1,length(pos.xy));
        float lag=1.83*time+.98*flow-h*.547+pos.y*.724;
        float x=pulse*(sin(lag)+.388*sin(1.93*lag+pos.x));
        p.xy+=tip*(vec2(.134,.058)*x+.042*vec2(sin(lag*.71),cos(lag-.5*pos.y)));
        p.z+=tip*.025*x*x;
     }
   }
   if(style==3){
      // 端叶受风，主干与叶柄根部保持连接
      float freeEnd=smoothstep(.832,2.588,length(pos.xy))*smoothstep(4.51,8.44,h);
      float windtip=sin(time*2.57+.613*anchor.x+pos.y*1.52)+.537*sin(time*3.91+pos.x*.882+1.7*seed);
      p+=freeEnd*windtip*vec3(.024,.014,.009);
   }
   if(style==1||style==2||style==13) {
     crown=clamp(.33+h*.055+.063*length(pos.xy)-.11*(1.-smoothstep(.0,1.,length(pos.xy))),.27,1.13);
     canopyN=normalize(vec3(p.xy,p.z-5.82*scl.z)+vec3(.0001));
   }else{
     canopyN=normalize(vec3(p.xy,p.z-.42*scl.z)+vec3(.0001));
   }
 }
 if(style==15&&mat>=213u&&mat<=218u){
   float reach=leafUV.y*smoothstep(-.034,.18,pos.z);
   float ripple=cos(time*2.013+.317*anchor.x+.524*anchor.y+.79*pos.y)+.47*sin(3.9*time+seed+2.71*pos.x);
   p+=reach*vec3(.006,.003,.002)*ripple;
   canopyN=normalize(vec3(.19*pos.xy,.264));
 }
 if(style==4){
   // 莲叶随同一株叶柄轻摆，贴水浮叶只随短波起伏。
   float h=smoothstep(.002,.786,pos.z);
   // 按同一根茎的编号和簇种子偏转。柄、花托、花瓣共享相位。水线不漂移。
   float stem=floor(finish.z);
   itemRGB.z=fract(finish.z);
   vec2 root=anchor.xy;
   float phi=stem*2.4+17.13*fract(seed*.2317);
   float strength=.44+.849*fract(seed*.371+stem*.7154);
   float wind=sin(1.16*time+dot(root,vec2(.307,-.386))+.17*p.x);
   float turnwind=sin(2.156*time+.397*root.y+.24*p.y+phi);
   float rollwind=cos((3.605+.397*strength)*time-phi*1.377-.42*root.x+.22*p.x);
   vec2 hinge=vec2(.0238,.0092)*wind+strength*(vec2(.0154,-.0046)*turnwind+vec2(.0062,.0065)*rollwind);
   p.xy+=h*hinge;
   p.z+=.0046*sin(1.503*time+dot(p.xy+root,vec2(.371,.581)))+.0071*h*turnwind;
   n.xy-=hinge*h*n.z;
   if(mat==98u||mat==144u||mat==145u){
      vec2 radius=2.*itemRGB.xy-1.;
      float weight=dot(radius,radius)*smoothstep(.062,.339,pos.z);
      float wavelet=sin(5.431*time+.953*phi+pos.x*3.4+dot(radius,vec2(2.438,1.421)));
      float fringe=.0056*wavelet+.0044*cos(7.841*time+phi*1.24+3.17*radius.y);
      vec2 tilt=turn(vec2(.016*turnwind+.009*wind,.012*rollwind),-r)*strength;
      float billow=dot(tilt,radius)*smoothstep(.032,.385,pos.z)+weight*fringe;
      p.z+=billow;
      p.xy+=vec2(.263,-.173)*billow;
      n.xy-=turn(tilt*3.3,r)*min(1.,weight*4.)*n.z+weight*vec2(.032,.017)*wavelet;
   }
 }
 vpos=anchor+p;vn=normalize(n);localpos=pos;
 vm=mat;tint=seed;
 gl_Position=mvp*vec4(vpos,1.0);
 gl_ClipDistance[0]=dot(vec4(vpos,1.),cutPlane);
}
