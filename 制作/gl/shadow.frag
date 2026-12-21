#version 430
flat in uint vm;
flat in float leafRandom;
in vec2 leafUV;
uniform sampler2DArray foliage;
uniform int style;
uniform sampler2D palette;
float rand(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){
 if(vm==254u)discard;
 if(style==23)return;
 if((vm>=81u&&vm<=95u)||(vm>=199u&&vm<=221u)||(vm>=231u&&vm<=237u)){
   float ch=texelFetch(palette,ivec2(int(vm),1),0).b;
   vec4 t=texture(foliage,vec3(leafUV,ch),-.35);
   float d=fract(rand(gl_FragCoord.xy)+leafRandom);
   if(t.a*.89<d)discard;
 }
}
