#version 330
in vec4 seed;
out vec2 uv;
out vec3 tint;
out float gain;
uniform float t,aspect,red,ash,burst,flare,rain,pan,zoom;
uniform int mode;
const float pi=3.14159265;
void main(){
    vec2 a=vec2(float(gl_VertexID%2),float(gl_VertexID/2))*2.-1.;
    uv=a;
    float depth=seed.w*seed.w;
    vec2 center; vec2 size;
    float angle=0.;
    if(mode==0){
        center=vec2(fract(seed.x+sin(seed.z*12.+t*.87)*.027+t*.015-pan*depth),fract(seed.y+t*(.029+depth*.134)));
        size=(.0005+depth*.0026)*vec2(1,1.1+seed.z*1.76)*mix(1.42,2.04,red);
        tint=mix(vec3(.77,.86,1.),mix(vec3(1.,.125,.014),vec3(1.,.81,.29),seed.y),red);
        gain=(.15+.85*seed.z)*(.37+.63*pow(.5+.5*sin(seed.y*80.+t*4.),2.))*(.97+red*1.92)*ash;
        angle=sin(seed.y*11.+t)*.64;
        if(seed.w>.956){size*=2.4;gain*=.39;}
    }else if(mode==1){
        float dt=burst-floor(seed.w*3.)*.47;
        float alpha=seed.x*2.*pi;
        vec2 dir=vec2(sin(alpha),cos(alpha));
        center=vec2(.18+floor(seed.w*3.)*.326-pan*.17,.58+sin(floor(seed.w*3.)*2.)*.119);
        center+=dir*vec2(1./aspect,1.)*(.083+.107*seed.y)*(1.-exp(-max(0.,dt)*2.6))-vec2(0,.052*dt*dt);
        angle=alpha;size=vec2(.00084,.003+seed.z*.008);
        gain=dt<0.?0.:max(0.,1.-dt*.87)*seed.z*2.72;tint=vec3(1.,.82,.62);
    }else if(mode==2){
        float age=seed.x*.31;
        float x=flare-age;
        center=vec2(1.11-1.28*x,.64-.45*x+.108*sin(5.*x));
        center+=vec2(seed.z-.5,seed.y-.5)*age*vec2(.15,.44);
        angle=1.4;size=vec2(.018,.033)*(age*2.+.38);
        gain=(1.-age*3.)*.084;tint=vec3(.64,.65,.66);
        if(seed.x<.034){size=vec2(.025,.066);gain=.88;tint=vec3(1.,.65,.25);}
        gain*=smoothstep(.0,.08,flare)*(1.-smoothstep(1.,1.3,flare));
    }else if(mode==3){
        float z=(.9+seed.z);
        center=fract(vec2(seed.x+t*.24*z,seed.y-t*1.45*z));
        size=vec2(.00062,.02+seed.w*.074);angle=-.41;
        gain=seed.w*.52*rain;tint=vec3(.78,.87,1.);
    }else{
        center=vec2(.155+.681*burst,.56+.235*sin(3.38*burst));
        angle=t*2.06;size=vec2(.031*(.42+.58*abs(sin(t*2.6))),.057);
        gain=.89;tint=vec3(.84,.68,.49);
    }
    vec2 q=mat2(cos(angle),-sin(angle),sin(angle),cos(angle))*(size*a);
    gl_Position=vec4((center+q*vec2(1./aspect,1.)-.5)*2.,0,1);
}
