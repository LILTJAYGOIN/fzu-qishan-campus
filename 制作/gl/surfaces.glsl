// 物理面积定标的微表面。所有扰动坐标从世界位置或稳定面坐标得到。
uniform sampler2DArray scanColor;
uniform sampler2DArray scanNormal;
uniform sampler2D soil;
uniform sampler2D gloss;
uniform sampler2D surfaceUV;
vec4 texarg(vec2 p,float px,float scale,float index){
 return vec4(p/scale,index,max(.0,log2(max(.00001,px)*1024./scale)-.36));
}
vec4 scan(vec4 v){
 vec4 sr=textureLod(scanColor,v.xyz,v.w);
 vec3 lin=sr.rgb*1.99;
 return vec4(max(vec3(.16),lin*lin),sr.w);
}
vec2 grain(vec4 v){return 2.*textureLod(scanNormal,v.xyz,v.w).rg-1.;}
#include "bookends.glsl"
float mottled(vec2 x,float lod){
 return .57*fb(x*.046,max(.0,lod-1.41))+.28*fb(mat2(.91,.41,.41,-.91)*x*.173,lod)+.15*fb(x*.62,lod+1.);
}
float band(float t,float a,float b){
 return smoothstep(a-b,a,t)*(1.-smoothstep(a,a+b,t));
}
void surfaceDetail(vec3 p,inout vec3 al,inout vec3 n,inout float rough,inout float wet,
   out float film,inout float ao,int id,int k,float px,float lod,vec3 v,vec2 wall,vec2 face,vec3 rnd,float lr) {
  film=0.;
  bool floorFace=abs(n.z)>.71;
  vec3 tan1=floorFace?vec3(1.,0.,.0):normalize(vec3(-n.y,n.x,.0));
  vec3 tan2=cross(n,tan1);
  float projpx=px*(1.+.43/(.23+abs(dot(v,n))));
  vec4 data=vec4(0.);
  if(abs(p.z)<2.711)data=textureLod(soil,(p.xy-vec2(.0,205.))/1536.+.5,max(.0,lod-5.5));
  float detail=(rnd.b-.5)*.079+(lr-.5)*.19;
  al*=1.+detail;
  vec2 perturb=vec2(.0);
  // 晋江楼按塔基真尺寸定位。横向幕墙分格跟随立面，不随镜头在屏幕上漂移。
  vec2 tower=p.xy-vec2(359.45028,257.38717);
  vec2 localJ=vec2(dot(tower,vec2(.95941247,.28200658)),dot(tower,vec2(-.28200658,.95941247)));
  bool J1=abs(localJ.x)<18.99&&abs(localJ.y)<18.81&&p.z>21.91;
  bool J2=localJ.x>-47.1&&localJ.x<59.7&&localJ.y>-69.663&&localJ.y<41.6&&p.z>9.72&&p.z<24.16;
  if(id==17&&(J1||J2)){
     // HZ04 白色板缝与挂水。纵向渗迹在檐口和窗台下方分叉，在收口处积水。
     vec2 normJ=vec2(dot(n.xy,vec2(.95941247,.28200658)),dot(n.xy,vec2(-.28200658,.95941247)));
     bool along=abs(normJ.y)>abs(normJ.x);
     float pitch=J1?(along?1.1475:1.1325):1.13354;
     float x=along?localJ.x:localJ.y;
     float u=(x+(J1?(along?18.36:18.12):(along?19.61:17.1)))/pitch;
     float start=p.z<38.7?30.33:p.z<64.3?51.545:74.925;
     float hz=J1?4.256:4.833;
     float t=J1?(p.z-start)/hz+(p.z>64.3?.5:.0):(p.z-11.158)/hz-.5;
     vec2 sheet=vec2(floor(u),floor(t*2.+.5));
     float age=hash(sheet+vec2(136.,38.));
     float span=max(.0,1.-smoothstep(.116,.578,px));
     float rise=p.z<=21.35?21.174:p.z<38.68?37.72:p.z<64.13?63.23:p.z<84.48?84.41:97.913;
     // 主楼楼带和大板。两侧留缝，底口有明暗不同的微斜面。
     float g1=grid(u,.006/pitch,projpx/pitch);
     float g2=grid(2.*t+.5,.0041,projpx*2./hz);
     float edge=grid(u+.017,.009/pitch,projpx/pitch);
     float offset=gnoise(vec2(x/15.81,p.z/45.),max(.0,lod-2.5));
     float line=fb(vec2(x*.412,p.z*.012),lod-1.114);
     float rain=fb(vec2(x*.168,p.z*.021),lod-.373);
     float fluted=fb(vec2(x*.527,p.z*.063),lod+.21);
     float drip=smoothstep(.484,.746,.353*rain+.21*offset+.438*line+.154*(fluted-.471));
     float fromTop=max(.0,rise-p.z);
     float crown=exp(-fromTop*(.284+.643*rain));
     float trough=abs(fract(t-.265+.5)-.5)*hz;
     float hem=exp(-trough*2.112);
     float runoff=drip*(.083+.591*crown+.179*hem);
     float ageVar=(age-.5)*(.086+.067*span);
     // 同一板带日晒、积灰相似。雨带和检修换板按世界位置或整块面板成组变化。
     float batch=hash(floor(sheet*vec2(.333,.39))+vec2(57.,107.));
     ageVar+=.049*(batch-.494);
     float deposit=smoothstep(.38,.688,line*.679+rain*.321);
     float wash=smoothstep(.38,.753,fluted*.62+rain*.38);
     runoff+=.131*deposit*exp(-fromTop*.35)+.124*wash*hem;
     vec4 dust=texarg(wall,projpx,7.514,11.);
     float shadow=clamp(.995-.476*g1-.237*g2+.21*edge+ageVar,.48,1.146);
     float soil=.207*(offset-.47)+.092*(line-.553)-.772*runoff;
     if(floorFace){
        shadow=.956;
        soil=soil*.362+.118*(lr-.5);
     }
     al=vec3(.611,.626,.645)*clamp(shadow+soil,.423,1.239)*(.977+.127*(scan(dust).rgb-.822));
     perturb=grain(dust)*.082;
     perturb+=vec2((age-.5)*.021*span-.059*g1+.029*edge,.013*(line-.5));
     rough=clamp(.493+.156*(lr-.5)-.174*runoff,.219,.689);
  }else if((id==100||id==101||id==104)&&J1&&p.z>87.91){
     float index=abs(dot(n.xy,vec2(.95941247,.28200658)))>.666?localJ.y:localJ.x;
     float pitch=abs(dot(n.xy,vec2(.95941247,.28200658)))>.666?1.34875:1.182;
     float offset=pitch>1.27?15.888:5.64;
     vec2 uv0=vec2((index+offset)/pitch,(p.z-92.791)/2.589);
     float joints=max(grid(uv0.x,.005,projpx/pitch),grid(uv0.y,.003,projpx/2.589));
     float panel=hash(floor(uv0));
     float stain=fb(vec2(.217*index,p.z*.068),lod-.122);
     al*=vec3(.701,1.18,1.376)*(.899+.149*panel+.16*(stain-.416)-.612*joints);
     perturb+=vec2(.013*(panel-.48),.011*(stain-.5));
     rough=.39+.22*panel;
  }else if(id==106){
     vec4 p0=texarg(wall,projpx,.389,14.);
     vec4 stains=texarg(wall+vec2(.149,.534),projpx,5.26,5.);
     al*=clamp(.322*scan(p0).rgb+.177*scan(stains).rgb+.469,vec3(.649),vec3(1.435));
     rough=.74-.28*lr;
     perturb+=grain(p0)*.142;
     wet=abs(n.z)>.81?.43*max(.11,lr):.0;
  }else if(id==13){
     vec2 center=p.xy-vec2(452.7419,139.23629);
     float xx=dot(center,vec2(-.290368,.956915));
     vec2 coord=vec2(abs(xx)-18.99,p.z-.32);
     float drift=fb(vec2(.092*xx,p.z*.0041),lod-.998);
     float runoff=fb(vec2(.212*xx,p.z*.0217),lod-.433);
     float edge=grid(coord.x/.608+.5,.013,px/.608);
     float rows=grid(coord.y/1.119,.011,px/1.119);
     vec4 gran=texarg(coord+vec2(.345,.24),projpx,1.31,14.);
     vec4 rawStone=texarg(coord,projpx,2.9,4.);
     vec3 granColor=min(vec3(1.78),.62*scan(gran).rgb+.38*scan(rawStone).rgb);
     float variance=hash(floor(coord/vec2(.608,1.119)+vec2(.5,0.)));
     float finish=smoothstep(.296,.642,drift*.67+.33*runoff);
     al*=mix(vec3(.38,.4,.41),vec3(1.54,1.42,1.39),finish)*(.74+.4*variance)*(1.-.791*max(edge,rows));
     al*=mix(vec3(1.),granColor,.856);
     perturb+=grain(gran)*.591+grain(rawStone)*.316;
     rough=.23+.32*finish;
  }else if(k==1||k==2){
    // 局部砖差、被风驱动的立面径流、地面的溅污带
    bool glassWall=id==17||id==20;
    vec2 tile=k==1?vec2(.231,.09):vec2(1.032,.664);
    if(id==4||id==8)tile=vec2(.134,.12);
    if(id==15||id==12)tile=vec2(1.095,.753);
    if(id==17)tile=vec2(1.19,1.063);
    if(id==23)tile=vec2(.0975,.0975);
    // Z2 的面砖是窄边朝上、上下通缝的陶砖。窗台与底部另有局部冲刷。
    vec2 zi=p.xy-vec2(-16.59271,519.67670);
    bool ceramic=id==2&&abs(dot(zi,vec2(-.28066671,.95980529))+.86)<18.2&&
                 abs(dot(zi,vec2(.95980529,.28066671))-16.77)<38.6;
    if(ceramic)tile=vec2(.0614,.228);
    vec2 w=wall/tile;
    if(id==15)w.y=(p.z-.422)/.753;
    w.x+=k==1&&!ceramic?mod(floor(w.y),2.)*.5:.0;
    float gaps=max(grid(w.x,.004/tile.x,projpx/tile.x),grid(w.y,.004/tile.y,projpx/tile.y));
    float variation=(hash(floor(w))-.5)*(.159)*(1.-smoothstep(.047,.489,px));
    vec4 fine=texarg(wall,projpx,1.76,11.);
    vec4 patina=texarg(wall+19.47,projpx,4.41,2.);
    vec4 pat=scan(patina);
    vec4 coarse=scan(fine);
    float stretch=fb(wall/vec2(16.6,111.),max(0.,lod-1.));
    float stripes=fb(wall/vec2(3.27,40.),lod);
    float drip=fb(wall/vec2(1.52,23.81),lod+1.);
    float stain=clamp((.31*stretch+.46*stripes+.23*drip-.428)*3.66,.0,.93);
    float air=smoothstep(.0,.97,p.z+.04);
    float bleed=1.-smoothstep(.0,.081+stretch*.083,min(1.-face.y,face.y));
    if(floorFace)bleed*=.21;
    float runoff=(.58+.84*bleed)*stain;
    float weight=glassWall?.55:1.;
    float aging=.994-weight*(.166*runoff+bleed*.028+(.185+.12*drip)*(1.-air));
    bool bookSkin=(id==15||id==14)&&!floorFace&&abs(p.x-5.)<83.&&abs(p.y)<79.;
    al*=aging*(1.-(bookSkin?.073:(id==15?.29:.53))*gaps+variation*(bookSkin?.29:1.));
    if((id==18||id==20||id==26)&&!floorFace){
        galleryFaces(p,lod,projpx,drip,stripes,float(id),al,rough);
    }
    if(ceramic){
      float rainfoot=1.-smoothstep(.1,1.68,p.z+.12*drip);
      float corbel=1.-smoothstep(.087,.44,abs(p.z-4.023));
      al*=vec3(.995,1.108,1.29)*(.866+.168*stretch+.134*drip);
      al*=1.-rainfoot*.144*stripes-.24*corbel*runoff;
      vec2 local=vec2(dot(zi,vec2(.95980529,.28066671)),dot(zi,vec2(-.28066671,.95980529)));
      if(local.y< -4.207&&local.y> -4.84&&local.x>-18.93&&local.x<26.852&&p.z>11.748){
          // 由台口和金属压条定位雨迹，墙中间不加等距脏线。
          float post=abs(mod(local.x+18.93-.991+1.82508,3.650167)-1.82508);
          float edge=abs(post-.403);
          float under=mod(12.949-p.z,4.072);
          float flow=1.-smoothstep(.021,.109+.181*drip,edge);
          float tail=1.-smoothstep(.04,.681+stripes,under);
          float desc=1.-smoothstep(.076,.618,20.263-p.z);
          float old=fb(vec2(local.x*.082,p.z*.281),lod);
          float salt=smoothstep(.49,.712,drip*1.12-.12*old)*flow*tail;
          float stain=(.35+.65*stripes)*(.257*flow*tail+.128*desc+.132*tail*drip);
          float cluster=hash(floor(w/vec2(12.,4.))+vec2(58.78,19.12));
          float warm=hash(floor(w)+vec2(355.13,789.71));
          float streak=fb(vec2(local.x*1.143,p.z*.149),lod+.37);
          float chalk=smoothstep(.63,.882,streak*.774+cluster*.226)*tail;
          float mottle=1.-smoothstep(.016,.123,projpx);
          al*=1.-1.13*stain;
          al*=1.+(.162*(cluster-.5)+.134*(warm-.5))*mottle;
          al*=mix(vec3(.929,.997,1.021),vec3(1.084,.983,.927),warm)*(.967+.064*streak);
          al+=vec3(.049,.044,.033)*salt+vec3(.02,.017,.013)*chalk;
          al*=mix(vec3(.843,.897,.938),vec3(1.111,1.057,1.023),smoothstep(.232,.801,old));
          rough=clamp(rough+.046*old-.291*stain,.212,.91);
      }
    }
    al*=vec3(1.)+weight*(.203*(pat.rgb-1.)+.284*(coarse.rgb-1.));
    al=mix(al,al*vec3(.54,.63,.48),.41*data.r+.12*data.a);
    perturb=.11*grain(fine)+.067*grain(patina);
    rough=clamp(rough-.164*runoff-.091*lr+.13*(pat.a-.5),.16,.93);
    if(bookSkin)bookPlates(p,projpx,n,lod,runoff,drip,al,rough,wet,perturb);
  }else if(k==5||k==8||k==13||k==15){
    vec3 aggregate=al;
    bool roof=(id>=68&&id<=70)||(id==67&&p.z>4.);
    bool sport=(k==13);
    bool mark=k==15;
    bool walk=id==72||id==73||id==74||id==75||id==66;
    bool lane=k==5||mark;
    vec4 arg=texarg(wall,projpx,walk?1.91:lane?1.716:2.38,walk?3.:lane?.0:2.);
    vec4 high=scan(arg);
    vec4 worn=texarg(wall+vec2(8.36,-2.11),projpx,27.7,1.);
    vec4 large=scan(worn);
    vec4 patina=texarg(wall+vec2(-.29,1.12),projpx,7.173,5.);
    vec4 plaster=scan(patina);
    float wetting=mottled(wall+vec2(6.8,-2.3),lod);
    float puddle=fb((wall+vec2(-23.,12.))/33.,max(.0,lod-1.8));
    float pool=.75*wetting+.25*puddle;
    float bands=.88+.224*fb(wall/77.,max(0.,lod-3.));
    float permeability=walk?.56:lane?.99:roof?.39:sport?.42:.52;
    float eddy=.63*data.g+.33*data.r;
    if(roof)eddy=.0;
    if(sport)eddy*=.24;
    float wear=mix(1.,.45,mark?.0:data.b);
    float roughwet=smoothstep(.44,.78,.965*pool+.065*puddle+.24*eddy-.074*data.b);
    wet=permeability*clamp(.053+.72*roughwet+.41*eddy,.0,1.)*smoothstep(.451,.9,n.z);
    // 封闭、很薄的局部水膜，有细碎不规则岸线
    float depression=.675*wetting+.273*puddle+.052*rnd.r+.215*eddy-.074*data.b;
    film=smoothstep(.566,.596,depression)*smoothstep(.463,.574,lr+.16*eddy);
    film*=smoothstep(.91,.998,n.z);
    film*=walk?.586:lane?1.:roof?.342:.34;
    if(mark)film*=.89;
    wet=max(wet,.812*film);
    if(walk){
        al*=mix(vec3(1.),high.rgb,.86)*mix(vec3(1.),plaster.rgb,.128);
        al*=1.-.25*data.g;
        al*=1.-.16*smoothstep(.54,.68,pool);
    }else if(roof){
        float block=max(grid(wall.x/3.54,.0034,px/3.54),grid(wall.y/2.84,.0041,px/2.84));
        float joins=max(grid(wall.x/1.181,.006,px/1.181),grid(wall.y/.71,.006,px/.71));
        vec4 stain=scan(texarg(wall.yx,projpx,17.81,5.));
        float roughness=clamp(.04+plaster.r*.473+stain.b*.22+.19*large.r+.24*(rnd.x-.5),.37,1.63);
        al*=mix(1.,roughness,.79)*(1.-.36*block-.14*joins);
        al*=.788+.414*lr;
        al*=mix(vec3(1.),vec3(.691,.714,.713),smoothstep(.47,.63,wetting));
        if(abs(p.z-22.526)<.004&&n.z>.966&&p.x< -200.&&p.x> -238.&&abs(p.y)<9.){
            float poolTop=runoffWing(p,lod,projpx);
            wet=max(wet,poolTop);
            film=max(film,poolTop);
            rough=mix(rough,.128,poolTop);
            al+=vec3(.036,.031,.019)*smoothstep(.025,.112,poolTop)*(1.-smoothstep(.141,.271,poolTop));
        }
    }else if(lane){
        al*=clamp(.78+.91*(large.rgb-.837)+.323*(high.rgb-1.),.273,1.51);
        al*=1.21-.278*data.b+.11*data.g;
        if(mark){
            float patinay=smoothstep(.47,.721,wetting+.124*(rnd.r-.5)+.015*data.b);
            float tatter=smoothstep(.586,.742,.521*plaster.r+.24*high.r+.21*lr-.32)*.52;
            al*=.83-.337*patinay;
            al=mix(al,vec3(.073,.071,.064)*high.rgb,tatter);
        }
    }else{
        al*=mix(vec3(1.),high.rgb,.46)*mix(vec3(1.),plaster.rgb,sport?.116:.215);
        if(!floorFace)al*=.92-.28*wetting;
    }
    al*=bands*(1.-.462*wet)*(1.-.253*film);
    perturb=(lane?.229:walk?.148:.16)*grain(arg)*(1.-film*.93);
    if(lane)perturb+=.082*grain(worn)*(1.-film*.91);
    if(id==73&&floorFace&&p.z>.092&&p.z<.098){
        vec2 fd=p.xy-vec2(7.124847,-1.662915);
        vec2 a=vec2(dot(fd,vec2(-.8809403,.4732274)),dot(fd,vec2(-.4732274,-.8809403)));
        if(a.x>51.&&a.x<166.6&&abs(a.y)<58.){
            // 一格内六列、四行石板。板缝随现存格带旋转，纹理方向按取料变化。
            vec2 pitch=vec2(3.753,3.754)/vec2(6.,4.);
            vec2 q=(a-vec2(52.819,-.173))/pitch;
            vec2 block=floor(q);
            float e=hash(block+56.204);
            float w=hash(block.yx-13.283);
            vec2 t=vec2(cos(6.283185*e),sin(6.283185*e));
            vec2 uf=mat2(t,vec2(-t.y,t.x))*((fract(q)-.5)*pitch)+vec2(w,e)*2.312;
            vec4 stone=texarg(uf,projpx,1.914,3.);
            vec4 fine=texarg(uf.yx,projpx,2.437,14.);
            vec2 f=projpx/pitch;
            float grout=max(grid(q.x,.0064,f.x),grid(q.y,.0044,f.y));
            float lip=max(grid(q.x,.024,f.x),grid(q.y,.017,f.y));
            float sp=fb(a*vec2(.52,.088)+72.346,lod-.25);
            float tracks=fb(a.yx*vec2(.373,.196)+.321,lod);
            float rub=1.-smoothstep(1.9,9.9,abs(a.y+2.72*(sp-.44)));
            float pit=smoothstep(.514,.642,.37*wetting+.29*tracks+.19*puddle+.132*sp+.049*w+.057*data.g+.061*lip);
            vec3 tone=mix(vec3(.923,.923,1.005),vec3(1.096,1.011,.966),e);
            al=aggregate*bands*tone*mix(vec3(1.),scan(stone).rgb,.592)*mix(vec3(1.),scan(fine).rgb,.217);
            al*=.923+.122*w+.044*rub;
            al*=1.-.602*grout-.103*lip-.146*data.g;
            wet=clamp(wet+.149+pit*.387+.114*data.g,.0,.933);
            film=max(.81*film,.737*pit);
            al*=(1.-.376*wet)*(1.-.149*film);
            perturb=(.107*grain(stone)+.039*grain(fine)+.009*vec2(e-.5,w-.5))*(1.-film*.86);
        }
    }
    if(walk&&floorFace&&p.z<.191){
        vec2 east=p.xy-vec2(478.10398,147.53832);
        vec2 axis=vec2(dot(east,vec2(.956915,.29036818)),dot(east,vec2(-.29036818,.956915)));
        if(axis.x>-113.&&axis.x<8.09&&abs(axis.y)<28.8){
            // 正前方 EG26B 中约 31 个分格对应 18.6 m 绿篱，纵向拼缝按透视照片反推
            vec2 P=(axis+vec2(1.16,.386))/vec2(.804,.602);
            float f=projpx/.6;
            float grout=max(grid(P.x,.0044,projpx/.804),grid(P.y,.0055,f));
            float nick=max(grid(P.x,.011,projpx/.804),grid(P.y,.014,f));
            vec2 block=floor(P);
            float r=hash(block);
            float slag=fb(P*.006+vec2(.43,.588),lod*.42);
            vec3 mixTile=mix(vec3(.693,.687,.745),vec3(.866,.893,.959),r);
            if(hash(block*.3+21.31)>.919)mixTile*=vec3(1.023,.942,.87);
            al*=mix(mixTile,vec3(.821,.847,.89),smoothstep(.09,.341,px));
            al*=1.-.81*grout-.21*nick;
            wet=clamp(wet+.29+.27*(slag-.58)+.136*(r-.43),.0,.97);
            film=clamp(film+.913*smoothstep(.599,.764,.772*pool+.198*slag+.03*r),.0,.881);
            perturb+=.0086*vec2(r-.5,hash(block*2.387)-.5);
            perturb+=.061*vec2(grid(P.x,.009,projpx/.804)*sign(fract(P.x+.5)-.5),grid(P.y,.011,f)*sign(fract(P.y+.5)-.5));
        }
    }
    if(floorFace&&p.z>.125&&p.z<.182&&distance(p.xy,vec2(-343.29397,128.06105))<30.){
        vec2 off=p.xy-vec2(-343.29397,128.06105);
        vec2 c=vec2(dot(off,vec2(-.28451734,.95867089)),dot(off,vec2(-.95867089,-.28451734)));
        if(abs(c.x)<11.83&&c.y> -26.424&&c.y< -3.805){
            vec2 at=c+vec2(11.7,24.4);
            vec2 cell=floor(at/vec2(2.54,2.61));
            vec2 block=floor((at-cell*vec2(2.54,2.61)-vec2(.371,.365))/vec2(.331,.348));
            // 广场上的每块方石都有不同的取料方向。井字带、接缝与露明铺砖的物理边界一致。
            vec2 fraction=at-cell*vec2(2.54,2.61);
            bool heart=all(greaterThan(fraction,vec2(.368,.36)))&&all(lessThan(fraction,vec2(2.36,2.451)));
            vec2 index=cell*vec2(8.091,31.11)+(heart?block:vec2(-1.));
            float r=hash(index),u0=hash(index.yx+3.571);
            float theta=6.2831853*hash(index-43.775);
            vec2 dir=vec2(cos(theta),sin(theta));
            vec2 sampleP=mat2(dir,vec2(-dir.y,dir.x))*c+vec2(u0,r)*5.73;
            vec4 blockTex=texarg(sampleP,projpx,1.63,2.);
            vec4 pore=texarg(sampleP.yx,projpx,1.174,3.);
            vec3 mineral=mix(scan(blockTex).rgb,scan(pore).rgb,.45);
            vec3 colour=mix(vec3(.866,.921,1.009),vec3(1.119,1.047,.941),u0);
            vec3 surface=aggregate*bands*mix(vec3(1.),mineral,.665)*mix(vec3(1.),colour,.63)*(1.-.344*wet)*(1.-.213*film);
            al=mix(al,surface,heart?.871:.65);
            perturb=mix(perturb,.125*grain(blockTex),.69);
            vec4 stone=texarg(sampleP,projpx,1.21,14.);
            float stain=fb(c*vec2(.093,.058)+vec2(2.,-.61),lod-.4);
            float edge=smoothstep(6.68,11.34,abs(c.x));
            float trace=smoothstep(.343,.692,stain+.103*edge+.063*(r-.5));
            al*=mix(vec3(.861,.855,.847),vec3(1.041,1.039,1.03),r);
            al*=mix(vec3(1.),scan(stone).rgb,.34);
            float rubbed=fb(c*vec2(.712,.081)+vec2(.321,r*.04),lod-.09);
            float grey=smoothstep(.31,.632,rubbed+.071*(r-.5));
            al*=id==75?1.183+.116*grey:id==79?.871:.931;
            al*=mix(vec3(1.),vec3(.936,.944,.914),edge*grey);
            // 分散的低洼、雨水道及从门洞走出的磨耗。细水线随不平整面收窄。
            float basin=mottled(c*vec2(.73,1.81)+33.,lod-.71);
            float pocks=smoothstep(.529,.616,.44*basin+.31*stain+.112*u0+.074*lr+.041*plaster.r+.077*edge);
            float track=1.-smoothstep(.867,2.61,abs(c.x+2.7+.244*c.y+.184*basin));
            float wear=track*smoothstep(.132,.683,lr+.144*r);
            al*=1.-.231*trace-.13*pocks+.091*wear;
            wet=clamp(wet+.08+.359*trace+.185*pocks,.0,.92);
            film=max(film,.677*pocks);
            // 每块小石板用固定的高差偏置。水膜沿格带边缘积存，室外机一侧与进门脚线允许局部干斑。
            vec2 paving=fract((fraction-vec2(.371,.365))/vec2(.331,.348));
            vec2 edgeP=min(paving,1.-paving);
            float sideSeam=(heart?1.:.0)*(1.-smoothstep(.008,.129+.42*projpx,min(edgeP.x,edgeP.y)));
            float run=fb(c*vec2(.164,.571)+vec2(26.11,.898),lod-.03);
            float rimWater=.216*sideSeam*smoothstep(.273,.713,stain+.156*r);
            float slope=length((c-vec2(5.993,-11.13))*vec2(.278,.609));
            float shallow=1.-smoothstep(.387,1.48,slope+.41*(run-.531));
            float channel=1.-smoothstep(.316,1.168,abs(c.y+9.761+.379*sin(c.x*1.233)+.443*(stain-.513)));
            float sink=shallow*.223+channel*.167+trace*.069;
            float still=smoothstep(.593,.758,.467*run+.189*basin+.144*stain+.129*u0+.064*r+sink);
            wet=clamp(wet+.147*shallow+.511*still+rimWater-.152*wear,.018,.972);
            film=max(film,min(.927,.831*still+.231*shallow+rimWater));
            al*=1.-.147*still-.159*rimWater;
            film=max(film,.382*trace+.261*smoothstep(.56,.773,stain+.123*r));
            perturb+=.066*grain(stone)*(1.-film);
            perturb*=1.-.917*film;
            vec2 d=c-vec2(8.021,-11.82);
            vec2 signXY=abs(vec2(dot(d,vec2(.9510565,-.309017)),dot(d,vec2(.309017,.9510565))));
            float bottom=length(max(vec2(.0),signXY-vec2(.16,.137)));
            ao*=1.-.667*exp(-bottom*bottom*46.);
            al*=1.-.41*exp(-bottom*bottom*19.);
        }
    }
    if(distance(p.xy,vec2(-343.29397,128.06105))<14.&&p.z>.174&&p.z<3.961){
        // 花岗石台阶沿踏面前缘受水，鼻口侧面能见到断续深色流痕。
        vec2 off=p.xy-vec2(-343.29397,128.06105);
        vec2 c=vec2(dot(off,vec2(-.28451734,.95867089)),dot(off,vec2(-.95867089,-.28451734)));
        if(abs(c.x)<6.044&&c.y> -3.855&&c.y<7.662){
            float run=c.y<2.678?(c.y+3.836)/.4568333:12.+(c.y-4.103)/.44525;
            float row=floor(run+.026);
            vec2 slab=vec2(floor((c.x+5.524-mod(row,2.)*.828)/1.888),row);
            float faceSeed=hash(slab*1.16+1.12);
            float path=1.-smoothstep(.388,2.342,abs(c.x-2.61+.21*c.y));
            float lip=1.-smoothstep(.0,.54,fract(run+.025));
            float drip=fb(vec2(c.x*.244,.015*p.z+.22*c.y),lod);
            float smear=fb(vec2(c.x*.714+9.23,.077*c.y-.327*row),lod);
            float line=smoothstep(.431,.751,.38*drip+.31*smear+.107*faceSeed+.059*lr+.086*lip+.083*path);
            float drops=fb(vec2(c.x*1.391,.178*p.z)+vec2(6.026,.083*row),lod-.16);
            float stream=fb(c*vec2(.284,.428)+vec2(-7.71,27.139),lod-.1);
            float carry=fb(vec2(c.x*.74,c.y*.533+.079*p.z)+vec2(3.18,8.62),lod-.37);
            float stain=smoothstep(.493,.646,.353*stream+.244*carry+.246*drops+.094*faceSeed+.062*smear+.044*lip);
            float seed=smoothstep(.413,.718,drops+.077*lip);
            float low=1.-smoothstep(1.94,3.53,p.z);
            float crease=grid((c.x+5.524-mod(row,2.)*.828)/1.888,.0038,projpx/1.888);
            float streak=mix(.73,1.08,seed)*(.7+.3*low)*stain;
            vec4 mineral=texarg(c+vec2(.336*row,3.88*faceSeed),projpx,1.72,14.);
            al=mix(al,aggregate*mix(vec3(1.),scan(mineral).rgb,.529)*(.912+.133*faceSeed),.397);
            al*=1.253-.232*line+.095*path-.051*lip-.348*streak-.36*crease+.166*(faceSeed-.51);
            wet=clamp(.082+.364*line+.072*lip+.542*streak,.0,.962);
            film=floorFace?.186*line+.613*streak:.0;
            perturb+=.136*grain(mineral);
        }
    }
    if((id==71||id==66||id==67)&&distance(p.xy,vec2(56.47161,20.15363))<16.1&&p.z<4.63){
        // 图书馆东口，雨后石材边缘泛水。接缝与实体踏步使用相同的局部坐标。
        vec2 loc=p.xy-vec2(56.47161,20.15363);
        vec2 b=vec2(dot(loc,vec2(-.28958313,.95715287)),dot(loc,vec2(-.95715287,-.28958313)));
        if(abs(b.x)<4.448&&b.y>-.028&&b.y<14.988){
            float t=b.y<9.88?b.y*16./5.492:(b.y-9.951)*15./5.025+16.;
            float row=floor(t+.068);
            float sx=b.x-.549*mod(row,2.);
            vec2 tileID=vec2(floor(sx/1.131),row);
            float pick=hash(tileID+8.421);
            vec2 face=vec2(b.x,.397*b.y-.921*p.z);
            vec4 dirt=texarg(face+tileID*vec2(.756,.411),projpx,1.966,14.);
            float vertical=fb(b*vec2(1.343,.541)+vec2(.0,.217*row),lod);
            float drip=smoothstep(.493,.748,.584*vertical+.219*wetting+.116*pick+.131*lr);
            float mineral=smoothstep(.223,.421,abs(fract(sx/1.131)-.5));
            float line=1.-smoothstep(.028,.272,fract(t+.065));
            float run=drip*(.716+.27*mineral+.185*line);
            float fade=1.-smoothstep(1.137,3.375,abs(b.x+.7+.1*b.y));
            float smoothWear=fade*lr*.69;
            al=mix(al,vec3(.54,.434,.292)*mix(vec3(1.),scan(dirt).rgb,.274)*(.865+.241*pick),.698);
            al*=1.23-.373*run+.114*smoothWear-.136*line-.094*mineral;
            wet=clamp(.214+.494*run+.112*line+.041*mineral,.0,.917);
            if(floorFace)film=.228*drip;
            perturb=mix(perturb,.249*grain(dirt),.421);
        }
    }
    // 草岸景石。按实景中两簇石群定位，不改动建筑同名灰石。
    if(id==80&&p.z<2.79&&(distance(p.xy,vec2(99.73,-23.38))<8.82||distance(p.xy,vec2(71.984,49.283))<3.97)){
        vec2 shelf=p.xy+vec2(.138,1.087)*p.z;
        vec4 chip=texarg(shelf,projpx,1.428,14.);
        vec4 scale=texarg(wall,projpx,2.617,2.);
        float lich=smoothstep(.543,.674,.693*fb(shelf/1.752,lod)+.206*wetting+.161*lr);
        float foot=1.-smoothstep(.091,.869,p.z+.181*lr-.178*fb(shelf/.919,lod));
        wet=clamp(.313*pool+.34*foot+.095*lr,.0,.773);
        al=mix(vec3(.344,.316,.285),vec3(.118,.131,.078),clamp(lich*.715+foot*.632,.0,1.));
        al*=mix(vec3(1.),scan(chip).rgb,.557)*(.879+.274*scan(scale).r-.326*wet);
        perturb=grain(chip)*.392+grain(scale)*.227;
        rough=.652;
    }
    // 第一田径场。色温、磨耗和跑道粉化参照校运会照片，磨痕跟随球场和分道几何。
    if((sport||mark)&&p.z>.074&&p.z<.177&&abs(p.x+332.55)<66.){
        vec2 offset=p.xy-vec2(-332.547523,-283.606659);
        vec2 pitch=vec2(dot(offset,vec2(.99206211,.12574880)),dot(offset,vec2(-.12574880,.99206211)));
        float flank=abs(pitch.x),end=abs(pitch.y);
        float rad=length(vec2(flank,max(.0,end-42.195)));
        float season=fb((pitch+vec2(24.31,-1.22))/13.617,max(.0,lod-.94));
        float thin=fb(pitch*vec2(.408,.677),lod)*.61+wetting*.39;
        float traces=smoothstep(.357,.692,.21*lr+.44*season+.35*thin);
        float rubber=abs(fract((rad-36.487)/1.22)-.5);
        float eraser=(1.-smoothstep(.023,.32,rubber))*smoothstep(36.62,36.86,rad)*(1.-smoothstep(45.2,46.31,rad));
        if(id==142||id==143){
            float tuft=fb(pitch/1.36,lod)*.38+thin*.37+large.r*.25;
            float brush=smoothstep(.27,.51,tuft*.75+season*.34);
            float flattened=smoothstep(.334,.778,season*.51+tuft*.61);
            float goal=1.-smoothstep(.18,1.37,length(vec2(flank/7.21,(end-51.31)/3.7))+.71*(tuft-.53));
            float spot=1.-smoothstep(1.14,4.72,length(vec2(flank,end-41.5))+.97*thin);
            float mid=1.-smoothstep(1.0,8.,length(pitch*vec2(1.21,.931))+2.94*(thin-.37));
            float run=clamp(.73*goal+.392*spot+.5*mid,.0,1.);
            vec3 turf=mix(vec3(.268,.357,.181),vec3(.419,.467,.251),flattened);
            turf=mix(turf,vec3(.323,.306,.229),run*(.354+.44*brush));
            turf*=mix(vec3(1.),high.rgb,.273)*(.833+.18*tuft+.124*brush);
            float joint=grid((pitch.x+33.7)/4.211,.005,px/4.211);
            al=mix(al,turf,.76)*(.94+.08*traces-.055*joint);
            al*=1.-.168*smoothstep(.632,.781,tuft+.19*season)-.063*run;
            // TRK2 看台正面。湿人造草纤维较暗，顺逆毛、场中磨平、接缝与不同积水量分别反映。
            vec2 sweep=vec2(pitch.x*.281+pitch.y*.118,pitch.y*.534);
            float lay=fb(sweep,lod);
            float worn=smoothstep(.388,.719,lay*.57+run*.308+season*.401);
            al*=mix(vec3(.459,.627,.492),vec3(.658,.766,.558),worn);
            al*=clamp(.988+.33*(thin-.492)+.13*(season-.5)+.18*(lay-.5),.79,1.18);
            rough=.814;
            film*=.105;
            wet=.087+.191*pool;
            perturb+=.158*grain(patina);
        }else if(id==138||id==139){
            float streak=fb(vec2(rad/1.786,(pitch.y+pitch.x)*.103),lod);
            float pale=clamp(.074+.438*traces+.196*eraser+.249*streak,.0,.82);
            al=mix(al,vec3(.513,.298,.276)*(.817+.144*large.r+.153*thin),pale*.54);
            al*=vec3(.948,.954,.992)*(.94+.067*season+.044*thin);
            al*=1.-.069*eraser*traces-.083*streak*(1.-smoothstep(36.,43.,rad));
            wet*=.842;
            rough=.695+.112*thin;
            perturb+=.12*grain(patina);
        }else if(mark&&rad<48.5){
            float faded=smoothstep(.393,.77,thin*.33+season*.28+.21*lr+.253*rnd.r);
            vec3 substrate=rad<36.?vec3(.329,.372,.213):vec3(.502,.247,.21);
            al=mix(al,substrate,.094+.326*faded+.083*eraser);
            rough=.69;
            film*=.079;
            wet*=.418;
        }
    }
    vec2 zj=p.xy-vec2(-16.59271,519.67670);
    if(length(zj)<19.4&&p.z>.063&&p.z<4.444){
       vec2 a=vec2(dot(zj,vec2(.95980529,.28066671)),dot(zj,vec2(-.28066671,.95980529)));
       if(abs(a.x)<3.291&&a.y< -4.02&&a.y>-18.107){
          float margin=smoothstep(2.318,3.104,abs(a.x));
          vec4 peb=texarg(wall,projpx,.78,14.);
          vec4 granite=scan(peb);
          float seep=fb(a*vec2(.22,.071),lod-.618);
          wet=clamp(.065+margin*.499+.712*smoothstep(.464,.711,seep),.0,.82);
          al*=vec3(.976,1.,1.064)*mix(vec3(1.),clamp(granite.rgb,vec3(.41),vec3(1.729)),.549);
          al*=.922+.336*(seep-.39)-.276*wet-.142*margin;
          perturb+=grain(peb)*.216;
       }
    }
    rough=mix(rough+.238*(high.a-.533),.174,wet);
  }else if(k==6||k==10){
    vec2 rot=mat2(.86,-.51,.51,.86)*p.xy;
    vec2 p0=p.xy;
    float clump=fb(rot/118.,max(.0,lod-3.2))*.686+fb(p0/47.,max(.0,lod-2.6))*.314;
    float dots=fb(p0/6.,lod);
    float roughness=mottled(wall,lod);
    if(k==10){
        al*=.148+.87*fb(p.xy/278.,0.);
        al*=clamp(.517+.704*clump+.316*(dots-.5),.17,1.24);
        perturb=.312*(noise3((p.xy+p.z*.38)/.33e2,max(0.,lod-4.)).gb-.5);
    }else if(id==197||id==63||id==239||id==240){
        al*=mix(vec3(1.),scan(texarg(wall,projpx,2.71,id==197?3.:12.)).rgb,.68)*.88;
    }else{
        vec4 arg=texarg(wall,projpx,id>189?2.4:4.15,7.);
        vec4 course=texarg(rot+.07*vec2(p.z),projpx,11.5,6.);
        vec4 base=scan(arg);
        vec4 turf=scan(course);
        vec4 moss=scan(texarg(wall+1.763,projpx,7.61,10.));
        float dampness=clamp(.434*clump+.47*dots+.36*data.r+.21*data.g,.0,1.);
        float bright=clump*.94+roughness*.66+dots*.38;
        if(id==192||id==193||id==194||id==195||id==196||id==62){
            al*=pow(base.rgb,vec3(.78))*(.518+.674*roughness);
            al*=.72+.59*(rnd.r-.414);
            if(id==192||id==193||id==194){
                vec2 delta=p.xy-vec2(99.774234,32.13108);
                float axial=dot(delta,vec2(.956915,.290368));
                float side=dot(delta,vec2(-.290368,.956915));
                if(axial>51.81&&axial<266.641&&abs(side)<7.32){
                   float change=fb(vec2(axial,side)/2.34,lod);
                   al*=(id==193?vec3(.824,.876,1.08):(id==194?vec3(.914,.762,.793):vec3(.772,.893,1.043)));
                   al*=.822+.291*change;
                   ao*=.736+.238*smoothstep(.328,1.008,p.z);
                }
            }
            perturb=grain(arg)*.51;
            ao*=.85;
        }else{
            al*=clamp(.242+.69*bright,.46,1.73);
            al*=clamp(.403+.25*turf.rgb+.173*moss.rgb+.245*base.rgb,.21,1.83);
            vec3 fade=vec3(1.69,1.18,.76);
            float bare=smoothstep(.541,.721,(.46*clump+.412*roughness+.128*lr)+.16*data.g-.086*data.a);
            al*=mix(vec3(.74,.91,.86),fade,bare);
            al*=1.-.23*data.a;
            if(data.r>.02||data.g>.04){
                vec3 debris=scan(texarg(wall,projpx,3.74,9.)).rgb;
                vec3 mulch=vec3(.089,.071,.037)*debris;
                float breaks=fb(wall/1.871,lod)*.44+clamp(base.r,.0,1.91)*.24+.26*dots;
                float coverage=clamp(.221*data.g+1.089*data.r+(.312*data.g+data.r)*((dots-.5)*1.826+(breaks-.54)*2.374),0.,1.);
                float bankwood=1.-smoothstep(25.,39.,length((p.xy-vec2(110.,-13.))*vec2(1.37,.88)));
                coverage*=mix(1.,.61+.39*smoothstep(.513,.789,breaks),bankwood);
                al=mix(al,mulch,coverage);
                float localWood=1.-smoothstep(28.,40.,length((p.xy-vec2(110.,-13.))*vec2(1.37,.88)));
                ao*=1.-(.51-.248*localWood)*data.r;
            }
            ao*=.94;
            perturb=grain(arg)*.36+grain(course)*.34;
            // 东门水幕背后的修剪草坡。保留实景窄绿带，泥水和返青先沿挡边出现。
            if((id==59||id==61)&&p.z>.113&&p.z<2.68&&n.z>.67){
                vec2 rGate=p.xy-vec2(99.774234,32.13108);
                vec2 meter=vec2(dot(rGate,vec2(.956915,.2903682)),dot(rGate,vec2(-.2903682,.956915)));
                float ax=meter.x, side=abs(meter.y);
                bool roof=(id==59||id==61)&&ax>318.97&&ax<367.55&&side<18.76&&p.z>.145&&p.z<2.712;
                bool pave=id==61&&ax>52.28&&ax<265.58&&side>8.21&&side<12.41;
                if(roof||pave){
                    float pitch=meter.y+.021*sin(ax*.73)+.14*cos(meter.y*.56);
                    float face=sin(pitch*5.082+.043*ax);
                    vec2 edgeP=vec2(ax-343.2025,meter.y);
                    float cutWidth=18.62-.511*smoothstep(344.,365.,ax);
                    if(ax<321.814)cutWidth-=2.764-sqrt(max(.0,7.639696-pow(321.814-ax,2.)));
                    vec2 boxlim=vec2(24.1525,cutWidth)-abs(edgeP);
                    float limit=min(boxlim.x,boxlim.y);
                    if(pave){
                        float gap=mod(ax-52.4,43.96);
                        float du=abs(mod(gap,2.19)-.565)-.325;
                        float dv=min(abs(side-9.27),abs(side-10.67))-.55;
                        limit=min(min(side-8.44,11.525-side),min(gap,37.1-gap));
                        limit=min(limit,max(du,dv));
                        if(side>11.5)limit=min(abs(12.1-side),abs(du+.055));
                    }
                    vec4 sod=texarg(meter+vec2(173.49,-3.4),projpx,1.34,6.);
                    vec4 chaff=texarg(rot*vec2(1.,1.088),projpx,.728,7.);
                    vec3 stubble=scan(sod).rgb;
                    vec3 young=scan(chaff).rgb;
                    float coarse=fb(meter*.236+.497,lod);
                    float cloud=fb(meter/3.776,lod);
                    float field=clamp(.276*dots+.257*coarse+.164*cloud+.14*clamp(young.r,.12,1.52)+.163*clamp(stubble.g,.23,1.6),.0,1.);
                    float rim=(1.-smoothstep(-.027,.144,limit+.089*(field-.621)))*(.52+.48*coarse);
                    float pale=smoothstep(.711,.913,field+.022*face+.171*rim);
                    float hollow=smoothstep(.435,.691,.327*coarse+.388*cloud+.285*dots);
                    float mowed=roof?.063*face*(.44+.56*smoothstep(.16,.68,field)):.0;
                    vec3 absorb=mix(vec3(1.09,.949,.874),vec3(1.24,.832,.635),smoothstep(.398,.822,field));
                    al*=absorb*(.965+mowed-.237*hollow-.29*rim);
                    al*=mix(vec3(1.),clamp(.46*stubble+.54*young,vec3(.454),vec3(1.628)),.414);
                    al=mix(al,vec3(.21,.131,.052)*moss.rgb,.586*pale);
                    al=mix(al,vec3(.098,.065,.036)*scan(texarg(meter,projpx,1.581,9.)).rgb,.428*rim);
                    wet=clamp(.083+.363*hollow+.18*rim-.176*pale,.0,.72);
                    perturb+=.457*grain(chaff)+.288*grain(sod);
                    ao*=1.-.247*rim;
                }
            }
            if(id==60&&p.z>-.18&&p.z<.0&&abs(p.x-80.)<53.&&abs(p.y-24.)<67.){
                // 同一块地表上，割草条带被潮湿斑和倒伏的叶梢打断。纹理以米为单位。
                float slope=dot(p.xy,vec2(.2754,-.9613));
                float mow=sin(2.761*slope+.418*sin(.426*p.x)+.171*sin(.317*p.y));
                float longer=smoothstep(.372,.682,.328*turf.r+.459*roughness+.242*dots-.158);
                float cut=smoothstep(.13,.815,.449*roughness+.343*lr+.21*clump);
                vec3 straw=mix(vec3(.856,.911,.819),vec3(1.778,1.293,.73),longer);
                straw*=.973+.068*mow*cut;
                vec2 bite=(p.xy-vec2(98.9,-9.1))*vec2(.071,.046);
                float drybank=(1.-smoothstep(.58,1.32,length(bite)+.264*(dots-.553)))*(.38+.619*cut);
                straw*=mix(vec3(1.),vec3(1.51,1.055,.736),drybank);
                al*=straw;
                al*=mix(vec3(1.),moss.rgb,.127);
                // 洼地暗绿。返长和割茬的过渡混合草根、泥纹，林缘破口间有少量暗土。
                float localGrass=1.-smoothstep(17.2,29.,length((p.xy-vec2(105.,-16.))*vec2(1.21,.98)));
                if(localGrass>.0){
                    vec2 cropped=p.xy*mat2(.948,.318,-.318,.948);
                    vec4 fragments=texarg(cropped,projpx,1.792,7.);
                    vec3 stubble=scan(fragments).rgb;
                    float changes=fb(cropped/2.31,max(.0,lod-.67));
                    float strand=clamp(.346*changes+.277*dots+.207*clamp(stubble.g,.11,1.33)+.17*clamp(base.g,.13,1.31),.0,1.);
                    float parched=smoothstep(.647,.913,strand+.073*mow+.042*data.g);
                    vec3 grassProfile=mix(vec3(.813,.92,.827),vec3(1.648,1.17,.756),smoothstep(.347,.766,strand));
                    vec3 earth=vec3(.112,.074,.032)*scan(texarg(cropped+.497,projpx,3.702,9.)).rgb;
                    al=mix(al,mix(al*grassProfile,earth,(.52+.25*data.r)*parched),localGrass);
                    wet=clamp(wet+localGrass*clamp(.583-strand,.0,.39),.0,1.);
                    perturb+=grain(fragments)*.269*localGrass;
                }
                perturb+=grain(texarg(p.xy,projpx,2.52,6.))*.166;
            }
            // 陆面到水边的泥痕，与世界坐标及相对水位连续。
            if(id==60&&p.z<-.195){
                float litter=.49*dots+.51*roughness;
                float shore=1.-smoothstep(-1.174,-.516,p.z+.283*(litter-.543)+.067*(base.g-.923));
                vec3 wetSoil=scan(texarg(p.xy+vec2(.616,-.557)*p.z,projpx,2.18,9.)).rgb;
                al=mix(al,vec3(.065,.062,.032)*wetSoil,shore*(.57+.34*litter));
                vec2 zoneP=p.xy-vec2(99.77423,32.13108);
                vec2 along=vec2(dot(zoneP,vec2(.956915,.2903682)),dot(zoneP,vec2(-.2903682,.956915)));
                if(along.x> -10.&&along.x<16.&&along.y> -69.&&along.y< -21.){
                    float v=along.y+1.761*(dots-.5)+.591*(base.r-1.)-.63*p.z;
                    float gap=exp(-.244*(v+49.71)*(v+49.71))+exp(-.355*(v+32.18)*(v+32.18))+.75*exp(-.411*(v+61.32)*(v+61.32));
                    float w=smoothstep(-10.,-7.98,along.x)*(1.-smoothstep(13.91,16.,along.x));
                    float water=1.-smoothstep(-1.216,-.228,p.z+.241*(roughness-.46));
                    float drift=smoothstep(.28,.967,.541*gap+.24*(litter-.399)+.48*water+.12*(base.g-1.));
                    float cover=clamp((.152+.659*drift)*w*water,.0,.865);
                    al=mix(al,(vec3(.102,.073,.036)+vec3(.034,.035,.019)*lr)*wetSoil,cover);
                    perturb+=.269*grain(texarg(p.xy+.451*p.z,projpx,1.352,9.))*cover;
                    wet=clamp(wet+.129*drift,.0,.864);
                }
                rough=mix(rough,.362,shore*.914);
                wet=max(wet,.38*shore);
            }
        }
    }
  }else if(k==18){
    // 与门廊同朝向的局部米制坐标。正面与侧面过渡，避免按各三角面法线重新投影。
    float depth=dot(p.xy-vec2(478.10398,147.53832),vec2(.956915,.2903682));
    vec2 coord=wall*vec2(1.0,1.1)+vec2(.415,-.386)*depth;
    coord.x+=.164*wall.y+.058*sin(wall.x*2.214+wall.y*.88);
    coord.y+=.074*wall.x;
    vec3 streak=scan(texarg(coord*vec2(1.84,.661),projpx,4.13,4.)).rgb;
    vec4 gran=texarg(coord,projpx,1.88,14.);
    vec4 brown=texarg(coord+vec2(-93.42,1.83),projpx,4.21,13.);
    vec4 pc=scan(brown);
    vec4 pt=scan(gran);
    vec3 moss=scan(texarg(coord,projpx,3.83,15.)).rgb;
    al*=clamp(pc.rgb*.377+pt.rgb*.306+streak*.391,.17,1.78);
    al*=clamp(mix(vec3(1.),moss,.41),.53,1.69);
    float oxid=fb(coord/4.51,lod);
    al*=.64+.934*oxid;
    al*=.925+.673*(lr-.5);
    al*=mix(vec3(.554,.611,.559),vec3(1.),smoothstep(.61,1.79,p.z-.366*(oxid-.492)));
    float course=wall.x+.0371*sin(wall.y*3.19+wall.x*12.)+.032*fb(wall*.29,lod);
    float trickle=fb(vec2(course*.049,wall.y*.0039),lod-.75);
    float channel=.271+1.15*smoothstep(.34,.659,trickle);
    float stained=smoothstep(.492,.721,.68*trickle+.34*fb(coord/2.5,lod));
    float fissure=exp(-abs(.341+course)*17.)+.97*exp(-abs(course-.556)*19.)+.57*exp(-abs(course+1.829)*21.);
    al*=vec3(.824,1.028,1.342)*mix(.47+.87*channel,.746,(1.-sat(dot(n,vec3(.956915,.29036818,0.)))));
    float cleft=course-.02+.047*oxid+.051*(stained-.53)+.045*(pc.r-.88);
    float bark=abs(cleft+.25-.07*wall.y);
    float drain=exp(-bark*bark*58.)+.784*exp(-abs(cleft- .376)*12.)+.772*exp(-abs(cleft+.603)*18.);
    drain+=.673*exp(-abs(cleft+1.75+.082*wall.y)*8.)+.711*exp(-abs(cleft-1.335)*11.);
    drain+=.662*exp(-abs(cleft+2.023)*17.)+.758*exp(-abs(cleft-2.45)*11.);
    float wetStain=smoothstep(.114,.825,.56*drain+.455*fissure+.384*stained*(1.-smoothstep(1.41,2.72,wall.y)));
    float wash=mix(1.011,.242,wetStain);
    al*=vec3(.945,.97,1.0)*wash;
    al*=.883+.196*fb(coord*vec2(.341,.065),lod);
    al=mix(al,al*.61,smoothstep(2.674,3.08,p.z+.35*wetStain));
    al*=1.-.29*smoothstep(2.678,3.136,wall.y+.21*stained);
    al*=.75+.276*scan(texarg(coord,projpx,.69,13.)).r;
    al*=1.-.335*smoothstep(.47,.68,oxid);
    perturb=grain(gran)*.47+grain(brown)*.431;
    rough=mix(.446+.33*oxid,.435,wetStain);
    float side=1.-smoothstep(.4,.816,abs(dot(n,vec3(.956915,.29036818,.0))));
    vec4 sideGrain=texarg(vec2(depth,wall.y+.156*wall.x),projpx,2.29,14.);
    al=mix(al,vec3(.133,.102,.085)*(.41+.74*oxid)*(.57+.86*wash)*scan(sideGrain).rgb,.73*side);
    perturb=mix(perturb,grain(sideGrain)*.35,side*.79);
  }else if(k==12){
    if(id==136||id==137){
        al*=.78+.41*fb(wall*vec2(.16,.082),lod);
        al*=1.-.37*grid(wall.y/.19,.029,px/.19);
    }else if(id==132||id>=226){
        al*=.95*(scan(texarg(wall,projpx,2.1,12.)).rgb);
        al*=1.-.44*data.a;
    }else{
        vec2 col=vec2(p.x*.862+p.y*.44,p.z+.052*sin(p.x+p.y));
        vec4 arg=texarg(col,projpx,1.72,8.);
        vec4 bark=scan(arg);
        vec4 wetbark=scan(texarg(vec2(p.x-p.y,p.z),projpx,3.52,5.));
        al*=clamp(.331+bark.rgb*.716+.18*(wetbark.rgb-1.),.16,1.73);
        al*=.52+.58*fb(wall*vec2(.29,.044),lod);
        al*=.815+.231*smoothstep(.18,2.,p.z);
        perturb=grain(arg)*.464;
        // 南岸和文源路近树。次投影避免主投影在侧面拉成长痕，低处有薄层藓衣和潮斑。
        vec2 ave=p.xy+vec2(459.25,180.298);
        vec2 row=vec2(dot(ave,vec2(.95852,.28502)),dot(ave,vec2(-.28502,.95852)));
        bool inRow=row.x>11.&&row.x<211.&&abs(row.y)<27.;
        bool inSouth=abs(p.x-109.)<18.&&abs(p.y+16.)<28.;
        if((inRow||inSouth)&&p.z<10.8){
            vec2 across=vec2(p.y*.906-p.x*.421,p.z);
            vec4 flakes=texarg(across*vec2(1.83,.993),projpx*1.51,1.17,8.);
            vec4 moss0=texarg(col+vec2(.41,.328),projpx,1.37,10.);
            vec3 lobe=scan(moss0).rgb;
            vec3 fissure=scan(flakes).rgb;
            float facing=abs(dot(n.xy,vec2(.887,.462)));
            float basement=1.-smoothstep(.28,3.73,p.z+.292*(bark.g-.67));
            float damp=clamp(.26+.39*basement+.243*fb(across*vec2(1.71,.336),lod)+.1*n.y,.0,1.);
            float mask=smoothstep(.703,1.007,.337*lobe.g+.163*wetbark.r+.195*clamp(fissure.g,.071,1.78)+.336*damp);
            float detailMix=(1.-smoothstep(7.2,10.8,p.z))*(1.-smoothstep(.136,.26,projpx));
            vec3 barkWet=al*vec3(.838,.964,1.08)*clamp(.622+.34*fissure.rgb,.438,1.46)*(.917+.213*(1.-damp));
            vec3 lichen=mix(vec3(.124,.155,.068),vec3(.074,.101,.039),basement)*clamp(.293+.506*lobe,.413,1.407);
            al=mix(al,mix(barkWet,lichen,mask*.45),detailMix);
            perturb+=detailMix*(grain(flakes)*facing*.376+.191*grain(moss0)*mask);
            rough=mix(rough,mix(.514,.816,mask),detailMix*.689);
            wet=mix(wet,damp*.523,detailMix*.49);
        }
    }
  }
  n=normalize(n+perturb.x*tan1+perturb.y*tan2);
}

