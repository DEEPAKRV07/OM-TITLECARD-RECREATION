#version 330
in vec3 pos;
in vec3 norm;
in vec2 coord;
uniform vec3 camera;
uniform mat4 world;
uniform float aspect;
out vec2 uv;
out vec3 N,P;
void main(){
    vec4 q=world*vec4(pos,1);
    vec3 eye=q.xyz-camera;
    gl_Position=vec4(eye.x*2.,eye.z*2.*aspect,eye.y-.4,eye.y);
    P=eye;uv=vec2(coord.x,1.-coord.y);
    N=mat3(world)*norm;
}
