#version 330
in vec2 uv;in vec3 tint;in float gain;
out vec4 color;
void main(){float r=dot(uv,uv);color=vec4(tint*gain*(exp(-r*7.)+.16*exp(-r*2.9)),1.);}
