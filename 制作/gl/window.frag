#version 430
in vec3 point;
flat in vec3 normal;
flat in float seed;
flat in float kind;
in vec2 glassUV;
layout(location=0) out vec4 frag;
uniform vec3 eye, sun;
uniform vec2 viewparam;
uniform sampler2D sky,noiseTex;
uniform mat4 inverseVP;
uniform int mirrorPass,isOrtho;
uniform float haze;
#include "environment.glsl"
#include "wing.glsl"
#include "bounce.glsl"
// 介质两面的非偏振菲涅耳。厚度远小于机位距离，净透射部分保留室内实际三维遮挡。
float airglass(float ci){
    const float n=1.511;
    float ct=sqrt(1.-(1.-ci*ci)/(n*n));
    float cs=(ci-n*ct)/(ci+n*ct);
    float cp=(ct-n*ci)/(ct+n*ci);
    float f=.5*(cp*cp+cs*cs);
    return 2.*f/(1.+f);
}
void main(){
    vec3 delta=point-eye;
    float dst=length(delta);
    vec3 v=delta/dst;
    vec3 n=dot(normal,v)<0.?normal:-normal;
    float scale=max(.0001,dst*viewparam.x);
    float ci=clamp(-dot(n,v),.001,1.);
    vec2 st=glassUV;
    vec2 edge=min(st,1.-st);
    vec2 d=max(fwidth(st),vec2(.00021));
    float rim=1.-smoothstep(.0,1.,min(edge.x/(d.x+.036),edge.y/(d.y+.028)));
    // 中空玻璃弓形弯曲和安装平整度。只改变法线的千分位，固定在玻璃本身。
    vec3 tangent=normalize(vec3(-n.y,n.x,.00013));
    vec3 up=cross(n,tangent);
    vec2 dir0=vec2(fract(490.07*seed),fract(373.11*seed));
    vec2 bend=(.003+.011*fract(71.82*seed))*(st-.5)+.0046*(dir0-.5);
    vec3 N=normalize(n+tangent*bend.x+up*bend.y);
    vec3 ray=reflect(v,N);
    vec4 reflected=planeLight(point,n,ray,scale,seed,dst);
    vec3 radiance0=reflected.rgb;
    if(reflected.a<.989)radiance0=mix(traceGlass(point,N,ray,dst,.381+seed*.39,point.z),reflected.rgb,reflected.a);
    // 附近的内开门与栏板使用清玻，建筑中空玻璃略带蓝绿色。
    bool isGuard=kind<.5;
    bool lowE=kind>1.5;
    float base=airglass(ci);
    float R=isGuard?base:base+(lowE?.079:.071)*(1.-base);
    R=clamp(R*(.936+.128*seed),.0,.975);
    float absorption=isGuard?.065:lowE?.227:.104;
    float grime=1.-smoothstep(.015,.131+scale,st.y);
    absorption+=.034*rim+.028*grime;
    vec3 tint=isGuard?vec3(.918,.987,.978):mix(vec3(.738,.922,1.017),vec3(.944,1.002,1.013),seed);
    float nearSun=max(0.,dot(ray,sun));
    vec3 spec=mix(radiance0*tint,vec3(.283,.328,.354),.028*rim+.013*grime);
    spec+=vec3(.719,.397,.179)*pow(nearSun,871.);
    float reach=max(0.,dst-16.);
    vec3 air=mix(vec3(.249,.362,.517),vec3(.758,.554,.293),pow(max(.0,dot(v,sun)),5.92));
    float T=exp(-reach*haze*.000192);
    spec=mix(air,spec,T);
    float canopyStain=.0;
    if(kind>2.5&&kind<3.5){
        // 教学楼斜顶为散射夹层玻璃。泛光叠在实际梁架和透射层上，不代替下面的结构。
        float f=clamp(.13+.27*pow(1.-ci,1.43)+.045*seed,.105,.48);
        R=mix(R,.33+.13*seed,.48);
        vec3 veil=mix(vec3(.122,.168,.201),vec3(.346,.39,.442),.68+.21*seed);
        spec=mix(spec,veil,.295+f*.46);
        // 下坡端积灰、雨水沿长边聚流。沿坡朝向和斜顶轴系取样，明暗与镜头无关。
        vec2 dry=point.xy-vec2(-207.13,110.72);
        float side=dot(dry,vec2(.470704,.882291));
        float drip=.42*sin(8.13*side+.203*point.z)+.35*sin(15.43*side+.081*point.z)+.23*sin(1.925*side+sin(side*2.57));
        float stretch=smoothstep(-.254,.71,drip+.073*st.x);
        float runoff=smoothstep(.69,.988,st.x)*(.38+.57*stretch);
        canopyStain=clamp(.133*runoff+.337*rim*stretch+.143*stretch+.12*seed,.0,.57);
        R*=1.-.163*canopyStain;
        spec=mix(spec,vec3(.207,.211,.203),.45*canopyStain);
        absorption=.402+.071*rim+.063*seed+.115*canopyStain;
    }
    if(kind>3.5){
       // 泉港廊下。玻璃门背后仍可看见大厅。近处灯光和廊道由对称机位取回。
       float grime=fb(point.xy*.36+point.z*vec2(.378,.216),.33);
       absorption=.113+.036*grime+.055*rim;
       R=clamp(.18+.372*base+.128*(1.-ci)+.052*grime,.129,.847);
       spec=mix(spec,radiance0*vec3(.946,1.06,1.109),.68);
       spec+=vec3(.011,.016,.017)*(.311+grime+.39*rim);
    }
    float A=R+absorption*(1.-R);
    vec3 film=(.007+.003*seed)*vec3(.622,.921,1.)*(.53+.47*ci);
    if(kind>2.5&&kind<3.5)film=mix(vec3(.143,.166,.183),vec3(.237,.272,.306),.416+.382*seed)*mix(vec3(.908,.847,.812),vec3(.931,.806,.687),canopyStain);
    frag=vec4(max(vec3(.0),R*spec+(A-R)*film),A);
}
