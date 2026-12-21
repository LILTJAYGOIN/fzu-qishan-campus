// 固定在曲面上的叶脉。枝状暗脉、蓝绿粉蜡正面、透光黄绿叶背分别求值。
void lotusLeaf(int kind,vec3 p,vec2 uvL,float v,inout vec3 alb,inout vec3 n,inout float rough,float face,float px,out float thickness){
   float footprint=px*(1.+.271/(.23+face));
   thickness=.0;
   if(kind==26){
      float outer=smoothstep(.06,.496,abs(uvL.x-.5));
      float bl=uvL.y;
      float rim=smoothstep(.69,1.,bl+.067*outer);
      float vein=.5+.5*sin(uvL.x*58.+bl*5.3+v*26.);
      float pink=sat(.069+.186*outer+.533*rim+.26*bl*v+.139*(v-.37));
      alb=mix(vec3(.909,.819,.685),vec3(.818,.127,.347),pink);
      alb=mix(alb,vec3(.831,.298,.378),.571*rim*outer);
      alb*=.887+bl*.119+(vein-.5)*.211*(1.-smoothstep(.001,.016,px));
      rough=.366+.138*outer;
      return;
   }
   bool lower=uvL.y>1.3;
   if(lower)uvL.y-=2.;
   vec2 t=uvL*2.-1.;
   float r=max(.0001,length(t));
   vec2 dir=t/r;
   float angle=atan(t.y,t.x+.000001);
   float z=sin(3.*angle+v*16.23)+cos(angle*2.-v*31.);
   float id=floor(17.+8.*v);
   float a=(angle*id+.47*sin(3.*angle)+.41*cos(2.*angle+v*7.)+v*13.121+.56*r)/6.2831853;
   float delta=fract(a+.5)-.5;
   // 叶缘约 18 至 24 根主脉。按脉距而非世界宽度滤除远处过细的线。
   float gap=.271*6.2831853*r/id;
   float blur=clamp(footprint/max(.003,gap),.015,.92);
   float target=.014+.013*(1.-r);
   float major=(1.-smoothstep(target*.41,.68*blur+target,abs(delta)))*min(1.,(.019+target)/(blur*.72));
   major*=smoothstep(.043,.116,r)*(1.-smoothstep(.794,1.13,r));
   float vv=sin(29.*r+v*18.+.21*z);
   float fork=abs(fract(7.8*r-abs(delta)*1.2+.058*vv+.082*sin(5.*angle+.61*v))-.5);
   float vein=(1.-smoothstep(.0,.039+.38*blur,fork))*min(.49,.071/blur);
   vein*=1.-smoothstep(.005,.021,footprint);
   float age=smoothstep(.653,.883,v);
   float rip=smoothstep(.77,1.,r+.041*z);
   float scratch=fb(t*.258+v*1.813,max(.0,log2(585.*px)));
   float yellow=smoothstep(.48,.83,scratch+.104*rip);
   float senescent=smoothstep(.51,.81,scratch);
   float burn=age*rip*smoothstep(.45,.736,scratch+.091*z+.082*vv);
   float pore=gnoise(t*.351+v*17.,max(.0,log2(782.*px)));
   float center=1.-smoothstep(.031,.12,r);
   alb*=.891+.218*pore;
   alb*=.813+.144*r+.193*scratch;
   alb*=vec3(.935,1.102,1.217);
   float patches=smoothstep(.341,.681,scratch+.067*z+.039*vv);
   alb*=mix(vec3(.921,.866,.903),vec3(1.031,1.087,1.132),patches);
   if(lower)alb=mix(alb*vec3(1.578,1.317,1.136),vec3(.142,.231,.086),.227);
   alb=mix(alb,vec3(.384,.481,.137),center*(lower?.508:.773));
   vec3 worn=mix(alb*vec3(1.517,1.121,.571),vec3(.243,.142,.058),senescent);
   alb=mix(alb,worn,age*yellow*(.142+.506*rip));
   alb=mix(alb,worn*.785,burn);
   // 外侧受雨冲刷、虫蚀和失绿。附着在叶片的局部坐标上，随风保持形状。
   float speckle=gnoise(1.029*t+.674*v,max(.0,log2(671.*px)));
   float fringe=smoothstep(.757,.994,r+.029*z+.117*(pore-.45));
   float wear=(.122+.826*age)*smoothstep(.461,.738,.557*scratch+.28*pore+.163*speckle+.087*vv);
   float lesion=smoothstep(.643,.831,speckle+.197*(pore-.44))*(.54*wear+.31*fringe);
   vec3 browning=mix(vec3(.184,.091,.025),vec3(.369,.301,.102),pore);
   alb=mix(alb,browning,clamp(.855*fringe*wear+.81*lesion,0.,.833));
   alb*=1.+.173*(speckle-.495)*(1.-smoothstep(.003,.017,footprint));
   float veinage=major+vein*.424;
   thickness=min(.88,veinage*(lower?.917:.481)+.15*center+.327*age+.152*(1.-patches));
   float ribdot=cos(a*6.2831853);
   float bump=(.658+.298*r)*(1.-smoothstep(.26,.632,blur));
   alb*=1.+.068*ribdot*bump;
   alb=mix(alb,alb*vec3(.49,.572,.44),veinage*(lower?.931:.48));
   if(!lower)alb+=vec3(.013,.032,.009)*veinage;
   rough=.394+.173*age-.083*major;
   // 带接触暗边的水滴随低处汇聚，凸面只在足够接近时可见。
   if(footprint<.022&&!lower){
      vec2 c=t*9.4+v*1.1;
      vec2 ij=floor(c);
      vec2 shft=vec2(hash(ij+v),hash(ij.yx-2.-v));
      vec2 xy=fract(c)-.24-.52*shft;
      float b=hash(ij+vec2(v+32.,.678));
      float size=(.031+.213*b*b*b)*(.741+.74*center);
      float drop=(1.-smoothstep(.614,1.,length(xy)/size))*step(.86,b)*(1.-smoothstep(.001,.016,footprint));
      rough=mix(rough,.074,drop);
      vec2 d=xy/size;
      n=normalize(n+vec3(.021*major*dir+drop*d*.718,.026*vein));
      alb*=1.-.319*drop;
   }
}
