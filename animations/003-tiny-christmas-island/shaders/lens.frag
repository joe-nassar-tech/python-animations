#version 330
// Camera-space contact shadows and the front surface of the globe.
in vec2 uv;
out vec4 result;
uniform sampler2D picture, depths;
uniform vec3 globe;
uniform float reveal, time, pxPerUnit;
uniform vec2 tilt;
uniform float baseY;

float sq(float v){return v*v;}
float depth(vec2 p){
    float z=texture(depths,p).r;
    return 100./(100.-99.*z);
}

float occlusion(vec2 p){
    float z=depth(p);
    if(z>94.) return 1.;
    vec2 size=vec2(1080.,1920.);
    const float golden=2.39996;
    float total=0.;
    float seed=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))));
    vec2 v=vec2(cos(seed*6.28),sin(seed*6.28));
    for(int i=0;i<10;i++){
        float radius=(.032+.19*sq((float(i)+seed)/10.));
        vec2 off=v*max(2.,radius*pxPerUnit)/size;
        vec2 dz=vec2(z-depth(p+off),z-depth(p-off));
        vec2 weight=1./(1.+dz*dz/(radius*radius*5.));
        vec2 front=clamp(dz/radius-.055,-1.,1.);
        total+=max(0.,dot(weight,front));
        v=mat2(cos(golden),sin(golden),-sin(golden),cos(golden))*v;
    }
    return 1.-.079*total;
}

float shine(vec3 n, vec3 dir, float a, float b){
    vec3 u=normalize(cross(dir,vec3(0,1,0)));
    vec3 v=cross(u,normalize(dir));
    vec2 q = vec2(dot(u,n)/a,dot(v,n)/b);
    return exp(-dot(q,q)*1.6)*step(.0,dot(n,dir));
}

vec3 glass(vec3 col,vec2 q){
    float r=length(q);
    float d=1.-r;
    vec3 rim=vec3(.48,.83,1.);
    vec3 highlight = rim*.075*exp(-sq(d*18.));
    if(d>0.){
        vec3 n=vec3(q,sqrt(1.-r*r));
        float f=pow(1.-n.z,3.);
        float s=.54+.46*sin(6.*atan(q.y,q.x)+.7);
        col*=1.-.4*f;
        highlight+=vec3(.11,.34,.69)*f*(.2+1.6*s);
        highlight+=rim*(.1+1.7*s)*exp(-sq((d-.007)*208.));
        highlight+=vec3(.18,.59,.91)*(.06+.32*s)*exp(-sq((d-.039)*132.));
        highlight+=vec3(.43,.76,.97)*(.05+.3*s)*exp(-sq((d-.023)*70.));
        float motion=clamp((time-17.)*.46,0.,1.);
        vec3 l=vec3(-.68+.09*motion,.6,.42);
        vec3 k=vec3(.79,.38-.08*motion,.41);
        highlight+=rim*(.61*shine(n,l,.15,.54)+.20*shine(n,k,.063,.56));
        highlight+=vec3(.84,.97,1.)*(2.3*shine(n,l,.042,.35)+.74*shine(n,l+vec3(.07,0,.14),.022,.18));
        highlight+=rim*(.87*shine(n,k,.021,.36)+.26*shine(n,vec3(.4,.91,.28),.12,.58));
        highlight+=vec3(.97,.52,.17)*shine(n,vec3(.87,-.38,.26),.063,.39);
        highlight+=vec3(.25,.41,.7)*.27*shine(n,vec3(-.57,-.68,.38),.11,.51);
        highlight+=rim*(.0007+.009*sq(n.y));
    }
    return col+highlight;
}

void main(){
    vec2 pixel=uv*vec2(1080.,1920.);
    vec2 p=pixel-globe.xy;
    vec2 q=vec2(dot(p,tilt),dot(p,vec2(-tilt.y,tilt.x)))/globe.z;
    float g=reveal*smoothstep(baseY-16./globe.z,baseY+9./globe.z,q.y);
    float radial=length(q);
    vec2 coord=uv;
    if(radial<1.) coord+=.019*g*pow(radial,12.)*p/vec2(1080.,1920.);
    vec3 c=texture(picture,coord).rgb;
    c*=occlusion(coord);
    if(g>.0) c=mix(c,glass(c,q),g);
    result=vec4(c,1.);
}
