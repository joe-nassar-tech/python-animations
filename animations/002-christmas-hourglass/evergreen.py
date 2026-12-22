"""A conifer made of rotating whorls of spruce branches and glass baubles."""
import math

import numpy as np

from drawing import burst, fraction, nib, stroke, sample_path

from ascii_light import (
    GOLD, CREAM, WHITE, ICE, TAU, grid, patch, dust, halo, flare, polygon, oval,
    bezier, tint, smooth, field,
)

LIGHTS = np.array([(420, 69, 17), (34, 205, 427), (472, 324, 93), (140, 255, 126),
                   (380, 67, 258), (105, 237, 350), (496, 202, 63)], np.float32)
STAR_Y = 174


def star_points():
    angle = np.arange(10)*TAU/10 - math.pi/2
    rays = np.stack([np.cos(angle), np.sin(angle)], -1)
    return angle, rays*np.tile([56, 24], 5)[:, None]


def star(canvas, phase, pulse):
    """Five points, ten triangular cut faces and a bright internal ridge."""
    x, y = 370, STAR_Y
    angle, points = star_points()
    center = np.array([x, y])
    halo(canvas, x, y, 69, 72, (224, 113, 12), .4+.45*pulse)
    polygon(canvas, points*1.075+center, (255, 133, 21))
    for i, point in enumerate(points):
        high = (i % 2 == 1) ^ (point[0] > 0)
        color = (500, 376, 105) if high else (225, 114, 9)
        sheen = 1 + .34*math.sin(phase*4+angle[i]) + .36*pulse
        polygon(canvas, [center, point+center, points[i-1]+center], tint(sheen, color))
        if i % 2 == 0:
            polygon(canvas, [point+center, center], CREAM, 2)
    flare(canvas, x, y, 41, CREAM, .55+pulse*.6)
    flare(canvas, x, y-56, 22+30*pulse, WHITE, .4+.65*pulse, .16)


def gift(canvas, x, y, w, h, box, ribbon, side):
    """Three visible planes, a fitted lid and two loops of curling ribbon."""
    box, ribbon = np.array(box), np.array(ribbon)

    def point(u, v):
        return x+u*w*side, y+v*h-u*w*.08

    def plane(uv, color):
        polygon(canvas, [point(*p) for p in uv], color)

    oval(canvas, x, y+.5, w*.64, w*.076, (41, 76, 121), .90)
    plane([(-.59, -.09), (-.26, 0), (-.26, -1), (-.59, -1.1)], box*.46)
    plane([(-.26, 0), (.53, 0), (.53, -1), (-.26, -1)], box*.87)
    plane([(-.62, -.9), (-.24, -.81), (-.24, -1.04), (-.62, -1.15)], box*.7)
    plane([(-.28, -.81), (.57, -.81), (.57, -1.04), (-.28, -1.04)], box*1.18)
    plane([(-.28, -1.04), (.57, -1.04), (.21, -1.16), (-.62, -1.15)], box*.95+52)
    plane([(-.6, -.55), (-.26, -.46), (-.26, -.61), (-.6, -.70)], ribbon*.63)
    plane([(-.26, -.46), (.54, -.46), (.54, -.61), (-.26, -.61)], ribbon*.91)
    plane([(.04, 0), (.21, 0), (.21, -1.04), (.04, -1.04)], ribbon)
    plane([(.04, -1.04), (.21, -1.04), (-.14, -1.16), (-.32, -1.16)], ribbon*1.26)
    for s in (-1, 1):
        path = bezier((0, 0), (.27*s, -.48), (.55*s, -.13), (0, 0), 26)
        path = path*[w, w*.8]+point(-.04, -1.1)
        polygon(canvas, path, ribbon*.7, max(4, int(w*.098)))
        polygon(canvas, path-[0, 1], ribbon*1.44, 2)
    oval(canvas, *point(-.04, -1.1), w*.074, w*.077, ribbon*1.2)


def presents(seconds):
    rgb = field(740, 660)
    ruby, amber, jade = (218, 13, 25), (357, 208, 40), (5, 151, 90)
    cobalt, berry = (27, 69, 179), (141, 23, 93)
    for i, (x, y, w, h, box, ribbon, side) in enumerate([
        (126, 542, 65, 56, ruby, amber, 1), (177, 552, 45, 73, amber, ruby, -1),
        (621, 535, 52, 48, jade, amber, -1), (581, 562, 76, 76, ruby, amber, -1),
        (154, 575, 64, 45, cobalt, CREAM, 1), (230, 592, 79, 57, ruby, amber, 1),
        (308, 600, 62, 43, jade, amber, 1), (434, 591, 53, 47, amber, ruby, -1),
        (512, 589, 76, 60, berry, CREAM, -1), (609, 570, 47, 32, cobalt, amber, -1),
    ]):
        age = seconds-16.41-.85*(x-120)/500-.12*(i >= 4)
        if age <= 0:
            continue
        # The box rises from its footprint and settles under the weight of its lid.
        a = fraction(age, 0, .39)
        scale = 1+2.66*(a-1)**3+1.66*(a-1)**2
        gift(rgb, x, y, w*min(1, scale), h*scale, box, ribbon, side)
        if a < 1:
            nib(rgb, x-.04*w, y-h*scale*1.1, CREAM, math.sin(a*math.pi), 23)
    return rgb


def branches(rng):
    """Generate boughs in cylindrical coordinates once, before projecting.

    A branch spreads into pairs of tapered fans. Repeated saw teeth along the
    sides split each fan into sprays. Drooping tips and shadow vary per whorl.
    """
    data = []
    for level in range(10):
        scale = (level+1)/10
        radius = 14 + 232*scale**1.12
        count = 8+level*2
        for j in range(count):
            theta = TAU*j/count + 2.4*level + rng.uniform(-.057, .057)
            reach = radius*rng.uniform(.81, 1.14)
            width = reach*3.8/count
            tip = 194+scale*333+rng.uniform(-8, 8)
            drop = 17 + .3*reach
            n = int(90+reach*width*.58)
            along = rng.uniform(.23, 1.03, n)
            side = rng.uniform(-1, 1, n)
            # The secondary twigs angle away from the branch axis.
            bud = (along*11) % 1
            fan = (.48 + .52*along)*(.57+.43*bud**.45)
            lateral = width * fan * side
            radial = reach*(along-.15*abs(side)**2)
            x = radial*np.cos(theta) - lateral*np.sin(theta)
            z = radial*np.sin(theta) + lateral*np.cos(theta)
            y = tip - drop*np.maximum(0, 1-along)**1.28 + 9*side**2 + 8*bud
            y -= (9+.074*reach)*smooth(.78, 1.03, along)
            y += rng.normal(0, 2.35, n)
            exposure = (.17+1.13*along**4)*(.4+.6*bud)*rng.uniform(.55, 1.6, n)
            needles = tint(exposure, (7, 161, 75))
            needles += tint(exposure**2, (12, 25, 19))
            frost = smooth(.88, 1.02, along)*rng.uniform(0, 1, n)**8
            needles += tint(frost, (173, 216, 227))
            # Lower boughs sprout first. Each fan grows outward along its own axis.
            birth = 12.78+.225*(9-level)+.37*along+.05*bud+.034*math.cos(theta)
            data.append(np.column_stack((x, y, z, needles, birth)))
    pine = np.concatenate(data).astype(np.float32)
    return pine[pine[:, 6].argsort()]


def rotate(points, phase):
    x, y, z = points[:, :3].T
    c, s = math.cos(phase), math.sin(phase)
    depth = c*z - s*x
    return 370+c*x+s*z, y+.16*depth, depth


def spiral(u, offset=0, height=0, bias=0):
    a = TAU*(u*5.3 + offset)
    r = 26+u*203+bias
    return np.column_stack((r*np.cos(a), 233+u*292+height, r*np.sin(a))).astype(np.float32)


class Spruce:
    def __init__(self):
        rng = np.random.default_rng(528)
        self.pine = branches(rng)
        # Two strings of gold, one tight and one in small suspended arcs.
        u = np.linspace(0, 1, 5000, dtype=np.float32)
        self.wire = spiral(u)
        self.chain = spiral(u, height=12*np.sin(32*math.pi*u)**2, bias=1)
        u = np.linspace(.011, .982, 47)
        self.balls = spiral(u, .48, height=rng.uniform(-4, 6, len(u)), bias=1)
        self.sizes = rng.uniform(12, 18, len(u))*(.75+.43*u)
        self.lights = spiral(rng.random(182), rng.uniform(.08, .89, 182), bias=4)
        self.delay = rng.random(len(self.lights))*TAU
        self.hue = rng.integers(len(LIGHTS), size=len(self.lights))
        self.gifts = presents(18)
        _, vertices = star_points()
        contour = np.vstack((vertices, vertices[0])) + [370, STAR_Y]
        self.outline = sample_path(contour, 412)
        self.snowflakes = rng.random((4, 489), dtype=np.float32)
        self.sparks = rng.random((5, 470), dtype=np.float32)
        x, d = grid(740, 660)
        snow = d-520-10*np.cos(x*.018)-5*np.sin(x*.05)
        self.background = tint(np.exp(-((x-370)/250)**2-((d-381)/210)**2), (3, 31, 46))
        self.background += tint(np.exp(-((x-370)/272)**2-((d-396)/188)**2), (2, 15, 4))
        value = .68 + .16*np.cos(.048*x+.12*d) + .08*np.sin(.17*d-.05*x)
        value += rng.random(d.shape)*.04
        ground = tint(value, (123, 186, 234)) + tint(np.exp(-(snow/9)**2), (100, 122, 150))
        self.background[snow >= 0] = ground[snow >= 0]
        oval(self.background, 370, 566, 198, 19, (19, 46, 82), .85)
        self.snow_time = 12.06+.68*abs(x-370)/335+.13*(d-520)/90+.024*np.sin(x*.052+.095*d)
        self.snow_line = np.column_stack((x[0], 520+10*np.cos(x[0]*.018)+5*np.sin(x[0]*.05)))

    def foliage(self, canvas, phase, seconds):
        """Resolve visibility by depth in screen space, including gaps in the crown."""
        count = np.searchsorted(self.pine[:, 6], seconds)
        grown = self.pine[:count]
        x, y, z = rotate(grown, phase)
        p = (np.rint(y).astype(np.int32)*740 + np.rint(x).astype(np.int32))
        depth = np.full(740*660, -400., np.float32)
        np.maximum.at(depth, p, z)
        first = depth[p] == z
        p, z = p[first], z[first]
        lamp = .77 + .41*np.maximum(z, 0)/238 - .19*(x[first]-370)/230
        lit = grown[first, 3:6]*lamp[:, None]
        if seconds < 15.6:
            age = seconds-grown[first, 6]
            lit += tint(np.exp(-age/.065), (90, 371, 199))
        # Spread each tuft to its immediate neighbors, keeping foreground needles.
        flat = canvas.reshape(-1, 3)
        for shift in (-740, 740, -1, 1):
            q = p+shift
            keep = depth[q] < z-1
            depth[q[keep]] = z[keep]-1
            flat[q[keep]] = lit[keep]*.73
        keep = depth[p] <= z
        flat[p[keep]] = lit[keep]
        return depth.reshape(660, 740)

    @staticmethod
    def sprout(canvas, seconds):
        """An ember drops through the neck, then weaves up the new boughs."""
        if seconds > 15.61:
            return
        t = np.linspace(0, 1, 352)
        path = np.column_stack((370+34*np.sin(13*t)*np.sin(t*math.pi), 14+538*t))
        stroke(canvas, path, seconds, 11.97, 12.57, GOLD, 29, .27)
        burst(canvas, 370, 552, (seconds-12.57)*1.48, CREAM, 119)
        if seconds < 12.88:
            return
        age = np.linspace(0, .247, 301)
        u = np.clip((seconds-age-12.88)/2.29, 0, 1)
        a = TAU*(3.79*u+.28)
        r = 249-220*u
        x = 370+r*np.cos(a)
        y = 515-307*u+.16*r*np.sin(a)
        gain = (1-age/.247)**1.6*(.13+.87*smooth(-.54, .32, np.sin(a)))
        gain *= smooth(12.88, 12.97, seconds-age)*smooth(15.31, 15.13, seconds-age)
        dust(canvas, x, y, tint(gain, (236, 383, 192)), 2.35)
        nib(canvas, x[0], y[0], (127, 255, 158), gain[0], 33)
        dust(canvas, x+87*age*np.sin(2888*age), y+147*age*np.cos(1805*age),
             tint(gain, (166, 363, 186)), 1.74)

    def garland(self, canvas, phase, depth, seconds):
        progress = fraction(seconds, 15.17, 16.92)
        if not progress:
            return
        for i, points in enumerate((self.chain, self.wire)):
            x, y, z = rotate(points, phase)
            visible = z+5 >= depth[y.astype(int), x.astype(int)]
            visible &= (z > -19) & (np.arange(len(points)) <= progress*len(points))
            xi, yi = x[visible], y[visible]
            du = np.arange(len(points))[visible]
            sheen = .52+.46*np.cos(du*.17+phase*5)**4
            amp = .69 if i else .36
            dust(canvas, xi, yi, tint(sheen*amp, (289, 141, 8)), 2.5 if i else 1.8)
            if i:
                bead = (du % 15) == 0
                dust(canvas, xi[bead], yi[bead], (449, 262, 50), 2.8)
                if progress < 1:
                    tip = int(progress*len(points))
                    strength = .21+1.1*smooth(-32, 3, z[tip])
                    nib(canvas, x[tip], y[tip], GOLD, strength, 36)
                    tail = np.arange(max(0, tip-95), tip)
                    dust(canvas, x[tail], y[tail], tint(strength*(1-(tip-tail)/95), CREAM), 2.2)

    def ornaments(self, canvas, phase, depth, seconds):
        if seconds < 15.22:
            return
        x, y, z = rotate(self.balls, phase)
        for i in np.argsort(z):
            if z[i] < -27:
                continue
            a, b, r = x[i], y[i], self.sizes[i]
            r *= smooth(0, .16, seconds-15.22-1.73*i/len(x))
            if r < .6:
                continue
            # Occlude individual pixels so a bauble never pops in all at once
            # when its center crosses a twig or reaches the silhouette.
            view, u, v = patch(canvas, a, b, r+2, r+8)
            behind, _, _ = patch(depth, a, b, r+2, r+8)
            cap = (abs(u)<2.5) & (v<-r+.5) & (z[i] > behind)
            view[cap] = GOLD
            u, v = u/r, v/r
            radius = u*u+v*v
            front = np.sqrt(np.maximum(0, 1-radius))
            # Dark equator, reflected snow underneath and one polished highlight.
            shine = .16+.89*front**2 + .42*(.5-u)*(.55-v) + .5*radius**6
            rgb = tint(shine, (229, 11, 21) if i % 7 else (268, 139, 14))
            rgb += tint(np.exp(-((u+.35)**2+(v+.45)**2)*16), (395, 287, 198))
            rgb += tint(np.exp(-((v-.61)/.14)**2)*front, (117, 49, 42))
            visible = (radius < 1) & (z[i]+r*front > behind)
            alpha = smooth(-27, 6, z[i])
            view[visible] += (rgb[visible]-view[visible])*alpha
            behind[visible] = (z[i]+r*front)[visible]
        x, y, z = rotate(self.lights, phase)
        strength = .18+.57*(.5+.5*np.sin(self.delay+phase*6))**3
        # A wave leaves the star on each downbeat and runs down the tree.
        beat = (phase*8/TAU) % 1
        wave = np.exp(-((y - (110+560*beat))/56)**2)
        strength += .88*wave
        # Sample a small cone around each lamp to soften intermittent occlusion.
        iy, ix = np.rint(y).astype(int), np.rint(x).astype(int)
        visibility = np.mean([smooth(-13, 8, z-depth[iy+j, ix+k])
                              for j in (-3, 0, 3) for k in (-3, 0, 3)], axis=0)
        strength *= visibility*smooth(-32, 0, z)
        strength *= smooth(0, .23, seconds-15.33-1.73*(self.lights[:, 1]-233)/292)
        for i in np.flatnonzero(strength > .02):
            hue = LIGHTS[self.hue[i]]
            halo(canvas, x[i], y[i], 8, 8, hue, strength[i]*.65)
            flare(canvas, x[i], y[i], 11+8*strength[i], hue, strength[i]*.87)

    def star_shower(self, canvas, seconds):
        """On the two strongest chords, little embers arc down toward the snow."""
        if not 0 <= seconds < 3:
            return
        delay, reach, rise, size, tint_id = self.sparks
        age = seconds-.44*delay
        direction = np.where(tint_id < .5, -1, 1)
        velocity = -87 + 142*rise
        color = tint(size**2, (522, 273, 42))
        cool = (reach < .25)
        color[cool] = tint(size[cool]**2, (181, 400, 549))
        # A short succession of dimmer samples traces each ballistic path.
        for k in range(6):
            t = age-k*.012
            x = 370+direction*(173+156*reach)*(1-np.exp(-1.35*t))
            y = STAR_Y + velocity*t + 110*t**2
            gain = smooth(.03, .45, t)*smooth(555, 340, y)
            dust(canvas, x, y, color*gain[:, None]*.68**k, 1.63)
            if k == 0:
                for i in np.flatnonzero((size > .97) & (gain > .16)):
                    flare(canvas, x[i], y[i], 20, CREAM, .82*gain[i], .2)

    def treetop(self, canvas, seconds, phase):
        if seconds < 17.26:
            return
        polygon(canvas, [(370, 225), (370, 225-38*fraction(seconds, 17.26, 17.5))], GOLD, 5)
        progress = fraction(seconds, 17.32, 18)
        if .01 < progress and seconds < 18.28:
            path = self.outline[:int(progress*len(self.outline))]
            polygon(canvas, path, (430, 256, 68), 4)
            stroke(canvas, self.outline, seconds, 17.32, 18, CREAM, 28)
        if seconds > 17.87:
            pulse = (.5+.5*math.cos(8*phase))**7
            if seconds < 18.1:
                lit = canvas.copy()
                star(lit, phase, pulse)
                canvas += (lit-canvas)*smooth(17.87, 18.1, seconds)
            else:
                star(canvas, phase, pulse)
            for hit in (18, 22):
                burst(canvas, 370, STAR_Y, seconds-hit, CREAM, 137)
                self.star_shower(canvas, seconds-hit)

    def draw(self, phase, seconds):
        canvas = self.background.copy()
        if seconds < 13.28:
            canvas *= smooth(0, .24, seconds-self.snow_time)[..., None]
            for path in (self.snow_line[370:], self.snow_line[370::-1]):
                stroke(canvas, path, seconds, 12.06, 12.8, ICE, 27)
        if seconds >= 12.49:
            height = 58*fraction(seconds, 12.49, 12.84)
            polygon(canvas, [(351, 582-height), (387, 582-height), (392, 582), (345, 582)], (101, 55, 25))
            stroke(canvas, [(370, 582), (370, 514)], seconds, 12.49, 12.84, GOLD)
            depth = self.foliage(canvas, phase, seconds)
            self.garland(canvas, phase, depth, seconds)
            self.ornaments(canvas, phase, depth, seconds)
            self.treetop(canvas, seconds, phase)
        self.sprout(canvas, seconds)
        if seconds > 16.41:
            gifts = self.gifts if seconds >= 17.84 else presents(seconds)
            cover = gifts[:, :, 2] > 1
            greeting = (.5+.5*math.cos(8*phase+1.38))**9
            canvas[cover] = gifts[cover]*(.91+greeting*.23)
        sx, sy, size, seed = self.snowflakes
        u = (sy + phase/TAU) % 1
        x = sx*720+10+np.sin(seed*TAU+phase*2)*17
        y = 84+u*551
        mist = smooth(12.12, 12.82, seconds)*size**3*np.sin(math.pi*u)*(.25+.75*smooth(125, 251, abs(x-370)))
        dust(canvas, x, y, tint(mist, (530, 629, 768)), 2.4)
        for i in range(16):
            flare(canvas, 80+sx[i]*580, 570+sy[i]*69, 13, WHITE, smooth(12.1, 12.8, seconds)*(.5+.5*np.sin(seed[i]*TAU+phase*5))**3)
        return canvas
