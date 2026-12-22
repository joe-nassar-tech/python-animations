"""Light field, geometric brushes and the ASCII compositor. Units are output pixels."""
from functools import lru_cache
import math
import os

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
import pygame

WIDTH, HEIGHT = 1080, 1920
CX, CY = WIDTH // 2, HEIGHT // 2
TAU = math.tau
BLUE = (76, 187, 255)
ICE = (181, 245, 255)
GOLD = (255, 179, 59)
CREAM = (255, 239, 175)
WHITE = (255, 255, 255)


def field(width, height):
    return np.zeros((height, width, 3), dtype=np.float32)


def grid(width, height):
    """Broadcastable x and y coordinates in drawing order."""
    return np.arange(width, dtype=np.float32)[None, :], np.arange(height, dtype=np.float32)[:, None]


def smooth(a, b, x):
    u = np.clip((x-a)/(b-a), 0, 1)
    return u*u*(3-2*u)


def tint(value, color):
    return np.asarray(value, np.float32)[..., None] * np.asarray(color, np.float32)


def palette(values, stops, colors):
    return np.stack([np.interp(values, stops, c) for c in zip(*colors)], -1).astype(np.float32)


def surface(rgb):
    return pygame.surfarray.make_surface(np.clip(rgb, 0, 255).astype("uint8").swapaxes(0, 1))


def patch(canvas, x, y, rx, ry):
    """Clipped view and grid relative to the brush center."""
    h, w = canvas.shape[:2]
    left, right = max(0, math.floor(x-rx)), min(w, math.ceil(x+rx)+1)
    top, bottom = max(0, math.floor(y-ry)), min(h, math.ceil(y+ry)+1)
    view = canvas[top:max(top, bottom), left:max(left, right)]
    u, v = grid(view.shape[1], view.shape[0])
    return view, u + (left-x), v + (top-y)


def polygon(canvas, points, color, width=0, alpha=1, add=False):
    """Rasterize just the coverage, preserving highlights brighter than white."""
    points = np.rint(points).astype(np.int32)
    l, t = points.min(axis=0) - width
    r, b = points.max(axis=0) + width + 1
    l, t = max(0, l), max(0, t)
    r, b = min(canvas.shape[1], r), min(canvas.shape[0], b)
    if r <= l or b <= t:
        return
    stamp = pygame.Surface((r-l, b-t), depth=8)
    vertices = (points - [l, t]).tolist()
    if width:
        pygame.draw.lines(stamp, 1, False, vertices, width)
    else:
        pygame.draw.polygon(stamp, 1, vertices)
    mask = pygame.surfarray.pixels2d(stamp).T.astype(bool)
    view = canvas[t:b, l:r]
    if add:
        view[mask] += np.asarray(color)*alpha
    elif alpha == 1:
        view[mask] = color
    else:
        view[mask] += (np.asarray(color)-view[mask])*alpha


def oval(canvas, x, y, rx, ry, color, alpha=1):
    view, u, v = patch(canvas, x, y, rx+1, ry+1)
    cover = np.clip((1-(u/rx)**2-(v/ry)**2)*min(rx, ry)*.65+.5, 0, 1)
    view += (np.asarray(color, np.float32)-view)*(cover*alpha)[..., None]


def halo(canvas, x, y, rx, ry, color, strength=1):
    view, u, v = patch(canvas, x, y, rx*2.4, ry*2.4)
    view += tint(np.exp(-((u/rx)**2+(v/ry)**2))*strength, color)


def flare(canvas, x, y, radius, color, strength=1, angle=0.0):
    """An optical glint with a tight core and four tapered rays."""
    if strength < .01:
        return
    view, u, v = patch(canvas, x, y, radius+2, radius+2)
    c, s = math.cos(angle), math.sin(angle)
    a, b = abs(u*c-v*s), abs(v*c+u*s)
    d = np.sqrt(u*u+v*v)/radius
    rays = np.exp(-np.minimum(a, b)/(1+radius*.022))
    power = (3.8*rays+.4)*np.maximum(1-d, 0)**3 + 2.3*np.exp(-90*d*d)
    view += tint(power*strength, color)


def dust(canvas, x, y, colors, radius=1.3):
    """Deposit subpixel particles with a separable tent kernel."""
    h, w = canvas.shape[:2]
    x, y = np.broadcast_arrays(x, y)
    x, y = x.ravel(), y.ravel()
    colors = np.broadcast_to(np.asarray(colors, np.float32), (len(x), 3))
    ix, iy = np.floor(x).astype(np.int32), np.floor(y).astype(np.int32)
    n = math.ceil(radius)
    inside = (ix >= n) & (iy >= n) & (ix < w-n) & (iy < h-n)
    ix, iy = ix[inside], iy[inside]
    fx, fy = x[inside]-ix, y[inside]-iy
    color = colors[inside]
    for j in range(1-n, n+1):
        wy = np.maximum(0, 1-abs(fy-j)/radius)
        for i in range(1-n, n+1):
            weight = wy*np.maximum(0, 1-abs(fx-i)/radius)
            np.add.at(canvas, (iy+j, ix+i), color*weight[:, None])


def bezier(a, b, c, d, count=60):
    t = np.linspace(0, 1, count, dtype=np.float32)[:, None]
    return (1-t)**3*a + 3*t*(1-t)**2*b + 3*t*t*(1-t)*c + t**3*d


@lru_cache(maxsize=32)
def font(size, serif=False, bold=True):
    pygame.font.init()
    names = "dejavuserif,georgia,timesnewroman" if serif else "dejavusansmono,consolas,menlo,monospace"
    return pygame.font.Font(pygame.font.match_font(names, bold=bold), size)


def lettering(text, size, tracking):
    """An inscription mask sampled by the same ASCII pass as the gold."""
    face = font(size, serif=True)
    glyphs = [face.render(ch, True, "white") for ch in text]
    width = sum(g.get_width() for g in glyphs)+tracking*(len(text)-1)
    strip = pygame.Surface((width, face.get_height()+8))
    x = 0
    for glyph in glyphs:
        strip.blit(glyph, (x, 0))
        x += glyph.get_width()+tracking
    coverage = pygame.surfarray.array3d(strip)[:, :, 0].T
    y, x = np.nonzero(coverage)
    return coverage[y.min():y.max()+1, x.min():x.max()+1].astype(np.float32)/255


def blur(rgb, radius):
    for axis in (0, 1):
        pad = [(0, 0)]*rgb.ndim
        pad[axis] = (radius+1, radius)
        total = np.cumsum(np.pad(rgb, pad), axis=axis, dtype=np.float32)
        side = 2*radius+1
        if axis == 0:
            rgb = (total[side:]-total[:-side])/side
        else:
            rgb = (total[:, side:]-total[:, :-side])/side
    return rgb


class ASCII:
    """Fit glyphs to the direction of each edge, then diffuse the emitted light."""
    cw, ch = 5, 8

    def __init__(self, width=WIDTH, height=HEIGHT):
        self.size = width, height
        self.cols, self.rows = width//self.cw, height//self.ch
        assert width % self.cw == height % self.ch == 0
        codes = r"/\|_-:=+^<>vT()[]Y7LJ*#@%MVH8&WX$ao013xt?;~!.,'" + '"'
        self.chars = codes
        masks = []
        for c in codes:
            tile = pygame.Surface((self.cw, self.ch))
            glyph = font(9).render(c, True, "white")
            tile.blit(glyph, ((self.cw-glyph.get_width())//2, -2))
            masks.append(pygame.surfarray.array3d(tile)[:, :, 0].T)
        self.atlas = np.stack(masks).astype(np.float32)/255.
        shapes = self.atlas.reshape(len(codes), -1)
        shapes = shapes - shapes.mean(1)[:, None]
        self.match = (shapes / np.maximum(.4, np.linalg.norm(shapes, axis=1))[:, None]).T.copy()
        rng = np.random.default_rng(2412)
        self.base = np.array([[codes.index(c) for c in word] for word in
                             (".,:!'~*+", "oxt+0?%a", "8H#&M@WX")])[:, rng.integers(8, size=self.rows*self.cols)]
        self.atlas = np.power(self.atlas, .77).reshape(len(codes), -1)

    def draw(self, image):
        rows, cols, h, w = self.rows, self.cols, self.ch, self.cw
        # Correlation with glyph strokes catches sloping glass and pine needles.
        cells = image.reshape(rows, h, cols, w, 3).transpose(0, 2, 1, 3, 4).reshape(-1, w*h, 3)
        lum = cells[:, :, 0]*.32 + cells[:, :, 1]*.5 + cells[:, :, 2]*.18
        peak = lum.max(1)
        low = lum.min(1)
        contrast = (peak-low)/(peak+12)
        letters = self.base[1].copy()
        dim, bright = peak < 50, peak > 147
        letters[dim], letters[bright] = self.base[0, dim], self.base[2, bright]
        edge = (contrast > .35) & (peak > 15)
        letters[edge] = np.argmax(lum[edge] @ self.match, axis=1)
        mask = self.atlas[letters]
        # Each character picks up a little of the brightest light in its cell.
        lit = np.einsum("ij,ijk->ik", lum, cells) / (lum.sum(1)+1)[:, None]
        emission = cells*.79 + lit[:, None, :]*.21
        ink = emission * (.29 + 1.55*mask[..., None])
        ink = ink.reshape(rows, cols, h, w, 3).transpose(0, 2, 1, 3, 4).reshape(image.shape)
        # Two scales of halation, computed at character resolution.
        light = lit.reshape(rows, cols, 3)
        hot = light * smooth(38, 260, peak).reshape(rows, cols, 1)
        hot = np.minimum(hot, 570)
        glow = .18*blur(hot, 1) + .20*blur(blur(hot, 4), 4)
        aura = pygame.transform.smoothscale(surface(glow), self.size)
        result = surface(ink)
        result.blit(aura, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        return result
