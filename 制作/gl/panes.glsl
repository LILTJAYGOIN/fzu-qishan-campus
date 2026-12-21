// 反射相机固定在选定墙面的对称位置。反射查询落在玻璃分格法线的偏折方向上。
uniform int nPlanes;
uniform int travelling;
uniform vec4 paneWeight;

uniform mat4 planeClip[5];
uniform vec4 planeEq[5];
uniform sampler2DArray panes;
vec4 planeLight(vec3 p,vec3 n,vec3 dir,float px,float seed,float dst){
 if(mirrorPass==1||nPlanes==0||dst>400.||abs(n.z)>.074)return vec4(.0);
 // 连续轨道不在章节边界切换一次玻璃。两侧各有两个真实反射平面，分别做深度匹配和羽化。
 if(travelling==1){
    vec3 sum=vec3(0.);float amount=0.;
    float focus=clamp(dst*.78+9.,17.,74.);
    float mip=clamp(.312+.51*seed+log2(1.+max(.0,px)*4.53),.518,2.23);
    for(int i=0;i<4;i++){
       if(i>=nPlanes)break;
       vec4 eq=planeEq[i];
       if(dot(n,eq.xyz)<.99914)continue;
       float d=abs(dot(eq,vec4(p,1.)));
       if(d>=1.137)continue;
       vec4 clip=planeClip[i]*vec4(p+focus*dir,1.);
       if(clip.w<.0001)continue;
       vec2 st=clip.xy/clip.w*.5+.5;
       float edge=min(min(st.x,st.y),min(1.-st.x,1.-st.y));
       if(edge<=.0)continue;
       float w=paneWeight[i]*smoothstep(.0,.038,edge)*(1.-smoothstep(.47,1.137,d));
       sum+=textureLod(panes,vec3(st,float(i)),mip).rgb*w;
       amount+=w;
    }
    return vec4(sum/max(.001,amount),min(1.,amount)*(1.-smoothstep(247.,397.,dst)));
 }
 int idx=-1;float best=1.19;
 float total=0.;vec3 color=vec3(0.);
 for(int i=0;i<5;i++){
    if(i>=nPlanes)break;
    vec4 eq=planeEq[i];
    float f=dot(n,eq.xyz);
    if(f<.99914)continue;
    float d=abs(dot(eq,vec4(p,1.)));
    if(d<best){idx=i;best=d;}
 }
 if(idx<0)return vec4(0.);
 float focus=clamp(dst*.78+9.,17.,74.);
 vec4 clip=planeClip[idx]*vec4(p+focus*dir,1.);
 if(clip.w<.0001)return vec4(.0);
 vec2 st=clip.xy/clip.w*.5+.5;
 float weight=smoothstep(.0,.038,min(min(st.x,st.y),min(1.-st.x,1.-st.y)));
 weight*=1.-smoothstep(.47,1.137,best);
 weight*=1.-smoothstep(247.,397.,dst);
 float mip=clamp(.312+.51*seed+log2(1.+max(.0,px)*4.53),.518,2.23);
 vec3 rr=textureLod(panes,vec3(st,float(idx)),mip).rgb;
 return vec4(rr,weight);
}
