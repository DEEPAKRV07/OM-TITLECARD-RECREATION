#version 330
in vec2 v;
out vec4 frag;
uniform sampler2D view,depth,weather;
uniform float bloom,fade,exposure,vignette,grain,flash,time,red,intro,blur,haze,focus;
uniform vec2 velocity,px;
uniform vec3 camera;
uniform mat3 basis;
float hash(vec2 p){return fract(52.982*fract(.06711056*p.x+.00583715*p.y+.003*time));}
float dist(vec2 p){return .18/max(.0009,1.-texture(depth,p).r);}
void main(){
    vec2 u=vec2(v.x,1.-v.y);
    vec2 r=(u-.5)*vec2(1.,.425);
    vec3 ray=basis*vec3(r,-1.);
    float z=dist(u);
    float blurAmt=min(3.75,log2(1.+max(0.,abs(1./z-1./focus)-.022)*14.7*.00069/px.x));
    float dof=blurAmt*(1.-smoothstep(19.,22.6,time));
    vec3 base=textureLod(view,u,dof).rgb;
    vec3 light=textureLod(view,u,2.9).rgb*.4+textureLod(view,u,4.3).rgb*.38+textureLod(view,u,5.6).rgb*.22;
    if(any(isnan(light))||any(isinf(light)))light=textureLod(view,u,0.).rgb;
    if(intro>.5){frag=vec4((textureLod(view,u,0.).rgb+light*.26*bloom)*fade,1);return;}
    vec2 speed=velocity*blur;
    if(length(speed)>.00007)base=base*.46+.27*(textureLod(view,u+speed*.45,dof).rgb+textureLod(view,u-speed*.45,dof).rgb);
    float occ=0.;
    for(int j=0;j<9;j++){
        float a=float(j)*2.4;
        vec2 dir=vec2(sin(a),cos(a));
        vec2 du=dir*vec2(1.,2.35294)*(.012+.031*float(j))/max(3.,z);
        float delta=z-dist(u+du);
        occ+=smoothstep(.024,.19,delta)*(1.-smoothstep(.28,1.04,delta));
    }
    base*=1.-occ*.052;
    // Integrate a moving mist field along the ray up to the nearest surface.
    float sum=0.,limit=min(z,46.);
    for(int j=0;j<9;j++){
        float step=(.44+float(j))/9.;
        vec3 a=camera+ray*limit*step;
        float h=(a.z-1.45)*.62;
        vec2 p=vec2(a.x-.49*time+a.y*.17,a.y*.47+a.z*2.8)*.043;
        vec2 t=texture(weather,p).rg;
        float field=texture(weather,p*1.83+vec2(-.018*time,0.)+t*.072).r;
        sum+=exp(-h*h)*(.2+.8*field)*(.28+t.g);
    }
    float layers=1.-exp(-haze*sum*limit*.00395);
    vec3 fog=mix(vec3(.45,.51,.59),vec3(.82,.062,.029),red);
    base=mix(base,fog*(.93+flash*.61),layers);
    vec3 col=base+max(light-.23,vec3(0))*.229*bloom+light*.04*bloom;
    col+=flash*vec3(.032,.029,.027);
    vec2 pos=(u-.5)*vec2(1.52,1.18);
    col*=1.-vignette*smoothstep(.17,.94,dot(pos,pos))*.66;
    col=(col-.21)*1.071+.21;
    col*=exposure;
    vec3 cut=max(vec3(0),col-.83);col=min(col,.83)+.17*(1.-exp(-cut*5.882));
    col+=grain*(hash(gl_FragCoord.xy)-.5)*.013;
    frag=vec4(max(col,vec3(0))*fade,1.);
}
