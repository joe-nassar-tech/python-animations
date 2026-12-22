"""Arc-length pen strokes with a moving white nib and a cooling trail of sparks."""
import numpy as np

from ascii_light import TAU, WHITE, CREAM, smooth, tint, flare, halo, dust


def fraction(time, start, end):
    """A uniform drawing speed between the two cues."""
    return min(1., max(0., (time-start)/(end-start)))


def sample_path(points, count):
    points = np.asarray(points, np.float32)
    distance = np.r_[0., np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    ticks = np.linspace(0, distance[-1], count)
    return np.stack([np.interp(ticks, distance, axis) for axis in points.T], axis=1)


def nib(canvas, x, y, color, strength, radius=34):
    halo(canvas, x, y, radius*.76, radius*.76, color, .5*strength)
    flare(canvas, x, y, radius*1.7, color, strength, .24)
    flare(canvas, x, y, radius*.8, WHITE, strength*1.23, 1.02)


def stroke(canvas, points, time, start, end, color=CREAM, radius=32, linger=.32):
    """Trace a path in drawing order. Shards continue moving after the tip passes."""
    if time < start or time > end+linger:
        return
    duration = end-start
    path = np.asarray(points, dtype=np.float32)
    length = np.linalg.norm(np.diff(path, axis=0), axis=1).sum()
    path = sample_path(path, max(14, int(length)+1))
    t = (time-start)/duration
    age = (t-np.linspace(0, 1, len(path)))*duration
    visible = (age >= 0) & (age < linger)
    trail = path[visible]
    cooling = 1-age[visible]/linger
    gain = cooling**2
    dust(canvas, *trail.T, tint(1.39*gain, color), 2.48)
    strength = smooth(end+linger*.6, end, time)
    x, y = path[min(len(path)-1, round(t*(len(path)-1)))]
    nib(canvas, x, y, color, strength, radius)

    # Fixed launch points and velocities keep the trail coherent across frames.
    index = np.flatnonzero(visible)
    direction = index*2.39996
    spread = radius*(1-cooling)*(.82+.69*np.cos(5.71*index))
    particles = trail + np.column_stack((np.cos(direction), np.sin(direction)))*spread[:, None]
    dust(canvas, *particles.T, tint(2.2*cooling**1.5, color), 1.55)


def burst(canvas, x, y, age, color=CREAM, extent=100):
    """A radial shower with different velocities and a small gravitational drop."""
    if not 0 <= age < 1:
        return
    k = np.arange(185)
    angle = TAU*k*.618033989
    distance = extent*(1-(1-age)**3)*(.59+.38*np.sin(k*8.12))
    px = x+distance*np.cos(angle)
    py = y+distance*np.sin(angle)+extent*.28*age**2
    power = (.6+.46*np.sin(k*2.36))*(1-age)**2
    dust(canvas, px, py, tint(3.1*power, color), 2.14)
    flare(canvas, x, y, extent, color, 1.56*(1-age)**5, age*.43)
