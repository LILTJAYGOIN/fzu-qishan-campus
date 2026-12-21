// 同一场阵雨后。局部大气颗粒在低空聚集；高处的旗山仍能透出阳光。
float cloudshade(vec3 p){
    vec2 flow=p.xy-sun.xy*(p.z/sun.z);
    float c=fb(flow/1964.+vec2(.212,.832),.66);
    c+=.241*(gnoise(flow/371.,.6)-.5);
    return .769+.246*smoothstep(.246,.534,c);
}
vec3 airMarch(vec3 p,vec3 v,float dist,float sunward){
    if(mirrorPass>0||isOrtho==1||dist<14.||sunward<.36)return vec3(0.);
    float lengthM=min(dist*.998,432.);
    float phi=hash(gl_FragCoord.xy+float(samples)*vec2(4.2,.77));
    float scat=.0;
    vec3 from=(sm0*vec4(eye,1.)).xyz*.5+.5;
    vec3 step1=(sm0*vec4(v*lengthM,0.)).xyz*.5;
    for(int i=0;i<10;i++){
       float k=(phi+float(i))*.1;
       vec3 q=from+step1*k;
       float h=eye.z+v.z*lengthM*k;
       float vert=1.-smoothstep(18.,119.,h);
       float d=texture(sh0,q);
       if(max(abs(q.x-.5),abs(q.y-.5))>.497)d=.56;
       scat+=(d-.43)*(.303+.69*vert);
    }
    float forward=pow(sunward,7.41);
    float phase=.22+forward*.99+pow(sunward,36.)*1.11;
    return vec3(.981,.643,.352)*(.000085*lengthM*scat*.1)*phase*smoothstep(.36,.61,sunward);
}
vec3 atmosphere(vec3 light,vec3 v,float dst,float z){
    float sunward=max(0.,dot(v,sun));
    float glow=pow(sunward,5.94);
    float D=max(.0,dst-16.);
    float ds=min(16400.,D);
    vec3 world=eye+v*dst;
    // 远距离按穿过的近地层厚度计算消光，避免所有山脊落在同一亮度
    float column=exp(-max(.0,z+max(.0,eye.z)-40.)*.001507);
    float tau0=(.000086+.000104*column)*ds*(1.-.154*smoothstep(2050.,7280.,ds));
    tau0+=.26*smoothstep(325.,2449.,ds)*column;
    float m=fb(world.xy*.000527+vec2(.379,.207),2.1);
    float floorFog=exp(-sq((z-66.)*.0064))*(.119+.112*smoothstep(.265,.705,m))*smoothstep(710.,2660.,ds);
    float ext=exp(-config.y*(tau0+floorFog));
    vec3 c=mix(vec3(.257,.368,.513),vec3(.782,.557,.348),glow);
    vec3 farColor=mix(vec3(.147,.247,.367),vec3(.295,.293,.307),glow);
    c=mix(c,farColor,smoothstep(1274.,5180.,ds));
    // 高处的空气柱较薄。保留阴坡的冷光与林色。
    float upland=smoothstep(1580.,4210.,ds)*smoothstep(63.,275.,z);
    ext=mix(ext,pow(ext,.862),upland);
    c=mix(c,c*vec3(.923,.942,.963),upland);
    vec3 outc=mix(c,light,ext);
    float land=smoothstep(50.,440.,z);
    if(ds>2400.&&z>86.){
        vec2 w=world.xy;
        // 凝结带沿山腰断开。形状固定在地形上，高地保留亮暗面
        float a=fb(w/2271.+.05,1.86)*.454+fb(w*vec2(.0008,.00174),2.47)*.314+gnoise(w/931.,3.17)*.232;
        float h0=241.+286.*(a-.5)+138.*(m-.5);
        float vertical=exp(-sq((.81+.64*m)*(z-h0)/113.));
        float tuft=fb(w/668.+vec2(.72,.23),1.745);
        float pockets=vertical*smoothstep(.411,.615,a+.21*(tuft-.5))*smoothstep(2100.,3960.,ds)*smoothstep(.394,.594,fb(w/6730.+vec2(.74,.811),1.15));
        vec3 mistColor=vec3(.397,.486,.567)+vec3(.176,.096,.051)*glow;
        outc=mix(outc,mistColor,.103*pockets);
        outc+=vec3(.009,.016,.027)*land*(.6*m+.4*a)*smoothstep(2730.,7600.,ds);
    }
    outc+=vec3(.17,.081,.036)*smoothstep(28.,422.,dst)*pow(sunward,39.);
    outc+=airMarch(world,v,dst,sunward);
    return max(vec3(.0),outc);
}
void apartment(inout vec3 alb,vec3 n,int id,vec2 wall,vec2 face,float px,vec3 pos,float dl){
    if(abs(n.z)>.431)return;
    float fx=float(id);
    bool hotel=id==149||id==151;
    bool rust=id==152||id==150;
    float bw=hotel?3.43:(rust?3.126:3.714);
    float fh=hotel?3.36:3.23;
    vec2 house=vec2(bw,fh);
    vec2 w=(wall+vec2(.53*mod(fx,4.),-.41))/house;
    vec2 block=floor(w);
    vec2 q=fract(w);
    float r=hash(block*.513);
    float bay=hash(vec2(block.x,fx));
    float column=mod(block.x+fx,4.);
    float gap=.14+.071*bay;
    if(rust&&column>2.9)gap=.273;
    float softness=clamp(.031+px*.166,.036,.253);
    float inside=interval(q.x,gap,1.-gap,softness)*interval(q.y,.196,.844,softness);
    float seam=mix(.0,1.,1.-smoothstep(.215,.421,px));
    float line=grid(q.x-.541,.032,px/bw)*seam;
    float edge=interval(q.y,.68,.835,softness);
    float base=interval(q.y,.116,.224,softness);
    vec3 materials=alb;
    if(id==150)materials*=vec3(1.18,.92,.789);
    if(id==146)materials*=vec3(.941,.967,1.044);
    if(id==152)materials*=vec3(1.014,.826,.734);
    if(id==149)materials*=vec3(1.075,1.061,1.051);
    if(column<.5&&hotel)materials*=vec3(.783,.738,.68);
    materials*=.836+.247*bay-.101*base;
    vec3 pane=mix(vec3(.041,.067,.082),vec3(.215,.236,.266),r*r);
    pane+=max(0.,.344*line+.07*edge+.012*(bay-.5))*vec3(.81,.846,.839);
    if(r>.952)pane=mix(pane,vec3(.394,.254,.137),.87);
    if(r<.078)pane*=.614;
    float fil=max(.0,1.-smoothstep(.32,1.59,px));
    vec3 shade=materials*(.936-.044*edge);
    vec3 avg=materials*.639+pane*.231;
    alb=mix(avg,mix(shade,pane*.633,inside),fil)*(.971+.217*fb(wall/127.,2.31));
    if(!hotel)alb*=1.-smoothstep(.812,.971,abs(face.x-.5)*2.)*.127;
}

