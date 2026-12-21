#version 430
in vec2 uv;
layout(location=0) out vec4 result;
uniform sampler2D src;
uniform float exposure;
#include "response.glsl"
void main(){
    vec3 rgb=textureLod(src,uv,0.).rgb;
    // 线性辐照度独立累积。第四通道单独积分小面积亮、暗前后景的响应，避免先平均后压缩吞掉细线。
    result=vec4(rgb,pictureResponse(rgb*lensGain(uv-.5,exposure)));
}
