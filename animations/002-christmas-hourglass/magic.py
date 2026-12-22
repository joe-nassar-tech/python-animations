"""Sixfold ice crystals and a spiral of light pulled through the hourglass."""
import math

import numpy as np

from ascii_light import (
    WIDTH, HEIGHT, CX, CY, TAU, ICE, BLUE, WHITE, CREAM, GOLD, field, tint,
    smooth, dust, flare, halo,
)


def crystal(order):
    """Branch one arm of the crystal, then apply all six rotations."""
    rays = []

    def branch(x, y, length, a):
        s = np.linspace(0, length, int(length*52)+2)
        rays.append(np.column_stack((x+s*np.cos(a), y+s*np.sin(a))))

    branch(0, 0, 1, 0)
    for sign in (-1, 1):
        angle = sign*math.pi/3
        for start, length in ((.34, .28), (.64, .34), (.81, .17)):
            branch(start, 0, length, angle)
            if order and start == .64:
                branch(start+.085, .147*sign, .119, 2*angle)
                branch(start+.085, .147*sign, .132, 0)
        branch(.21, 0, .21, angle*2)
        if order:
            branch(.54, 0, .181, angle)
            branch(.54, 0, .212, angle*2)
    arm = np.concatenate(rays)
    rotations = np.arange(6)*TAU/6
    c, s = np.cos(rotations), np.sin(rotations)
    turns = np.stack((c, s, -s, c), -1).reshape(6, 2, 2)
    return (arm @ turns).reshape(-1, 2).astype(np.float32)


class Night:
    def __init__(self):
        rng = np.random.default_rng(2512)
        self.base = field(WIDTH, HEIGHT)
        x, y = rng.uniform(0, self.base.shape[1], 2550), rng.uniform(0, len(self.base), 2550)
        colors = np.array((BLUE, WHITE, CREAM, ICE, BLUE))[rng.integers(5, size=len(x))]
        dust(self.base, x, y, colors*rng.random((len(x), 1))**3*1.61, 1.32)
        self.points = rng.random((5, 930), dtype=np.float32)
        self.bright = rng.random((4, 93), dtype=np.float32)
        self.crystals = [crystal(0), crystal(1)]
        # Leave negative space around the throat of the glass.
        self.motifs = [
            (67, 82, 33), (938, 99, 24), (994, 504, 37), (80, 551, 27),
            (280, 821, 48), (806, 781, 21), (970, 798, 16),
            (778, 1090, 43), (299, 1100, 25), (197, 1081, 15),
            (55, 1290, 39), (1016, 1443, 29), (951, 1819, 40),
            (125, 1834, 30), (344, 1821, 15), (49, 1615, 21),
        ]

    def draw(self, phase, height, focus):
        canvas = self.base[:height].copy()
        sx, sy, speed, seed, weight = self.points
        # Two layers with independent velocities, each wrapping after one loop.
        u = (sy + phase/TAU * (1+(speed>.88))) % 1
        x = sx*canvas.shape[1]+16*np.sin(phase*2+sy*TAU+sx*11)
        y = u*len(canvas)
        blink = .33+.67*(.5+.5*np.cos(seed*TAU+phase*4))**3
        color = tint(weight**3*blink, (398, 627, 701))
        dust(canvas, x, y, color, 1.83)
        for i, (x, y, size, seed) in enumerate(self.bright.T):
            pulse = .07+.93*(.5+.5*math.sin(seed*TAU+phase*(2+i % 4)))**5
            hue = CREAM if i % 3 == 0 else ICE
            flare(canvas, x*canvas.shape[1], y*len(canvas), 9+26*size, hue, pulse, .2)
        for i, (x, y, size) in enumerate(self.motifs):
            a = phase/6*(1 if i % 2 else -1)+i*.74
            c, s = math.cos(a), math.sin(a)
            u, v = self.crystals[int(size >= 30)].T
            px = x+12*math.cos(phase+i) + size*(u*c-v*s)
            py = y*height/HEIGHT+19*math.sin(phase+i) + size*(u*s+v*c)
            strength = (.72+.27*math.cos(phase*2+i))*size/52
            if 170 < x < 910:
                strength *= 1-focus
            else:
                strength *= 1-.69*focus
            dust(canvas, px, py, tint(strength, (59, 134, 188)), 1.47)
            halo(canvas, x, y*height/HEIGHT, size, size, BLUE, .08*strength)
        return canvas


def clock_face(canvas, seconds, angle, center):
    """A cloud of minute marks forms behind the glass during the turn."""
    power = smooth(9.56, 10.61, seconds)*smooth(12.4, 11.46, seconds)
    if not power:
        return
    y = center
    radii = np.arange(0, 60)[:, None]
    a = radii*TAU/60
    large = radii % 5 == 0
    radius = 479+np.linspace(0, 1, 42)*np.where(large, -34, -13)
    rgb = np.where(large, 1.1, .34)*power*np.ones_like(radius)
    dust(canvas, CX+radius*np.cos(a), y+radius*np.sin(a), tint(rgb.ravel(), GOLD), 1.7)
    for alpha in np.arange(12)*TAU/12:
        flare(canvas, CX+462*math.cos(alpha), y+462*math.sin(alpha), 32, CREAM, power, -alpha)
    # Two oppositely placed comets follow the axis of the moving instrument.
    for side, color in ((-1, ICE), (1, GOLD)):
        length = np.linspace(0, 1, 1350)
        t = angle + math.pi/2 + length*2.95
        for r in (492, 499):
            x = CX+side*r*np.cos(t)
            z = y-side*r*np.sin(t)
            dust(canvas, x, z, tint(power*(1-length)**1.32, color), 1.83)
        flare(canvas, x[0], z[0], 97, color, 1.53*power, .1)
        t += np.sin(length*83)*.06
        r = 495+62*length**.71*np.cos(length*1433)
        dust(canvas, CX+side*r*np.cos(t), y-side*r*np.sin(t),
             tint(power*(1-length)**2*1.28, color), 1.79)


class Vortex:
    """Three interleaved particle streams, a tilted accretion disk and a comet."""
    def __init__(self):
        rng = np.random.default_rng(161225)
        self.stream = rng.random((6, 4900), dtype=np.float32)
        self.disk = rng.random((6, 3700), dtype=np.float32)
        self.comet = rng.random((4, 540), dtype=np.float32)

    @staticmethod
    def plane(canvas, x, z, thickness=0):
        # The projected ellipse is tilted slightly relative to the spindles.
        return canvas.shape[1]/2 + x, canvas.shape[0]/2 + .236*z - .205*x + thickness

    def galaxy(self, canvas, phase, front):
        u, spread, seed, lane, pulse, mass = self.disk
        r = 28 + 238*u**1.49
        angle = phase*2 + 6.3*u + np.floor(lane*3)*TAU/3 + (spread-.5)**3*4
        x, z = r*np.cos(angle), r*np.sin(angle)
        x, y = self.plane(canvas, x, z, (seed-.5)**3*(90+150*u))
        # The rim divides front and rear particles without a discontinuity.
        visible = (z >= 0) if front else (z < 0)
        glimmer = .28+.72*(.5+.5*np.cos(pulse*TAU+phase*7))**2
        light = (.26+1.5*mass**3)*glimmer*smooth(1, .78, u)*smooth(.02, .39, u)
        light *= 1.07 if front else .86
        rgb = tint(light, (140, 300, 598))
        amber = lane < .34
        rgb[amber] = tint(light[amber], (620, 365, 90))
        dust(canvas, x[visible], y[visible], rgb[visible], 1.85)
        # Follow the same logarithmic arms with thin, continuous luminous threads.
        s = np.linspace(0, 1, 1200, dtype=np.float32)
        spread = 28+238*s**1.49
        for i, color in enumerate(((425, 216, 39), (80, 229, 481), (104, 166, 328))):
            a = phase*2 + 6.3*s + i*TAU/3
            arm_x, arm_y = self.plane(canvas, spread*np.cos(a), spread*np.sin(a))
            weight = smooth(.09, .66, s)*smooth(1, .74, s)*(.65+.25*np.cos(phase*4+23*s))
            weight *= (np.sin(a) >= 0) if front else (np.sin(a) < 0)
            dust(canvas, arm_x, arm_y, tint(weight, color), 1.55)
        for i in np.flatnonzero(visible & (mass > .985)):
            flare(canvas, x[i], y[i], 16, CREAM if amber[i] else ICE, light[i]*1.65, .21)
        # A bright traveler traces the outer orbit, its wake dispersing over time.
        time, sx, sy, strength = self.comet
        a = 3*phase - time*3.74
        r = 240+(sx-.5)*(1+time*28)
        u, v = self.plane(canvas, r*np.cos(a), r*np.sin(a), (sy-.5)*(3+time*15))
        weight = np.maximum(1-time, 0)**2*strength
        weight *= (np.sin(a) >= 0) if front else (np.sin(a) < 0)
        dust(canvas, u, v, tint(weight, (659, 323, 72)), 1.96)
        if (math.sin(3*phase) >= 0) == front:
            px, py = self.plane(canvas, 240*math.cos(3*phase), 240*math.sin(3*phase))
            flare(canvas, px, py, 44, CREAM, 1.2, .21)

    def flow(self, canvas, phase):
        u, seed, band, offset, mass, brightness = self.stream
        # Moving the same particles along the curve, with acceleration at the waist.
        t = (u+phase/TAU*(3+np.floor(seed*3))) % 1
        y = -249 + 378*t - 21*np.sin(t*TAU)
        lane = np.floor(band*3)
        a = lane*TAU/3 + 16*t - 2*phase + (offset-.5)**3*4.5
        radius = 12 + 114*smooth(-8, -212, y) + 29*np.sin(np.clip(y/130, 0, 1)*math.pi)
        radius *= .74+.45*mass
        radius *= smooth(135, 81, y)
        x, z = radius*np.cos(a), radius*np.sin(a)
        y += z*.19
        intensity = smooth(0, .27, t)*smooth(1, .89, t)
        blink = .33+.67*(.5+.5*np.cos(TAU*seed+phase*9))**3
        intensity *= (.23+brightness**4*1.59)*blink*smooth(.0, .30, abs(t-.64))*.91+.036
        rgb = tint(intensity, (169, 364, 614))
        amber = lane == 1
        rgb[amber] = tint(intensity[amber], (514, 282, 70))
        white = lane == 2
        rgb[white] = tint(intensity[white], (430, 471, 521))
        dust(canvas, CX+x, CY+y, rgb, 1.83)
        t0 = np.linspace(0, 1, 680, dtype=np.float32)
        y0 = -249 + 378*t0 - 21*np.sin(t0*TAU)
        radius = (12+114*smooth(-8, -212, y0)+29*np.sin(np.clip(y0/130, 0, 1)*math.pi))
        radius *= smooth(135, 81, y0)
        for i, color in enumerate((ICE, GOLD, BLUE)):
            a = i*TAU/3 + 16*t0 - 2*phase
            glow = smooth(0, .18, t0)*smooth(1, .9, t0)*(.51+.37*np.sin(t0*26-phase*6))
            dust(canvas, CX+radius*np.cos(a), CY+y0+radius*.19*np.sin(a), tint(glow, color), 1.64)
        for i in np.flatnonzero((brightness > .976) & (intensity > .31)):
            flare(canvas, CX+x[i], CY+y[i], 15, CREAM if amber[i] else ICE, .86*intensity[i])
        halo(canvas, CX, CY, 19, 59, BLUE, .34)
        # Energy accumulates at the neck, then strikes the tree on each downbeat.
        t = (phase*8/TAU) % 1
        height = -230 + t*350
        a = t*12+phase*2
        x = CX+math.cos(a)*(14+94*smooth(-9, -230, height))*smooth(119, 64, height)
        flare(canvas, x, CY+height, 43, WHITE, 1.23*math.sin(t*math.pi), .14)
