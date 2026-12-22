"""The falling cut crystal, light trails, ice shelf and snowdrifts."""
from functools import cache
from math import cos, exp, pi, sin, tau
from random import Random

import numpy as np

from geometry import (
    CRYSTAL,
    ICE,
    SNOW,
    WHITE,
    clamp,
    ease,
    facets,
    move,
    point,
    pop,
    roll,
    scale,
    surface,
    tilt,
    turn,
)

IMPACT = 3.
FROST = "a8ecff"
POWDER = "d9efff"


@cache
def prism():
    """A tiny six-sided ice prism with a bevel at each end."""
    a = np.arange(6)*tau/6
    profile = [(-1, .05), (-.85, 1), (.85, 1), (1, .05)]
    return surface(np.array([[(r*sin(x), y, r*cos(x)) for x in a]
                             for y, r in profile]), flat=True)


@cache
def diamond():
    corners = [(0, 1, 0), (1, 0, 0), (0, -1, 0), (-1, 0, 0)]
    return facets([[(0, 0, z), corners[i-1], corners[i]]
                   for z in (-1, 1) for i in range(4)])


def drift(t):
    phase = min(1., t / IMPACT)
    sway = sin(2.4*pi*phase) * (1-phase**5)
    height = .11 + 4.4 * (1-phase)
    return 1.26*sway, height, .27*sin(t*3.)


def snowflake(scene, t):
    size = 1.19+.12*cos(2.3*t)+.55*ease(2.06, .0, t)
    size *= (1-.65*ease(1.9, 3., t)) * ease(3.12, 3., t)
    if size <= .001:
        return
    root = move(*drift(t)) @ scale(size)
    crystal = root @ tilt(-.24-.31*sin(2.94*t)) @ turn(.61*sin(3.8*t)) @ roll(.19+t*.86)
    scene.spark(point(root), 2.6*size, "4389ff", .25)
    scene.spark(point(crystal, 0, 0, .14), .43*size, "dafaff", 3., .7)
    for ray in range(6):
        arm = crystal @ roll(ray*pi/3)
        spine = arm @ move(0, .52, 0)
        scene.add(prism(), spine @ scale(.047, .52, .05),
                  "8eceff", CRYSTAL, .58)
        scene.add(diamond(), arm @ move(0, .32, .017) @ scale(.097, .19, .076),
                  FROST, CRYSTAL, .74)
        scene.add(diamond(), arm @ move(0, .975, 0) @ scale(.055, .094, .051),
                  WHITE, CRYSTAL, 1.)
        for side in (-1, 1):
            for y, length, angle in ((.18, .22, .82), (.53, .31, .77), (.73, .19, .84)):
                branch = arm @ move(0, y, 0) @ roll(side*angle)
                scene.add(prism(), branch @ move(0, length*.5, 0) @ scale(.032, length*.56, .033),
                          "b5eaff", CRYSTAL, .58)
                scene.add(diamond(), branch @ move(0, length, 0) @ scale(.037, .056, .04),
                          "c6fbff", CRYSTAL, .71)
            knot = arm @ move(0, .52, 0) @ roll(side*1.04)
            scene.add(prism(), knot @ move(0, .132, 0) @ scale(.018, .159, .017),
                      "59b5ff", CRYSTAL, .94)
        tip = point(arm, 0, .973, .06)
        flash = (.5+.5*cos(ray*8.7+6.8*t))**9
        scene.spark(tip, size*(.11+.38*flash), WHITE, 1.6+3*flash, 1.)
        scene.spark(point(arm, 0, .32, .12), size*.18, FROST, 1.4, .72)
        scene.add(diamond(), arm @ roll(pi/6) @ move(0, .551, 0) @ scale(.047, .07, .055),
                  "80deff", CRYSTAL, 1.4)

    rng = Random(428)
    for i in range(154):
        age = (t*.87+rng.random()) % 1
        x, y, z = drift(max(-.68, t-age))
        dx, dy = rng.uniform(-.85, .85), rng.uniform(-.45, .75)
        p = x+dx*(.55+age), y+dy, z+.22
        scene.spark(p, rng.uniform(.022, .108), FROST, 1.65*(1-age)**2, int(i % 12 == 1))


def ripple(a):
    return 1+.028*cos(5*a)+.017*sin(8*a)+.013*cos(13*a)


def contour(u, side):
    """Two threads run out of the impact point and meet at the front."""
    r = 4.34*ease(0., .25, u)
    angle = side*(pi-.60*sin(pi*ease(0, .27, u))-pi*ease(.22, 1, u))
    r *= ripple(angle)
    return r*sin(angle), .13+.095*sin(5*angle)*ease(.2, .31, u), r*cos(angle)


def trace(scene, t):
    fade = ease(5.67, 4.52, t)
    if not fade:
        return
    progress = clamp((t-IMPACT)/1.53)
    for sign in (-1, 1):
        rng = Random(561+sign)
        for i in range(int(progress*465)):
            u = i/465.
            v = progress-u
            pos = contour(u, sign)
            strength = (1.3+2.6*exp(-18*v))*fade
            scene.spark(pos, .067, "bef5ff", strength)
            if i % 3 == 0:
                scene.spark(pos, .31, "488cff", .29*fade)
            x, y, z = pos
            scene.spark((x, y-.16-.14*sin(u*23), z), .042, "60c7ff", .97*fade)
            scene.spark((x+rng.uniform(-.095, .095), y+rng.uniform(-.1, .5)*sin(6*v),
                         z+rng.uniform(-.09, .09)), rng.uniform(.023, .09),
                        FROST, fade*(.36+cos(i*14+t*4)**8), i % 14 == 0)
        pos = contour(progress, sign)
        scene.spark(pos, .72, "f5fcff", 4.9*fade, 1.)
        scene.spark(pos, 1.42, "4aa9ff", .42*fade)
    for i in range(108):
        a = i*2.4
        f = (t-IMPACT)*rng.uniform(.61, 1.2)
        r = (1-exp(-1.8*f))*rng.uniform(1, 4.2)
        scene.spark((r*sin(a), .08+sin(f*pi)*.82, r*cos(a)), .08, FROST,
                    2.1*ease(1., .2, f))


@cache
def snowcap():
    profile = [(-.51, .001), (-.43, 3.46), (-.36, 4.04), (-.23, 4.26), (-.11, 4.32),
               (.0, 4.31), (.074, 4.23), (.118, 4.04), (.124, 3.88), (.108, 3.62),
               (.09, 3.32), (.086, 2.87), (.08, 2.3), (.08, 1.74), (.08, .73), (.08, .001)]
    def sample(y, r, a):
        edge = ease(2.7, 4.42, r)
        radius = r*(1+edge*(ripple(a)-1))
        wave = .068*sin(5*a)+.063*cos(9*a)+.044*sin(17*a+1.)
        return (radius*sin(a), y+edge*wave, radius*cos(a))
    return surface(np.array([[sample(y, r, i*tau/168) for i in range(168)] for y, r in profile]))


@cache
def ice_rock():
    rng = Random(4)
    tiers = [(-1.98, .01), (-1.77, 1.49), (-1.1, 2.97), (-.62, 3.77), (-.26, 4.06), (-.19, .01)]
    def sample(y, r, a):
        rr = r*(ripple(a)+rng.uniform(-.047, .047))
        return rr*sin(a), y+rng.uniform(-.21, .07), rr*cos(a)
    return surface(np.array([[sample(y, r, (i+.37*j)*tau/34) for i in range(34)]
                             for j, (y, r) in enumerate(tiers)]), flat=True)


@cache
def icicle():
    layers = [(-1., .04), (-.41, .76), (-.14, 1), (0, .88)]
    return surface(np.array([[(r*sin(a), y, r*cos(a)) for a in np.arange(6)*pi/3]
                             for y, r in layers]), flat=True)


def shelf(scene, t):
    trace(scene, t)
    expand = pop(4.05, 1.67, t)
    if expand <= .001:
        return
    rise = ease(4.38, 5.84, t)
    m = scale(expand, max(.008, rise), expand)
    scene.add(ice_rock(), m, "4590cf", ICE)
    scene.add(snowcap(), m, POWDER, SNOW)
    rng = Random(144)
    for i in range(83):
        a = tau*i/83
        radius = 3.89*ripple(a)
        w = rng.uniform(.089, .27)
        length = rng.uniform(.48, 1.83)*(.85+.23*cos(8*a))
        bottom = m @ turn(a) @ move(0, -.21, radius)
        scene.add(icicle(), bottom @ scale(w, length, w), rng.choice(
            ("509edb", "6ecfff", "68b1f5", "388bd3")), ICE, .13)
        if i % 4 == 0:
            scene.spark(point(bottom, 0, -length, .04), .17, "7adfff",
                        (1.+sin(5*t+i))**4*.16*rise, 1.2)

    # Overhanging snow pillows and a few small clumps of powder.
    for i in range(58):
        a = i*tau/58
        r = 4.04*ripple(a)
        w = rng.uniform(.23, .47)
        scene.oval(m @ turn(a), (0., -.096+.056*sin(5*a), r), (w*1.46, w*.8, w),
                   POWDER, SNOW, n=20)
    for i in range(97):
        a = rng.uniform(0, tau)
        r = rng.uniform(3.42, 4.1)*ripple(a)
        if cos(a) > .18 and sin(a) < -.51:
            continue
        w = rng.uniform(.048, .32)*(.8+.51*sin(6*a))
        scene.oval(m @ turn(a), (0, .09, r), (w*1.64, w*.76, w), POWDER, SNOW, n=16)

    for i in range(182):
        a = rng.random()*tau
        r = 4.18*rng.random()**.5
        intensity = (.5+.5*sin(4.7*t+25*a))**13
        scene.spark(point(m, r*sin(a), .152+rng.random()*.18, r*cos(a)),
                    rng.uniform(.064, .22), WHITE, intensity*2.9*rise, 1.)
