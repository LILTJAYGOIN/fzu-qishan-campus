// 所有通道共用高光压缩。附加标量用于估计部分像素被遮住时的高光偏差。
float pictureY(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
vec3 soft(vec3 x){
    vec3 y=max(vec3(0.),x);
    vec3 q=y*(1.-.275*smoothstep(.283,1.825,pictureY(y)));
    return clamp((q*(2.473*q+.032))/(q*(2.416*q+.624)+.151),0.,1.);
}
float pictureResponse(vec3 x){
    return sqrt(pictureY(soft(x-.0036)));
}
float lensGain(vec2 q,float ev){
    return ev*(1.035-dot(q,q)*.37);
}
