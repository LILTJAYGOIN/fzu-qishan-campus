// 两个门厅内灯与反射。灯组位置由几何生成器同一平面定义，不依赖镜头方向。
// 灯贴天花。合并相邻灯带，采用最接近的一行加左右侧墙反弹的近似项。
float stripLamp(vec3 v,vec3 normal,float halfLen){
   v.y-=clamp(v.y,-halfLen,halfLen);
   float dd=dot(v,v)+.122;
   float co=max(.0,dot(v,normal))*max(.0,v.z)/dd;
   return co/(.663+dd);
}
void foyer_lighting(vec3 p,vec3 normal,vec3 alb,int k,int id,float ao,float lr,
                    vec3 R,float fresnel,float px,float dst,inout vec3 light) {
   if(p.x> -305. || p.x< -378. || p.y<42. || p.y>154. || p.z>16.52)return;
   vec2 ax=vec2(.95867089,.28451734);
   vec2 ay=vec2(-.28451734,.95867089);
   vec2 delta=p.xy-vec2(-318.52746,56.94436);
   vec3 sx=vec3(dot(delta,ax),dot(delta,ay),p.z);
   vec3 n0=vec3(dot(normal.xy,ax),dot(normal.xy,ay),normal.z);
   vec2 cc=p.xy-vec2(-343.29397,128.06105);
   vec3 sc=vec3(dot(cc,ay),-dot(cc,ax),p.z);
   vec3 nc=vec3(n0.y,-n0.x,n0.z);
   vec3 bounce=vec3(.0);
   bool xRoom=abs(sx.x)<3.512 && sx.y>.432 && sx.y<8.87 && sx.z<4.479;
   bool chem=abs(sc.x)<7.043 && sc.y>4.448 && sc.y<20.813 && sc.z>3.792 && sc.z<7.27;
   // 化院连廊的下层夹胶玻璃。整条水平玻璃带共享透反率，上层仍保留天空和楼身。
   if(k==3&&abs(sc.x)<12.17&&abs(sc.y-10.91)<.41&&sc.z>8.358&&sc.z<15.962){
       float spandrel=1.-smoothstep(11.288,11.455,sc.z);
       vec3 sky=vec3(.164,.216,.254)*(.859+.254*lr);
       float low=.29*spandrel+.046;
       light=mix(light,sky,low*(1.-.673*fresnel));
   }
   if(k==19&&id==245&&abs(sc.y-4.017)<.112&&sc.z>8.443&&sc.z<9.948){
       // 亚光红漆面的天空漫反射。笔画自身有厚度，背支架仍按铁灰处理。
       light+=vec3(.119,.009,.004)*(.769+.238*lr)*(.644+.356*ao);
   }
   if((k==9||k==12)&&abs(sc.x)>5.81&&abs(sc.x)<12.89&&sc.y> -12.73&&sc.y<9.18&&sc.z<9.61){
       // 浅墙和雨后石阶对林下叶片、枝杆的二次反光。远离墙基后按距离递减。
       float edge=abs(sc.x);
       float panel=1.-smoothstep(5.67,13.989,sc.y);
       float ground=1.-smoothstep(2.322,7.347,sc.z);
       float sidewall=1.-smoothstep(1.37,6.049,abs(edge-11.942));
       float side=(sc.x<.0?1.09:.56)*panel*sidewall;
       vec3 courtyardBounce=vec3(.202,.191,.166)*side+vec3(.089,.113,.125)*ground;
       float kick=k==12?1.767:1.133;
       light+=kick*alb*courtyardBounce*(.29+.71*ao)*(.553+.371*abs(nc.z)+.339*lr);
       if(k==9){
           float gloss=.253+.437*smoothstep(.339,.726,lr)+.31*max(.0,nc.z);
           light+=vec3(.011,.014,.018)*gloss*side*ao;
       }
   }
   if(xRoom){
       float lum=.0;
       for(int l=-1;l<=1;l+=2){
          float y=3.03+2.53*clamp(round((sx.y-3.03)/2.53),0.,2.);
          lum+=stripLamp(vec3(float(l)*1.625,y,4.31)-sx,n0,.512);
       }
       float open=smoothstep(.91,2.09,sx.y);
       vec3 base=vec3(.879,.921,.924);
       vec3 flux=base*(.231+.171*lr)*(.54+.46*open)+vec3(.997,.962,.91)*(1.916*lum);
       if(k==11&&id!=127&&id!=128)light+=vec3(.774,.789,.787);
       else if(k!=3&&k!=20&&id!=127&&id!=128){
           bounce+=flux;
           float tile=1.-smoothstep(.221,.34,sx.z);
           float center=1.-smoothstep(.817,1.828,abs(abs(sx.x)-1.625));
           light+=base*.067*center*tile;
       }
   }
   if(chem){
       float x=2.178*clamp(round(sc.x/2.178),-1.,1.);
       float y=9.046+1.91*clamp(round((sc.y-9.046)/1.91),.0,2.);
       float lum=stripLamp(vec3(x,y,7.079)-sc,nc,.089);
       float back=smoothstep(9.071,14.121,sc.y);
       float side=smoothstep(3.81,4.15,abs(sc.x))*smoothstep(13.881,15.157,sc.y);
       if(k==11&&id!=127&&id!=128){
           light+=vec3(.347,.339,.302)*(.728+.479*side);
       }else if(k!=3&&k!=20&&id!=127&&id!=128){
           bounce+=vec3(.932,.908,.892)*(.047+.164*side);
           bounce+=vec3(.878,.795,.687)*(.073*back+.723*lum);
           if(abs(sc.y-14.156)<.084&&abs(sc.x)<3.928&&sc.z>4.05){
               float strip=exp(-sq((sc.x-x)/(.27+.213*max(.0,7.18-sc.z))));
               float wash=strip*(1.-smoothstep(.197,2.746,7.241-sc.z));
               bounce+=vec3(.616,.451,.26)*wash+vec3(.154,.124,.104);
               if(sc.z<5.98&&k==2){
                  vec3 reflWall=traceGlass(p,normal,R,dst,.44,p.z);
                  light+=min(vec3(.573),reflWall)*(.113+.371*fresnel);
               }
           }
       }
   }
   if(xRoom || chem){
       light+=alb*bounce*(.39+.61*ao);
       if(k==20&&abs(normal.z)<.38){
           vec4 reflection=planeLight(p,normal,R,px,.311,dst);
           vec3 environment=traceGlass(p,normal,R,dst,.081,p.z);
           vec3 image=mix(environment,reflection.rgb,reflection.a);
           light=mix(light,min(vec3(1.537),image)*(.454+.186*lr),.653+.289*fresnel);
       }
   }
   // 雨棚边梁与挂点。沿顶部的积灰和锈渍顺重力方向延伸。
   if(abs(sx.x)<2.78 && sx.y<1.93 && sx.y>-2.56 && sx.z>3.68 && sx.z<4.051 && k==4) {
       float arcs=gnoise(vec2(sx.x+.573*sx.y,.175*sx.z)*1.643,.0);
       float joints=1.-smoothstep(.0,.14,abs(sx.x-1.23*round(sx.x/1.23)));
       float rust=smoothstep(.4,.82,arcs+.236*joints+.124*lr-.117);
       light*=mix(vec3(1.),vec3(.618,.569,.515),rust);
   }
}
