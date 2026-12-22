"""Portrait cover with beveled gold type and a six-fold ice ornament."""
import numpy as np

from ascii_light import (
    HEIGHT, CX, GOLD, CREAM, ICE, BLUE, grid, tint, palette, halo, flare,
    dust, smooth, blur, font, lettering, pygame, surface,
)
from magic import crystal


def stamp(canvas, inscription, size, tracking, middle, strength):
    """Set type in gold leaf. A bevel catches the light from above."""
    mask = np.pad(lettering(inscription, size, tracking), 19)
    h, w = mask.shape
    x, y = grid(w, h)
    u = np.clip((y-19)/(h-38), 0, 1) + .068*np.cos(x*.011-.4)
    gradient = palette(u, (0, .24, .41, .5, .66, .91, 1.06),
                       ((255, 231, 156), (255, 247, 210), (255, 206, 103),
                        (187, 104, 24), (228, 153, 40), (255, 226, 132), (186, 103, 30)))
    ridge = mask-np.roll(mask, 2, axis=0)
    metal = gradient + tint(ridge, (119, 142, 149))
    metal += tint(.83*np.cos(x*.035+y*.017)**14, (73, 53, 21))
    glow = blur(blur(mask, 8), 7)
    l, t = CX-w//2, middle-h//2
    view = canvas[t:t+h, l:l+w]
    view += tint(glow*strength, (144, 67, 8))
    shadow = np.roll(mask, 3, axis=0)
    view *= (1-.83*shadow)[..., None]
    view += (metal-view)*mask[..., None]


def ornament(canvas, y, offset, length):
    """An engraved line tapering to a four-point star at either end."""
    t = np.linspace(0, 1, length)
    for sign in (-1, 1):
        x = CX+sign*(offset+t*length)
        dust(canvas, x, y, tint(.73*np.sin(t*np.pi)**.6, GOLD), 1.7)
        dust(canvas, x, y+4, tint(.41*np.sin(t*np.pi)**.6, GOLD), 1.3)
        flare(canvas, x[0], y+2, 19, CREAM, .74, .1)
        flare(canvas, x[-1], y+2, 19, CREAM, .65, .1)


def title(canvas, credits):
    # Keep the stars visible through the spacious parts of the title.
    rgb = pygame.surfarray.array3d(canvas).transpose(1, 0, 2).astype(np.float32)
    y = np.arange(HEIGHT, dtype=np.float32)
    shade = smooth(438, 387, y)+smooth(1700, 1770, y)
    rgb *= (1-shade*.92)[:, None, None]
    halo(rgb, CX, 205, 398, 215, (35, 75, 121), .40)
    halo(rgb, CX, 358, 389, 78, (96, 37, 2), .23)
    # Repeat the sixfold crystal from the night sky above the title.
    u, v = crystal(1).T
    dust(rgb, CX+v*61, 141+u*61, (58, 134, 183), 1.46)
    flare(rgb, CX, 141, 71, ICE, .8)
    halo(rgb, CX, 141, 72, 72, BLUE, .16)
    ornament(rgb, 140, 78, 128)
    stamp(rgb, "THE CHRISTMAS", 49, 14, 274, .41)
    ornament(rgb, 273, 360, 85)
    stamp(rgb, "HOURGLASS", 120, 4, 360, .77)
    for x, y, strength in [(99, 316, .92), (339, 400, .56), (622, 315, .63), (950, 392, .8)]:
        flare(rgb, x, y, 46, CREAM, strength, .13)
        halo(rgb, x, y, 30, 25, GOLD, .23*strength)
    stamp(rgb, "WHEN TIME BECOMES MAGIC", 33, 7, 1771, .26)
    ornament(rgb, 1770, 396, 66)
    canvas.blit(surface(rgb), (0, 0))
    byline = "   /   ".join(credits)
    signature = font(23, bold=False).render(byline, True, "#dec69e")
    canvas.blit(signature, signature.get_rect(center=(CX, 1846)))
