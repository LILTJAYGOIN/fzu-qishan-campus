#version 430
in vec2 uv;
layout(location=0) out vec4 outputColor;
uniform sampler2D img;
uniform vec2 texel;
uniform float exposure;
uniform float time;
uniform float grain;
uniform float gain;
#include "response.glsl"
float luma(vec3 x){return dot(x,vec3(.2126,.7152,.0722));}
float rand(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){
 vec2 q=uv-.5;
 vec4 sums=textureLod(img,uv,0.)*gain;
 vec3 x=sums.rgb;
 float sensor=lensGain(q,exposure);
 float exposed=pictureResponse(x*sensor);
 float highlight=max(.0,exposed-sums.a)*smoothstep(.394,.849,exposed);
 float weight=clamp(7.49*highlight,0.,1.);

 vec3 fusion=vec3(0.);
 for(int i=1;i<=5;i++){
   vec3 v=textureLod(img,uv,float(i)+.35).rgb*gain;
   fusion+=v*smoothstep(.97,3.09,luma(v))*.010;
 }
 vec3 lo=textureLod(img,uv,1.).rgb*gain;
 x+=clamp((x-lo)*mix(.115,.027,weight),vec3(-.017),vec3(.034));
 x+=fusion;
 x*=sensor;
 x=soft(max(vec3(0.),x-.0036));
 // 只校正同一像素内高反差采样的测光偏差。保留纯色区的原曝光和实际天空亮度。
 float ratio=clamp(1.-.792*highlight/max(.126,exposed),.588,1.);
 x*=ratio*ratio;
 float y=luma(x);
 x=mix(vec3(y),x,.958);
 x=x*vec3(1.011,1.003,.985)+vec3(.0021,.0049,.0087)*(1.-smoothstep(.0,.44,y));
 x=pow(clamp(x,0.,1.),vec3(1./2.22));
 x+=(rand(gl_FragCoord.xy+floor(time*24.)*vec2(11.,7.))-.5)*grain/255.;
 outputColor=vec4(clamp(x,0.,1.),1.);
}
