#version 430
// 连续走位用。每帧重画全场。只在同一实体与同一深度处收敛亚像素噪声。
in vec2 uv;
uniform sampler2D nowColor;
uniform sampler2D nowZ;
uniform sampler2D material;
uniform sampler2D entity;
uniform sampler2D previous;
uniform sampler2D previousId;
uniform sampler2D allowance;
uniform sampler2D kindTable;
uniform mat4 reproj;
uniform float maxReuse;
layout(location=0) out vec4 sampleOut;
layout(location=1) out vec2 tagOut;
float distEye(float z){
    return 1.12/(1.-z*(1.-1.12/17420.));
}
vec3 yc(vec3 p){return vec3(dot(p,vec3(.25,.5,.25)),p.r-p.b,p.g-.5*(p.r+p.b));}
vec3 rgb(vec3 a){return vec3(a.x-.5*a.z+.5*a.y,a.x+.5*a.z,a.x-.5*a.z-.5*a.y);}
vec3 catmull(vec2 xy,vec2 dims){
    // 四乘四插值压成九次双线性采样，不用锐化遮盖不稳定。
    vec2 p=xy*dims;
    vec2 m=floor(p-.5)+.5;
    vec2 q=p-m;
    vec2 a=q*(-.5+q*(1.-.5*q));
    vec2 b=1.+q*q*(-2.5+1.5*q);
    vec2 c=q*(.5+q*(2.-1.5*q));
    vec2 d=q*q*(-.5+.5*q);
    vec2 combined=b+c;
    vec2 l=(m-1.)/dims, h=(m+2.)/dims, center=(m+c/combined)/dims;
    vec3 r=vec3(0.);
    r+=texture(previous,l).rgb*a.x*a.y;
    r+=texture(previous,vec2(center.x,l.y)).rgb*combined.x*a.y;
    r+=texture(previous,vec2(h.x,l.y)).rgb*d.x*a.y;
    r+=texture(previous,vec2(l.x,center.y)).rgb*a.x*combined.y;
    r+=texture(previous,center).rgb*combined.x*combined.y;
    r+=texture(previous,vec2(h.x,center.y)).rgb*d.x*combined.y;
    r+=texture(previous,vec2(l.x,h.y)).rgb*a.x*d.y;
    r+=texture(previous,vec2(center.x,h.y)).rgb*combined.x*d.y;
    r+=texture(previous,h).rgb*d.x*d.y;
    return r;
}
void main(){
    ivec2 ij=ivec2(gl_FragCoord.xy);
    vec2 fsize=vec2(textureSize(nowColor,0));
    float z=texelFetch(nowZ,ij,0).x;
    float depth=distEye(z);
    vec3 c=texelFetch(nowColor,ij,0).rgb;
    sampleOut=vec4(c,depth);
    tagOut=texelFetch(entity,ij,0).xy;
    if(maxReuse<.01||z>=.999994)return;
    int batch=int(round(dot(tagOut,vec2(255.,65280.))));
    int id=int(round(texelFetch(material,ij,0).a*255.));
    int k=int(round(texelFetch(kindTable,ivec2(id,0),0).a));
    float weight=texelFetch(allowance,ivec2(batch,0),0).r;
    // 活动人物、风中近叶、雨水高光和镜面反射不延用历史颜色。
    if(weight<.05||k==7||k==25||k==26||k==24||k==22)return;
    if(k==3||k==16||k==20)weight*=.47;
    if(k==9)weight*=mix(.12,.82,smoothstep(3.,82.,depth));
    vec4 prevPos=reproj*vec4(2.*uv-1.,2.*z-1.,1.);
    if(prevPos.w<=.0)return;
    vec2 xy=prevPos.xy*(.5/prevPos.w)+.5;
    if(any(lessThan(xy,2./fsize))||any(greaterThan(xy,1.-2./fsize)))return;
    ivec2 j=ivec2(xy*fsize);
    float dz=abs(texelFetch(previous,j,0).a-depth*prevPos.w);
    float tol=.026+.0043*depth+.000004*depth*depth;
    float change=length(texelFetch(previousId,j,0).xy-tagOut);
    if(change>.001||dz>=tol)return;
    weight*=1.-smoothstep(tol*.37,tol,dz);
    vec3 lo=vec3(1.e4),hi=vec3(-1.e4),sum=vec3(.0),square=vec3(.0);
    for(int v=-1;v<=1;v++)for(int u=-1;u<=1;u++){
        vec3 a=yc(texelFetch(nowColor,clamp(ij+ivec2(u,v),ivec2(0),ivec2(fsize)-1),0).rgb);
        lo=min(lo,a);hi=max(hi,a);
        sum+=a;square+=a*a;
    }
    vec3 mu=sum/9.;
    vec3 sd=sqrt(max(vec3(.0),square/9.-mu*mu));
    vec3 guard=sd*1.38+.004;
    vec3 prev=yc(catmull(xy,fsize));
    vec3 base=yc(c);
    vec3 h=clamp(prev,min(base,max(mu-guard,lo)),max(base,min(mu+guard,hi)));
    float motion=length((xy-uv)*fsize);
    float disagree=abs(h.x-yc(c).x);
    weight*=.98-.51*smoothstep(2.5,24.,motion);
    weight*=1.-.76*smoothstep(.058,.211,disagree);
    weight*=1.-.52*smoothstep(.083,.18,abs(prev.x-h.x));
    sampleOut=vec4(mix(c,rgb(h),clamp(weight*maxReuse,.0,.69)),depth);
}
