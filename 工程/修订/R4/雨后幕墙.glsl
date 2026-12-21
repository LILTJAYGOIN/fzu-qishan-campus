 // 机院朝前院的蓝色镀膜和五扇上悬窗。原点在雨棚后缘，轴向取自北区测量网。
 // 仅在近距主摄影启用。镜面二次光和幕墙外的原有玻璃仍走原路径。
 if (mirrorPass==0 && isOrtho==0 && nPlanes>0 && (id==cityIndex || id==38 || id==32) &&
     p.z>4.16 && p.z<18.99 && distance(p.xy,vec2(84.,566.))<24.){
    vec2 mxA=vec2(.959805292,.280666709);
    vec2 mxB=vec2(-mxA.y,mxA.x);
    vec2 mxD=p.xy-vec2(82.88387369,570.64408738);
    vec2 mxQ=vec2(dot(mxD,mxA),dot(mxD,mxB));
    bool mxFront=mxQ.x> -10.05 && mxQ.x<19.15 && mxQ.y> -2.03 && mxQ.y< -1.66 && p.z>4.31 && p.z<18.51 && abs(dot(n.xy,mxB))>.85;
    bool mxSide=mxQ.y> -15.14 && mxQ.y< -1.632 && mxQ.x> -13.445 && mxQ.x< -9.532 && p.z>4.19;
    bool mxPop=(id==38||id==32) && ((mxFront && p.z>8.05 && p.z<12.86) ||
           (mxSide && mxQ.x> -9.89 && mxQ.y> -11.08 && mxQ.y< -5.6 && p.z>10.07 && p.z<14.55));
    if((id==cityIndex&&(mxFront||mxSide))||mxPop){
       vec3 mxRef=ref;
       if(mxFront && !mxPop){
          // 反射相机在真实幕墙另一侧。看向地面时按光线到地坪的距离取样。
          int mxLayer=nPlanes-1;
          float mxDepth=clamp(p.z/max(.031,-dir.z),4.8,86.);
          vec4 mxP=planeClip[mxLayer]*vec4(p+mxDepth*dir,1.);
          vec2 mxUV=.5+.5*mxP.xy/max(.01,mxP.w);
          float mxEdge=min(min(mxUV.x,mxUV.y),min(1.-mxUV.x,1.-mxUV.y));
          float mxWt=smoothstep(.001,.045,mxEdge);
          float mxMip=clamp(.15+.445*seed+.86*log2(1.+max(.0,px)*5.),.16,1.57);
          vec3 mxImage=textureLod(panes,vec3(clamp(mxUV,.0,1.),float(mxLayer)),mxMip).rgb;
          mxRef=mix(mxRef,mxImage,mxWt);
       }
       // 外开扇仍用自身倾角求反射。固定扇上玻璃的竖直变形已反映在 dir 中。
       float mxFace=clamp(-dot(n,v),.05,1.);
       float mxFres=pow(1.-mxFace,4.2);
       float mxBand=mxFront?mxQ.x:mxQ.y;
       float mxHeight=p.z+clamp(.35/mxFace,.28,1.34)*v.z;
       // 横梁与室内分隔退入玻璃，梁后可见窗帘深浅。不改变室外窗格的间距。
       float mxLine=abs(fract((mxHeight-4.58)/4.215+.5)-.5)*4.215;
       float mxSill=1.-smoothstep(.19,.29+px,mxLine);
       float mxFins=abs(fract((mxBand+.34*dot(v.xy,mxA)/mxFace+9.08)/2.9676+.5)-.5)*2.9676;
       float mxFin=1.-smoothstep(.052,.089+px,mxFins);
       float mxRim=1.-smoothstep(.003,.029+px*.43,min(min(st.x,1.-st.x),min(st.y,1.-st.y)));
       vec3 mxTint=vec3(.271,.584,.94)+vec3(.036,.062,.037)*(lr-.51)+vec3(.044,.054,.03)*(seed-.47);
       float mxCoat=.51+.083*seed+.235*mxFres;
       vec3 mxBase=vec3(.0083,.023,.054)*(.62+.37*ao+.16*lr);
       vec3 mxRoom=min(inside,vec3(.13,.151,.165))*vec3(.21,.28,.339);
       mxRoom*=1.-.721*max(mxFin,mxSill);
       vec3 mxSky=mxRef/(vec3(1.)+.37*mxRef);
       vec3 mxGlass=mxBase+mxRoom+mxTint*mxCoat*mxSky;
       mxGlass*=.89+.11*ao;
       if(mxPop){
          // 透过开扇看到的室内次反射偏暖，镀膜与相邻面一致。
          mxGlass=vec3(.005,.013,.035)+mxTint*(.39+.29*mxFres)*mxSky
                    +min(inside,vec3(.129))*vec3(.133,.166,.18);
          mxGlass=mix(mxGlass,min(color,vec3(.292,.292,.313)),.076);
       }
       mxGlass=mix(mxGlass,vec3(.015,.023,.036)+.224*mxGlass,.43*mxRim);
       mxGlass+=soil*vec3(.009,.014,.016);
       float mxNear=1.-smoothstep(102.,116.,distance(eye,vec3(84.,566.,11.)));
       color=mix(color,mxGlass,(mxPop?.983:.957)*mxNear);
    }
 }
