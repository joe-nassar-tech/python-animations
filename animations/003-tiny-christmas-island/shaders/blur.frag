#version 330
uniform sampler2D src;
uniform vec2 dir;
uniform bool first;
in vec2 uv;
out vec4 result;

vec3 sampleLight(vec2 p){
    vec3 c=texture(src,p).rgb;
    if(!first)return c;
    float l=max(max(c.r,c.g),c.b);
    return min(c,vec3(18.))*smoothstep(1.05,2.52,l);
}

void main(){
    vec3 c=sampleLight(uv)*.227027;
    vec2 p=dir*1.384615;
    c+=(sampleLight(uv+p)+sampleLight(uv-p))*.316216;
    p=dir*3.230769;
    c+=(sampleLight(uv+p)+sampleLight(uv-p))*.070270;
    result=vec4(c,1.);
}
