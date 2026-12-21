const float PI=3.14159265359;
float sat(float a){return clamp(a,0.,1.);}
float sq(float x){return x*x;}
float lum(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
vec3 position(vec2 uv0,float z){
 vec4 q=inverseVP*vec4(uv0*2.-1.,z*2.-1.,1.);
 return eye+q.xyz/q.w;
}
float hash(vec2 p) {
 vec3 p3=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
 p3+=dot(p3,p3.yzx+33.33);
 return fract((p3.x+p3.y)*p3.z);
}
vec3 noise3(vec2 p,float lod){return textureLod(noiseTex,p,lod).rgb;}
float gnoise(vec2 p,float lod){return textureLod(noiseTex,p,lod).r;}
float fb(vec2 p,float lod){return textureLod(noiseTex,p,lod).a;}
vec3 env(vec3 v,float lod){
 float az=atan(v.y,v.x);
 float a=atan(sun.y,sun.x);
 float u=fract(.7009277+(az-a)*.15915494);
 float align=max(0.,cos(az-a));
 float c=max(dot(v,sun),0.);
 // 在天空采样前绕天球横轴转动，避免云纹在太阳正上方集中
 vec2 fwd=normalize(sun.xy);
 vec3 v0=normalize(vec3(v.xy,1.428*v.z));
 float delta=.135-atan(1.428*sun.z/length(sun.xy));
 float cs=cos(delta),sn=sin(delta);
 float front=dot(v0.xy,fwd);
 vec3 dir=vec3(v0.xy+fwd*((cs-1.)*front-sn*v0.z),cs*v0.z+sn*front);
 u=fract(.7009277+(atan(dir.y,dir.x)-a)*.15915494);
 float d=asin(clamp(dir.z,-1.,1.));
 float vv=clamp(.5-d*.3183099,.004,.493);
 vec3 hdr=textureLod(sky,vec2(u,vv),lod).rgb;
 float U=pow(c,7.);
 vec3 ratio=mix(vec3(.714,.857,1.17),vec3(1.34,.71,.31),pow(c,4.3));
 float cloud=lum(hdr);
 vec3 h=mix(vec3(.43,.53,.71),vec3(1.02,.664,.419),align*align);
 hdr=pow(max(.001*vec3(1.),hdr),vec3(1.23))*ratio*.838;
 hdr*=.89+.18*smoothstep(.25,2.,cloud);
 float golden=exp(-sq((v.z-.056)*7.61));
 hdr+=vec3(1.0,.53,.23)*(.08+U*.62)*golden;
 hdr=mix(h,hdr,.18+.82*smoothstep(-.054,.113,dir.z));
 hdr+=vec3(1.0,.619,.252)*(pow(c,37.)*.51+pow(c,552.)*1.06+pow(c,35200.)*16.);
 return hdr;
}
