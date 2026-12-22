#version 330
uniform mat4 vp;
uniform float focal;
in vec4 mote;
in vec4 tint;
in vec2 style;
out vec2 xy;
flat out vec4 color;
flat out float rays;
void main(){
    vec2 uv=vec2(gl_VertexID&1,(gl_VertexID>>1)&1);
    xy=uv*2.-1.;
    color=tint;
    rays=style.x;
    vec4 p=vp*vec4(mote.xyz,1.);
    vec2 canvas = vec2(1080.,1920.);
    if(style.y>.5)
        p=vec4((mote.xy/canvas*2.-1.)*vec2(1.,-1.),mote.z,1.);
    p.xy+=xy*2.*mote.w*(style.y>.5?1.:focal)/canvas;
    gl_Position=p;
}
