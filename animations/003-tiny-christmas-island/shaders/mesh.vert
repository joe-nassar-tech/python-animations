#version 330
uniform mat4 vp;
in vec3 pos, norm;
in vec4 row0, row1, row2, paint;
in float strength;
out vec3 world, normal, local;
flat out vec4 pigment;
flat out float power;

void main(){
    mat4 model = transpose(mat4(row0, row1, row2, vec4(0,0,0,1)));
    world = (model * vec4(pos, 1)).xyz;
    local = pos;
    normal = transpose(inverse(mat3(model))) * norm;
    power = strength;
    pigment = paint;
    gl_Position = vp * vec4(world, 1);
}
