"""Gold-leaf title and evergreen ornaments for the portrait cover."""
from math import pi, sin

import numpy as np
import pygame

from terminal import credit_line, face

SERIF = "dejavuserif,georgia,timesnewroman"


def flare(canvas, x, y, radius, tint=(255, 197, 90)):
    """Four tapered rays over a soft amber glow."""
    h, w = np.ogrid[-radius:radius, -radius:radius]
    r2 = (h*h+w*w)/(radius*radius)
    b = np.exp(-r2*4.8)*.17 + np.exp(-r2*218.)*.88
    b += np.exp(-np.minimum(abs(h), abs(w))*42./radius-4.*r2)
    canvas[y-radius:y+radius, x-radius:x+radius] += b[..., None]*tint


def title_line(canvas, line, size, spacing, y, width, cream=False):
    font = face(size, True, SERIF)
    glyphs = [font.render(c, True, "white") for c in line]
    w = sum(g.get_width() for g in glyphs)+spacing*(len(glyphs)-1)
    row = pygame.Surface((w, font.get_height()+20), pygame.SRCALPHA)
    x = 0
    for glyph in glyphs:
        row.blit(glyph, (x, 1))
        x += glyph.get_width()+spacing
    row = row.subsurface(row.get_bounding_rect())
    ink = pygame.transform.smoothscale(row, (width, size))
    mask = np.pad(pygame.surfarray.array_alpha(ink).T/255., 20)
    h, w = mask.shape
    left = (1080-w)//2
    region = canvas[y-h//2:y-h//2+h, left:left+w]
    u, v = np.ogrid[:h, :w]
    f = (u-20)/size + .054*np.cos(v*.012)
    leaf = [(243, 164, 52), (255, 249, 206), (255, 212, 126),
            (202, 109, 28), (255, 184, 55), (255, 224, 140), (229, 138, 39)]
    colors = np.stack([np.interp(f, [0, .15, .41, .52, .66, .92, 1.], ch)
                       for ch in zip(*leaf)], axis=-1)
    if cream:
        colors = .34*colors+.66*np.array((255, 245, 216))
    bevel = np.roll(mask, -2, axis=0)-np.roll(mask, 2, axis=0)
    bevel += .62*(np.roll(mask, -1, axis=1)-np.roll(mask, 1, axis=1))
    colors += bevel[..., None]*[55, 61, 74]
    colors += (np.cos(.021*v+.014*u)**26)[..., None]*[45, 48, 42]
    shadow = np.roll(mask, 5, axis=0)
    region *= 1-.89*shadow[..., None]
    rim = np.roll(mask, 3, axis=0)[..., None]
    region += rim*([133, 62, 18]-region)
    region += mask[..., None]*(colors-region)


def sprig(dst, x, y, sign):
    def p(dx, dy):
        return round(x+sign*dx), round(y+dy-13.*sin(dx*.024))

    for i in range(24):
        along = 6*i
        for side in (1, -1):
            length = sin((i+1)*pi/25)**.72
            color = ("#4eac93", "#98c790", "#418e7a", "#236a61")[(i+side)%4]
            a, b = p(along, 0), p(along+34, side*(9+22*length))
            pygame.draw.line(dst, color, a, b, 3)
    for i in range(144):
        pygame.draw.line(dst, "#d9ac59", p(i, 0), p(i+1, 0), 2)
    for dx, dy in ((2, -7), (4, 12), (21, 0)):
        a, b = p(dx, dy)
        pygame.draw.aacircle(dst, "#9a1630", (a, b), 11)
        pygame.draw.aacircle(dst, "#ef3440", (a-1, b-2), 9)
        pygame.draw.aacircle(dst, "#ffda9c", (a-3, b-5), 3)


def title(image):
    canvas = pygame.surfarray.array3d(image).transpose(1, 0, 2).astype("f4")
    y, x = np.ogrid[:1920, :1080]
    sky = np.exp(-((y-367.)/220)**2-((x-540.)/510)**2)
    canvas *= (1.-.68*sky)[..., None]
    canvas += sky[..., None]*[13, 21, 46]
    title_line(canvas, "THE TINY", 43, 12, 298, 368, True)
    title_line(canvas, "CHRISTMAS", 107, 0, 400, 918)
    title_line(canvas, "ISLAND", 102, 9, 526, 670, True)
    for i, j, r in ((116, 355, 43), (496, 446, 36), (806, 358, 47),
                    (237, 483, 36), (820, 569, 44)):
        flare(canvas, i, j, r)
    for sign in (-1, 1):
        for d in (471, 444):
            flare(canvas, 540+sign*d, 297, 17)
        flare(canvas, 540+sign*389, 527, 34)
    pygame.surfarray.blit_array(image, np.clip(canvas, 0, 255).astype("u1").transpose(1, 0, 2))
    for sign in (-1, 1):
        sprig(image, 540+sign*222, 301, sign)
    credit_line(image, 1775)
