#version 430
in vec3 coord;
in vec3 faceN;
in vec2 st;
in float variance;
in float role;
out vec3 point;
flat out vec3 normal;
flat out float seed;
flat out float kind;
out vec2 glassUV;
uniform mat4 vp;
void main(){
   gl_Position=vp*vec4(coord,1.);
   gl_ClipDistance[0]=1.;
   normal=faceN;
   seed=variance;
   point=coord;
   kind=role;
   glassUV=st;
}
