// 紫金楼。实物门灯、玻璃和入口门槛，反弹按门厅的空间范围计算。
uniform sampler2D porchField;
void lobby(vec3 p,vec3 normal,vec3 al,int k,int id,float ao,float lr,
           vec3 R,float fresnel,float px,float dst,inout vec3 light) {
   vec2 delta=p.xy-vec2(-16.59271,519.67670);
   if(max(abs(delta.x),abs(delta.y))>29.4||p.z<.05||p.z>20.68)return;
   vec2 ax=vec2(.95980529,.28066671),ay=vec2(-.28066671,.95980529);
   vec3 b=vec3(dot(delta,ax),dot(delta,ay),p.z);
   vec3 n=vec3(dot(ax,normal.xy),dot(ay,normal.xy),normal.z);
   // 南翼上两层和入口右首跨。反射受实际开扇角控制，未遮挡部分透至后方的布帘。
   bool upper=b.z>12.386&&b.x>-18.89&&b.x<26.822;
   bool lower=b.z>4.918&&b.z<11.54&&b.x>5.43&&b.x<8.93;
   if((upper||lower)&&b.y>-5.11&&b.y< -3.832) {
       float exposed=smoothstep(-4.461,-4.026,b.y);
       float ripple=fb(vec2(b.x*.43,b.z*.036),max(.0,log2(1.+px*3.57)));
       if(k==20){
          vec4 hit=planeLight(p,normal,R,px,.177,dst);
          vec3 sky=traceGlass(p,normal,R,dst,.103,p.z);
          vec3 reflection=min(vec3(1.271),mix(sky,hit.rgb,hit.a));
          float clearcoat=.627+.236*fresnel;
          vec3 glass=reflection*clearcoat*vec3(.847,.961,.967);
          light=mix(light,glass+.013,.867);
       }else if(k==3||id==127||id==128){
          light*=vec3(.976,1.012,.973)*(.878+.207*ripple);
       }else if((id==111||id==174||id==114||id==122)&&b.y> -4.078){
          // 布料靠近窗上沿时受遮挡，侧开口处留有天光漫反射。
          float y=upper?mod(b.z-12.985,4.072):mod(b.z-4.983,3.862);
          float bounce=.061+.067*abs(n.y)+.041*smoothstep(.12,1.82,y);
          light=(light*.536+al*vec3(.844,.936,.993)*bounce)*(.49+.51*ao);
       }else if(id==49||id==41||id==46){
          float oxide=smoothstep(.344,.769,ripple);
          light*=mix(vec3(.861,.876,.843),vec3(1.086,1.057,1.014),oxide);
          if(id==46)light+=vec3(.017,.019,.022)*ao*exposed;
       }
       return;
   }
   bool hall=b.x>-12.63&&b.x<3.582&&b.y<4.321&&b.y> -5.51&&b.z>4.398;
   if(!hall)return;
   if(id==244&&abs(b.x)<2.02&&b.z>7.1&&b.z<8.119){
       // 电子显示字符压在深色板内。远处按发光面积平均，近处才分辨灯点。
       vec2 led=fract((b.xz-vec2(.0,7.608))/.029)-.5;
       float dotted=.105+.895*(1.-smoothstep(.26,.501,length(led)));
       light*=vec3(.541,.499,.498)*mix(dotted*1.82,1.,smoothstep(.004,.026,px));
       return;
   }
   float side=smoothstep(-12.64,-12.32,b.x)*(1.-smoothstep(3.31,3.58,b.x));
   float north=1.-smoothstep(3.832,4.34,b.y);
   float plaza=1.-smoothstep(1.77,4.22,abs(b.x));
   float edge=smoothstep(-5.569,-4.62,b.y);
   vec3 flux=vec3(.0);
   if(b.z<7.121&&b.y>=-.36&&abs(b.x)<=2.15){
       // 门内三排灯。坐标取自同一座门廊的排灯平面。
       float lamps=.0;
       for(int j=0;j<3;j++){
          float y=j==0?.184:j==1?1.811:3.602;
          float x=1.22*clamp(round(b.x/1.22),-1.,1.);
          lamps+=stripLamp((vec3(x,y,6.897)-b).yxz,n.yxz,.299);
       }
       flux+=vec3(1.,.941,.803)*clamp(.184+lamps*1.341,.1,1.28);
   }
   float open=1.-smoothstep(-2.9,3.59,b.y);
   float above=smoothstep(7.1,8.199,b.z);
   // 在外部天光与入口内光之间过渡。露台下口只接受外面地坪的反弹。
   flux+=vec3(.981,.942,.891)*(.055+.178*open)*side*edge*north;
   // 门灯射出玻璃后的余光、雨后亮平台对行人和门框内缘的反弹。
   float threshold=exp(-.294*sq(b.y+.493)-.173*sq(b.x+.57));
   float headroom=smoothstep(4.32,4.54,b.z)*(1.-smoothstep(6.158,6.94,b.z));
   flux+=vec3(.986,.901,.764)*threshold*(.068+.103*max(n.z,.0))*smoothstep(-4.72,-3.69,b.y);
   flux+=vec3(.868,.925,.973)*edge*side*open*headroom*(.109+.151*max(-n.z,.0))*(1.-smoothstep(.17,.73,b.y));
   if(above>.0&&b.y> -1.282){
       float l1=min(abs(b.x+10.26),abs(b.x+6.98));
       float l2=min(min(abs(b.x+3.137),abs(b.x+.71)),abs(b.x-2.331));
       float dy=min(abs(b.y+.16),abs(b.y-2.64));
       float lamp=sq(min(l1,l2))+sq(dy)+sq(11.645-b.z);
       flux+=vec3(1.,.913,.825)*above*side*north*(.069+.71/(lamp+.46));
   }
   bool lampsOnGlass=(id==127||id==128);
   if(k==11&&!lampsOnGlass)light+=vec3(.686,.667,.532);
   else if(k==3||k==20||lampsOnGlass){
       vec4 hit=planeLight(p,normal,R,px,.236,dst);
       vec3 ref0=traceGlass(p,normal,R,dst,.082,p.z);
       vec3 reflected=min(vec3(1.491),mix(ref0,hit.rgb,hit.a));
       if(k==20)light=mix(light,reflected*.516+.021,.719+.162*fresnel);
       else if(lampsOnGlass)light=light*.366+reflected*(.179+.323*fresnel);
       else light+=reflected*(.11+.129*fresnel)*(.68+.32*ao);
   }else if(k!=19){
       light+=al*flux*(.41+.59*ao);
   }
   float h=min(abs(b.z-4.407),abs(b.z-8.153));
   if(h<.039&&n.z>.83&&b.y>-4.376&&b.x>-12.99&&b.x<4.48){
       vec2 coord=(b.xy+vec2(13.,4.38))/vec2(17.5,9.);
       vec2 vis=textureLod(porchField,coord,max(.0,log2(px*64.))).rg;
       float oc=b.z>7.?vis.g:vis.r;
       // 距边缘近处遮光更强。仅修接触，保留天空和顶棚的原有照明。
       light*=1.-.678*smoothstep(.045,.943,oc)*(1.-smoothstep(.017,.039,h));
   }
}

