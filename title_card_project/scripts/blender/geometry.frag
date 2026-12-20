#version 330
in vec2 uv;
in vec3 N,P;
out vec4 frag;
uniform sampler2D tex,weather;
uniform float power,red,clock,flash,rim,focus,sweep,fstop,relief,haze,beat,subtitle,glint,opacity,hero;
uniform int role;
uniform float steps,distant;
uniform vec2 face;
uniform vec3 hot;
vec3 silver=vec3(.9,.95,1.04);
vec3 fire=vec3(1.,.17,.085);
float sq(float a){return a*a;}
float bright(vec4 q){return q.g/max(.06,q.a);}
void main(){
    float sx=P.x/P.y+.5;
    float sy=.5-P.z/P.y*2.35294;
    float key=exp(-sq((sx-sweep)*3.85));
    float fog=clamp((P.y-focus)*.035,0.,.57);
    vec3 air=mix(vec3(.37,.4,.46),vec3(.78,.055,.018),red);
    vec3 edge=mix(vec3(.68,.82,1.),fire,red);
    if(role==1){
        vec2 t=vec2(P.x*.155+P.y*.084,P.z*.184+P.y*.082);
        // Keep mineral strata fixed to world coordinates.
        t=uv;
        vec3 r=texture(weather,t*1.2).rgb;
        vec3 k=texture(weather,t*vec2(4.,9.)+.2*r.rg).rgb;
        vec3 l=texture(weather,t*vec2(16.,33.)).rgb;
        vec3 normal=normalize(N+vec3(k.r-.5,.13*(l.g-.5),r.z-.5)*1.13+(l-.5)*.72);
        float spec=max(0.,dot(normal,normalize(vec3(.48,-.23,.92))));
        float shale=clamp(.56+(k.g-.5)*1.2+(l.b-.5)*1.2+(r.r-.5),0.,1.);
        float reflected=pow(spec,7.)*(.25+.75*shale);
        vec3 color=vec3(.023,.026,.04)+silver*shale*(.046+.085*max(normal.z,0.));
        color+=edge*(.09*max(normal.z,0.)+reflected*(.38+.27*key+.67*flash))*rim;
        color*=.44+.56*smoothstep(0.,.83,1.-sy);
        color=mix(color,air*(.69+.38*flash),fog*.87*haze);
        frag=vec4(color,1);return;
    }
    if(role==2){
        vec4 q=texture(tex,uv);
        float amount=mix(1.46,1.32,red)*haze;
        frag=vec4(air*(1.13+flash*.63),q.a*amount);return;
    }
    if(role==3){
        vec4 q=texture(tex,uv);frag=vec4(q.rgb*opacity,q.a);return;
    }
    if(role==5){ frag=vec4(.062,.008,.013,.88*smoothstep(uv.x-.02,uv.x+.02,beat)*opacity);return;}
    if(role==4){
        vec4 q=texture(tex,uv);
        float x=uv.x;
        float progress=smoothstep(x-.019,x+.019,beat);
        float light=exp(-sq((x-glint+.05*uv.y)*14.));
        float spark=exp(-sq((x-beat)*78.));
        vec3 base=q.rgb;
        float metallic=clamp(-N.y,0.,1.);
        vec3 side=vec3(.25,.113,.072)+hot*max(N.z,0.)*.64+vec3(.42,.15,.06)*abs(N.x);
        vec3 col=mix(side,base*(.83+subtitle*.06),smoothstep(.45,.96,metallic));
        col+=vec3(1.,.86,.69)*(light*(.22+.38*base.r)+spark*.96+flash*.038);
        col+=hot*(1.-base.g)*(.14+.14*(1.-uv.y));
        frag=vec4(col,opacity*progress);return;
    }
    float lod=clamp((abs(P.y-focus)-2.7)*.195*3.2/fstop,0.,2.6);
    vec4 q=texture(tex,uv,lod);
    if(q.a<.007)discard;
    vec2 dl=1./vec2(textureSize(tex,0));
    float val=bright(q);
    vec2 d=dl*2.6;
    vec4 left=texture(tex,uv-vec2(d.x,0),lod),right=texture(tex,uv+vec2(d.x,0),lod);
    vec4 up=texture(tex,uv-vec2(0,d.y),lod),down=texture(tex,uv+vec2(0,d.y),lod);
    vec2 g=vec2(bright(left)-bright(right),bright(up)-bright(down));
    vec3 normal=normalize(N+vec3(g.x,0.,-g.y)*1.7);
    float emboss=relief*(dot(normal,normalize(vec3(sweep*1.6-.91,-.6,.55)))-.57);
    float edgeLight=(1.-distant)*smoothstep(.84,.99,q.a)*(1.-steps*smoothstep(.29,.52,uv.y))*clamp((1.-left.a)*.79+(1.-right.a)*.96+(1.-up.a)*1.3,0.,1.);
    float gleam=max(0.,bright(texture(tex,uv,2.3))-val);
    float onFace=exp(-sq((uv.x-face.x)*3.8)-sq((uv.y-face.y)*4.9));
    float fall=1.-.43*smoothstep(.52,1.,uv.y);
    vec3 cool=mix(silver,vec3(1.08,.835,.79),red);
    vec3 base=q.rgb/max(.015,q.a);
    vec3 color=(base*(.803+.18*key+emboss+.034*flash)+.043*onFace+.016)*power*cool*fall;
    color+=edge*(edgeLight*.58+gleam*.134+pow(val,3.)*(.076+red*.21)+flash*val*.07)*rim;
    color+=fire*red*(.068+.15*hero)*pow(abs(uv.x-.5)*1.48,2.);
    color=mix(color,air*(.46+.25*flash),fog*.62*haze);
    float drop=smoothstep(.69,.948,uv.y);
    if(steps>.5){
       drop=.9*smoothstep(.62,1.,uv.y)+.78*smoothstep(.26,.5,abs(uv.x-.5));
    }
    color*=1.-.71*clamp(drop,0.,1.);
    color=mix(color,color*vec3(.7,.55,.5)+vec3(.017,.02,.027),distant);
    if(distant>.5) q.a*=(1.-smoothstep(.4,.95,uv.y))*smoothstep(0.,.096,uv.y)*smoothstep(0.,.17,min(uv.x,1.-uv.x));
    if(hero>.5){
        float dark=smoothstep(.138,.221,uv.y);
        color=mix(color,color*vec3(.38,.22,.24)+vec3(.052,.0,.0),dark);
        color*=1.-.49*smoothstep(.46,.85,sy);color+=vec3(.045,.039,.036)*onFace*(1.-dark);
    }else if(red>.5){
        color*=mix(vec3(.88,.9,.94),vec3(.58,.43,.41),smoothstep(.29,.83,uv.y));
    }
    frag=vec4(color,q.a*opacity);
}
