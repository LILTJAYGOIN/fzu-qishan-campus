// 近区按真实距离估算半影。投影在屏幕和深度轴的比例不同，先还原到米。
uniform sampler2D shadowDepth;
float soften(vec3 s,vec3 n,float ndl,float stepN){
 float d=.0;
 float w=.0;
 float px=1./float(textureSize(sh1,0).x);
 float rotation=6.283185*fract(.61803398875*float(samples)+hash(gl_FragCoord.xy));
 mat2 rot=mat2(cos(rotation),sin(rotation),-sin(rotation),cos(rotation));
 vec3 plane=normalize((mat3(sm1)*n)*vec3(config.w,config.w,6200.));
 vec2 deriv=-plane.xy*(plane.z<0.?-1.:1.)/max(.149,abs(plane.z));
 for(int i=0;i<8;++i){
    vec2 delta=disk[i]*3.46;
    vec2 st=s.xy+px*delta;
    float h=textureLod(shadowDepth,st,0.).r;
    // 最近点采样对应纹素中心。先沿接收面作深度外推，再判定是否有更靠近日光的遮挡物。
    vec2 center=(floor(st/px)+.5)-s.xy/px;
    float depthM=max(.0,(s.z-h)*6200.+stepN*clamp(dot(deriv,center),-7.,7.));
    float wt=smoothstep(.21,.87,depthM);
    d+=min(depthM,118.)*wt;
    w+=wt;
 }
 float blocker=d/max(.33,w);
 float halfW=clamp(.00561*blocker/stepN,.859,13.52);
 float scatter=0.;
 int total=occlusion>=19?12:9;
 for(int i=0;i<total;++i){
    vec2 t=rot*disk[i]*halfW;
    vec2 q=s.xy+px*t;
    float dz=clamp(dot(deriv,t),-6.63,6.63);
    scatter+=texture(sh1,vec3(q,s.z+dz*stepN/6200.));
 }
 return scatter/float(total);
}

