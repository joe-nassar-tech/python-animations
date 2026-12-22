#version 330
in vec2 uv;
out vec4 result;
uniform float time, reveal;
uniform vec2 drift;
uniform sampler2D clouds;

vec2 hash(vec2 p){
    vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.xx+q.yz)*q.zy);
}
float sq(float v){ return v*v; }

vec3 stars(vec2 pixel, float spacing, float size, float power){
    vec2 p=pixel/spacing;
    vec2 seed=hash(floor(p)+spacing);
    vec2 delta=(fract(p)-.12-.76*seed)*spacing;
    float phase=seed.y*360.;
    float t=.53+.47*cos(phase+time*(1.5+seed.x*2.9));
    float d=length(delta)/(size*(.42+.84*seed.x));
    float star=exp(-d*d)+.097*exp(-.09*d*d);
    float rays=exp(-.57*d)*exp(-abs(delta.x*delta.y)*.66);
    star+=step(.79,seed.y)*rays*pow(t,3.)*1.6;
    vec3 c=mix(vec3(.43,.73,1.),vec3(1.,.68,.31),step(.86,seed.x));
    return c*star*power*(.20+.8*t)*(.24+.76*seed.y);
}

void main(){
    vec2 p=uv*vec2(1080.,1920.);
    vec2 q=(p-vec2(540.,1115.))*.001;
    float f=texture(clouds,(p+drift)*.00053).r;
    float v=exp(-dot(q,q)*2.28);
    vec3 col=vec3(.00065,.001,.006)+vec3(.003,.014,.053)*v;
    float cloud=exp(-sq((q.y-.34*q.x+.09*sin(q.x*5.)+.2*f)*3.5));
    col+=vec3(.003,.034,.076)*cloud*(.16+.84*f)*(.5+.5*v);
    col+=vec3(.014,.005,.045)*f*exp(-sq(2.9*(q.y+.54)));
    col+=stars(p+drift*.55,31.,.93,.36)+stars(p+drift*.85,88.,1.56,1.05);
    col+=stars(p+drift,202.,2.28,1.59);
    col*=1.-.35*reveal;
    result=vec4(col,1.);
}
