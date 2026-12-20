#version 330
in vec4 seed;
out vec2 uv;
out vec3 tint;
out float gain;
uniform mat4 view;
uniform float t,aspect,red,ash,lens;
void main(){
    vec2 a=vec2(float(gl_VertexID%2),float(gl_VertexID/2))*2.-1.;
    uv=a;
    vec3 p=vec3((seed.x-.5)*44.,seed.y*106.,fract(seed.z+t*(.026+seed.w*.095))*20.-4.);
    p.x+=.58*sin(seed.z*30.+t*.54)+t*.113;
    vec3 e=(view*vec4(p,1.)).xyz;
    float z=-e.z;
    float distanceFactor=smoothstep(.8,4.5,z)*(1.-smoothstep(9.,42.,z));
    float angle=.61*sin(t*.81+seed.w*50.);
    float radius=(.009+.041*seed.w*seed.w)*mix(.84,1.53,red);
    vec2 q=mat2(cos(angle),-sin(angle),sin(angle),cos(angle))*(radius*vec2(1.,1.42+seed.z*1.5)*a);
    tint=mix(vec3(.82,.86,.94),mix(vec3(1.,.17,.025),vec3(1.,.71,.26),seed.w),red);
    gain=distanceFactor*(.5+.48*sin(t*2.37+seed.z*30.))*(1.05+2.2*red)*ash;
    gl_Position=vec4((e.xy+q)*vec2(2.*lens,2.*aspect*lens),z-.36,z);
}
