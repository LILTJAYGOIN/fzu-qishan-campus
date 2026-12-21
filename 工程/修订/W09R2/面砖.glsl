    // 嘉锡楼后翼东面。沿用原来的 97.5 mm 面砖。仅在实墙上改变局部吸水和漫反射。
    if(id==23 && !floorFace && abs(n.z)<.157 && p.x< -303. && p.x> -331. && p.y>67. && p.y<110.){
        vec2 vj=p.xy-vec2(-378.54975,54.07854);
        vec2 bj=vec2(dot(vj,vec2(.95867089,.28451734)),dot(vj,vec2(-.28451734,.95867089)));
        if(abs(bj.x-67.658)<.014 && bj.y>=11.121 && bj.y<23.913 && p.z<20.62){
            float h=p.z-.44;
            float ht=20.55-p.z;
            float t=bj.y-11.122;
            float rim=min(t,12.79-t);
            float soft=1.-smoothstep(.088,.73,px);
            float wide=fb(vec2(t*.093+h*.0018,h*.049)+vec2(.313,.772),max(0.,lod-1.03));
            float dust=fb(vec2(t*.542,h*.031)+vec2(.118,.51),lod);
            float trail=fb(vec2(t*.726+wide*.025,ht*.0184),max(0.,lod-.39));
            float rising=1.-smoothstep(.0,.53+1.19*wide,h+.23*(drip-.5)+.142*(dust-.5));
            float green=smoothstep(.39,.72,.71*dust+.29*wide)*rising;
            float runs=1.-smoothstep(.0,1.24+6.3*trail,ht);
            float rainTop=1.-smoothstep(.0,.047+.276*wide,ht);
            float rain=.67*smoothstep(.403,.693,.63*trail+.37*stripes)*runs+.43*rainTop;
            // 低对比度分仓缝、白华和局部汇水，不增加贯穿空墙的横条。
            float j1=grid((t-4.075)/19.,.009/19.,projpx/19.);
            float j2=grid((t-8.6575)/19.,.008/19.,projpx/19.);
            float seam=max(j1,j2);
            float side=1.-smoothstep(.0,.193+.067*drip,rim);
            float wake=max(exp(-abs(t-4.075)*6.22),exp(-abs(t-8.6575)*9.13));
            float localDamp=clamp(.24*rain+.084*wake*(.22+trail)+.139*rising+.1*side*(.612+drip),.0,.365);
            float coat=smoothstep(.31,.702,.467*wide+.31*dust+.223*stretch);
            float salt=smoothstep(.545,.80,dust*.634+.366*wide)*smoothstep(.41,.79,drip);
            vec3 dampTone=mix(vec3(.89,.905,.937),vec3(1.07,1.038,.971),coat);
            vec3 skin=dampTone*(1.-.412*seam-localDamp);
            skin*=mix(vec3(1.),vec3(.71,.787,.678),green);
            al*=mix(vec3(1.),skin,soft);
            al+=soft*vec3(.045,.039,.026)*salt*(.34+.66*runs);
            rough=clamp(rough-.477*localDamp*soft+.066*(dust-.51)*soft,.214,.84);
            wet=max(wet,localDamp*.438*soft);
        }
    }

