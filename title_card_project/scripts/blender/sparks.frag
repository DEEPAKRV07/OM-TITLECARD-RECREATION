#version 330
in vec2 uv;
in vec3 tint;
in float gain;
uniform int mode;
out vec4 color;
void main(){
    float r=dot(uv,uv);
    float v=exp(-r*8.)+.13*exp(-r*2.7);
    if(mode==4){
        float radius=abs(uv.x+.16*sin(uv.y*4.))+.59*abs(uv.y);
        v=(1.-smoothstep(.41,.54,radius))*(.4+.3*sin(34.*uv.x+8.*uv.y)+.3*cos(9.*uv.y));
    }
    color=vec4(tint*gain*v,1.);
}
