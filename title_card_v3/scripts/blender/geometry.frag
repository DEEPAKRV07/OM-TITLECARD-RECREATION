#version 330
in vec2 uv;
in vec3 N,P,W;
uniform sampler2D sun;
uniform int shadow;
uniform float feet,faceLift,soften,portraitGain;
uniform vec4 contact;
out vec4 frag;
uniform sampler2D tex,weather;
uniform float power,red,clock,flash,rim,focus,sweep,fstop,relief,haze,beat,subtitle,glint,opacity,hero;
uniform int role;
uniform float steps,distant;
uniform vec2 face,band;
uniform vec3 hot;
vec3 silver=vec3(.9,.95,1.04);
vec3 fire=vec3(1.,.17,.085);
float sq(float a){return a*a;}
float bright(vec4 q){return q.g/max(.06,q.a);}
// Dot products of unit vectors can round just past unity. Keep fractional powers
// defined and prevent one invalid fragment contaminating a whole bloom mip.
vec3 finiteColor(vec3 c,vec3 fallback){
    return any(isnan(c))||any(isinf(c))?fallback:clamp(c,vec3(0),vec3(6));
}
void main(){
    if(shadow==1){
        frag=vec4(1);return;
    }
    float sx=P.x/P.y+.5;
    float sy=.5-P.z/P.y*2.35294;
    float key=exp(-sq((sx-sweep)*3.15));
    vec2 sp=vec2((W.x+.54*W.z)/64.,(W.y-.86*W.z-48.)/132.)+.5;
    float occ=0.;
    for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
        float depth=texture(sun,sp+vec2(i,j)*.00031).r;
        occ+=smoothstep(.0015,.004,.5-W.z/84.-depth)/9.;
    }
    
    float fog=(1.-exp(-pow(max(0.,(P.y-9.)/29.),1.68)))*haze;
    if(role==0)fog*=1.-.29*red;
    vec3 air=mix(vec3(.253,.286,.331),vec3(.62,.054,.032),red);
    vec3 edge=mix(vec3(.74,.856,1.),fire,red);
    float hills=exp(-sq((sy-.62)*3.6));
    vec3 mist=air*(.33+.64*hills+.34*flash);
    vec3 n=dot(N,N)>.000001?normalize(N):vec3(0.,-1.,0.);
    vec3 V=normalize(-P);
    float fresnel=pow(clamp(1.-abs(dot(n,V)),0.,1.),2.8);
    vec3 L=normalize(vec3(-.54,.86,1.));
    if(role==1 || role==6 || role==7){
        vec2 t=vec2(.157*W.x+.052*W.y+.029*W.z,.148*W.z+.121*W.y-.013*W.x);
        vec3 r=texture(weather,t*.73).rgb;
        vec3 k=texture(weather,t*vec2(3.4,6.8)+.13*r.rg).rgb;
        vec3 fine=texture(weather,t*vec2(9.1,19.)+.06*r.gr).rgb;
        float vein=fract(W.z*3.19+W.x*.46+W.y*.22+.62*r.r+.32*k.g);
        float split=smoothstep(.04,.21,abs(.5-vein));
        vec3 normal=normalize(n+(k-.5)*.91+(fine-.5)*.62);
        float top=max(0.,dot(normal,L));
        float lobe=pow(max(0.,dot(normal,normalize(V+L))),14.);
        float grain=clamp(.53+(k.g-.5)*.96+(fine.b-.5)*1.13+(r.r-.5)*.87,.08,1.);
        float reflected=(lobe+.25*top)*(.26+.74*grain)*(1.-occ*.84);
        vec3 color=vec3(.017,.024,.036)+silver*grain*(.052+.092*top)*(1.-occ*.68);
        color+=edge*(.07*top+reflected*(.43+.19*key+.82*flash))*rim;
        color*=.76+.24*split;
        if(role==1){
            float micro=texture(weather,t*vec2(39.,81.)+r.gb*.07).b;
            color*=clamp(.8+.42*micro+.43*(fine.g-.5),.66,1.36);
            float stepAO=exp(-sq((W.y-88.73)*3.9));
            color*=1.-.65*stepAO*max(exp(-sq(W.x/.72)-sq((W.z-.96)*4.)),exp(-sq((W.x-1.46)/.86)-sq((W.z-2.)*4.)));
        }
        color*=.58+.42*smoothstep(-2.,2.,W.z);
        if(role>5){
            float keyLight=max(dot(n,normalize(vec3(-.66,-.51,.72))),0.);
            float gloss=pow(max(0.,dot(n,normalize(V+vec3(.83,.5,.61)))),9.);
            color=silver*(.039+keyLight*.102+.049*grain)+edge*(.106*fresnel+.097*gloss+.122*top)*(1.-occ*.53);
            float folds=.88+.085*sin(46.*W.z+W.x*17.+k.r*6.)+.035*sin(100.*W.z+W.x*13.);
            color*=mix(1.,folds,.66);
            if(role==7)color=color*.56+edge*.19*gloss;
            if(role==6){
                float dye=bright(texture(tex,uv));
                float weft=clamp(.024+pow(max(dye,.01),.82)*.58,.043,.42);
                color=color*.51+weft*mix(silver,vec3(1.05,.59,.47),red)*(.57+.33*keyLight);
            }
        }
        color=mix(color,mist,fog);
        frag=vec4(finiteColor(color,mist*.39),opacity);return;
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
    float lod=clamp((P.y-21.)*.056*3.2/fstop,0.,1.65);
    vec4 q=texture(tex,uv,lod);
    float bodyX=fract(uv.x*2.);
    vec2 dl=1./vec2(textureSize(tex,0));
    float val=bright(q);
    vec2 d=dl*2.6;
    vec4 left=texture(tex,uv-vec2(d.x,0),lod),right=texture(tex,uv+vec2(d.x,0),lod);
    vec4 up=texture(tex,uv-vec2(0,d.y),lod),down=texture(tex,uv+vec2(0,d.y),lod);
    vec2 g=vec2(bright(left)-bright(right),bright(up)-bright(down));
    vec3 normal=normalize(n+vec3(g.x,0.,-g.y)*1.54);
    float emboss=relief*(dot(normal,normalize(vec3(sweep*1.6-.91,-.6,.55)))-.57);
    float edgeLight=.29*fresnel*(1.-occ*.79)*(1.-smoothstep(.37,.93,uv.y));
    float gleam=max(0.,bright(texture(tex,uv,2.3))-val);
    float onFace=exp(-sq((bodyX-face.x)*3.8)-sq((uv.y-face.y)*mix(8.2,4.9,hero)));
    float fall=1.-feet*.76*smoothstep(.64,1.,uv.y);
    vec3 cool=mix(silver,vec3(1.08,.835,.79),red);
    vec3 base=q.rgb/max(.015,q.a);
    base+=onFace*.087*clamp(soften,0.,2.)*(texture(tex,uv,lod+1.38).rgb-base);
    float side=max(0.,dot(normal,L));
    float back=pow(1.-clamp(dot(normal,V),0.,1.),3.);
    float spec=pow(max(0.,dot(normal,normalize(V+L))),14.);
    float sculpt=(.768+.17*key+emboss+.06*flash)*(.89+.14*max(0.,dot(normal,normalize(vec3(-.58,-.74,.48)))));
    float roll=1.-smoothstep(.32,.85,uv.y)*.16;
    vec3 color=(base*sculpt+.90*faceLift*onFace+.009)*power*cool*fall*roll;
    color+=edge*(.14*spec+.106*back+.081*side)*(1.-occ*.76)*rim;
    color*=1.-.19*occ;
    color*=1.-.31*smoothstep(.75,.99,uv.y);
    color+=edge*(edgeLight*.38+gleam*.134+pow(val,3.)*(.076+red*.21)+flash*val*.07)*rim;
    color+=fire*red*(.068+.15*hero)*pow(abs(bodyX-.5)*1.48,2.);
    
    if(hero>.5){
        fog*=1.-.69*smoothstep(14.,19.5,clock);
        color+=vec3(.071,.076,.085)*onFace*(1.-red);
        float dark=smoothstep(.138,.221,uv.y)*red;
        color=mix(color,color*vec3(.38,.22,.24)+vec3(.052,.0,.0),dark);
        color*=1.-.49*smoothstep(.46,.85,sy);color+=vec3(.045,.039,.036)*onFace*(1.-dark);
        color+=vec3(.060,.055,.051)*red*onFace*(1.-dark);
    }else{
        color*=mix(vec3(1.),mix(vec3(.88,.9,.94),vec3(.58,.43,.41),smoothstep(.29,.83,uv.y)),smoothstep(.22,.82,red));
    }
    // The original portraits carry their own key. Preserve their contrast under a grazing sweep.
    float region=(1.-smoothstep(band.x,band.y,uv.y))*(1.-.86*hero*red);
    float fine=clamp(base.r-texture(tex,uv,lod+2.12).r,-.086,.086);
    float photographic=base.r+.28*fine;
    float exposure=clamp(1.+.44*(power-1.16),.65,1.29);
    float response=portraitGain*exposure*(.99+.074*key+.076*flash+.043*emboss);
    float bounce=.011+(faceLift-.068)*.9;
    vec3 quiet=mix(vec3(.983,.992,1.004),vec3(1.058,.82,.75),red);
    vec3 source=quiet*(response*photographic+bounce);
    source+=edge*(.027*spec+.017*back+.024*side+.025*flash*base.r)*rim;
    // Retain the outer edge and shade the reverse as metal.
    float keep=region*(1.-smoothstep(.493,.5,uv.x));
    color=mix(color,source,keep*.976);
    fog*=1.-.25*keep;
    color=mix(color,mist,fog);
    frag=vec4(finiteColor(color,base*cool*.74),opacity);
}
