// 水面坐标和所有波组均锚定真实场地。法线按色散关系推进，投影随真实反射点距离改变。
uniform sampler2D basin;
uniform sampler2D refDepth;
uniform mat4 waterVP;
uniform mat4 streetVP;
uniform int lockProjection;
#include "meniscus.glsl"
float windF(vec2 q) { return textureLod(noiseTex,q,0.).a; }
vec2 modeW(vec2 p,vec2 k,float a,float phase,float t,float px){
   float w=length(k);
   float keep=1.-smoothstep(.79,3.57,w*px);
   return (a*keep*cos(dot(k,p)+phase-t*sqrt(9.81*w)))*(k/w);
}
vec2 ringlet(vec2 pos,float t,float px){
   // 近岸零星树梢滴水，落点每次更新。跨格用紧支撑保持位移连续。
   vec2 box=floor(pos/1.67);
   float phase=t*(.418+.324*hash(box-16.))+.991*hash(box);
   vec2 r=box+floor(phase)*vec2(7.,11.);
   float h=hash(r+1.874);
   vec2 q=mod(pos,vec2(1.67))-.835-.71*(vec2(hash(r),hash(r.yx+19.42))-.5);
   float age=fract(phase);
   q-=age*vec2(.046+.024*hash(r+9.),-.021);
   float d=length(q*vec2(1.01,.97))*(.982+.091*hash(r+8.));
   float w=(1.-smoothstep(.37,.469,d))*smoothstep(.0,.072,age)*(1.-smoothstep(.29,.97,age));
   float s=exp(-109.*sq(d-.477*age));
   float f=cos((73.+34.*hash(r+3.))*(d-.51*age));
   return q/max(d,.012)*(.024*s*f*w*step(.908,h)*(1.-smoothstep(.022,.082,px)));
}
vec3 lakeView(vec3 p,vec3 v,float px,float dst,float ao,float shade,vec3 sunlight){
   vec2 coord=(p.xy-vec2(.0,205.))/1536.+.5;
   vec4 field=textureLod(basin,coord,0.);
   float bank=48.*field.x*field.x;
   float pier=48.*field.y*field.y;
   float lee=field.z;
   float t=time;
   vec2 pos=p.xy;
   vec2 q=vec2(.857*pos.x-.517*pos.y,.517*pos.x+.857*pos.y);
   vec2 adv=q-vec2(.856,.107)*t;
   float gust=windF(adv/vec2(120.9,187.383));
   float chop=windF((adv+31.71)/vec2(33.1,97.61));
   float energy=smoothstep(.378,.619,.724*gust+.461*chop-.09)*(.21+.79*smoothstep(.1,.851,lee));
   float margin=1.-smoothstep(1.44,7.38,bank);
   float around=1.-smoothstep(.5,3.64,pier);
   float span=px/(.373+.627*abs(v.z));
   // 两组短涌及交错毛细波。像素滤除已无法分辨的高频，能量转入镜面宽度。
   vec2 p0=q+vec2(1.26*gust,.69*chop);
   vec2 slope=modeW(p0,vec2(2.716,1.061),.0039,.5,t,span)+modeW(p0,vec2(4.613,-.806),.0043,.83,t,span);
   slope+=modeW(p0,vec2(6.416,-3.03),.0031,1.4,t,span)+modeW(p0,vec2(8.203,.626),.0051,2.5,t,span);
   slope+=modeW(p0,vec2(11.272,4.123),.0045,.02,t,span)+modeW(p0,vec2(17.847,-1.367),.0058,1.36,t,span);
   slope+=modeW(p0,vec2(21.03,-9.44),.0052,.21,t,span)+modeW(p0,vec2(26.862,6.221),.0043,.67,t,span);
   slope+=modeW(p0,vec2(32.049,-3.69),.0057,.93,t,span)+modeW(p0,vec2(41.59,8.13),.0043,5.19,t,span);
   // 侧风与反向小波群打断同向高光，风脉随时间掠过，避免在桥脚形成规则年轮。
   vec2 crossP=pos+vec2(.687*chop,1.37*gust);
   float reach=windF((q-vec2(.61,.411)*time+43.77)/vec2(34.98,52.7));
   vec2 skew=modeW(crossP,vec2(-2.714,2.596),.0029,.064,t,span)+modeW(crossP,vec2(4.24,6.29),.0023,3.21,t,span);
   skew+=modeW(crossP,vec2(2.603,-9.817),.0038,5.1,t,span)+modeW(crossP,vec2(-5.625,-13.479),.0024,1.2,t,span);
   skew+=modeW(crossP,vec2(-16.306,3.827),.0031,1.,t,span)+modeW(crossP,vec2(-9.074,24.19),.0026,4.29,t,span);
   skew+=modeW(crossP,vec2(12.72,28.714),.0038,.97,t,span)+modeW(crossP,vec2(21.079,-32.49),.0029,3.94,t,span);
   vec2 fine=textureLod(noiseTex,(q-vec2(.51,.124)*t)/vec2(15.4,63.15),max(.0,log2(max(.002,span)*37.7))).rg-.5;
   slope+=vec2(fine.x*.021+.0044*fine.y,fine.y*.0093);
   slope*=.158+1.154*energy+.071*lee;
   vec2 d=mat2(.857,-.517,.517,.857)*slope+skew*(.126+.84*energy+.47*around+.32*reach);
   d*=mix(.617,1.,smoothstep(.03,1.12,min(bank,pier)));
   if(margin+around>.02){
      vec2 ds=vec2(.00059,.0);
      vec2 a=textureLod(basin,coord+ds.xy,.0).xy-textureLod(basin,coord-ds.xy,.0).xy;
      vec2 b=textureLod(basin,coord+ds.yx,.0).xy-textureLod(basin,coord-ds.yx,.0).xy;
      float ripple=sin(9.63*bank-time*6.503+2.4*chop);
      vec2 lateral=normalize(vec2(a.x,b.x)+.00001);
      vec2 radial=normalize(vec2(a.y,b.y)+.00001);
      float swirl=sin(7.13*pier-dot(pos,vec2(1.79,2.71))-time*5.07+5.01*reach);
      d+=lateral*((.0031*ripple+.0016*swirl)*margin)+radial*(.0057*around*cos(10.32*pier-time*7.17+6.14*gust+3.19*reach)*(.67+.33*swirl));
      if(px<.08)d+=max(margin,around)*ringlet(pos,t,px);
   }
   float rimContact=1.;
   meniscus(pos,t,span,px,energy,d,rimContact);
   vec3 nw=normalize(vec3(d,1.));
   float grazing=sat(dot(-v,nw));
   vec3 r=reflect(v,nw);
   vec4 source=waterVP*vec4(p,1.);
   vec2 anchor=lockProjection==1?clamp(source.xy/max(.001,source.w)*.5+.5,.001,.999):uv;
   float z=textureLod(refDepth,anchor,0.).r;
   float under=1.12*17420./(17420.-z*(17420.-1.12));
   // 深度缓冲沿相机视轴，dst 是射线长度。用同一尺度求倒影投影偏移。
   float waterDepth=max(.1,(waterVP*vec4(p,1.)).w);
   float fraction=clamp(1.-waterDepth/under,.0,.908);
   float touch=smoothstep(.067,.95,under-waterDepth);
   fraction*=.041+.959*touch;
   // 沿反射相机投影到虚像深度。使近岸根脚与自身倒影可靠接合。
   vec4 proj=waterVP*vec4(p+vec3(r.xy,-r.z)*(dst*fraction/(1.-fraction)),1.);
   vec2 st=proj.xy/proj.w*.5+.5;
   if(fraction>.025){
      // 被扭曲的采样落回更近的岸墙、出水桩或桥台时，截断越过水线的偏移。
      float obstacle=textureLod(refDepth,clamp(st,.001,.999),.0).r;
      float depth2=1.12*17420./(17420.-obstacle*(17420.-1.12));
      float ratio=clamp((1.-waterDepth/depth2)/max(.001,fraction),.012,1.);
      st=mix(anchor,st,mix(.33,1.,ratio));
   }
   float dev=energy*(.91+smoothstep(.033,.267,span))+.19*around+.12*margin;
   float mip=clamp(.366+.335*chop+dev*(1.122+.57*fraction)+.34*grazing,.21,3.9);
   mip=min(mip,.181+3.69*touch);
   vec3 pond=textureLod(refl,clamp(st,.001,.999),mip).rgb;
   // 全反射前用空气、水的非偏振菲涅耳曲线。浑浊水下的漫射光由岸坡、叶荫和水深决定。
   float ct=sqrt(.4375+.5625*grazing*grazing);
   float rs=sq((grazing-1.333*ct)/(grazing+1.333*ct));
   float rp=sq((ct-1.333*grazing)/(ct+1.333*grazing));
   float F=.5*(rs+rp);
   float nearshore=smoothstep(1.2,4.43,bank);
   float cover=1.-.46*around-.21*margin;
   float murk=clamp(.274*field.a+.49*windF(pos/134.)+.23*(1.-nearshore)+.187*chop,.0,1.);
   vec3 sediment=mix(vec3(.026,.068,.063),vec3(.116,.146,.077),murk);
   // 水下散射的光程在水面以下。用入水视线与日光折射方向求出水面的采光位置。
   // 越远离岸脚，越不能把桥栏的整条投影直接画在反射面上。
   float distill=(.136+.224*nearshore)*(.687+.341*lee+.171*chop);
   vec3 inward=refract(v,nw,.7502);
   vec3 beam=refract(-sun,nw,.7502);
   vec2 enter=p.xy+distill*(inward.xy/max(.38,-inward.z)-beam.xy/max(.38,-beam.z));
   vec3 sub=(sm1*vec4(enter,p.z+.057,1.)).xyz*.5+.5;
   float spread=shade;
   if(config.w>1. && abs(sub.x-.5)<.493 && abs(sub.y-.5)<.493)
       spread=pcf(sh1,sub,(distill*1.16+.081)/config.w,8);
   float scatter=.482+.039*shade+.138*spread;
   vec3 body=sediment*(scatter+.139*gust+.115*chop)*ao*cover;
   float coat=clamp(F+.124+.048*lee-.046*field.a,.0,.985);
   vec3 reflC=pond*vec3(.868,.951,.981);
   float gloss=pow(sat(dot(r,sun)),mix(2090.,617.,energy));
   vec3 outColor=mix(body,reflC,coat);
   outColor+=sunlight*gloss*shade*(.63+.48*F);
   return outColor*rimContact;
}
