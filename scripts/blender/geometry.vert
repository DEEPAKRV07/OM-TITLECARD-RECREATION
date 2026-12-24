#version 330
in vec3 pos;
in vec3 norm;
in vec2 coord;
uniform mat4 world,view;
uniform float aspect,lens;
uniform int shadow;
out vec2 uv;
out vec3 N,P,W;
void main(){
    vec4 q=world*vec4(pos,1);
    vec3 e=(view*q).xyz;
    vec3 eye=vec3(e.x,-e.z,e.y);
    gl_Position=vec4(eye.x*2.*lens,eye.z*2.*aspect*lens,eye.y-.36,eye.y);
    if(shadow==1)gl_Position=vec4((q.x+.54*q.z)/32.,(q.y-.86*q.z-48.)/66.,-q.z/42.,1.);
    W=q.xyz;P=eye;uv=vec2(coord.x,1.-coord.y);
    N=mat3(world)*norm;
}
