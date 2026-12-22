#version 330
in vec2 uv;
out vec4 result;
uniform sampler2D scene, small, mediumGlow, wide;
uniform float whiteout, flash;
uniform vec2 impact;

void main(){
    vec3 color=texture(scene,uv).rgb;
    color+=texture(small,uv).rgb*.38 + texture(mediumGlow,uv).rgb*.32 + texture(wide,uv).rgb*.37;
    vec2 q=uv-vec2(.5,.57);
    color*=1.-.91*dot(q,q);
    vec2 h=uv*vec2(1080.,1920.)-impact;
    color+=flash*vec3(.45,.88,1.)*(exp(-dot(h,h)*.000006)+2.*exp(-abs(h.y)*.066-abs(h.x)*.005));
    vec3 film=pow(1.-exp(-color*1.21),vec3(.477));
    film=mix(film,vec3(.91,.974,1.),whiteout);
    float dither=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))-.5;
    result=vec4(film+dither/255.,1.);
}
