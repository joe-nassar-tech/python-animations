"""A three-line viewport onto the actual functions rendering the shot."""
import inspect
import keyword
import re
import textwrap
from functools import lru_cache

import numpy as np
import pygame

import fir
import globe
import island
import magic
import santa
from geometry import ease

# Keep the code above the caption and left of the right-hand control rail.
TOP = 1220
LEFT = 76
PANEL_WIDTH = 852
PANEL_HEIGHT = 194
HEIGHT = 1920
CREDITS = ("Joe Nassar", "joenassar.info", "@joe.nassar.404")


@lru_cache(None)
def face(size, bold=False, family="dejavusansmono,consolas,menlo,couriernew"):
    pygame.font.init()
    return pygame.font.SysFont(family, size, bold=bold)


def excerpt(fn, start):
    """Return three lines from the indicated file, including their line numbers."""
    rows, number = inspect.getsourcelines(fn)
    k = next((i for i, line in enumerate(rows) if start in line), 0)
    lines = textwrap.dedent("".join(rows[k:k+3])).splitlines()
    return [(number+k+i, line) for i, line in enumerate(lines)]


def syntax(token, following):
    if keyword.iskeyword(token):
        return "#efabec"
    if token[0].isdigit() or token.isupper() or token[0] in "\"'":
        return "#ffd177"
    if following == "(":
        return "#88ebd5"
    if token in ("t", "pi", "u", "scene", "x", "y", "z", "level"):
        return "#84c4ff"
    return "#edf5ff"


def row(number, line):
    image = pygame.Surface((803, 40), pygame.SRCALPHA)
    image.blit(face(24).render(f"{number:3}", True, "#6882a2"), (0, 4))
    x = 65
    font = face(29)
    code = pygame.Surface((font.size(line)[0]+12, 42), pygame.SRCALPHA)
    cursor = 0
    for match in re.finditer(r'''"[^"]*"|'[^']*'|[\d.]+|\w+|\s+|[^\w\s]''', line):
        word = match.group()
        if not word.isspace():
            color = syntax(word, line[match.end():match.end()+1])
            code.blit(font.render(word, True, color), (cursor, 0))
        cursor += font.size(word)[0]
    if cursor > 716:
        code = pygame.transform.smoothscale(code, (721, 38))
        cursor = 710
    image.blit(code, (x, 0))
    return image, cursor+x


def credit_line(dst, y, mono=True, compact=False):
    family = "dejavusansmono,consolas,menlo,couriernew" if mono else "dejavusans,arial"
    font = face(24 if compact else 25, False, family)
    centers = (184, 471, 784) if compact else (201, 534, 872)
    for x, caption in zip(centers, CREDITS):
        glyph = font.render(caption, True, "#eed4a4")
        dst.blit(glyph, glyph.get_rect(center=(x, y)))
    for x in ((308, 624) if compact else (354, 712)):
        pygame.draw.polygon(dst, "#dda960", [(x, y-6), (x+4, y), (x, y+6), (x-4, y)])


class Terminal:
    def __init__(self, picture, camera):
        self.cues = []
        for at, fn, anchor in (
            (0., island.drift, "def drift"),
            (1.69, island.snowflake, "for ray"),
            (3., island.trace, "progress ="),
            (4.38, island.shelf, "def shelf"),
            (5.34, magic.snowfall, "def snowfall"),
            (6.13, fir.grow, "def grow"),
            (7.47, fir.grow, "for level"),
            (8.84, fir.decorate, "start = ornament"),
            (10., santa.stride, "def stride"),
            (11.3, santa.legs, "for i in range(1, 6)"),
            (12.51, santa.gesture, "def gesture"),
            (13.65, magic.star_path, "def star_path"),
            (14.74, magic.comet, "arc ="),
            (16., picture, "lit = ease"),
            (17.11, camera, "light ="),
            (18.07, globe.write, "def write"),
            (19.35, picture, "star, lamp ="),
            (20., magic.shake, "def shake"),
        ):
            code = excerpt(fn, anchor)
            self.cues.append((at, [row(*line) for line in code]))
        self.plate = self.panel()
        self.backdrop = pygame.Surface((1080, HEIGHT-TOP+74), pygame.SRCALPHA)
        self.backdrop.fill((1, 5, 16))
        fog = np.minimum(1., np.arange(self.backdrop.get_height())/135.)**1.47
        pygame.surfarray.pixels_alpha(self.backdrop)[:] = (fog*237).astype("u1")

    def panel(self):
        sheet = pygame.Surface((1080, 258), pygame.SRCALPHA)

        x, w, h = LEFT, PANEL_WIDTH, PANEL_HEIGHT
        area = pygame.Rect(x, 0, w, h)
        pygame.draw.rect(sheet, (5, 14, 30, 248), area, border_radius=26)
        pygame.draw.rect(sheet, (85, 142, 179, 188), area, 2, border_radius=26)
        pygame.draw.line(sheet, "#21354b", (x+24, 58), (x+w-24, 58), 2)
        for i, color in enumerate(("#ff7773", "#ffc35c", "#5be2b2")):
            pygame.draw.aacircle(sheet, color, (x+37+i*31, 30), 9)
        cmd = "$ python animate_island.py --render"
        sheet.blit(face(29, True).render(cmd, True, "#88eccc"), (x+143, 12))
        credit_line(sheet, 230, compact=True)
        return sheet

    def draw(self, image, t):
        if 20.48 < t < 21.87:
            alpha = max(ease(21.04, 20.48, t), ease(21.25, 21.87, t))
        else:
            alpha = 1.
        if t >= 21.13:
            t = 0.
        if alpha < .001:
            return
        panel = self.plate.copy()
        panel.set_clip((LEFT+20, 63, PANEL_WIDTH-40, 122))
        cue = max(i for i, (at, _) in enumerate(self.cues) if t >= at)
        at, rows = self.cues[cue]
        scroll = ease(at, at+.24, t) if cue else 1.
        for offset, lines in ((scroll-1, rows), (scroll, self.cues[cue-1][1])):
            if offset == 1:
                continue
            for i, (strip, length) in enumerate(lines):
                y = round(66+i*38-119*offset)
                if i == 2 and offset <= 0:
                    typed = ease(at+.14, at+.82, t)
                    x = round(65+(length-65)*typed)
                    panel.blit(strip, (LEFT+22, y), (0, 0, x, 42))
                    if typed < 1. or int(t*4) % 3:
                        pygame.draw.rect(panel, "#ffd480", (LEFT+24+x, y+5, 12, 26))
                else:
                    panel.blit(strip, (LEFT+22, y))
        panel.set_clip(None)
        self.backdrop.set_alpha(round(alpha*255))
        image.blit(self.backdrop, (0, TOP-74))
        panel.set_alpha(round(alpha*255))
        image.blit(panel, (0, TOP))
