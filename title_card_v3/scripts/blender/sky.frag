#version 330
in vec2 v;
out vec4 outColor;
uniform sampler2D weather,arc;
uniform float time,flash,red,bolt,haze,skyPower,flare;
uniform vec3 low,mid,high,night;
uniform vec2 scroll;
void main(){
    vec2 uv=vec2(v.x,1-v.y);
    vec2 p=uv+scroll+vec2(-time*.009,0.);
    vec3 field=texture(weather,p*vec2(.68,.51)).rgb;
    vec2 flow=(field.rg-.5)*.13;
    vec3 a=texture(weather,p*vec2(.88,.47)+flow+vec2(.23,.004*time)).rgb;
    vec3 b=texture(weather,p*vec2(1.43,.65)-.5*flow+vec2(.012*time,.67)).rgb;
    vec3 c=texture(weather,p*vec2(.76,.34)+vec2(time*.004,0)).rgb;
    float n=clamp((a.r*.43+b.r*.25+c.g*.32-.5)*1.59+.51,0.,1.);
    float cloud=(n*.7+.3*field.g);
    float horizon=exp(-pow(abs((uv.y+.12*c.g-.83)*3.9),2.));
    float core=exp(-dot((uv-vec2(.52,.39))*vec2(2.95,1.66),(uv-vec2(.52,.39))*vec2(2.95,1.66)));
    vec3 strike=texture(arc,uv).rgb*bolt;
    float sky=clamp(.02+.56*core+.19*horizon+1.08*(cloud-.5)+.15*(c.g-.5)+flash*.19,0.,1.5);
    vec3 base=night+vec3(.81,.86,1.)*(.048*cloud+.192*cloud*cloud+(.192+cloud*.26)*horizon*haze+.31*core*cloud);
    base+=vec3(.75,.85,1.)*flash*(.09+sky*.37+horizon*.28);
    base+=vec3(.92,.926,1.)*exp(-dot((uv-vec2(.48,.41))*vec2(4.,3.2),(uv-vec2(.48,.41))*vec2(4.,3.2)))*smoothstep(16.,20.7,time)*(.15+.24*n);
    vec3 storm=mix(low*.29,low,smoothstep(-.11,.24,sky));
    storm=mix(storm,mid,smoothstep(.14,.94,sky));
    storm=mix(storm,high,smoothstep(.85,1.39,sky)*.86);
    storm+=vec3(.49,.04,.012)*horizon*(.36+n)*.66;
    vec3 color=mix(base,storm*skyPower,red);
    color+=mix(vec3(.66,.82,1.),vec3(1.,.22,.1),red)*(strike.g*2.25+strike.b*5.)+vec3(1.,.91,.8)*strike.r*1.28;
    outColor=vec4(color,1);
}
