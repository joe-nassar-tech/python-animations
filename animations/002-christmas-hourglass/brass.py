"""Turned brass, guilloché engraving and the optics of the two glass bulbs."""
import math

import numpy as np

from ascii_light import (
    WIDTH, HEIGHT, CX, CY, TAU, GOLD, CREAM, ICE, field, grid, patch,
    palette, tint, polygon, oval, lettering, bezier, flare, smooth,
)
from drawing import sample_path, stroke, nib, burst, fraction


def gold(light):
    """Reflection ramp from umber in the cuts to hot ivory on the polished edges."""
    return palette(light, (0, .12, .32, .56, .8, 1.05, 1.5, 2.2),
                   ((9, 3, 2), (42, 14, 4), (108, 46, 10), (186, 95, 18),
                    (244, 157, 42), (287, 202, 75), (358, 290, 151), (470, 428, 330)))


def reflection(u):
    return (.24 + .2*np.cos(6*u+1) + .52*np.exp(-((u+.35)/.32)**2)
            + 1.25*np.exp(-((u+.51)/.106)**2) + .84*np.exp(-((u-.58)/.15)**2)
            + .64*np.exp(-((abs(u)-.92)/.052)**2))


def jewel(canvas, x, y, rx, ry):
    """Raised, faceted garnet in a beaded setting."""
    view, u, v = patch(canvas, x, y, rx*1.42, ry*1.42)
    u, v = u/rx, v/ry
    r = np.hypot(u, v)
    a = np.arctan2(v, u)
    bevel = .45+.38*np.sin(a*2)+1.2*np.exp(-((r-1.16)/.045)**2)
    bevel += (.5+.5*np.cos(a*20))**3 * .77
    edge = r < 1.3
    view[edge] = gold(bevel[edge])
    cut = np.cos(9*a+np.sin(3*a))*.12 + .86
    shine = .15 + v*.42 + .73*r**2 + .28*np.cos(8*a+2*r)
    stone = tint(np.maximum(shine, .14), (238, 14, 25))
    stone += tint(np.exp(-((u+.29)**2+(v+.42)**2)/.05), (360, 280, 182))
    stone += tint(.45*np.exp(-((r-.65)/.08)**2), (236, 57, 52))
    inset = r < cut
    view[inset] = stone[inset]


def strand(canvas, path, size=5):
    """A raised wire with shadow, gold body and a hairline reflection."""
    path = np.asarray(path)
    polygon(canvas, path+[0, 2], (50, 20, 4), size+2)
    polygon(canvas, path, (178, 83, 15), size)
    polygon(canvas, path-[1, 1], (312, 220, 92), max(1, size//3))


def volute(canvas, x, y, radius, flip_x, flip_y):
    # Logarithmic scroll centered on a cabochon.
    a = np.linspace(0, 3.36*math.pi, 105)
    r = radius*np.exp(-.21*a)
    path = np.column_stack((x+flip_x*r*np.cos(a), y+flip_y*r*np.sin(a)))
    strand(canvas, path, 6)
    oval(canvas, x, y, 5, 6, CREAM)


def pillar(canvas, side):
    cx = CX+side*411
    y = np.arange(-638, 639, dtype=np.float32)[:, None]
    d = abs(y)
    x = np.arange(-56, 57, dtype=np.float32)[None, :]
    # Radius profile of a lathe. The changes of slope form the ring highlights.
    z = [0, 25, 45, 51, 55, 58, 64, 67, 71, 76, 78, 80, 90, 109, 137, 164,
         290, 400, 450, 460, 464, 468, 475, 479, 488, 493, 496, 505, 526, 537,
         542, 555, 566, 578, 580, 585, 588, 596, 601, 613, 622, 638]
    widths = [40, 35, 23, 23, 33, 34, 31, 24, 22, 26, 26, 21, 20, 26, 22, 16,
              19, 22, 23, 25, 30, 31, 30, 25, 25, 34, 35, 33, 22, 23, 31, 36,
              30, 31, 40, 41, 37, 45, 46, 44, 37, 40]
    radius = np.interp(d, z, widths)
    u = x/radius
    theta = np.arcsin(np.clip(u, -1, 1))
    slope = np.gradient(radius, axis=0)
    groove = .5+.5*np.cos(12*theta)
    twist = .5+.5*np.cos(5*theta+side*y*.077)
    body = (d > 152) & (d < 460)
    polished = reflection(u) * (.68+.32*groove)
    polished *= np.where(body, .42+.46*twist, 1)
    polished += body * (.94*twist**9+.44*(1-twist)**15)
    polished *= np.clip(1+.64*slope, .22, 1.78)
    polished += .13*abs(slope) + .2*np.cos(theta*10)**8*(d > 520)
    for pos in (51, 61, 72, 86, 138, 147, 155, 448, 458, 470, 482, 499, 534, 574, 587, 599, 612):
        ring = d-pos-2.1*np.sqrt(np.maximum(1-u*u, 0))
        polished *= 1-.8*np.exp(-((ring-3)/1.6)**2)
        polished += 1.12*np.exp(-(ring/1.7)**2)
    section = canvas[CY-638:CY+639, cx-56:cx+57]
    section[abs(u) <= 1] = gold(polished[abs(u) <= 1])
    for flip in (-1, 1):
        path = bezier((43, 608), (30, 550), (115, 542), (84, 495))
        strand(canvas, path*[-side, flip]+[cx, CY], 8)
        volute(canvas, cx-side*60, CY+flip*495, 24, -side, -flip)
        for side2 in (-1, 1):
            # Slim pointed petals flare away from the center collar.
            path = bezier((0, 33), (25, 57), (44, 16), (0, 8))
            strand(canvas, path*[side2, flip]+[cx, CY+flip*83], 4)
        jewel(canvas, cx, CY+flip*111, 8, 13)
    for i in range(12):
        a = i*TAU/12
        oval(canvas, cx+34*math.cos(a), CY+46*math.sin(a), 4, 5, GOLD)
    jewel(canvas, cx, CY, 23, 31)


def arc(x):
    return 53*np.sqrt(np.maximum(0, 1-(x/460)**2))


def finial(canvas, x, y, scale):
    u = np.arange(-44, 45)[None, :]
    v = np.arange(88)[:, None]
    w = np.interp(v/scale, [0, 8, 14, 17, 25, 34, 41, 51, 56, 61, 71, 87],
                  [34, 37, 35, 24, 22, 26, 24, 14, 12, 16, 7, 0])*scale
    t = u/np.maximum(w, .1)
    value = reflection(t)*np.clip(1+.4*np.gradient(w, axis=0), .24, 1.5)
    value += .45*np.cos(t*8)**6
    value += np.exp(-((v/scale-13)/2)**2)
    view = canvas[y:y+len(v), x-44:x+45]
    view[abs(u) < w] = gold(value[abs(u) < w])


# Coordinates along the engraved centerline of each Roman capital. A stroke can
# cross a letter twice, as in the diagonal of R or the crossbar of A.
PEN_PATHS = {
    "M": [(0, 1), (0, 0), (.5, .85), (1, 0), (1, 1)],
    "E": [(1, 0), (0, 0), (0, .5), (.76, .5), (0, .5), (0, 1), (1, 1)],
    "R": [(0, 1), (0, 0), (.7, 0), (.93, .12), (.93, .43), (.62, .55), (0, .55),
          (.58, .55), (1, 1)],
    "Y": [(0, 0), (.5, .52), (1, 0), (.5, .52), (.5, 1)],
    "C": [(1, .2), (.75, 0), (.37, .01), (0, .25), (0, .74), (.35, 1), (.76, 1), (1, .78)],
    "H": [(0, 0), (0, 1), (0, .5), (1, .5), (1, 0), (1, 1)],
    "I": [(.5, 0), (.5, 1)],
    "S": [(1, .18), (.74, 0), (.2, .05), (.04, .29), (.24, .44), (.78, .56),
          (.95, .72), (.78, .95), (.35, 1), (0, .84)],
    "T": [(0, 0), (1, 0), (.5, 0), (.5, 1)],
    "A": [(0, 1), (.5, 0), (1, 1), (.82, .66), (.16, .66)],
}


class Engraving:
    """Map the strokes of a pen to the bevel and serifs on the cylindrical band."""
    text = "MERRY CHRISTMAS"

    def __init__(self):
        letters = lettering(self.text, 56, 4)
        height, width = letters.shape
        x = np.arange(-355, 355)
        y = np.arange(-21, 22)[:, None]
        u = np.rint((x+355)/710*(width-1)).astype(int)
        v = np.rint((y+21)/42*(height-1)).astype(int)
        self.alpha = letters[v, u]
        self.x = CX+x
        self.y = CY+np.rint(680+arc(x)).astype(int)+y
        self.light = gold(1.41+.36*np.cos(y*.13+.95)+.21*np.cos(x*.05))
        self.arrival = np.ones_like(self.alpha)
        # Glyph boundaries come from the typesetting mask, including font fallback.
        ink = self.alpha.max(axis=0) > 0
        edges = np.flatnonzero(np.diff(np.r_[False, ink, False])).reshape(-1, 2)
        word = self.text.replace(" ", "")
        if len(edges) != len(word):
            edges = np.linspace(0, len(x), len(word)+1, dtype=int)
            edges = np.stack([edges[:-1], edges[1:]], -1)
        paths = []
        for i, (letter, (a, b)) in enumerate(zip(word, edges)):
            path = sample_path(PEN_PATHS[letter], 72)
            path = path*[max(1, b-a-6), 37] + [a+2, 3]
            paths.append(path)
            rows, cols = np.mgrid[:43, a:b]
            d2 = (cols[..., None]-path[:, 0])**2 + (rows[..., None]-path[:, 1])**2
            self.arrival[:, a:b] = (i+d2.argmin(axis=-1)/len(path))/len(word)
        u, v = np.vstack(paths).T
        self.pen = np.column_stack((CX+u-355, CY+659+arc(u-355)+v))

    def write(self, canvas, seconds):
        if seconds < 19.45:
            return
        progress = fraction(seconds, 19.45, 21.86)
        reveal = smooth(-.012, 0, progress-self.arrival)*self.alpha
        glint = np.exp(-((self.arrival-progress+.029)/.023)**2)
        for offset, color in ((3, (11, 4, 2)), (0, self.light+tint(glint, GOLD))):
            original = canvas[self.y+offset, self.x]
            canvas[self.y+offset, self.x] = original + (color-original)*reveal[..., None]
        if seconds < 22.12:
            x, y = self.pen[round(progress*(len(self.pen)-1))]
            nib(canvas, x, y, GOLD, smooth(22.12, 21.86, seconds), 28)
        if 21.86 <= seconds < 23.5:
            x = -364 + 728*fraction(seconds, 21.86, 23.42)
            flare(canvas, CX+x, CY+661+arc(x), 56, CREAM, .96, .27)


def pedestal(top):
    """Construct the front of a cylindrical band in angular coordinates."""
    face = field(WIDTH, CY)
    x, d = grid(WIDTH, CY)
    x -= CX
    y = d-arc(x)
    u = x/460
    angle = np.arcsin(np.clip(u, -1, 1))
    cuts = [598, 607, 612, 615, 620, 627, 632, 635, 640, 643, 648, 650, 709, 713,
            716, 720, 722, 730, 734, 738, 741, 749, 754, 758, 762, 766]
    radius = [401, 432, 441, 461, 470, 471, 464, 450, 446, 456, 453, 439, 439, 452,
              451, 446, 461, 466, 463, 439, 423, 421, 412, 365, 361, 288]
    inside = (y >= cuts[0]) & (y < cuts[-1]) & (abs(x) < np.interp(y, cuts, radius))
    level = [.23, .8, .3, 1.4, 1.17, .44, .15, .44, .08, 1.23, .2, .14, .17, .7,
             1.37, .37, .47, .89, .14, .86, .26, .18, .62, .14, .68, .2]
    shine = np.interp(y, cuts, level)*(.49+.78*reflection(u))
    for ridge in (605, 615, 632, 646, 711, 724, 738, 752, 761):
        shine += (.35+reflection(u)*.67)*np.exp(-((y-ridge)/1.9)**2)
    # Beaded molding and a double helical braid below it.
    shine += 1.44*np.exp(-((y-636)/3.3)**2)*(.5+.5*np.cos(152*angle))**2
    shine += .66*np.exp(-((y-745)/5.8)**2)*(.5+.5*np.sin(178*angle+.35*y))**2
    band = (y >= 650) & (y <= 709)
    shine[band] *= .67
    # Interlocking rose engine tracery. Leave a cartouche for the lettering.
    ornate = band & (top | (abs(x) > 366))
    ny = (y-679.5)/28
    for freq, k, size in ((14, 1, .88), (14, -1, .88), (28, 1, .63), (28, -1, .63)):
        line = ny-size*np.sin(angle*freq)*k
        shine += ornate*np.exp(-(line/.07)**2)*.72
    shine += ornate*(.5+.5*np.cos(angle*28))**12*np.exp(-(ny/.24)**2)
    face[inside] = gold(shine[inside])
    for pos in (-406, 406):
        finial(face, CX+pos, 747, .96)
    if top:
        for i in range(-5, 6):
            px = round(444*math.sin(i*math.pi/14))
            y0 = int(679+arc(px))
            if i == 0:
                for s in (-1, 1):
                    for v in (-1, 1):
                        path = bezier((23, 12), (50, 35), (60, -2), (80, 0))
                        strand(face, path*[s, v]+[CX, y0])
                jewel(face, CX, y0, 25, 24)
            elif i % 2 == 0:
                jewel(face, CX+px, y0, 10, 11)
        finial(face, CX, 814, .75)
    else:
        for s in (-1, 1):
            jewel(face, CX+s*394, int(679+arc(394)), 10, 14)
    return face


def glass_radius(d):
    # Interpolate the meridian with two cubic Béziers sharing a vertical tangent.
    lower = bezier((0, 24), (93, 24), (162, 354), (425, 354), 512)
    upper = bezier((425, 354), (526, 354), (599, 302), (654, 209), 256)
    z, radius = np.vstack((lower, upper)).T
    return np.interp(d, z, radius).astype(np.float32)


class Hourglass:
    def __init__(self):
        brass = field(WIDTH, HEIGHT)
        for side in (-1, 1):
            pillar(brass, side)
        for top in (False, True):
            half = brass[CY-1::-1] if top else brass[CY:]
            # The rear half of the ellipse sits behind the snow and the glass.
            x, d = grid(WIDTH, CY)
            x -= CX
            rho = np.hypot(x/464, (d-619)/58)
            metal = (rho < 1) & (d > 561)
            shine = .24+.17*np.cos(rho*56)+.5*np.cos(x*.012)**8
            shine += 1.48*np.exp(-((rho-.975)/.021)**2)
            half[metal] = gold(shine[metal])
            front = pedestal(top)
            show = front[:, :, 0] > 0
            half[show] = front[show]
        self.metal = brass*np.array([.81, .76, .8], np.float32)
        self.silhouette = brass[:, :, 0] > 0
        # Both chambers share the same meridian, refraction and reflection terms.
        x, d = grid(740, 660)
        x -= 370
        r = glass_radius(d)
        edge = (r-abs(x)) / np.hypot(1, np.gradient(r, axis=0))
        relative = x/r
        self.inside = (edge > 0) & (d < 603+35*np.sqrt(np.maximum(1-relative**2, 0)))
        self.shade = (1-.52*np.exp(-abs(edge)/23))[..., None]
        glints = .6+.33*np.cos(d*.029+relative*1.4)+.14*np.sin(d*.089)
        rim = tint(np.exp(-(edge/4.4)**2), (20, 137, 292))
        rim += tint(np.exp(-((edge-1.1)/1.7)**2)*glints, (281, 342, 371))
        rim += tint(np.exp(-((edge-10)/1.6)**2)*glints, (84, 226, 290))
        rim += tint(np.exp(-abs(edge)/16), (9, 49, 110))
        for off, size, pos, spread, warmth in (
            (-.79, .045, 427, 100, .9), (-.72, .011, 427, 83, .75),
            (.865, .026, 352, 136, .7), (.81, .01, 341, 105, .74),
            (.66, .016, 205, 42, .45), (-.95, .012, 210, 116, 1.8),
        ):
            delta = relative-off+.12*((d-pos)/160)**2*np.sign(off)
            ridge = np.exp(-(delta/size)**2-((d-pos)/spread)**4)
            rim += tint(warmth*ridge, (98, 195, 255))
        self.rim = rim
        self.d = d
        self.engraving = Engraving()
        self.contour = np.column_stack((r[:, 0], d[:, 0]))
        length = np.r_[0, np.cumsum(np.hypot(1, np.diff(r[:, 0])))]
        self.glass_time = (-.17+1.66*length/length[-1])[:, None]
        sy, sx = np.nonzero(self.silhouette)
        span, z = abs(sx-CX), abs(sy-CY+.5)
        # The two caps are chased from their center to the beaded rims.
        radial = np.clip(span/464, 0, 1)
        band = z-arc(span)
        cap_time = 1.15+.91*(.68*radial+.32*np.arcsin(radial)*2/math.pi)
        cap_time += np.clip((band-608)/157, 0, 1)*.51
        shaft_time = 2.29+1.49*(1-z/615)
        shaft_time += .14*abs(span-411+15*np.sin(z*.048))/37
        self.gold_time = np.where(z > 603, cap_time, shaft_time).astype(np.float32)
        self.gold_time[(z < 45)] += .13

    def draw_glass(self, canvas, time):
        """Four pens leave the neck and follow the measured glass meridian."""
        if time > 1.86:
            return
        for sign in (-1, 1):
            for flip in (-1, 1):
                line = self.contour * [sign, flip] + [CX, CY]
                stroke(canvas, line, time, -.17, 1.49, ICE, 36)
        burst(canvas, CX, CY, time+.09, CREAM, 151)

    def gild(self, canvas, time):
        """Two turning tools cut the caps. Four spiral strokes meet at the rubies."""
        if time > 4.65 or time < 1.04:
            return
        t = np.linspace(0, 1, 320)
        x = 464*np.sin(t*math.pi/2)
        z = 605*(1-t)
        for sign in (-1, 1):
            for flip in (-1, 1):
                rim = np.column_stack((CX+sign*x, CY+flip*(616+arc(x))))
                stroke(canvas, rim, time, 1.1, 2.05, GOLD, 34)
                lip = np.column_stack((CX+sign*x*.95, CY+flip*(737+arc(x))))
                stroke(canvas, lip, time, 1.55, 2.48, CREAM, 26)
                helix = 411-15*np.sin(.048*z)
                pillar_path = np.column_stack((CX+sign*helix, CY+flip*z))
                stroke(canvas, pillar_path, time, 2.27, 3.79, GOLD, 38)
            burst(canvas, CX+sign*411, CY, (time-3.84)*1.4, CREAM, 110)

    def mount(self, canvas, upper, lower, phase, time):
        """Assemble the frame and the two moving worlds in local coordinates."""
        if time > 1.04:
            y, x = np.nonzero(self.silhouette)
            shine = .96+.08*np.cos(phase*2+x*.019+y*.008)
            shine += .45*np.maximum(0, np.cos((x-CX)*.009-.003*y-phase*2))**32
            # Catch the final chord with a traveling reflection in the brass.
            if 23.17 < time < 25.63:
                sweep = 1250-2510*fraction(time, 23.17, 25.63)
                shine += .87*np.exp(-((y-CY-(x-CX)*.38-sweep)/72)**2)
            if time < 4.32:
                age = time-self.gold_time
                shine *= smooth(-.06, .11, age)*(1+1.17*np.exp(-((age-.07)/.082)**2))
            canvas[y, x] = self.metal[y, x]*shine[:, None]
            self.engraving.write(canvas, time)
        for side, chamber in ((-1, upper), (1, lower)):
            target = canvas[CY-1:CY-661:-1] if side < 0 else canvas[CY:CY+660]
            view = target[:, CX-370:CX+370]
            if chamber is not None:
                if side < 0:
                    chamber = chamber[:, ::-1]
                view[self.inside] = (chamber*self.shade)[self.inside]
            else:
                view[self.inside] *= .27
            pulse = .96 + .2*np.sin(self.d*.035+side*phase*3)
            pulse *= smooth(-.02, .09, time-self.glass_time)
            view += self.rim*pulse[..., None]
            if time > 2:
                for sign in (-1, 1):
                    d = 372 + 142*math.sin(phase*2+sign*1.8+side)
                    flare(view, 370+sign*glass_radius(d), d, 36, ICE, .7, .2)
                    if time > 4:
                        blink = (.5+.5*math.cos(phase*5+sign+side))**9
                        flare(target, CX+sign*409, 497, 47, CREAM, blink)
        self.draw_glass(canvas, time)
        self.gild(canvas, time)
