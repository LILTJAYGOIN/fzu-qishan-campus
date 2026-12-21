// 门厅内墙和地面分别接收开口天光和内灯。CPU 只传入机位附近的实际门厅。
// 每两行对应门框原点、宽度、朝向、高度、进深。泉港的横向架空廊采用独立灯位。
uniform int hallCount;
uniform vec4 hallData[24];
void interiorLight(vec3 p,vec3 normal,vec3 alb,int k,int id,float ao,float dst,float px,inout vec3 result){
    if(hallCount==0 || p.z>5.131 || dst>121. || p.z<-.022)return;
    for(int i=0;i<hallCount;++i){
        vec4 a=hallData[2*i];
        vec2 delta=p.xy-a.xy;
        if(max(abs(delta.x),abs(delta.y))>19.89)continue;
        vec4 h=hallData[2*i+1];
        vec2 X=h.xy;vec2 Y=vec2(-h.y,h.x);
        vec3 q=vec3(dot(delta,X),dot(delta,Y),p.z-a.z);
        vec3 n=vec3(dot(normal.xy,X),dot(normal.xy,Y),normal.z);
        float width=.5*a.w;
        bool pass=h.w<.0;
        float depth=abs(h.w);
        float falloff=1.-smoothstep(83.,121.,dst);
        vec3 inc=vec3(.0);
        float nz=max(0.,n.z);
        float aperture=1.-smoothstep(.32,depth+.76,q.y);
        if(q.y>-.326&&q.y<depth+.027&&abs(q.x)<width+.076&&q.z>-.078&&q.z<h.z+.078){
            float lamps=.0;
            for(int j=0;j<2;++j){
               float y=(.252+.49*float(j))*depth;
               float x=sign(q.x)*.26*a.w;
               lamps+=stripLamp(vec3(x,y,h.z-.129)-q,n,.456);
            }
            // 门外高亮的地坪是下半球的大面积反光体。
            float toward=clamp(.287+.473*nz-.37*n.y,.0,1.);
            inc+=vec3(.91,.946,.995)*(.046+.296*aperture*toward);
            inc+=vec3(.998,.908,.739)*(.028+min(1.47,lamps*1.236));
            if(k==11)result+=vec3(.831,.816,.677)*falloff;
            if(pass)inc*=1.262;
            // 室内旧铝窗减少无关的天空，保留门框和玻璃内反光。
            if(k==3||id==127||id==128)result*=1.-.537*falloff;
        }
        if(pass){
            // q.x 反向沿泉港楼入口走向。q.y=0 是玻璃门，q.z=0 是门内地坪。
            vec3 b=vec3(q.y+4.974,-q.x-.368,p.z);
            vec3 v=vec3(n.y,-n.x,n.z);
            if(abs(b.x)<8.85 && b.y>6.41&&b.y<15.41&&p.z<5.11){
                float day=smoothstep(6.41,7.232,b.y)*(1.-smoothstep(13.89,15.41,b.y));
                day*=1.-smoothstep(4.42,5.02,p.z);
                day*=1.-smoothstep(6.21,8.85,abs(b.x));
                inc+=vec3(.613,.681,.818)*day*(1.067+.896*max(.0,v.z)+.179*max(.0,-v.y));
                if(k==3)result+=vec3(.069,.074,.087)*falloff*day;
                if(k==4||k==2)result+=vec3(.063,.066,.082)*falloff*day*ao;
            }
            if(b.x> -5.09&&b.x<4.995&&abs(b.y)<7.082&&b.z> .095&&b.z<3.276){
                float lamps=.0;
                float highlights=.0;
                vec3 cameraRay=normalize(eye-p);
                vec3 V=vec3(dot(cameraRay.xy,Y),dot(cameraRay.xy,-X),cameraRay.z);
                for(int j=-1;j<2;++j){
                    vec3 r=vec3(b.x<-.148?-2.66:2.375,.033+4.32*float(j),2.763)-b;
                    float rr=dot(r,r)+.096;
                    // 灯碗下方的主光束和浅色砖面的宽反光
                    float mu=clamp(r.z*inversesqrt(rr),.0,1.);
                    float weight=pow(mu,5.74);
                    lamps+=max(dot(v,r),.0)*max(r.z,.0)/rr*weight/(rr+.262);
                    if(n.z>.812){
                       vec3 ht=normalize(r*inversesqrt(rr)+V);
                       highlights+=clamp(pow(max(.0,ht.z),82.)*mu,.0,.974);
                    }
                }
                float spillLamp=exp(-.66*sq(b.y+.361)-.439*sq(3.956-b.x));
                float floorN=clamp(.397+.599*nz,.0,1.);
                float shade=1.-smoothstep(6.51,7.084,abs(b.y));
                float reach=pow(clamp((abs(b.y)+1.76)/8.83,.0,1.),1.72);
                float openness=max(.0,dot(v,normalize(vec3(-.243,sign(b.y),.531))));
                inc+=shade*vec3(.856,.953,1.082)*(.134+.109*floorN+reach*(.327+.163*openness));
                inc+=vec3(1.06,.917,.737)*shade*min(1.536,lamps*6.017);
                result+=vec3(.107,.096,.074)*highlights*falloff*shade;
                if(b.z>3.068){
                    inc+=vec3(.261,.289,.297)*(.583+.391*reach);
                    result+=vec3(.207,.024,.009)*spillLamp*falloff;
                }
                if(k==8&&id==74){
                    inc+=vec3(.137,.118,.094)*shade;
                    result+=vec3(.027,.026,.019)*shade*smoothstep(.41,1.,ao)*falloff;
                }
                if(id==21&&abs(q.x-2.231)<.311&&p.z<1.791)inc+=vec3(.199,.216,.234);
                if(k==24)inc+=vec3(.21,.173,.142)*shade*(.74-.47*n.z);
                if(k==9)inc+=vec3(.274,.376,.193)*(.63+.33*v.z);
                if((id==113||id==115||id==118||id==119||id==104||id==101||id==100||id==99)
                    &&abs(q.x)>2.647&&q.y> -1.425&&q.y< -.297&&p.z<1.233){
                    // 窗后的回光与朝向相关。蜡质叶表和花苞比未上釉的盆沿略亮。
                    vec3 diffuseSky=vec3(.174,.291,.117);
                    if(id<110)diffuseSky=vec3(.329,.072,.032);
                    float rim=smoothstep(.043,.871,-v.z);
                    float pulp=fb(1.719*p.xy+.732*p.z,max(.0,log2(41.*px)));
                    inc+=diffuseSky*(.186+.631*rim+.349*pulp);
                    float shine=pow(max(.0,dot(reflect(-cameraRay,normal),normalize(vec3(-.782,.246,.762)))),13.);
                    result+=falloff*(vec3(.087,.091,.079)*shine+(.012+.019*rim)*diffuseSky)*(.386+.674*pulp);
                }
                if(id==105&&abs(q.x)>2.647&&q.y> -1.425&&q.y< -.297&&p.z<.491){
                    vec3 dir=reflect(-cameraRay,normal);
                    float glass=pow(max(.0,dot(dir,normalize(vec3(-.256,.896,.362)))),5.);
                    float shine=pow(max(.0,dot(dir,normalize(vec3(.151,-.875,.444)))),17.);
                    result+=falloff*vec3(.066,.061,.058)*(.72*glass+1.12*shine)*(.273+.664*ao);
                }
                if(k==8&&id==74&&n.z>.787){
                    // 盆底接触阴影。玻璃门框下和两侧墙边的湿尘。
                    float d=1.9;
                    if(q.x<.0){
                        d=min(length(q.xy-vec2(-3.972,-.731)),min(length(q.xy-vec2(-3.526,-.814)),length(q.xy-vec2(-3.09,-.671))));
                    }else{
                        d=min(length(q.xy-vec2(3.087,-.844)),min(length(q.xy-vec2(3.576,-.693)),length(q.xy-vec2(3.946,-.908))));
                    }
                    float edge=1.-smoothstep(.0,.172,min(abs(q.y+.31),abs(b.x+4.79)));
                    float damp=fb(1.164*p.xy,1.);
                    float shadePot=.416*(1.-smoothstep(.118,.157,d))+.394*exp(-10.*sq(d));
                    result*=1.-falloff*shadePot;
                    inc*=1.-falloff*clamp(.731*shadePot+.473*edge*damp,.0,.948);
                }
                if(k==11)result+=vec3(5.12,4.51,3.96)*falloff;
                if(id==99&&abs(q.y+.362)<.044&&p.z>2.5){
                    float dots=max(grid(q.x/.0095,.067,px/.0095),grid(p.z/.0095,.066,px/.0095));
                    result+=vec3(2.453,.335,.071)*falloff*(1.-.52*dots);
                }
                if(id==110||id==50){
                    float r2=sq(q.x*.782)+sq((p.z-2.843)*3.418);
                    result+=falloff*vec3(.084,.007,.001)*exp(-2.736*r2);
                }
                if(abs(q.y+.38)<.41&&abs(q.x)<2.75){
                    // 深色花岗石门套的亮纹和顶部灯箱漏光
                    float vein=fb(vec2(q.x*.58+q.z,q.z*.719+q.y*.116),.84);
                    float line=1.-smoothstep(.001,.02,abs(vein-.521));
                    if(id==15||id==13||id==25){
                        float age=fb(q.xz*vec2(4.21,1.59),1.21);
                        result*=.532+.436*age;
                        result+=falloff*vec3(.096,.089,.085)*line*age;
                        result+=vec3(.045,.039,.031)*falloff*(.416+.587*age)*smoothstep(.037,.909,reflect(-cameraRay,normal).z);
                    }
                    result+=falloff*vec3(.047,.006,.002)*exp(-.81*sq(q.x)-7.6*sq(p.z-2.779));
                }
            }
        } else if(q.y> -2.447&&q.y<=-.326&&abs(q.x)<width&&q.z>-.267&&q.z<h.z){
            inc+=vec3(.992,.894,.729)*(.021+.049*nz)*(1.-smoothstep(.372,2.447,-q.y));
        }
        result+=falloff*inc*alb*(.421+.579*ao);
    }
}
