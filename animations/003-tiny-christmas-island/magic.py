"""Star choreography, golden comet dust, drifting flakes and the transition back to frame 0."""
from functools import cache
from math import cos, exp, pi, sin, tau
from random import Random

import numpy as np

from fir import LIGHTS_ON, TOP
from geometry import (
    GOLD,
    WHITE,
    clamp,
    ease,
    mix,
    move,
    point,
    pop,
    roll,
    scale,
    tilt,
    turn,
)
from santa import THROW, palm, star_mesh

CATCH = LIGHTS_ON - .5


@cache
def launch():
    return palm(THROW)+[0, .101, .18]


def comet(u):
    """The star curves away from the branches, crests, then falls onto the tip."""
    x, y, z = mix(launch(), np.array(TOP), u)
    arc = 10.67*u*(1.-u)
    bend = sin(pi*u)
    return x-1.16*bend, y+arc, z+1.47*bend


def star_path(t):
    if t < THROW:
        return palm(t)+[0, .101, .18]
    u = clamp((t-THROW)/(CATCH-THROW))
    p = np.asarray(comet(u))
    if t > CATCH:
        p[1] += .081*sin((t-CATCH)*23)*exp(-9*(t-CATCH))
    return p


def trail(scene, t):
    if not THROW < t < CATCH+.71:
        return
    rng = Random(901)
    for i in range(490):
        u = i/489.
        age = t-(THROW+u*(CATCH-THROW))
        s = rng.uniform(.042, .206)
        a = rng.uniform(0, tau)
        if not 0 <= age < .71:
            continue
        x, y, z = comet(u)
        fade = ease(.71, .0, age)
        w = age*age+.008
        scatter = w*2.6
        scene.spark((x+scatter*sin(a), y+scatter*cos(a)-w*2.3, z+scatter*cos(9*a)),
                    s, "ffd868" if i % 3 else "fff5b1", 1.12*fade, i % 12 == 0)
        for k in (-1, 1):
            r = .126*sin(5*u*pi)*k
            scene.spark((x+r*cos(tau*u*5), y, z+r*sin(tau*u*5)), .047+.131*age,
                        "ffac16", .67*fade**3)


def burst(scene, t):
    if not LIGHTS_ON <= t < LIGHTS_ON+2.87:
        return
    rng = Random(744)
    for i in range(392):
        a, b = i*2.4, rng.uniform(-1., 1.)
        speed = rng.uniform(.52, 3.94)
        age = (t-LIGHTS_ON)*rng.uniform(.68, 1.53)
        k = 1.-exp(-2.34*age)
        d = speed*k
        x = TOP[0]+d*sin(a)
        y = TOP[1]+d*b-2.4*age**2
        z = TOP[2]+d*cos(a)
        scene.spark((x, y, z), rng.uniform(.037, .184), "ffdb71",
                    2.68*ease(1.94, .081, age)*(.67+.33*cos(13*age+i)), i%9 == 1)


def golden_star(scene, t, lit):
    radius = pop(13.65, .265, t) * (.219+.378*ease(THROW, 15.24, t))
    if radius <= .0001:
        return TOP, 0.
    u = clamp((t-THROW)/(CATCH-THROW))
    pos = star_path(t)
    landing = exp(-((t-CATCH)/.103)**2)
    shine = exp(-((t-LIGHTS_ON-.12)/.185)**2)
    size = radius*(1.+.13*landing+.16*shine)
    m = (move(*pos) @ roll(-tau*2*ease(0., 1., u)-.32*(1-u))
         @ turn(.62*sin(u*4*pi)) @ tilt(-.22*sin(pi*u)) @ scale(size))
    # Come to rest with one point vertical.
    scene.add(star_mesh(), m, "ffad13", GOLD, .36+.59*lit)
    scene.add(star_mesh(), m @ move(0, 0, .053) @ scale(.804), "ffca34", GOLD, 1.21*lit)
    scene.spark(pos, 2.71*size, "ff9517", .45+1.07*lit+.51*sin(pi*u))
    for i in range(5):
        a = i*tau/5
        p = point(m, sin(a), cos(a), .02)
        pulse = (.5+.5*cos(i*5.+7.*t))**6
        scene.spark(p, size*(.16+.67*pulse), "fff6a9", .47+3.46*pulse, 1.)
    scene.spark(point(m, 0, 0, .36), size*(.6+1.52*shine+1.1*landing), "fffca7",
                .44+4.2*shine+3.*landing, 1.)
    trail(scene, t)
    burst(scene, t)
    return pos, size*(1.13+1.6*lit+3.4*shine)


@cache
def weather():
    rng = Random(912)
    return [(rng.uniform(-6.9, 6.9), rng.random(), rng.uniform(-5., 5.),
             rng.random(), rng.uniform(.31, .95)) for _ in range(545)]


def snowfall(scene, t, reveal):
    strength = ease(3., 5.21, t)
    if not strength:
        return
    for i, (x, seed, z, speed, light) in enumerate(weather()):
        y = 10.-(seed*16+t*(.55+.99*speed)) % 16.
        dx = x+.42*sin(t*1.28+i)+.34*cos(t*.52+z)
        distance = (dx*dx+(y-2.55)**2+z*z)**.5
        brightness = strength*light*(1.-reveal*ease(5.3, 5.62, distance))
        brightness *= ease(-6., -4., y)*ease(10., 9., y)
        if z > 2.42:
            brightness *= .56
        size = .024+.038*speed
        if i%14 == 0:
            size *= 2.46
            brightness *= .35
        scene.spark((dx, y, z), size, "d4f5ff", brightness, -1.)


def shake(t):
    u = max(0., t-20.)
    swing = sin(20.*u)*exp(-u*2.68)
    return (66*swing, 19*abs(swing), -.113*swing)


def blizzard(scene, t):
    """Throw snow towards the lens. The last flakes recede into the opening sky."""
    if t <= 20.02 or t >= 21.94:
        return 0.
    fade = ease(21.94, 21.17, t)
    rng = Random(311)
    for i in range(3200):
        delay = rng.uniform(.0, .56)
        angle = rng.random()*tau
        speed = rng.uniform(.57, 1.4)
        size = rng.uniform(.38, 1.22)
        r = rng.random()**.5
        u = max(0., t-20.02-delay)
        flight = ease(0., .944, u*speed)
        a = angle+u*(1.86+speed*.98)
        dist = (329.+flight*1211.)*r
        x = 540+dist*sin(a)
        y = 960+dist*cos(a)-151*u
        if u and -180 < x < 1260 and -180 < y < 2100:
            radius = (3.+53.*flight**2)*size
            scene.spark((x, y, -.91), radius, "caeeff",
                        fade*ease(.0, .15, u)*(.54+.34*speed), -1., True)
            if i % 7 == 0:
                scene.spark((x, y, -.93), radius*3.4, WHITE, fade*.92, 1., True)
    return ease(20.61, 21.12, t)*ease(21.78, 21.21, t)
