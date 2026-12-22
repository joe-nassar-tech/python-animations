"""A little articulated Father Christmas and a sack heavy enough to swing."""
from functools import cache
from itertools import pairwise
from math import cos, exp, pi, sin, tau
from random import Random

import numpy as np

from geometry import (
    GLASS,
    GOLD,
    HAIR,
    HONEY,
    PAINT,
    SKIN,
    VELVET,
    WHITE,
    between,
    ease,
    facets,
    hoop,
    lathe,
    mix,
    move,
    point,
    roll,
    scale,
    stroke,
    surface,
    tilt,
    turn,
)

COAT = "ce0621"
BERRY = "9d0019"
TRIM = "fff4de"
GLOVE = "164545"
LEATHER = "321521"
FACE = "ffae73"
BLUSH = "fa6255"
BEARD = "fff2de"
TOY_GOLD = "ffbf4a"
STEP = .3125
WALK = 10.
STOP = WALK+6*STEP
THROW = 14.30
END_X, END_Z = -1.69, 1.37
STRIDE = .456
FIRST = END_X-6*STRIDE


def tween(t, *poses):
    """Interpolate between a small list of timed poses."""
    value = poses[0][1]
    for (a, start), (b, end) in pairwise(poses):
        if t < b:
            return mix(start, end, ease(a, b, t))
        value = end
    return value


@cache
def star_mesh():
    ring = []
    for i in range(10):
        a = i*pi/5
        radius = 1. if i % 2 == 0 else .487
        ring.append((radius*sin(a), radius*cos(a), .0))
    return facets([[(0, 0, z), ring[i-1], ring[i]]
                   for z in (-.31, .31) for i in range(10)])


def puff(scene, matrix, center, size, seed, n=14):
    """Small, overlapping curls around a larger ball of white wool."""
    x, y, z = center
    scene.oval(matrix, center, size, TRIM, HAIR, n=20)
    rng = Random(seed)
    for i in range(n):
        a, b = i*2.39996, 2*(i+.5)/n-1
        r = size*.77*(1.-b*b)**.5
        scene.oval(matrix, (x+r*sin(a), y+.77*size*b, z+r*cos(a)),
                   size*rng.uniform(.28, .48), TRIM, HAIR, n=12)


@cache
def cap():
    return stroke(((0, .012, 0, .708), (-.04, .22, -.03, .657),
                   (-.175, .462, -.048, .501), (-.389, .599, -.056, .325),
                   (-.622, .575, -.045, .206), (-.813, .429, -.013, .129),
                   (-.913, .244, .016, .055)), 6, 42)


def hat(scene, head, swing):
    hatband = head @ move(0, .463, -.042) @ roll(-.095) @ tilt(.04)
    scene.add(cap(), hatband @ scale(1.05, 1., 1.018), COAT, VELVET)
    scene.add(hoop(.674, .144, 56, 16), hatband @ scale(1., 1.06, .934), TRIM, HAIR)
    for i in range(36):
        a = i*tau/36
        scene.oval(hatband @ turn(a), (0, .002, .667-.036*cos(a)**2),
                   (.139, .155+.012*cos(5*i), .151), TRIM, HAIR, n=16)
    tail = hatband @ move(-.95, .32, .012) @ roll(-.16+swing)
    scene.add(stroke(((.019, .06, 0, .102), (0, -.055, 0, .078), (0, -.173, 0, .037))),
              tail, COAT, VELVET)
    puff(scene, tail, (0, -.22, .019), .194, 88, 24)
    # A sprig of holly tucked into the hat.
    holly = hatband @ turn(-.82) @ move(0, .097, .798)
    for a in (-1.21, -.42, .66):
        scene.oval(holly @ roll(a), (0, .122, 0), (.067, .167, .036), "087452", PAINT, n=16)
    for x, y in ((-.066, .01), (.058, .049), (.033, -.063)):
        scene.oval(holly, (x, y, .053), .07, "f71925", GLASS, n=16)


def whiskers(scene, head, smile):
    # Chin, beard and individual tapered locks.
    scene.oval(head, (0, -.401, .25), (.696, .515, .536), BEARD, HAIR)
    scene.oval(head, (0, -.65, .41), (.502, .437, .391), BEARD, HAIR)
    for i in range(-4, 5):
        a = i*.278
        p = head @ turn(a) @ move(0, .105*abs(i)-.59, .635)
        size = 1-.061*abs(i)
        scene.oval(p @ roll(.14*i), (0, -.12, 0),
                   (.181, .344*size, .198*size), BEARD, HAIR, n=24)
    for sign in (-1, 1):
        scene.oval(head, (sign*.637, -.108, .14), (.128, .274, .324), TRIM, HAIR)
        scene.oval(head, (sign*.59, -.281, .317), (.147, .191, .211), TRIM, HAIR)
    mouth = head @ move(0, -.372, .785) @ tilt(.33)
    scene.oval(mouth, (0, 0, 0), (.171, .085+.064*smile, .066), "481926", PAINT)
    scene.oval(mouth, (0, -.047-.034*smile, .047),
               (.091, .032+.011*smile, .023), "ec605c", SKIN, n=16)
    lock = stroke(((.0, -.245, .77, .041), (.116, -.237, .815, .109),
                   (.277, -.308, .783, .12), (.394, -.343, .74, .097),
                   (.506, -.318, .685, .057), (.57, -.248, .678, .004)), 6, 20)
    for sign in (-1, 1):
        scene.add(lock, head @ scale(sign, 1., 1.) @ roll(.047*smile), "fffae9", HAIR)


def face(scene, head, t, smile):
    scene.oval(head, (0, .006, .014), (.742, .653, .666), FACE, SKIN, n=48)
    scene.oval(head, (0, .068, -.179), (.765, .686, .63), BEARD, HAIR)
    blink = 1.-.955*max(exp(-((t-b)/.063)**2) for b in (10.82, 12.56, 13.68, 15.91, 18.11, 20.15))
    gaze = tween(t, (11.74, .67), (12.08, 1.), (12.65, 0.), (13.4, .0),
                 (13.8, 1.), (16.4, 1.), (17.28, .18), (19.5, .22))
    for sign in (-1, 1):
        cheek = head @ scale(sign, 1, 1)
        scene.oval(cheek, (.749, -.013, .014), (.116, .17, .103), FACE, SKIN)
        scene.oval(cheek, (.787, -.01, .098), (.06, .091, .03), BLUSH, SKIN)
        scene.oval(cheek @ turn(.51), (.104, -.107, .653),
                   (.16, .089, .04), "fa7363", SKIN)
        eye = head @ move(sign*.265, .076, .624) @ turn(sign*.26)
        scene.oval(eye, (.023*gaze, 0, 0), (.061, .096*blink, .044), "2a1421", PAINT)
        if blink > .45:
            scene.oval(eye, (.023*gaze-.016, .029*blink, .043), .016*blink, WHITE, PAINT, .62, n=12)
        brow = cheek @ move(.273, .224+.019*smile, .609) @ roll(-.17+.17*smile)
        scene.add(stroke(((-.128, -.004, .031, .024), (-.055, .046, .04, .054),
                          (.055, .057, -.004, .052), (.157, -.007, -.049, .01)), 4, 10),
                  brow, TRIM, HAIR)
        lens = cheek @ move(.275, .047, .715) @ turn(.246) @ tilt(pi/2)
        scene.add(hoop(.191, .013, 40, 8), lens, "e9a034", GOLD)
        scene.line(cheek, (.451, .061, .661), (.761, .063, .12), .012, HONEY, GOLD)
    scene.add(stroke(((-.092, .049, .762, .016), (0, .093, .788, .016),
                      (.092, .049, .762, .016))), head, TOY_GOLD, GOLD)
    whiskers(scene, head, smile)
    scene.oval(head, (0, -.121, .738), (.177, .147, .168), "ff8362", SKIN)


def coat(scene, torso):
    body = lathe(((.443, .01), (.46, .621), (.51, .746), (.605, .76), (.883, .731),
                  (1.191, .677), (1.425, .569), (1.625, .478), (1.68, .01)), 48)
    suit = torso @ scale(1., 1., .91)
    scene.add(body, suit, COAT, VELVET)
    scene.add(hoop(.701, .086), suit @ move(0, .494, 0), TRIM, HAIR)
    for i in range(25):
        scene.oval(suit @ turn(i*tau/25), (0, .49, .69), (.128, .094, .099), TRIM, HAIR, n=12)
    scene.add(hoop(.755, .017), suit @ move(0, .618, 0), TOY_GOLD, GOLD)
    belt = lathe(((.772, .692), (.777, .754), (.867, .76), (.997, .739), (1., .711)), 48)
    scene.add(belt, suit, LEATHER)
    for y, r in ((.802, .758), (.971, .745)):
        scene.add(hoop(r, .007), suit @ move(0, y, 0), "d58c44", GOLD)
    for i in range(4):
        angle = i*pi/2
        length = .187 if i%2 == 0 else .117
        y = .117 if i%2 == 0 else .187
        scene.oval(suit @ move(0, .883, .775) @ roll(angle),
                   (0, y, 0), (length+.013, .029, .039), TOY_GOLD, GOLD, n=20)
    scene.line(suit, (-.16, .88, .8), (.04, .88, .8), .021, TOY_GOLD, GOLD)
    for x in (-.22, .22):
        scene.oval(suit, (x, 1.146, .659), .052, HONEY, GOLD, n=16)
        scene.oval(suit, (x, .681, .732), .044, HONEY, GOLD, n=16)


@cache
def bag_mesh():
    profile = ((0., .001), (.03, .45), (.132, .671), (.38, .787), (.61, .8),
               (.93, .69), (1.104, .57), (1.356, .29), (1.42, .172), (1.58, .249),
               (1.71, .39), (1.738, .25), (1.69, .004))
    grid = []
    for y, r in profile:
        ring = []
        for a in np.arange(76)*tau/76:
            fold = .09*sin(9*a+.41*y)+.051*sin(14*a)
            radius = r*(1.+fold*(y/1.7)**2)
            ring.append((radius*sin(a)+.27*y*y, y+sin(4*a)*.039*(y/1.7), radius*cos(a)))
        grid.append(ring)
    return surface(np.array(grid))


def sack(scene, m, weight):
    bag = m @ move(-1.19, .35-weight, -.198) @ roll(.09) @ scale(.94, 1.054, .91)
    scene.add(bag_mesh(), bag, "9e0d33", VELVET)
    seam = bag @ move(.563, 1.44, 0) @ roll(-.33)
    for h in (0, .061):
        scene.add(hoop(.206, .039, 28), seam @ move(0, h, 0), TOY_GOLD, GOLD)
    for i, (y, a, radius, size) in enumerate((
        (.41, -.36, .787, .142), (.82, .23, .73, .106), (1., -.46, .637, .087),
        (.45, .53, .79, .073), (.9, -1.28, .718, .09), (.57, -1.9, .803, .096),
    )):
        mark = bag @ move(.27*y*y, y, 0) @ turn(a) @ move(0, 0, radius)
        scene.add(star_mesh(), mark @ tilt(-.27 if y>.6 else .01) @ roll(i) @ scale(size),
                  TOY_GOLD, GOLD)
    return point(seam, 0., 0., .166)


def boot(scene, foot):
    scene.oval(foot, (0, .082, .061), (.22, .083, .318), "201627", PAINT)
    scene.oval(foot, (0, .171, .14), (.213, .154, .304), LEATHER, PAINT)
    scene.oval(foot, (0, .253, -.056), (.206, .176, .208), LEATHER, PAINT)
    scene.add(hoop(.173, .047, 24, 8), foot @ move(0, .338, -.051), LEATHER)
    scene.add(hoop(.184, .017, 24, 8), foot @ move(0, .304, -.051), HONEY, GOLD)


def stride(t):
    phase = (t-WALK)/STEP
    start = ease(-.26, .5, phase)
    pace = start * ease(6.35, 5.64, phase)
    x = FIRST+STRIDE*min(phase, 6.)
    bounce = (.113-.056*cos(phase*tau))*pace
    yaw = tween(t, (11.52, 1.26), (12.28, .61), (12.87, .14), (13.59, .13),
                (14.4, .163), (16.5, .52), (17.48, .21))
    return phase, pace, x, bounce, yaw


def legs(scene, t, torso):
    phase, pace, x, _, yaw = stride(t)
    # Each foot stays planted for a beat, then swings through to its next print.
    for side in (-1, 1):
        beat = int((phase+(side == -1))//2)*2-(side == -1)
        u = ease(beat, beat+1, phase)
        lift = sin(pi*u)*pace
        toe = FIRST + STRIDE*min(6., beat-.5+2*u)
        z = END_Z-side*.243
        to = move(toe, .083+.189*lift, z) @ turn(1.33) @ tilt(-.242*sin(tau*u)*pace)
        still = move(x, .086, END_Z) @ turn(yaw) @ move(side*.294, 0, 0) @ turn(side*.21)
        foot = mix(to, still, ease(STOP-.275, STOP+.375, t))
        ankle = point(foot, 0, .25, -.04)
        hip = point(torso, .287*side, .717, 0)
        scene.add(lathe(((0., .13), (.13, .184), (.64, .198), (1., .157)), 18),
                  between(ankle, hip, 1.), BERRY, VELVET)
        boot(scene, foot)
        center = point(foot, 0., .01, .065)
        scene.feet.append(tuple(center))
    for i in range(1, 6):
        age = t-WALK-i*STEP
        if age < 0:
            continue
        pos = FIRST+(i-.5)*STRIDE
        s = 1 if i % 2 == 0 else -1
        print_at = move(pos, .085, END_Z-s*.243) @ turn(1.33)
        for front, length in ((.136, .181), (-.132, .071)):
            scene.oval(print_at, (0, 0, front), (.161, .013, length),
                       "749bd4", PAINT, n=16)
        for j in range(9):
            h = age*(.47+j*.108)-1.85*age*age
            if h > 0:
                scene.spark(point(print_at, .187*cos(j), h, -.18-age*j*.15), .064, WHITE, 1.3)


def mitt(scene, m, side):
    scene.add(hoop(.146, .055, 24), m, TRIM, HAIR)
    scene.oval(m, (0, .037, 0), (.189, .084, .174), TRIM, HAIR, n=16)
    scene.oval(m, (0, .227, 0), (.171, .231, .147), GLOVE, VELVET)
    thumb = m @ move(-.136*side, .185, .068) @ roll(side*.41)
    scene.oval(thumb, (0, .024, 0), (.08, .126, .088), GLOVE, VELVET)
    scene.add(star_mesh(), m @ move(0, .232, .145) @ scale(.084), TOY_GOLD, GOLD)


def sleeve(scene, shoulder, elbow, wrist):
    for a, b in ((shoulder, elbow), (elbow, wrist)):
        part = between(a, b, 1.)
        scene.add(lathe(((0., .171), (.27, .198), (.74, .185), (1., .158)), 24),
                  part, COAT, VELVET)
        scene.oval(move(), a, .186, COAT, VELVET, n=20)


def gesture(t):
    phase, pace, *_ = stride(t)
    wave = ease(12.38, 12.87, t)
    wave *= ease(13.81, 13.47, t)
    swing = sin(phase*pi+.3)*pace
    raise_arm = tween(t, (11.77, .45), (12.4, .77), (12.85, 1.50), (13.53, 1.48),
                      (14.02, .61), (14.36, 1.98), (14.73, 1.84), (15.65, .63), (17.11, .48))
    wave_angle = wave*.435*sin((t-12.68)*tau*2.16)
    forearm = tween(t, (11.71, 2.46), (12.39, 1.87), (12.84, .473), (13.49, .468),
                    (13.81, 1.08), (14.04, 1.68), (14.37, .37), (14.72, .61),
                    (15.57, 1.89), (17., 2.34))
    elbow = move(.484, 1.47, 0) @ tilt(.41*swing) @ roll(raise_arm)
    pivot = point(elbow, 0, -.456, .071)
    return move(*pivot) @ tilt(.32-.58*swing) @ roll(-forearm-wave_angle) @ move(0, .393, 0), pivot


def pose(t):
    phase, pace, x, bounce, yaw = stride(t)
    lean = .114*pace+.044*cos(phase*pi)*pace
    anticipation = .21*ease(13.7, 14.06, t)*ease(14.35, 14.06, t)
    stretch = .094*exp(-((t-14.36)/.136)**2)
    y = .072+bounce-anticipation+stretch+.018*sin(4.1*t)
    return move(x, y, END_Z) @ turn(yaw) @ tilt(lean+.38*anticipation-.41*stretch)


def palm(t):
    hand, _ = gesture(t)
    return point(pose(t) @ hand, -.17, .415, .14)


def santa(scene, t, cover=False):
    phase, pace, x, bounce, yaw = stride(t)
    torso = pose(t)
    legs(scene, t, torso)
    sack_frame = move(x, .047+.47*bounce, END_Z) @ turn(.65*pace+.205) @ roll(.055*sin(pi*phase)*pace)
    grip = sack(scene, sack_frame, .085*pace*sin(pi*phase-.8))
    coat(scene, torso)
    shoulder = point(torso, -.444, 1.498, -.013)
    elbow = (x-.76+.163*pace, 1.27+bounce, END_Z+.37+.49*pace)
    fist = (x-.931+.28*pace, 1.83+bounce, END_Z+.332+.516*pace)
    wrist = np.subtract(fist, (-.056, .205, -.03))
    sleeve(scene, shoulder, elbow, wrist)
    scene.line(move(), grip, fist, .057, TOY_GOLD, GOLD)
    mitt(scene, move(*wrist) @ roll(.27) @ tilt(-.15), -1)
    hand, pivot = gesture(13.14 if cover else t)
    sleeve(scene, point(torso, .49, 1.47, 0), point(torso, *pivot), point(torso @ hand))
    mitt(scene, torso @ hand, 1)
    look = tween(t, (11.78, .81), (12.19, .89), (12.75, .02), (13.51, .01),
                 (13.91, .63), (14.47, .52), (15.62, .91), (16.61, .9), (17.65, .073))
    up = tween(t, (11.44, -.049), (12.15, .67), (12.39, .68), (12.78, -.055),
               (13.39, -.132), (14., -.11), (14.78, .77), (15.51, .55),
               (16.50, .58), (17.62, .01))
    smile = ease(12.33, 12.76, t)
    head = (torso @ move(0, 2.09, .103) @ turn(look-yaw) @ tilt(-up-.035*sin(t*5))
            @ roll(.041*cos(phase*pi)*pace+.11*sin(t*3.)*smile))
    face(scene, head, t, smile)
    hat(scene, head, .30*pace*sin(phase*pi)+.18*sin(7*t))
