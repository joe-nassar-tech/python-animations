"""Turned walnut, brass marquetry and a handwritten inscription on a cylinder."""
from functools import cache
from math import pi
from random import Random

import numpy as np

from geometry import (
    GOLD,
    HONEY,
    SNOW,
    WOOD,
    ease,
    hoop,
    lathe,
    move,
    point,
    roll,
    scale,
    spline,
    tube,
    turn,
)
from santa import star_mesh

# Pen position and nib radius. Y runs up from the baseline. The letters overlap
# at their joins; cross strokes and the diaeresis are drawn separately.
GREETING = (
    # J
    ((6, 82, .4), (14, 98, 1.8), (48, 110, 2.8), (88, 111, 2.1),
     (101, 106, 1.6), (97, 100, 1.), (76, 92, 2.), (68, 66, 5.3),
     (50, 14, 6.), (34, -9, 4.), (13, -13, 2.4), (1, 0, 1.3),
     (7, 17, 1.6), (28, 24, 1.2), (68, 32, 1.6), (85, 46, 1.)),
    # o
    ((103, 51, 1.), (89, 49, 3.), (75, 31, 5.5), (75, 10, 4.), (85, 5, 2.),
     (101, 14, 1.6), (110, 40, 1.8), (103, 51, 2.3), (98, 44, 3.),
     (108, 33, 1.7), (127, 39, 1.6)),
    # y
    ((122, 39, 1.), (135, 51, 2.5), (127, 21, 5.2), (128, 7, 3.8),
     (138, 6, 2.), (154, 24, 1.5), (168, 51, 4.), (148, -12, 5.1),
     (131, -34, 2.5), (115, -37, 1.4), (111, -29, 1.4), (128, -17, 1.4),
     (166, 12, 1.7), (189, 33, 1.6)),
    # e
    ((179, 24, 1.4), (207, 37, 1.9), (208, 50, 2.4), (196, 50, 3.),
     (181, 30, 5.2), (181, 12, 4.7), (193, 5, 2.4), (211, 12, 1.8), (228, 28, 1.5)),
    # u
    ((221, 20, 1.3), (237, 51, 3.), (227, 18, 5.), (232, 5, 3.4),
     (248, 15, 1.6), (266, 49, 4.4), (257, 14, 5.), (262, 5, 2.1), (279, 18, 1.5)),
    # x
    ((272, 40, 1.3), (284, 50, 2.4), (295, 42, 4.), (308, 9, 5.), (318, 5, 2.),
     (332, 15, .7)),
    ((270, 7, 1.), (287, 17, 1.6), (312, 45, 2.2), (321, 51, 3.7)),
    # N
    ((348, 77, .7), (354, 94, 1.4), (379, 103, 2.2), (400, 93, 4.),
     (413, 68, 5.9), (431, 14, 6.), (437, 5, 3.), (447, 47, 1.9),
     (465, 95, 2.7), (486, 109, 2.4), (501, 104, 1.), (496, 93, .5)),
    ((398, 95, 1.), (388, 67, 2.4), (369, 14, 2.9), (352, 3, 1.6),
     (344, 10, 1.), (349, 18, .4)),
    # o
    ((488, 51, 1.), (474, 49, 3.), (460, 31, 5.5), (460, 10, 4.), (470, 5, 2.),
     (486, 14, 1.6), (495, 40, 1.8), (488, 51, 2.3), (483, 44, 3.),
     (493, 33, 1.7), (511, 39, 1.6)),
    # ë
    ((504, 24, 1.4), (532, 37, 1.9), (533, 50, 2.4), (521, 50, 3.),
     (506, 30, 5.2), (506, 12, 4.7), (518, 5, 2.4), (536, 12, 1.8), (553, 28, 1.5)),
    ((519, 67, 3.3), (521, 71, 4.3)),
    ((538, 67, 3.3), (540, 71, 4.3)),
    # l and terminal flourish
    ((548, 25, 1.), (578, 64, 1.7), (586, 92, 1.7), (579, 99, 2.),
     (568, 89, 3.8), (548, 36, 5.), (548, 12, 4.8), (561, 4, 2.6),
     (591, 16, 1.7), (607, 31, 1.), (603, 39, .3)),
)

WALNUT = (
    (-3.51, .001), (-3.5, 4.43), (-3.47, 4.62), (-3.40, 4.81),
    (-3.32, 4.89), (-3.19, 4.92), (-3.09, 4.86), (-3., 4.75),
    (-2.94, 4.58), (-2.84, 4.44), (-2.72, 4.35), (-2.61, 4.32),
    (-1.56, 4.32), (-1.41, 4.38), (-1.34, 4.53), (-1.28, 4.61),
    (-1.16, 4.66), (-1.04, 4.64), (-.96, 4.53), (-.931, 4.41),
    (-.924, 4.26), (-.925, .001),
)


@cache
def lettering():
    paths = []
    length = 0.
    for controls in GREETING:
        pen = spline(controls, 9)
        x, y, w = pen.T
        a = (x-303)*.00276
        p = np.column_stack((4.351*np.sin(a), -2.38+.00751*y, 4.351*np.cos(a)))
        lengths = np.linalg.norm(np.diff(p, axis=0), axis=1)
        s = np.r_[0., np.cumsum(lengths)]+length
        length = s[-1]
        radii = .0092*w+.005
        paths.append((s, p, radii, tube(p, radii, axis=(0, 0, 1))))
    return length, paths


def write(scene, root, t):
    total, strokes = lettering()
    distance = total*ease(18.01, 19.66, t)
    rng = Random(211)
    for s, path, radii, mesh in strokes:
        if distance < s[0]:
            break
        n = np.searchsorted(s, distance, side="right")
        if n == len(s):
            scene.add(mesh, root, "ffd968", GOLD, .98)
        else:
            if n > 1:
                part = tube(path[:n], radii[:n], axis=(0, 0, 1))
                scene.add(part, root, "ffd968", GOLD, .98, dynamic=True)
            tip = point(root, *path[n-1])+[0., 0., .12]
            scene.spark(tip, .57, "ffdd73", 5.1, 1.)
            scene.spark(tip, .93, "ff9313", .54)
            for j in range(32):
                u = (j/32+t*3.) % 1
                drift = (rng.uniform(-.42, .42), rng.uniform(-.36, .41), .027)
                scene.spark(tip+np.multiply(u, drift), .075, "ffe280", 2.8*(1-u))


def pedestal(scene, t):
    if t <= 17.15:
        return
    dock = ease(17.15, 18.17, t)
    root = move(0., -7.5*(1-dock), 0.)
    scene.add(lathe(WALNUT, 160), root, "63220e", WOOD)
    drift = ((-.94, 4.296), (-.86, 4.292), (-.79, 4.16), (-.72, 3.98),
             (-.68, 3.8), (-.62, 3.54), (-.61, .001))
    scene.add(lathe(drift, 128), root, "b1d8f6", SNOW)
    for y, r, w in ((-.913, 4.41, .065), (-1.116, 4.651, .028), (-1.214, 4.649, .018),
                    (-1.44, 4.365, .053), (-1.505, 4.344, .011), (-2.747, 4.398, .04),
                    (-2.91, 4.536, .021), (-3.062, 4.82, .059), (-3.19, 4.923, .026),
                    (-3.335, 4.88, .018)):
        scene.add(hoop(r, w, 156, 10), root @ move(0, y, 0), "edab49", GOLD)
    for side in (-1, 1):
        for i, a in enumerate((.974, 1.147, 1.282)):
            m = root @ turn(a*side) @ move(0., -2.09, 4.341)
            if i:
                scene.add(star_mesh(), m @ roll(.22) @ scale(.123), HONEY, GOLD, .36)
            else:
                for k in range(6):
                    ray = m @ roll(pi*k/3)
                    scene.line(ray, (0., 0., 0.), (0., .35, 0.), .016, HONEY, GOLD, .51)
                    for sign in (-1, 1):
                        scene.line(ray, (0., .184, 0.), (.09*sign, .274, 0.), .013, HONEY, GOLD, .5)
                    scene.oval(ray, (0., .38, 0.), .027, HONEY, GOLD, .43, n=10)
    if t >= 18.01:
        write(scene, root, t)
