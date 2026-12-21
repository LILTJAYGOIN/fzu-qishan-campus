// 叶柄近根波面，速度按短重力波估值，随风压强弱变化。沿正视法线产生微弱亮暗交替。
layout(std430,binding=5) readonly buffer StemContact {
   vec4 rootTable[];
};
uniform int stemCount;
void meniscus(vec2 pos,float t,float span,float px,float energy,inout vec2 d,inout float contact){
   if(stemCount<=0||span>.044)return;
   ivec2 id=ivec2(floor(pos/.60));
   uint hashID=(uint(id.x)*73856093u ^ uint(id.y)*19349663u)&16383u;
   uvec2 info=uvec2(rootTable[hashID].xy);
   float anti=1.-smoothstep(.008,.044,span);
   float core=1.-smoothstep(.002,.022,px);
   for(uint j=0u;j<info.y;++j) {
      vec4 s=rootTable[info.x+j];
      vec2 delta=pos-s.xy;
      float r=length(delta);
      if(r>.234) continue;
      float w=s.z;float extent=.204+.029*sin(w);
      float pitch=80.+12.*cos(w*3.);
      float spread=1.-smoothstep(.011,extent,r);
      float gain=.29+.21*energy+.41*sq(.5+.5*cos(4.53*t+w));
      float ripple=cos(pitch*r-t*sqrt(9.81*pitch)+w)*(.022*anti*spread*spread*gain);
      float edge=exp(-max(0.,r-s.w)*142.);
      d+=delta/max(.005,r)*(.119*core*edge+ripple);
      contact=min(contact,1.-.398*edge*core-.21*exp(-27.*r)*anti);
   }
}
