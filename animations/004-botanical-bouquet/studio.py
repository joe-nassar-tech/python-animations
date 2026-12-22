"""Tessellated ink surfaces. Vertex growth and engraving run on OpenGL 3.3."""

import moderngl as gl
import pygame
from bouquet import Garden

VERTEX = """
#version 330
in vec2 point, uv, root;
in float kind, light, start, span, curl;
uniform float clock;
uniform vec3 view;
out vec2 st;
out float age, power;
flat out int id;
void main(){
    id=int(kind);
    age=(clock-start)/span;
    power=light;
    float open=smoothstep(0.,1.,age);
    vec2 local=point-root;
    vec2 pos=root+local*(1.-curl*(1.-open));
    pos.x+=local.y*curl*.16*sin(open*3.14159);
    // Gather the stem ends at the tie point, then tuck them into the sheets.
    if(id==1 && root.y>1085.)
        pos.y+=87.*pow(1.-uv.x,4.)*(1.-smoothstep(27.6,29.4,clock));
    vec2 knot=vec2(530.,1165.);
    vec2 d=point-knot;
    if(id==8){
        // Each sheet hinges out of a narrow pleat. Its corners lag the spine.
        float reach=clamp(length(d)/600.,0.,1.);
        float p=smoothstep(0.,1.,age-.13*reach*(1.-open));
        float spin=sign(root.x-530.)*.28*(1.-p);
        float fly=sin(3.14159*p);
        vec2 sheet=d*vec2(p*(1.+.12*fly),smoothstep(0.,.88,p));
        sheet.y+=fly*(.25*d.x*uv.y+65.*reach);
        pos=knot+mat2(cos(spin),sin(spin),-sin(spin),cos(spin))*sheet;
        power*=1.-.38*fly;
    }
    if(id==6){
        float u=uv.x;
        if(curl==1.){
            // A bend travels out to the split tip, then gravity settles it.
            float p=smoothstep(0.,1.,(age-.26*u)/.74);
            float arc=(1.-p)*1.42+.31*sin(10.*p)*(1.-p);
            float a=-sign(d.x)*arc;
            pos=knot+mat2(cos(a),sin(a),-sin(a),cos(a))*d*sqrt(p);
        }else if(curl==2.){
            float p=smoothstep(0.,.87,age);
            float pull=sin(3.14159*open);
            pos=knot+vec2(d.x*(p+.21*pull),d.y*p-26.*pull*u);
        }else{
            pos=knot+d*open*(1.+.45*sin(open*3.14159));
        }
    }
    pos=pos*view.x+view.yz;
    gl_Position=vec4(pos.x/540.-1.,1.-pos.y/960.,0.,1.);
    if(age<=0.) gl_Position=vec4(2.,2.,0.,1.);
    st=uv;
}
"""

FRAGMENT = """
#version 330
in vec2 st;
in float age, power;
flat in int id;
out vec4 frag;
uniform sampler2D paper;
float sq(float x){return x*x;}
float bell(float x){return exp(-x*x);}
float hair(float x,float width){
    return 1.-smoothstep(width,width+max(fwidth(x),.001),abs(x));
}
float wave(float x,float w){
    return (1.-smoothstep(w,w+fwidth(x),abs(fract(x)-.5)))*(1.-smoothstep(.27,.74,fwidth(x)));
}
void main(){
    float t=st.x, v=st.y, a=abs(v), e=1.-a;
    float ink=age*1.23-t-.085*a-(id==8?.009:.036)*sin(v*32.+t*5.)-.03;
    if(id==8 || id==6)ink=1.;
    if(ink<0.)discard;
    float edge=hair(e,.006);
    float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))-.5;
    float etched=smoothstep(.05,.42,ink);
    float vein=etched*wave(v*11.+.4*sin(t*6.)+.4,.035);
    vec3 color;
    if(id==0){
        float rib=t*12.-a*1.77+.16*sin(4.*a)+v*.38;
        float line=etched*wave(rib,.016);
        color=vec3(.117,.264,.003)*(.41+.39*t+.2*cos(v*7.+t*6.)+.18*v+.14*cos(rib*6.28));
        color+=vec3(.55,.76,.035)*(.41*line+edge+.82*hair(v,.008));
        color+=vec3(.033,.06,.002)*(vein+.4*grain);
    }else if(id==1){
        color=mix(vec3(.13,.115,.002),vec3(.68,.62,.058),.32+.34*sin(4.*v)+.34*e);
    }else if(id==2){
        float stripe=v*2.8+.19*sin(t*5.+v*1.8);
        float h=.51+.51*smoothstep(.14,.87,t)+.093*cos(stripe*6.283)+v*.12;
        color=mix(vec3(.40,.118,.003),vec3(1.,.69,.006),smoothstep(.04,1.,h));
        color+=vec3(.35,.27,.052)*(edge*1.7+.77*wave(stripe+.5,.044)+.25*vein+.43*pow(a,6.)+.085*grain);
        color+=vec3(.075,.065,0.)*t*t;
    }else if(id==3){
        color=vec3(.073,.025,.002)*(.9+.55*grain);
    }else if(id==4){
        float h=bell((t-.46)*2.9)*bell((v+.21)*1.7);
        color=vec3(.067,.014,.004)+vec3(.32,.119,.008)*h;
        color+=vec3(1.16,.726,.138)*bell((t-.32)*7.)*bell((v+.36)*3.6);
    }else if(id==5){
        float lip=1.-t;
        float thread=etched*wave(28.*v+sin(5.*t+v)*1.74,.09);
        float l=.069+.17*pow(t,2.)+.32*pow(t,7.)+.057*sin(v*6.+t*3.)+.14*pow(a,7.);
        l+=.12*bell((t-.845+.065*sin(5.*v))*17.)+.056*thread+.056*grain;
        color=vec3(1.,.008,.135)*max(.028,l);
        color+=vec3(1.,.046,.10)*(hair(lip,.009)+.61*edge*t+.36*bell(lip*34.));
    }else if(id==6){
        float h=.47+.23*v+.27*cos(v*4.3+5.*t)+.14*vein+.1*wave(v*19.+sin(t*4.),.07)+.05*grain;
        color=vec3(.98,.012,.109)*h+vec3(.97,.078,.15)*(edge+.55*pow(a,7.));
    }else if(id==7 || id==10){
        float h=.32+.58*t+.16*cos(8.*v+4.*t)+.16*v+.09*vein;
        color=mix(vec3(.14,.006,.21),vec3(.77,.319,.88),h);
        color+=vec3(.66,.52,.61)*(edge+.42*wave(v*2.7+.4+.14*sin(6.*t),.027)+.24*pow(a,8.));
        if(id==10)color=mix(color,vec3(1.,.84,.39),smoothstep(.24,.95,t)*.96);
        color+=vec3(.26,.17,.08)*hair(v,.012)*t;
    }else if(id==8){
        float h=.55+.42*t+.12*v+.16*sin(4.5*v+2.*t)+.065*grain;
        float letters=texture(paper,vec2((v+1.)*.5,1.-t)).r;
        color=vec3(1.,.799,.575)*(h-.76*letters);
        color+=vec3(.44,.39,.3)*(edge+.92*hair(1.-t,.007)+.55*hair(a-.93,.009)+.41*hair(t-.96,.005));
    }else{
        color=mix(vec3(.99,.52,.042),vec3(1.,1.,.72),t+.16*e);
    }
    color*=power;
    float scratch=wave(v*32.+.74*sin(7.*t),.095);
    color*=1.-.26*(1.-etched)*(1.-scratch);
    color+=vec3(.31,.18,.096)*scratch*bell((ink-.081)*9.);
    color+=vec3(.31,.18,.066)*bell(ink*29.);
    frag=vec4(color,1.);
}
"""


def newsprint():
    pygame.font.init()
    sheet = pygame.Surface((640, 800))
    face = pygame.font.match_font("dejavuserif,serif")
    serif = pygame.font.Font(face, 17)
    headline = pygame.font.Font(face, 31)
    sheet.blit(headline.render("THE   BOTANICAL   GAZETTE", True, "white"), (54, 24))
    pygame.draw.line(sheet, "white", (31, 70), (608, 70), 3)
    words = (
        "The garden woke before the dawn and every leaf carried a little light. "
        "Sunflowers follow the golden angle. A rose unfolds slowly among the quiet "
        "stems of lavender, each petal brushed with dew."
    ).split()
    i = 0
    for x in (35, 232, 429):
        for y in range(82, 755, 20):
            row = words[i % len(words)]
            i += 1
            while serif.size(row + " " + words[i % len(words)])[0] < 178:
                row += " " + words[i % len(words)]
                i += 1
            sheet.blit(serif.render(row, True, "white"), (x, y))
        pygame.draw.line(sheet, "white", (x - 8, 82), (x - 8, 756), 2)
    return sheet


class Studio:
    def __init__(self, scale=1, still=False):
        try:
            ctx = gl.create_standalone_context(backend="egl")
        except Exception:
            ctx = gl.create_standalone_context()
        self.ctx = ctx
        self.still = still
        self.size = (1080 * scale, 1920 * scale)
        self.out = ctx.simple_framebuffer(self.size, components=3)
        self.target = ctx.simple_framebuffer(self.size, components=3, samples=4)
        self.program = ctx.program(vertex_shader=VERTEX, fragment_shader=FRAGMENT)
        self.program["view"] = (0.935, 16, 300) if still else (0.876, 28, 121)
        page = newsprint()
        self.texture = ctx.texture(page.get_size(), 3, pygame.image.tobytes(page, "RGB"))
        self.texture.build_mipmaps()
        self.texture.use()
        vertices, indices = Garden().compose()
        self.mesh = ctx.vertex_array(
            self.program,
            [
                (
                    ctx.buffer(vertices),
                    "2f 2f f f f f 2f f",
                    "point",
                    "uv",
                    "kind",
                    "light",
                    "start",
                    "span",
                    "root",
                    "curl",
                )
            ],
            ctx.buffer(indices),
        )

    def frame(self, time):
        if not self.still:
            # Follow the first stems upward and widen to fit the lower flowers.
            p = max(0, 1 - time / 5.15)
            q = max(0, 1 - time / 6.5)
            k = 0.876 + 0.90 * p * p * (3 - 2 * p)
            self.program["view"] = (
                k,
                510 - 550 * k,
                1141 - 260 * q * q * (3 - 2 * q) - 1165 * k,
            )
        self.target.use()
        self.target.clear()
        self.program["clock"] = time
        self.mesh.render()
        self.ctx.copy_framebuffer(self.out, self.target)
        rgb = self.out.read(components=3, alignment=1)
        return pygame.image.frombytes(rgb, self.size, "RGB", True)


if __name__ == "__main__":
    from pathlib import Path

    folder = Path(__file__).with_name("renders")
    folder.mkdir(exist_ok=True)
    pygame.image.save(
        Studio(2, True).frame(39), folder / "botanical_bouquet.png"
    )
