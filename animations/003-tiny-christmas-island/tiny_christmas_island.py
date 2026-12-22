"""The Tiny Christmas Island • 003 • Joe Nassar

Run this file to draw the cover, or pass --frame 390 for a single movie frame.
"""
import argparse
import os
from functools import cache
from math import exp, sin
from pathlib import Path

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame

import fir
import globe
import island
import magic
import santa
from cover import title
from geometry import Scene, ease
from renderer import HEIGHT, WIDTH, Camera, Renderer
from terminal import Terminal

TITLE = "The Tiny Christmas Island"
AUTHOR = "Joe Nassar"
POSTER = Path(__file__).with_suffix(".png")
FPS, SECONDS = 30, 22
FRAMES = FPS * SECONDS


def camera(t):
    """Dolly from a macro shot to Santa, then follow the star to the wide shot."""
    land = ease(0., 3., t)
    draw = ease(2.82, 4.79, t)
    growth = ease(5.97, 9.69, t)
    walk = ease(9.44, 11.33, t)
    turn = ease(11.14, 13.06, t)
    toss = ease(13.48, 14.32, t)
    arc = ease(14.17, 14.98, t)
    light = ease(15.21, 16.28, t)
    pull = ease(16.96, 18.69, t)
    focus = .76*growth - 2.64*walk + .34*turn + .42*toss
    x = focus + .86*arc + .23*light
    y = 2.81*growth-.97*walk+.13*turn+1.76*arc-.63*light
    z = 1.25*(walk-arc)
    zoom = 119+12*land-27*draw+59*growth+57*walk+29*turn-34*toss-73*arc
    yaw = .21*draw-.34*growth+.19*walk-.085*turn+.155*arc-.16*light
    pitch = .24+.17*draw-.273*growth+.035*walk-.047*turn-.064*arc+.03*light
    center = 929-119*draw+31*(arc-light)+114*(1-land)
    # Allow room for the raised terminal without cutting off the star or the base.
    frame = ease(3., 6., t)
    center -= 129*frame
    zoom *= 1.-.094*growth-.029*(arc-light)
    return Camera((x*(1-pull), y+(2.55-y)*pull, z),
                  zoom+(74-zoom)*pull, yaw*(1-pull), pitch+(.106-pitch)*pull,
                  center-15*pull, shake=magic.shake(t))


@cache
def terminal():
    return Terminal(expose, camera)


def expose(renderer, t, cover=False):
    # Reset the set underneath the whiteout. The end uses the same sky, crystal
    # and camera as the first frame, with no dependence on earlier frames.
    scene = Scene()
    whiteout = magic.blizzard(scene, t)
    if t >= 21.13:
        t -= (FRAMES-1)/FPS
    view = camera(t)
    if cover:
        view = Camera((0., 2.55, 0.), 81.5, .0, .106, 1075.)
    reveal = ease(17.13, 18.59, t)
    lit = ease(fir.LIGHTS_ON, fir.LIGHTS_ON+.18, t)
    lit += .84*exp(-((t-16.21)/.206)**2)*lit
    island.snowflake(scene, t)
    if t >= island.IMPACT:
        island.shelf(scene, t)
    if t > fir.GROW:
        fir.grow(scene, t, lit)
    if t >= 9.89:
        santa.santa(scene, t, cover)
    star, lamp = magic.golden_star(scene, t, lit)
    globe.pedestal(scene, t)
    magic.snowfall(scene, t, reveal)
    flash = .79*exp(-((t-3.)/.109)**2)
    drift = (56*sin(.259*t)+16*view.pos[0], 28*sin(.617*t)+view.pos[1]*5.)
    raw = renderer.draw(scene, view, t, star=star, lamp=lamp, lit=lit, reveal=reveal,
                        flash=flash, whiteout=whiteout, drift=drift)
    return pygame.image.frombytes(raw, (WIDTH, HEIGHT), "RGB", True)


def picture(renderer, t, cover=False):
    if cover:
        image = expose(renderer, t, True)
        title(image)
        return image

    # Sample motion during the shutter interval, then composite crisp code.
    if 20. <= t < 21.94:
        offsets = (-.21, -.14, -.07, 0., .07, .14, .21)
    elif 14.11 < t < 14.99:
        offsets = (-.121, -.081, -.04, 0., .04, .081, .121)
    elif 3.08 < t < 4.63 or 9.85 < t < 11.92 or 12.66 < t < 15.53 or 16. < t < 18.5:
        offsets = (-.087, 0., .087)
    else:
        offsets = (0.,)
    images = [expose(renderer, t+offset/FPS) for offset in offsets]
    image = pygame.transform.average_surfaces(images) if len(images)>1 else images[0]
    terminal().draw(image, t)
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frame", type=int, help=f"Save one frame (0–{FRAMES-1}) instead of the cover")
    args = parser.parse_args()
    if args.frame is not None and not 0 <= args.frame < FRAMES:
        parser.error(f"Choose a frame between 0 and {FRAMES-1}.")
    renderer = Renderer(2.)
    if args.frame is None:
        image = picture(renderer, 19.8, True)
        path = POSTER
    else:
        image = picture(renderer, args.frame/FPS)
        path = POSTER.with_name(f"island-frame-{args.frame:03d}.png")
    pygame.image.save(image, str(path))
    print(f"Saved {path}")


if __name__ == "__main__":
    main()
