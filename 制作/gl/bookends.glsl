void bookPlates(vec3 p,float px,vec3 n,float lod,float runoff,float drip,inout vec3 al,inout float rough,inout float wet,inout vec2 pert){
    if(abs(p.x-8.)>84.||abs(p.y)>81.||abs(n.z)>.285||p.z<.05||p.z>46.)return;
    vec2 b,along;bool north;
    bool slab=bookBlock(p.xy,b,along,north);
    bool tower=length(p.xy-vec2(-8.71224,53.6745))<6.57;
    if(!(slab||tower))return;
    float u=b.x;
    float top=north?22.57:27.09;
    float gap=north?7.511:15.794503;
    float width=north?60.115:91.717;
    float edgeDistance=min(u,width-u);
    float slot=north?1.729:2.317;
    if(tower){
        top=45.06;
        vec2 c=wingLocal(p.xy-vec2(-8.7122446,53.6745276),vec2(.869839554,-.493334724));
        bool end=abs(c.x)<abs(c.y)*.947;
        u=(end?c.x:c.y)+4.217;
        edgeDistance=u;
        slot=4.217;
    }
    float footing=1.-smoothstep(.11,1.18+.68*drip,p.z);
    float faint=1.-smoothstep(.17,.346,px);
    float alongLine=abs(abs(edgeDistance-slot)-.536);
    float belowHead=mod(.429+3.055-p.z+.019,4.516);
    vec2 grainUV=vec2(u,p.z);
    float bandNoise=fb(grainUV*vec2(.063,.019),lod-.231);
    float water=fb(grainUV*vec2(.391,.083),lod+.52);
    float drag=smoothstep(.194,.777,.72*water+.28*drip);
    float dirt=smoothstep(.21,.946,.79*runoff+.22*water);
    // 湿痕来自窗台端头、女儿墙板收边和近地返潮，向下扩散。板块色差与垂直水流独立。
    float jamb=(1.-smoothstep(.018,.048+.242*water+px,alongLine))*(1.-smoothstep(.02,1.206+.691*water,belowHead));
    float cap=1.-smoothstep(.014,.48+3.17*bandNoise,abs(top-p.z));
    float seams=abs(mod(u+.493,.986)-.493);
    float channel=1.-smoothstep(.0,.081+.124*drip+px,seams);
    float mark=(.38+.63*drag)*(.356*jamb+.148*cap*(.33+channel)+.122*dirt+.282*footing);
    // 规则分缝由实体网格表达。石板只在内部有结晶色差，不再叠加第二套通缝。
    float row=floor((p.z-.422)/.753);
    float panel=floor(u/(north?1.03:1.071));
    float slate=hash(vec2(panel,row)+vec2(7.33,5.41));
    float pale=hash(floor(vec2(panel,row)*.29)+.712);
    float ochre=hash(vec2(row,panel)+.251);
    vec3 mineral=mix(vec3(.954,.946,.938),vec3(1.091,1.057,1.037),slate);
    mineral*=mix(vec3(.997,.979,.941),vec3(1.,1.012,1.052),ochre);
    mineral*=.956+.078*pale;
    vec4 scale=texarg(grainUV+vec2(.38,3.245),px,1.602,14.);
    vec4 grainRGB=scan(scale);
    float crystal=clamp(dot(grainRGB.rgb,vec3(.21,.71,.08)),.357,1.804);
    al*=mix(vec3(1.),mineral*(.84+.16*crystal),.944*faint)*vec3(1.061,1.004,.956);
    al*=1.-mark;
    al+=vec3(.029,.025,.019)*cap*channel*max(.0,(.668-water)*1.496);
    pert+=.104*faint*grain(scale);
    rough=clamp(rough+.108*(grainRGB.w-.43)-.273*mark-.043*drag,.212,.758);
    wet=max(wet,min(.62,.151*drag+.51*mark));
}
