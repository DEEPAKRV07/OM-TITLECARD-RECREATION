#version 330
in vec2 v;
out vec4 frag;
uniform sampler2D view;
uniform float bloom,fade,exposure,vignette,grain,flash,time,red,intro,blur;
uniform vec2 velocity;
float hash(vec2 p){return fract(52.982*time+52.982*fract(.06711056*p.x+.00583715*p.y+time));}
void main(){
    vec2 u=vec2(v.x,1.-v.y);
    vec3 base=textureLod(view,u,0).rgb;
    vec3 light=textureLod(view,u,3.).rgb*.44+textureLod(view,u,4.35).rgb*.35+textureLod(view,u,5.4).rgb*.21;
    vec2 speed=velocity*blur;
    if(length(speed)>.0001)base=base*.42+.29*(textureLod(view,u+speed*.45,0).rgb+textureLod(view,u-speed*.45,0).rgb);
    vec3 col=base+max(light-.19,vec3(0))*.167*bloom+light*.039*bloom;
    col+=flash*vec3(.032,.029,.025);
    vec2 pos=(u-.5)*vec2(1.48,1.07);
    col*=1.-vignette*smoothstep(.19,.9,dot(pos,pos))*.66;
    col=(col-.21)*1.065+.21;
    col*=exposure;
    vec3 cut=max(vec3(0),col-.84);col=min(col,.84)+.16*(1.-exp(-cut*6.25));
    if(intro>.5)col=base+light*.29*bloom;
    col+=grain*(hash(gl_FragCoord.xy)-.5)*.013*(1.-intro);
    frag=vec4(max(col,vec3(0))*fade,1.);
}
