// 使用生成地形的同一组 Terrarium 栅格。RG 为坡向，B 为沿阳光方向的遮挡标高，A 表示谷底与山肩。
uniform sampler2D demLight;
uniform vec4 demST;
vec4 hills(vec2 xy){return textureLod(demLight,xy*demST.xy+demST.zw,.0);}
void hillside(inout vec3 albedo,inout vec3 n,inout float ao,vec3 world,float px,out float cover){
    vec4 terrain=hills(world.xy);
    vec2 warp=world.xy+vec2(.38,-.52)*world.z;
    vec2 oblique=mat2(.751,.661,-.661,.751)*world.xy+vec2(-.241,.455)*world.z;
    float footprint=log2(max(.431,px));
    float tree=gnoise(warp*.000821,footprint-1.69);
    float cluster=fb(oblique*.00318,footprint-1.472);
    float aspect=gnoise((oblique+vec2(71.*cluster,15.*tree))*.000127,footprint-2.21);
    float single=fb(warp*.00954,footprint-1.78);
    float flank=fb(warp*.000817,footprint-2.91);
    float moor=smoothstep(.16,.92,.63*flank+.57*aspect+.16*terrain.a);
    float clump=smoothstep(.194,.802,.362*tree+.429*single+.554*cluster-.127);
    float vari=.486+.194*terrain.a+.771*(cluster-.5)+.35*(aspect-.5);
    vec2 grain=textureLod(noiseTex,oblique*.000472,max(0.,footprint-1.39)).rg-.5;
    vec3 ridge=normalize(vec3(terrain.xy+grain*.358,1.));
    n=normalize(n*.64+ridge*.63+vec3(tree-.5,clump-.5,0.)*.167);
    vec3 bamboo=mix(vec3(.021,.046,.028),vec3(.064,.111,.037),moor);
    vec3 highland=mix(vec3(.023,.033,.027),vec3(.063,.09,.044),clump);
    albedo=mix(bamboo,highland,.12+.634*smoothstep(165.,611.,world.z));
    albedo*=clamp(.395+.549*vari+.652*clump,.363,1.58);
    albedo*=.927+.256*terrain.a;
    ao=mix(.71,1.,smoothstep(-.945,.658,terrain.a));
    cover=smoothstep(-15.,19.,world.z-terrain.z+8.79*(tree-.47));
}
void beyond(vec3 world,float distanceM,vec3 alb,int kind,int mid,inout vec3 light){
    float fade=smoothstep(562.,1215.,distanceM);
    if(fade<.001)return;
    float leaf=kind==9?1.:0.;
    vec2 loc=world.xy;
    vec4 soil=hills(loc);
    // 远树处于建筑之间或山脚，彼此投影的暗隙沿地表起伏，不让每颗树都取到全部太阳直射。
    float stand=fb((loc+vec2(.495,-.281)*world.z)/303.,1.861);
    float flank=fb((loc+vec2(-71.1,13.7))/876.,1.574);
    float slope=1.-smoothstep(-17.,9.,world.z-soil.z);
    float facet=smoothstep(.182,.721,stand*.45+flank*.787-.163*slope);
    float tall=smoothstep(4.,29.,world.z+28.*(flank-.5));
    if(leaf>.5){
        vec3 low=vec3(.019,.031,.021)*(.393+.56*facet+.292*tall);
        vec3 hue=mix(vec3(.712,.921,.829),vec3(.777,.95,.718),flank);
        vec3 can=light*hue*(.093+.271*facet+.051*tall);
        float mag=dot(can,vec3(.2126,.7152,.0722));
        can/=1.+mag*6.324;
        light=mix(light,low+can,fade);
    }else if(kind==14){
        vec3 cool=vec3(.118,.146,.162);
        float inner=.117+.412*(1.-tall)+.219*slope;
        float street=.589+.27*facet+.071*tall-.183*slope;
        vec3 lose=light*street*mix(vec3(1.082,.948,.879),vec3(.878,.948,1.),smoothstep(.27,.77,flank));
        light=mix(light,lose+.081*inner*cool,fade*.746);
    }
}
