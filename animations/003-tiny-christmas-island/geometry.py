"""Small parametric mesh library. Y is up, +Z faces the audience."""
from functools import cache
from math import cos, sin, tau

import numpy as np

# Material numbers shared with shaders/toy.frag
PAINT, GOLD, SNOW, VELVET, GLASS, ICE, WOOD, LAMP, SKIN, HAIR, PINE, CRYSTAL = range(12)
WHITE = "ffffff"
HONEY = "ffad32"


def clamp(x):
    return max(0., min(1., x))


def ease(a, b, t):
    f = clamp((t-a)/(b-a))
    return f*f*(3-2*f)


def mix(a, b, t):
    return a + (b-a)*t


def pop(start, duration, t):
    x = clamp((t-start)/duration)-1
    return max(0, 1 + x*x*(2.6*x+1.6))


def move(x=0, y=0, z=0):
    return np.array(((1., 0, 0, x), (0, 1, 0, y), (0, 0, 1, z), (0, 0, 0, 1)))


def scale(x, y=None, z=None):
    return np.diag((x, x if y is None else y, x if z is None else z, 1.))


def turn(a):
    s, c = sin(a), cos(a)
    return np.array(((c, 0, s, 0), (0, 1, 0, 0), (-s, 0, c, 0), (0, 0, 0, 1.)))


def tilt(a):
    s, c = sin(a), cos(a)
    return np.array(((1., 0, 0, 0), (0, c, -s, 0), (0, s, c, 0), (0, 0, 0, 1)))


def roll(a):
    s, c = sin(a), cos(a)
    return np.array(((c, -s, 0, 0), (s, c, 0, 0), (0, 0, 1., 0), (0, 0, 0, 1)))


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1.e-10)


def point(matrix, x=0., y=0., z=0.):
    return (matrix @ (x, y, z, 1))[:3]


@cache
def rgb(code):
    return tuple((c/255)**2.2 for c in bytes.fromhex(code))


class Mesh:
    def __init__(self, positions, normals, faces):
        self.vertices = np.column_stack((np.reshape(positions, (-1, 3)),
                                         np.reshape(normals, (-1, 3)))).astype("f4")
        self.indices = np.asarray(faces, "u4").ravel()


def surface(grid, normals=None, flat=False, loop=True):
    """Connect adjacent rings. Supply analytic normals for poles and spheres."""
    rows, cols = grid.shape[:2]
    i = np.arange((rows-1)*cols).reshape(rows-1, cols)
    j = np.roll(i, -1, axis=1)
    if not loop:
        i, j = i[:, :-1], j[:, :-1]
    faces = np.stack((i, j, i+cols, j, j+cols, i+cols), axis=-1).reshape(-1, 3)
    if flat:
        return facets(grid.reshape(-1, 3)[faces])
    if normals is None:
        around = np.roll(grid, -1, axis=1)-np.roll(grid, 1, axis=1)
        if not loop:
            around[:, 0] = grid[:, 1]-grid[:, 0]
            around[:, -1] = grid[:, -1]-grid[:, -2]
        normals = unit(np.cross(around, np.gradient(grid, axis=0)))
    return Mesh(grid, normals, faces)


def facets(triangles):
    a, b, c = np.asarray(triangles).transpose(1, 0, 2)
    normal = unit(np.cross(b-a, c-a))
    return Mesh(triangles, normal.repeat(3, axis=0), np.arange(len(a)*3))


def rings(y, r, count):
    angle = np.arange(count)[None, :]*(tau/count)
    x, z = r*np.sin(angle), r*np.cos(angle)
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1)


@cache
def lathe(profile, count=64):
    y, r = np.array(profile).T[:, :, None]
    return surface(rings(y, np.maximum(.00001, r), count))


@cache
def ball(n=32):
    a = np.linspace(-np.pi/2, np.pi/2, n//2+1)[:, None]
    points = rings(np.sin(a), np.cos(a), n)
    return surface(points, points)


@cache
def hoop(radius, wire, n=48, sides=10):
    return lathe(tuple((wire*sin(t), radius+wire*cos(t))
                       for t in np.linspace(0, tau, sides+1)), n)


def spline(controls, steps=6):
    """Catmull-Rom interpolation of positions and optionally radii."""
    p = np.array([controls[0], *controls, controls[-1]], dtype=float)
    a, b, c, d = p[:-3], p[1:-2], p[2:-1], p[3:]
    t = np.arange(steps)[:, None]/steps
    t = t[None, ...]
    curve = b[:, None] + .5*t*((c-a)[:, None] + t*((2*a-5*b+4*c-d)[:, None]
                                                  + t*(3*b-a-3*c+d)[:, None]))
    return np.vstack((curve.reshape(-1, p.shape[1]), p[-1]))


def tube(points, radii, sides=10, axis=(1, 0, 0)):
    """Sweep a soft taper along a curve, keeping its cross section upright."""
    data = np.array(points)
    tangent = unit(np.gradient(data, axis=0))
    v = unit(np.cross(tangent, axis))
    u = np.cross(v, tangent)
    a = np.arange(sides)[:, None]*(tau/sides)
    normal = u[:, None]*np.cos(a) + v[:, None]*np.sin(a)
    profile = np.maximum(.00001, np.asarray(radii).reshape(-1, 1, 1))
    return surface(data[:, None]+profile*normal)


@cache
def stroke(controls, steps=5, sides=10, axis=(0, 0, 1)):
    curve = spline(controls, steps)
    return tube(curve[:, :3], curve[:, 3], sides, axis)


def between(a, b, radius):
    """Place a unit cylinder between two points."""
    d = np.subtract(b, a)
    w = np.hypot(d[0], d[2])
    return (move(*a) @ turn(np.arctan2(d[0], d[2])) @ tilt(np.arctan2(w, d[1]))
            @ scale(radius, np.linalg.norm(d), radius))


ROD = lathe(((0, 0), (0, .99), (.01, 1), (.99, 1), (1, .99), (1, 0)), 12)


class Scene:
    """Collect instances of the same mesh for a single draw call."""
    def __init__(self):
        self.groups = {}
        self.particles = []
        self.feet = []
        self.temporary = set()

    def add(self, mesh, matrix, color, material=PAINT, power=0., *, dynamic=False):
        if dynamic:
            self.temporary.add(mesh)
        data = self.groups.setdefault(mesh, [])
        data.append((*matrix[:3].flat, *rgb(color), material, power))

    def oval(self, matrix, center, size, color, material=PAINT, power=0., n=32):
        shape = scale(*size) if isinstance(size, tuple) else scale(size)
        self.add(ball(n), matrix @ move(*center) @ shape, color, material, power)

    def line(self, matrix, a, b, radius, color, material=PAINT, power=0.):
        self.add(ROD, matrix @ between(a, b, radius), color, material, power)

    def spark(self, p, size, color="ffe595", power=1., rays=0., screen=False):
        if size > 0 and power > .00001:
            self.particles.append((*p, size, *rgb(color), power, rays, float(screen)))
