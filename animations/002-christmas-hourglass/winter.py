"""A little alpine village. Draw it right side up and turn it over at assembly."""
import math

import numpy as np

from ascii_light import (
    TAU, ICE, CREAM, GOLD, WHITE, grid, field, smooth, tint, polygon, oval,
    patch, dust, halo, flare,
)

from drawing import burst, stroke, fraction

SNOW = (177, 219, 255)
SNOW_LIGHT = (235, 250, 292)
SHADOW = (53, 92, 157)
WOOD = (84, 38, 35)
EBONY = (20, 12, 25)
LAMP = (445, 229, 54)


def pine(canvas, x, y, h, rng, light=1):
    """Successive fans of bent branches with moonlit upper edges."""
    width = h*rng.uniform(.17, .25)
    trunk = [(x, y-h), (x, y)]
    polygon(canvas, trunk, (38, 27, 36), max(2, round(.04*h)))
    for level in range(9, 0, -1):
        reach = level/10
        radius = (.12+.9*reach)*width
        peak = y-h+h*(reach-.1)*.83
        for side in (1, -1):
            half = radius*side
            along = np.linspace(0, 1, 12)
            ends = peak + (.11+.12*reach)*h*along**.7
            ends += rng.uniform(-.03, .015, len(along))*h
            path = np.column_stack((x+along*half, ends))
            body = np.vstack((path, (x-side*2, ends[-1]+h*.022)))
            polygon(canvas, body, tint(light, (7, 49, 56) if side < 0 else (5, 25, 41)))
            if level % 3 != 0:
                cap = path.copy()
                cap[:, 1] += h*rng.uniform(.011, .042, len(cap))
                polygon(canvas, np.vstack((path, cap[::-1])), tint(light, (138, 197, 229) if side < 0 else (63, 110, 160)))
    oval(canvas, x, y-h, h*.014, h*.033, tint(light, SNOW))


def window(canvas, x, y, w, h, arch=False):
    """Window recess, warm glass, mullions and snow on the sill."""
    def box(a, b, c, d, color):
        polygon(canvas, [(x+a, y+b), (x+c, y+b), (x+c, y+d), (x+a, y+d)], color)

    box(-w*.72, -h*.6, w*.72, h*.6, EBONY)
    if arch:
        oval(canvas, x, y-h*.47, w*.5, w*.48, LAMP)
    box(-w/2, -h/2, w/2, h/2, LAMP)
    box(-w*.4, -h*.39, w*.4, h*.15, (490, 318, 103))
    if w > 8:
        polygon(canvas, [(x, y-h/2), (x, y+h/2)], (75, 25, 12), 2)
        polygon(canvas, [(x-w/2, y-h*.1), (x+w/2, y-h*.1)], (91, 40, 11), 2)
    box(-w*.75, h*.56, w*.75, h*.56+2, SNOW)
    halo(canvas, x, y, w*1.4, h*.95, (245, 98, 11), .49)


def snow_eaves(canvas, a, b, width, rng):
    path = np.linspace(a, b, max(4, int(math.dist(a, b)/5)))
    polygon(canvas, path+[0, width*.56], (37, 24, 40), max(2, round(width*1.5)))
    polygon(canvas, path, (99, 138, 190), round(width))
    polygon(canvas, path-[0, width*.23], SNOW_LIGHT, max(2, round(width*.60)))
    for x, y in path:
        r = width*rng.uniform(.22, .54)
        oval(canvas, x, y, r, r, SNOW)
        if rng.random() < .2:
            polygon(canvas, [(x-1.8, y), (x, y+r*2.8), (x+2, y)], SNOW)


def cottage(canvas, x, y, w, side, rng, chimneys, roof):
    def point(a, b):
        return x+side*a*w, y+b*w

    def draw(points, c, stroke=0):
        polygon(canvas, [point(*p) for p in points], c, stroke)

    oval(canvas, x+side*.14*w, y, .86*w, .097*w, (50, 84, 137), .83)
    draw([(.48, -.81), (.98, -.88), (.98, -.1), (.48, 0)], (55, 30, 41))
    draw([(-.5, 0), (-.5, -.74), (0, -1.33), (.5, -.74), (.5, 0)], WOOD)
    for t in np.arange(-.69, -.02, .085):
        draw([(-.48, t), (.48, t)], (121, 65, 43), 1)
    for t in (-.47, .47, 0):
        draw([(t, -.74), (t, 0)], (38, 16, 23), max(2, round(w*.045)))
    draw([(-.49, -.73), (.51, -.73)], EBONY, 4)
    draw([(.13, 0), (.13, -.46), (-.13, -.46), (-.13, 0)], EBONY)
    draw([(-.085, 0), (-.085, -.4), (.085, -.4), (.085, 0)], (135, 39, 27))
    for a in (-.29, .29):
        window(canvas, *point(a, -.37), w*.175, w*.245)
    window(canvas, *point(0, -.91), w*.14, w*.145, True)
    for a in (.65, .88):
        window(canvas, *point(a, -.42-a*.06), w*.102, w*.245)
    # Thick blanket over the visible roof plane, with a brick chimney.
    draw([(0, -1.34), (.45, -1.43), (1.07, -.81), (.55, -.71)], roof)
    draw([(.0, -1.36), (.44, -1.45), (1.04, -.86), (.52, -.76)], (126, 169, 221))
    draw([(.0, -1.36), (.44, -1.45), (.68, -1.21), (.23, -1.11)], (192, 227, 255))
    draw([(.53, -1.16), (.53, -1.58), (.68, -1.58), (.68, -1.17)], (98, 40, 33))
    draw([(.63, -1.18), (.63, -1.58), (.69, -1.58), (.69, -1.19)], EBONY)
    draw([(.49, -1.59), (.73, -1.59)], WHITE, round(w*.063))
    chimneys.append(point(.61, -1.59))
    snow_eaves(canvas, point(.56, -.74), point(1.08, -.84), w*.087, rng)
    for direction in (-1, 1):
        snow_eaves(canvas, point(0, -1.36), point(direction*.59, -.72), w*.116, rng)
    for a in (-.36, .37):
        oval(canvas, *point(a, -.01), w*.26, w*.044, SNOW)
    oval(canvas, *point(0, -.47), w*.037, w*.036, (516, 301, 79))
    halo(canvas, *point(0, -.31), w*.19, w*.48, GOLD, .32)
    halo(canvas, *point(0, .03), w*.17, w*.08, GOLD, .58)


def chapel(canvas, rng):
    # Long nave behind the bell tower.
    x, y = 419, 525
    polygon(canvas, [(440, 408), (547, 398), (547, 521), (440, 533)], (92, 75, 98))
    polygon(canvas, [(435, 345), (495, 338), (561, 411), (438, 421)], (105, 138, 184))
    polygon(canvas, [(440, 344), (491, 337), (549, 394), (441, 408)], (204, 232, 263))
    snow_eaves(canvas, (440, 417), (558, 407), 9, rng)
    for i in range(3):
        window(canvas, 466+32*i, 453-i*3, 13, 41, True)
    # The lighter side faces the moon.
    polygon(canvas, [(x-33, 346), (x+20, 346), (x+20, y), (x-33, y)], (146, 135, 146))
    polygon(canvas, [(x+20, 346), (x+39, 351), (x+39, y), (x+20, y)], (70, 58, 81))
    for t in (-32, 19, 39):
        polygon(canvas, [(x+t, 352), (x+t, y)], (55, 42, 51), 3)
    for i in (-21, -5, 10):
        window(canvas, x+i, 373, 7, 23, True)
    for y0 in (350, 395):
        snow_eaves(canvas, (x-37, y0), (x+41, y0+1), 6, rng)
    oval(canvas, x-6, 423, 21, 21, (54, 24, 10))
    oval(canvas, x-6, 423, 16, 16, (388, 216, 56))
    # The hands are painted each frame, after the rest of the village.
    window(canvas, x-5, 487, 22, 44, True)
    polygon(canvas, [(x-43, 347), (x, 252), (x+46, 348)], (42, 44, 82))
    polygon(canvas, [(x-43, 347), (x, 252), (x+6, 347)], (92, 120, 169))
    polygon(canvas, [(x-42, 347), (x, 249), (x-23, 333)], SNOW_LIGHT)
    polygon(canvas, [(x, 250), (x+42, 346)], SNOW, 3)
    polygon(canvas, [(x, 227), (x, 261)], CREAM, 4)
    polygon(canvas, [(x-10, 237), (x+10, 237)], CREAM, 4)
    halo(canvas, x-3, 378, 27, 28, (255, 110, 13), .21)


class Building:
    """Keep the wood, snow and lit windows on a separate drawing layer."""

    def __init__(self, rng, start, x=None, y=None, w=None, side=None, roof=None):
        self.rgb = field(740, 660)
        self.start = start
        self.chimney = None
        if x is None:
            chapel(self.rgb, rng)
            self.paths = [
                ([(547, 521), (547, 409), (558, 407), (495, 338), (437, 344)], 0, .53),
                ([(386, 525), (386, 348), (376, 347), (419, 250), (465, 348),
                  (458, 348), (458, 525)], .15, 1.04),
                ([(419, 254), (419, 227), (419, 237), (409, 237), (429, 237)], .94, 1.21),
            ]
            floor, height, duration = 525, 298, 1.07
        else:
            chimneys = []
            cottage(self.rgb, x, y, w, side, rng, chimneys, roof)
            self.chimney = chimneys[0]
            contour = [(-.5, 0), (-.5, -.72), (-.59, -.72), (0, -1.36),
                       (.59, -.72), (.51, -.72), (.51, 0), (-.5, 0)]
            roofline = [(0, -1.36), (.44, -1.45), (.53, -1.34), (.53, -1.58),
                        (.68, -1.58), (.68, -1.16), (1.07, -.84), (.56, -.74)]
            self.paths = [(np.array(path)*[side*w, w]+[x, y], a, b)
                          for path, a, b in ((contour, 0, .61), (roofline, .28, .65))]
            floor, height, duration = y, 1.59*w, .53

        self.mask = self.rgb[:, :, 2] > .8
        # The nib leads, followed by pigment. The lamps turn on last.
        px, py = grid(740, 660)
        self.birth = start+.07+duration*((floor-py)/height+.024*np.sin(px*.31))

    def prepare(self):
        self.y, self.x = np.nonzero(self.mask)
        self.ink = self.rgb[self.y, self.x]
        self.birth = self.birth[self.y, self.x]
        self.warm = smooth(34, 105, self.ink[:, 0]-self.ink[:, 2])
        del self.rgb, self.mask

    def paint(self, canvas, seconds, phase):
        if seconds < self.start:
            return
        age = seconds-self.birth
        glow = smooth(.04, .32, age)
        flicker = .14*np.sin(phase*5+self.x*.056)+.08*np.sin(phase*9+self.y*.04)
        power = 1+self.warm*(glow*(.95+flicker)-.95)
        view = canvas[self.y, self.x]
        new = self.ink*power[:, None]
        canvas[self.y, self.x] = view+(new-view)*smooth(0, .1, age)[:, None]
        for points, start, end in self.paths:
            stroke(canvas, points, seconds-self.start, start, end, CREAM, 26, .24)


def streets(rng):
    canvas = field(740, 660)
    x, y = grid(740, 660)
    houses = []
    previous = canvas.copy()

    def occlude():
        # Later snow banks and nearer pines cover earlier architecture.
        changed = np.any(canvas != previous, axis=2)
        for house in houses:
            house.mask[changed] = False
        previous[:] = canvas

    ridge = 450+32*np.sin(x*.019)+28*np.sin(x*.007)
    cloud = y >= ridge
    for a in range(2):
        for i in range(9, 730, 13):
            h = rng.integers(40, 110)
            pine(canvas, i, ridge[0, i]+a*35, h, rng, .31+a*.21)
    canvas[cloud] = (76, 117, 165)
    for step in range(3):
        bank = 490+step*53+22*np.cos(x*.013+step*2)
        slope = y-bank
        cover = slope >= 0
        canvas[cover] = tint(.55+.41*np.exp(-slope[cover]/13), SNOW)
        if step == 0:
            for px, py, h in [(69, 499, 127), (178, 496, 153), (357, 502, 119),
                              (564, 490, 145), (630, 510, 182), (695, 519, 144)]:
                pine(canvas, px, py, h, rng, .79)
            occlude()
            houses.append(Building(rng, 7.11))
            houses.append(Building(rng, 5.21, 275, 502, 73, -1, (123, 38, 36)))
        elif step == 1:
            for px, py, h in [(343, 559, 159), (587, 552, 124), (79, 555, 178)]:
                pine(canvas, px, py, h, rng)
            occlude()
            houses.append(Building(rng, 5.66, 159, 562, 84, 1, (30, 78, 87)))
            houses.append(Building(rng, 6.78, 638, 546, 65, -1, (127, 39, 28)))
    # A gap between foreground roofs reveals the lamp-lit lane.
    polygon(canvas, [(395, 530), (390, 567), (425, 618), (480, 632),
                     (385, 632), (352, 584), (382, 529)], (137, 140, 161))
    occlude()
    houses.append(Building(rng, 6.03, 285, 602, 88, -1, (132, 35, 22)))
    houses.append(Building(rng, 6.41, 501, 599, 86, 1, (83, 45, 49)))
    for px, py, h in ((189, 607, 151), (122, 575, 102), (457, 592, 110),
                      (616, 596, 163), (365, 586, 83), (691, 601, 204)):
        pine(canvas, px, py, h, rng, 1.05)
    for px, py in [(342, 599), (421, 598), (388, 548), (155, 585)]:
        polygon(canvas, [(px, py), (px, py-37)], (34, 27, 42), 4)
        oval(canvas, px, py-37, 5, 8, LAMP)
        polygon(canvas, [(px-9, py-42), (px, py-50), (px+9, py-42)], EBONY)
        halo(canvas, px, py-37, 22, 24, GOLD, .52)
        halo(canvas, px, py, 23, 6, GOLD, .48)
    for px in range(20, 740, 19):
        y0 = 621+9*math.cos(px*.04)
        oval(canvas, px, y0, 31, rng.integers(5, 14), SNOW, .64)
    occlude()
    for house in houses:
        house.prepare()
    return canvas, houses


def hills(x, y, rng):
    rgb = field(740, 660)
    for base, shade in ((370, (40, 81, 144)), (421, (22, 58, 94))):
        peak = np.interp(x, np.arange(0, 801, 80), rng.uniform(-71, 34, 11))
        ridge = base+peak+7*np.sin(.19*x)+4*np.sin(.43*x)
        snow = y-ridge
        visible = snow > 0
        rgb[visible] = shade
        rgb[visible] += tint(np.exp(-snow[visible]/18)*.49, (71, 98, 136))
    return rgb


def moon(canvas, x, y, seconds):
    if seconds < 4.63:
        return
    progress = fraction(seconds, 4.63, 5.52)
    view, u, v = patch(canvas, x, y, 126, 126)
    r = 49
    disk = np.hypot(u, v)
    bite = np.hypot(u-21, v+14)
    cover = smooth(r+1, r-1, disk)*smooth(r-1, r+1, bite)
    if progress < 1:
        axis = math.atan2(-14, 21)
        half = math.acos(math.hypot(21, 14)/(2*r))
        outer = np.linspace(axis+half, axis+TAU-half, 170)
        inner = np.linspace(axis+math.pi+half, axis+math.pi-half, 130)
        curve = np.vstack((np.column_stack((np.cos(outer), np.sin(outer)))*r,
                           np.column_stack((np.cos(inner), np.sin(inner)))*r+[21, -14]))
        stroke(canvas, [x, y]+curve, progress, 0, 1, CREAM, 29)
        arc = (np.arctan2(v, u)-axis) % TAU
        cover *= smooth(-.045, 0, progress*.94-(arc-half)/(TAU-2*half)*.74)
    view += tint(progress*np.exp(-(disk/60)**2), (72, 87, 114))
    view += tint(progress*np.exp(-abs(disk-r)/12)*smooth(r-18, r+3, bite), (182, 131, 60))
    view += tint(cover, (406, 346, 181))
    flare(canvas, x-32, y+35, 30, CREAM, .74*progress)


def wish(canvas, seconds):
    """Once per phrase a falling star crosses from the moon to the steeple."""
    t = ((seconds-8.29) % 8)/1.09
    if not 0 <= t <= 1.32:
        return
    age = np.linspace(0, .32, 145, dtype=np.float32)
    u = t-age
    x = 185 + 234*u
    y = 295-61*u+27*np.sin(math.pi*u)
    power = smooth(0, .12, u)*smooth(1.01, .94, u)*(1-age/.32)**2
    dust(canvas, x, y, tint(power, (483, 277, 63)), 1.64)
    flare(canvas, x[0], y[0], 38, CREAM, power[0], .22)


class Village:
    def __init__(self):
        rng = np.random.default_rng(1225)
        self.x, self.y = grid(740, 660)
        self.land, self.houses = streets(rng)
        self.hills = hills(self.x, self.y, rng)
        self.sky = (self.hills[:, :, 2] == 0)
        self.solid = self.land[:, :, 2] > 1
        self.ridge = np.column_stack((self.x[0], np.argmax(self.solid, axis=0)))
        self.terrain = 4.02+.88*abs(self.x-370)/370+.26*(612-self.y)/273
        self.terrain += .026*np.cos(self.x*.13+self.y*.06)
        self.stars = rng.random((4, 380), dtype=np.float32)
        self.flakes = rng.random((4, 270), dtype=np.float32)
        self.smoke = rng.random((4, 140), dtype=np.float32)
        self.horizon = tint(np.exp(-((self.y-389)/124)**2), (32, 70, 139))

    def draw(self, phase, seconds):
        x, y = self.x, self.y
        canvas = self.hills.copy()
        # Rippling curtains of light behind the mountain silhouettes.
        a = y - 299 - 54*np.sin(x*.009+phase) - 19*np.sin(x*.025+phase*2)
        aurora = .45+.33*np.sin(.15*x+.034*y+phase*2)+.15*np.sin(.35*x+.04*y)
        strength = np.exp(-abs(a)/65)*smooth(80, -5, a)*aurora
        sky = self.horizon+tint(strength, (6, 105, 112))+(2, 6, 19)
        canvas[self.sky] = sky[self.sky]
        sx, sy, lum, seed = self.stars
        shine = (.68+.32*np.cos(seed*TAU+3*phase))*lum**2
        dust(canvas, sx*736, sy*378+76, tint(shine, (760, 882, 981)), 1.6)
        for i in range(20):
            flare(canvas, sx[i]*736, sy[i]*340+81, 17, ICE, shine[i]*1.6, .18)
        moon(canvas, 212, 286, seconds)
        wish(canvas, seconds)
        t, drift, r, _ = self.smoke
        for i, house in enumerate(self.houses):
            if not house.chimney or seconds < house.start+.61:
                continue
            px, py = house.chimney
            u = (t+phase/TAU*(2+i % 2)) % 1
            dx = px + 28*u + 11*u*np.sin(11*u+phase*2) + (drift-.5)*(4+19*u)
            dy = py-100*u
            dust(canvas, dx, dy, tint((1-u)*r*.62*smooth(.61, 1.12, seconds-house.start), (104, 142, 173)), 3.6)
        if seconds < 5.65:
            canvas *= smooth(0, .57, seconds-self.terrain+.15)[..., None]
            strength = smooth(0, .2, seconds-self.terrain)*self.solid
            canvas += (self.land-canvas)*strength[..., None]
            for line in (self.ridge[370::5], self.ridge[370::-5]):
                stroke(canvas, line, seconds, 4.26, 5.19, ICE, 26)
            for side in (-1, 1):
                x0 = np.linspace(370, 370+300*side, 144)
                path = np.column_stack((x0, 618+9*np.cos(x0*.04)))
                stroke(canvas, path, seconds, 4.01, 4.82, ICE)
        else:
            canvas[self.solid] = self.land[self.solid]
        for house in self.houses:
            house.paint(canvas, seconds, phase)
        if seconds >= 8.21:
            chime = (.5+.5*math.cos((seconds-9.38)*TAU/4))**44
            flare(canvas, 419, 234, 24+42*chime, CREAM, .56+.65*chime)
            burst(canvas, 419, 234, seconds-9.35, CREAM, 116)
        if seconds > 7.7:
            # The minute hand lands on midnight as the shooting star arrives.
            angle = (seconds-9.38)*TAU/12
            tip = (413+14*math.sin(angle), 423-14*math.cos(angle))
            polygon(canvas, [(413, 412), (413, 423), tip], EBONY, 4)
            oval(canvas, 413, 423, 3, 3, EBONY)
            flare(canvas, 413, 404, 30, CREAM, (.5+.5*math.cos(angle))**42)
        sx, sy, size, seed = self.flakes
        u = (sy + phase/TAU) % 1
        dust(canvas, sx*716+12+np.sin(seed*TAU+phase*2)*12, 128+u*488,
             tint(size**2 * np.sin(math.pi*u)**.5*smooth(4.2, 5.2, seconds), (480, 599, 702)), 2.4)
        return canvas
