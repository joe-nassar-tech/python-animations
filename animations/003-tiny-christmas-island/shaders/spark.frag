#version 330
in vec2 xy;
flat in vec4 color;
flat in float rays;
out vec4 result;

void main(){
    float d=length(xy);
    if(d>1.)discard;
    float energy;
    if(rays<-.5){
        energy=(1.-smoothstep(.34,1.,d))*.88;
    }else if(rays<.5){
        energy=exp(-d*d*11.)+.065*exp(-d*d*3.1);
    }else{
        vec2 w=abs(xy);
        float cross=exp(-29.*min(w.x,w.y)/(1.-d+.01))*pow(1.-d,2.);
        energy=exp(-d*d*210.)+.089*exp(-d*d*10.)+rays*cross;
    }
    result=vec4(color.rgb*color.a*energy,0.);
}
