#version 430
layout(binding=0,r32ui) uniform uimage3D field;
uniform vec3 voxMin,voxInv;
uniform vec3 sun;
uniform sampler2DShadow shadow;
uniform sampler2D palette;
uniform sampler2DArray foliage;
uniform mat4 sm;
uniform float unitSize;
in vec3 hit;
in vec2 uvLeaf;
flat in vec3 norm;
flat in uint id;
flat in float rnd;
void main(){
    vec3 uv=(hit-voxMin)*voxInv;
    if(any(lessThan(uv,vec3(0.)))||any(greaterThanEqual(uv,vec3(1.))))discard;
    vec4 c=texelFetch(palette,ivec2(int(id),0),0);
    int k=int(c.a+.5);
    vec3 al=pow(c.rgb,vec3(2.18));
    float opacity=1.;
    vec3 a=norm;
    if(dot(a,sun)<.0)a=-a;
    vec3 q=(sm*vec4(hit+unitSize*(.79*a+sun*.47),1.)).xyz*.5+.5;
    float s=texture(shadow,q);
    float nl=abs(dot(a,sun));
    float ambient=.53+.39*abs(norm.z);
    vec3 bounce=vec3(.263,.359,.412)*ambient;
    vec3 light=vec3(3.2,1.796,.844)*(s*nl);
    if(k==20)discard;
    if(k==22||k==24)al=vec3(.099,.102,.106);
    if(k==9){
       float layer=texelFetch(palette,ivec2(int(id),1),0).b;
       float cover=texture(foliage,vec3(uvLeaf,layer)).a;
       if(rnd>cover*1.47+.035)discard;
       opacity=.443+min(.387,cover*.591);
       al*=vec3(.748,.625,.541);
       light=vec3(1.04,.631,.312)*s;
    }
    if(k==3||k==16){
       al=al*.69+vec3(.014,.021,.026);
       light*=.124;
       opacity=.86;
    }
    if(k==14){al*=.75;opacity=.82;}
    if(k==6||k==10)al*=.778;
    vec3 result=al*(light+bounce);
    if(k==7)result=vec3(.079,.157,.163);
    if(k==11)result=al*vec3(.49,.304,.184);
    // 抗并发覆盖。实体比稀疏植物优先，每个像元在全部采样中保留更明亮的方向。
    vec3 rgb=sqrt(clamp(result*.46,0.,1.))*opacity;
    uint packet=packUnorm4x8(vec4(rgb.bgr,opacity));
    imageAtomicMax(field,ivec3(uv*vec3(imageSize(field))),packet);
}
