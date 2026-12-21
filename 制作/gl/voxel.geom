#version 430
layout(triangles) in;
layout(triangle_strip,max_vertices=3) out;
in vec3 vpos[];
flat in uint vm[];
flat in float leafRandom[];
in vec2 leafUV[];
uniform vec3 voxMin,voxInv;
out vec3 hit;
out vec2 uvLeaf;
flat out vec3 norm;
flat out uint id;
flat out float rnd;
void main(){
 vec3 a=vpos[0],b=vpos[1],c=vpos[2];
 vec3 m=cross(b-a,c-a);
 if(dot(m,m)<.00000000001)return;
 vec3 low=(min(a,min(b,c))-voxMin)*voxInv;
 vec3 high=(max(a,max(b,c))-voxMin)*voxInv;
 if(any(lessThan(high,vec3(.0)))||any(greaterThan(low,vec3(1.))))return;
 vec3 M=abs(m);
 int axis=M.z>max(M.x,M.y)?2:(M.y>M.x?1:0);
 for(int i=0;i<3;i++){
   hit=vpos[i];norm=normalize(m);
   uvLeaf=leafUV[i];id=vm[0];rnd=leafRandom[0];
   vec3 q=(hit-voxMin)*voxInv;
   vec2 st=axis==2?q.xy:axis==1?q.xz:q.yz;
   gl_Position=vec4(st*2.-1.,0.,1.);
   EmitVertex();
 }
 EndPrimitive();
}
