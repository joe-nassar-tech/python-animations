#version 330
uniform mat4 sun;
uniform vec3 feet[2];
uniform vec3 camera, sunDir, star;
uniform float lit, time, starLight;
uniform sampler2DShadow shadowMap;
in vec3 world, normal, local;
flat in vec4 pigment;
flat in float power;
out vec4 result;

float hash(vec2 v){
    vec3 p = fract(vec3(v.xyx) * .1031);
    p += dot(p,p.yzx + 33.33);
    return fract((p.x+p.y)*p.z);
}

float shade(vec3 n){
    vec3 p = (sun*vec4(world+.016*n,1)).xyz*.5+.5;
    p.z -= .0006;
    float s = 0.;
    vec2 v = vec2(.18,0.);
    float a = 6.283*hash(gl_FragCoord.xy);
    mat2 rot = mat2(cos(a),sin(a),-sin(a),cos(a));
    for(int i=0; i<20; ++i){
        vec2 d = rot * v * (.005 + .00021*float(i));
        s += texture(shadowMap, p+vec3(d,0.));
        v = mat2(-.737, .675,-.675,-.737)*v*1.083;
    }
    return s*.05;
}

float sq(float x){return x*x;}
float spot(vec3 r, vec3 l, float gloss){
    return pow(max(0., dot(r,normalize(l))),gloss);
}

// A pair of studio strip lights, a window and the blue horizon reflected in lacquer.
vec3 studio(vec3 r){
    vec3 c = mix(vec3(.06,.04,.04),vec3(.58,.75,1.),smoothstep(-.22,.78,r.y));
    c += vec3(1.,.82,.58)*(4.*spot(r,vec3(-.68,.78,.32),18.)
                         + 6.*spot(r,vec3(.45,.42,.8),60.));
    c += vec3(1.,1.7,2.)*(exp(-sq((r.y-.17)*17.))*.44
                          + 3.6*spot(r,vec3(.8,.22,-.8),30.));
    c += vec3(3.,1.9,.75)*spot(r,vec3(-.8,.2,-.8),45.);
    c += vec3(2.5,1.9,1.45)*exp(-sq((r.x+.64)*27.)-sq((r.y-.3)*2.))*step(.0,r.z);
    return c;
}

void main(){
    vec3 n = normalize(normal);
    vec3 v = normalize(camera-world);
    if(dot(n,v)<0.) n=-n;
    vec3 r = reflect(-v,n);
    vec3 base = pigment.rgb;
    int mat = int(pigment.a+.1);
    float fresnel = pow(1.-max(dot(n,v),0.),3.);
    float shadow = shade(n);
    float grain = hash(floor(world.xy*315.)+floor(world.z*309.));
    float ao = 1.;
    vec3 color;
    float key = max(0.,(dot(n,sunDir)+.23)/1.23)*shadow;
    vec3 sky = mix(vec3(.09,.135,.29),vec3(.35,.49,.78),n.y*.5+.5);
    vec3 light = sky + key*vec3(1.03,.9,.75);
    light += vec3(.34,.54,.81)*max(0.,dot(n,vec3(.92,.25,-.38)));
    light += vec3(.37,.63,.99)*fresnel*(.5+.5*n.y);
    vec3 gold = vec3(1.,.426,.082);
    vec3 toStar = star-world;
    float d = length(toStar);
    vec3 magic = starLight*gold*(.11+.89*max(.0,dot(n,normalize(toStar))))/(.14+d*d);
    // Warm spill from the garlands fades with distance to the branches.
    vec3 toTree = vec3(.93,clamp(world.y,1.15,5.87),-.38)-world;
    float reach = max(.0,length(toTree)-max(.0,(6.-world.y)*.36));
    float spill = lit*(.45+.55*dot(n,normalize(toTree)))/(1.+reach*reach);
    magic += gold*spill*3.2;
    light += magic;
    float gloss = .07;
    if(mat==2){ // powder
        light = mix(light, vec3(.19,.34,.76)+magic,.22);
        if(world.y < .49 && world.y>-.57) {
            float gleam=exp(-.335*dot(toTree.xz,toTree.xz))*lit;
            light=mix(light,vec3(2.39,1.39,.484)*(.71+.43*n.y),.89*gleam);
            light+=gleam*vec3(1.3,.26,.0);
        }
        base *= .86+.119*grain;
        if(grain>.996 && n.y>0.) light += 2.*shadow*spot(n,vec3(-.1,1.,.48),3.);
        if(world.y<.48 && world.y>-.57){
            vec2 p=world.xz;
            for(int i=0;i<2;++i){
                vec2 df=p-feet[i].xz;
                float dFoot=dot(df,df);
                ao *= 1.-(.71*exp(-dFoot*10.)+.21*exp(-dFoot*2.1))*exp(-3.*abs(feet[i].y-.09));
            }
            ao *= 1.-.76*exp(-dot(p-vec2(.93,-.38),p-vec2(.93,-.38))*6.2)
                       *smoothstep(6.,6.45,time);
            ao *= 1.-.63*exp(-dot(p-vec2(.93,-.38),p-vec2(.93,-.38))*.60)
                       *smoothstep(6.,7.5,time);
        }
        gloss = .045;
    }else if(mat==3 || mat==9){ // fuzzy wool and beard
        base *= .91+.18*grain;
        light += vec3(.42,.41,.45)*fresnel;
        gloss = .035;
    }else if(mat==8){ // peach
        light += vec3(.23,.085,.04)*(1.-key);
        gloss = .08;
    }else if(mat==10){ // pine
        light += vec3(.10,.37,.15)*max(0.,-n.z);
        gloss = .11;
    }else if(mat==6){ // turned wood, wavy fine grain
        float a = atan(world.x,world.z);
        float u = world.y*22.+4.*sin(2.*a+.24*sin(8.*a))+.65*sin(world.y*13.+7.*a);
        base *= 1.+.16*sin(u)+.08*sin(u*5.)+.055*sin(u*15.)+.10*(grain-.5);
        base *= 1.12-.57*pow(abs(sin(a)),2.);
        gloss = .16;
    }else if(mat==4){
        gloss = 1.25;
    }
    color = base*light*ao;
    color += (.28+.72*shadow) * (gloss*spot(r,sunDir,48.)+gloss*.29*spot(r,vec3(.95,.35,-.32),26.));
    color += fresnel*vec3(.16,.31,.51)*(.33+.67*n.y)*min(gloss*4.,1.);
    if(mat==1){ // gold
        color = base*(studio(r)*(.45+.55*shadow)+.32*light+vec3(.12,.05,.01))
              + .13*fresnel*studio(r);
    }else if(mat==4){ // blown glass
        color += studio(r)*(.055+.45*fresnel);
        color += .47*base*pow(max(.0,-n.y),3.);
    }else if(mat==5 || mat==11){ // faceted ice
        color = base*(.17+studio(r)*.58+abs(n.y)*.3+fresnel*.67);
        color += vec3(.18,.48,.91)*pow(1.-abs(n.z),3.);
        if(mat==5) color *= (.24+.81*smoothstep(-2.1,.12,world.y));
    }else if(mat==7){
        color = base*(.34+.51*key) + color*.12;
    }
    if (mat==10) color *= vec3(.65,.76,.64);
    color += base*power;
    result=vec4(max(color,0.),1.);
}
