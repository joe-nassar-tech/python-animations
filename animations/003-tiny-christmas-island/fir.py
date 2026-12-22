"""A conifer grown in whorls. Branches, drifts, wires and ornaments are 3D."""
from functools import cache
from math import cos, pi, sin, tau
from random import Random

import numpy as np

from geometry import (
    GLASS,
    GOLD,
    HONEY,
    LAMP,
    PINE,
    SNOW,
    WOOD,
    ease,
    hoop,
    lathe,
    move,
    point,
    pop,
    roll,
    scale,
    surface,
    tilt,
    tube,
    turn,
)

ROOT = (.93, .06, -.38)
TOP = (.93, 6.41, -.38)
GROW = 6.
LIGHTS_ON = 16.
# Bottom height, horizontal radius, number of principal branches.
LAYERS = ((.91, 2.33, 14), (1.66, 2.10, 14), (2.39, 1.83, 13),
          (3.10, 1.55, 12), (3.77, 1.28, 11), (4.38, 1.02, 10),
          (4.93, .78, 9), (5.40, .53, 8))
PINES = ("006149", "047759", "005746", "148260", "007052")
LIGHTS = ("ffb129", "ffe686", "ffbd3c", "ff9623")


@cache
def frond(snow=False):
    """An arched bough with an upswept point, and snow on its outer half."""
    rings = []
    for u in np.linspace(.001, .999, 22):
        f = .53+.439*u if snow else u
        w = .99*(sin(pi*u)**.51)*(1.27-.63*u)
        z = f+.021 if snow else f
        y = (1.-f)**1.63 + .104*f**8
        if snow:
            y += .139+.017*sin(u*9)
            w *= .758
        ring = []
        for a in np.arange(18)*tau/18:
            depth = (.112 if snow else .185)
            h = w*depth*sin(a)
            ring.append((w*cos(a), y+h, z))
        rings.append(ring)
    return surface(np.asarray(rings))


@cache
def tier(n):
    """The dark inner canopy fills the space between the outer tips."""
    points = []
    for t in np.linspace(0., 1., 19):
        ring = []
        for a in np.arange(n*8)*tau/(n*8):
            r = (.014+.83*(1-t)**1.27)*(1+.064*cos(n*a))
            y = .05+.096*(1-cos(n*a))*(1-t)**4+t*1.30
            ring.append((r*sin(a), y, r*cos(a)))
        points.append(ring)
    return surface(np.array(points))


def branches(scene, root, level, t):
    height, radius, count = LAYERS[level]
    start = 6.43 + level*.328
    unfurl = pop(start, .73, t)
    if unfurl <= .001:
        return
    snow = ease(start+.33, start+.90, t)
    length = min(1.03, radius*.74+.195)

    pivot = root @ move(0, height, 0) @ turn(level*1.347)
    scene.add(tier(count), pivot @ scale(radius*unfurl, length*unfurl, radius*unfurl),
              "004436", PINE)
    for i in range(count):
        rng = Random(71*i+87+level)
        a = tau*(i+rng.uniform(-.081, .081))/count
        # A short stagger keeps the unfold from looking like a growing cone.
        f = pop(start+rng.uniform(.0, .082), .68, t)
        if f < .001:
            continue
        width = (pi*radius/count)*.96
        depth = radius*rng.uniform(.94, 1.085)
        y0 = rng.uniform(-.109, .112)
        lift = .21*(1.-f)*radius
        m = (pivot @ turn(a) @ move(0, lift+y0, 0) @ scale(f)
             @ tilt(-.64*(1-f)))
        scene.add(frond(), m @ scale(width, length, depth), rng.choice(PINES), PINE)
        for sign in (-1, 1):
            sub = (m @ move(.22*width*sign, .02, .39*depth)
                   @ turn(sign*.74*pi/count) @ scale(width*.53, length*.57, depth*.56))
            scene.add(frond(), sub, rng.choice(PINES), PINE)
            for j in range(3):
                start_z = (.15+.19*j)*depth
                twig = (m @ move(.28*width*sign, length*(.56-.189*j), start_z)
                        @ turn(sign*(1.28-.23*j)*pi/count)
                        @ tilt(.26-.108*j) @ scale(width*.37, .47*length, depth*(.58-.12*j)))
                scene.add(frond(), twig, rng.choice(PINES), PINE)
        if snow > .001 and (i+level) % 5:
            top = m @ move(0., -.048*(1.-snow), 0.)
            scene.add(frond(True), top @ scale(width*snow, length, depth), "d7f2ff", SNOW)
            for sign in (-1, 1):
                size = snow*width*rng.uniform(.105, .206)
                scene.oval(m, (.36*width*sign, length*.21, depth*.82),
                           (size*1.23, size*.8, size*1.23), "def4ff", SNOW, n=12)


def ornament_time(level):
    return 7.25 + level*.3125


def ornament(scene, m, red, striped):
    color, material = ("ec0020", GLASS) if red else ("ffac26", GOLD)
    scene.oval(m, (0, 0, 0), 1., color, material, n=24)
    scene.add(hoop(.178, .044, 12, 6), m @ move(0, 1.23, 0) @ tilt(pi/2), HONEY, GOLD)
    scene.add(lathe(((.88, .25), (1.11, .21), (1.13, .02)), 12), m, HONEY, GOLD)
    if striped:
        for h in (-.19, .19):
            scene.add(hoop(.987, .033, 26, 6), m @ move(0, h, 0), "ffdf7b", GOLD)


@cache
def necklace(radius, n):
    a = np.linspace(.0, tau, 161)
    x = radius*np.sin(a)
    y = .033+.123*np.cos(a*n)
    z = radius*np.cos(a)
    return tube(np.column_stack((x, y, z)), .012, sides=6, axis=(0, 1, 0))


def decorate(scene, root, level, t, lit):
    y, r, n = LAYERS[level]
    start = ornament_time(level)
    size = pop(start, .29, t)
    if size < .001:
        return
    wire = .974*r
    shift = level*1.347
    m = root @ move(0, y+.111, 0) @ turn(shift)
    rng = Random(675+level)
    loop = m @ scale(size, 1., size)
    scene.add(necklace(wire, n//2), loop, HONEY, GOLD, .52*lit)
    for i in range(n*4 if level % 2 == 0 else 0):
        a = i*tau/(n*4)
        pos = wire*sin(a), .033+.123*cos(a*(n//2)), wire*cos(a)
        scene.oval(loop, pos, .023*size, HONEY, GOLD, .13+.94*lit, n=8)
    for i in range(n):
        a = tau*i/n
        if (level+i) % 2:
            f = pop(start+rng.uniform(0, .073), .27, t)
            if f <= .001:
                continue
            radius = .074+.042*r+rng.uniform(-.018, .012)
            drop = .15*sin(t*6.+i+level)*(.12+.88*ease(start+.96, start, t))
            tie = .033+.123*cos(a*(n//2))
            branch = loop @ turn(a) @ move(0, tie, wire) @ roll(drop)
            place = branch @ move(0, -.086-radius, 0)
            scene.line(branch, (0, .01, 0), (0, -.121, 0), .009*f, HONEY, GOLD)
            ornament(scene, place @ scale(f*radius), (i//2+level)%2, (i+level)%3 == 0)
            gleam = (.5+.5*sin(t*3.5+7*i+level))**18
            scene.spark(point(place, -.07, .08, radius), radius*1.64, "fffca1", gleam*3., 1.)
    for i in range(n*2):
        a = tau*(i+.22)/(n*2)
        bulb = loop @ turn(a)
        pos = 0, .033+.123*cos(a*(n//2)), wire
        glow = lit*(.64+.36*cos(6*t+i*6.7+level*3.))
        color = LIGHTS[(i+level)%4]
        scene.oval(bulb, pos, .037*size, color, LAMP, .01+7.2*glow, n=12)
        if glow:
            p = point(bulb, *pos)
            scene.spark(p, .42, color, .77*glow)
            scene.spark(p, .17, "fffaae", 2.3*glow, .7)


def grow(scene, t, lit):
    sprout = ease(GROW, 6.44, t)
    height = 1.28*sprout + 4.58*ease(6.38, 8.74, t)
    if height < .001:
        return
    root = move(*ROOT)
    trunk = lathe(((0., .31), (.041, .244), (.24, .184), (.84, .065), (1., .015)), 24)
    scene.add(trunk, root @ scale(1., height, 1.), "77311b", WOOD)
    for level in range(len(LAYERS)):
        branches(scene, root, level, t)
        decorate(scene, root, level, t, lit)

    if t < 9.98:
        for i in range(145):
            phase = t-6.-i/196.
            f = ease(0., 3.49, phase)
            a = 8.*phase+sin(i*4)*.07
            r = (.35+2.71*(1.-f))*ease(.0, .74, phase)
            p = point(root, r*sin(a), .13+f*5.94+sin(i*13)*.09, r*cos(a))
            scene.spark(p, .157 if i % 16 else .45, "fff1a1",
                        1.58*(1-i/145.)**2*ease(3.54, 3.31, phase), i%16 == 0)
