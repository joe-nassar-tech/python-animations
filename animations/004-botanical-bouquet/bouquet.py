"""Botanical plates in a 1120 by 1400 drawing space. All curves are generated here."""

from math import pi, tau, sqrt
import random
import numpy as np
from numpy import cos, sin

LEAF, STEM, GOLD, DISK, SEED, ROSE, SILK, VIOLET, PAPER, POLLEN, BUD = range(11)
BLOOM_SPEED = 1.08
WRAP = 26.45
TIE = WRAP + 3.55
FINISH = TIE + 2.65

GOLDEN_ANGLE = pi * (3 - sqrt(5))


def unit(angle):
    return np.array([cos(angle), sin(angle)])


def bezier(t, a, b, c, d):
    s = 1 - t
    return s**3 * a + 3 * s * s * t * b + 3 * s * t * t * c + t**3 * d


class Garden:
    def __init__(self):
        self.rng = random.Random(404)
        self.vertices, self.faces, self.count = [], [], 0
        self.grids = {}

    def patch(self, shape, kind, start, span, root, light=1, mesh=(28, 10), curl=0.18):
        # A ribbon of vertices carries pigment, local coordinates and its own clock.
        if mesh not in self.grids:
            n, m = mesh
            u, v = np.meshgrid(
                np.linspace(0, 1, n + 1), np.linspace(-1, 1, m + 1), indexing="ij"
            )
            a = np.arange(u.size).reshape(u.shape)[:-1, :-1].ravel()
            indices = a[:, None] + np.array([0, m + 1, 1, m + 1, m + 2, 1])
            self.grids[mesh] = u, v, indices.astype("u4")
        u, v, indices = self.grids[mesh]
        x, y = shape(u, v)
        if kind not in (PAPER, SILK):
            start = (start - 5) / BLOOM_SPEED
            span /= BLOOM_SPEED
        values = np.broadcast_arrays(x, y, u, v, kind, light, start, span, *root, curl)
        self.vertices.append(np.stack(values, -1).reshape(-1, 11).astype("f4"))
        self.faces.append(indices + self.count)
        self.count += u.size

    def blade(
        self, base, tip, width, bend, kind, start, span, light=1, squash=1, root=None
    ):
        delta = np.subtract(tip, base)
        normal = np.array([-delta[1], delta[0]]) / np.linalg.norm(delta)

        def shape(u, v):
            arch = np.maximum(0, sin(pi * u))
            if kind in (VIOLET, POLLEN, BUD):
                radius = arch**0.48 * (0.56 + 0.84 * u)
            elif kind == STEM:
                radius = 1 - 0.52 * u
            elif kind == LEAF:
                radius = arch**0.92 * (1 + 0.12 * sin(tau * u))
            else:
                radius = arch**0.76 * (1.06 - 0.15 * u)
            offset = bend * arch * (0.6 + 0.7 * u) + width * v * radius
            t = u + 0.015 * arch * v * v
            return (
                base[0] + t * delta[0] + normal[0] * offset,
                base[1] + (t * delta[1] + normal[1] * offset) * squash,
            )

        small = kind in (STEM, POLLEN)
        self.patch(
            shape,
            kind,
            start,
            span,
            base if root is None else root,
            light,
            (18, 2) if small else (34, 12),
            0.07 if small else 0.31,
        )

    def leaf(self, base, tip, width, bend, time, light=1):
        self.blade(base, tip, width, bend, LEAF, time, 2.25, light)

    def stem(self, base, tip, width, bend, time, duration):
        self.blade(base, tip, width, bend, STEM, time, duration)

    def oval(self, center, length, radius, angle, kind, time, duration, light=1, squash=1):
        axis, normal = unit(angle), unit(angle + pi / 2)

        def shape(u, v):
            a = length * (2 * u - 1)
            b = radius * v * np.sqrt(np.maximum(0, 4 * u * (1 - u)))
            return (
                center[0] + axis[0] * a + normal[0] * b,
                center[1] + squash * (axis[1] * a + normal[1] * b),
            )

        self.patch(
            shape,
            kind,
            time,
            duration,
            center,
            light,
            (6, 2) if kind in (SEED, POLLEN) else (52, 8),
            0.52,
        )

    def sunflower(self, x, y, size, tilt, squash, time):
        center = np.array([x, y])
        axis, up = unit(tilt), unit(tilt + pi / 2)

        def project(p):
            return np.array(
                [
                    center[i] + size * (p[0] * axis[i] + p[1] * squash * up[i])
                    for i in (0, 1)
                ]
            )

        for layer, count in enumerate((21, 19)):
            for j in [*range(0, count, 2), *range(1, count, 2)]:
                angle = tau * (j + 0.46 * layer) / count + self.rng.uniform(-0.045, 0.045)
                direction = unit(angle)
                reach = self.rng.uniform(0.87, 1.053) - 0.055 * layer
                width = self.rng.uniform(0.124, 0.163)
                bend = self.rng.uniform(-0.12, 0.115)

                def petal(u, v):
                    arch = np.maximum(0, sin(pi * u))
                    across = bend * arch + v * width * arch**0.79 * (1.18 - 0.39 * u)
                    along = 0.24 + (reach - 0.24) * u + 0.014 * v * v * arch
                    return project(
                        [
                            direction[0] * along - direction[1] * across,
                            direction[1] * along + direction[0] * across,
                        ]
                    )

                phase = (j * 8 % count) / count
                self.patch(
                    petal,
                    GOLD,
                    time + 0.94 * phase + 0.36 * layer,
                    1.48,
                    center,
                    self.rng.uniform(0.83, 1.04) * (0.76 + 0.26 * layer),
                    curl=0.57,
                )
        self.oval(
            center, 0.388 * size, 0.389 * size * squash, tilt, DISK, time + 0.16, 1.05
        )
        for k in reversed(range(532)):
            angle = k * GOLDEN_ANGLE
            radius = sqrt(k / 532)
            seed = project(0.377 * radius * unit(angle))
            length = size * (0.008 + 0.016 * radius)
            self.oval(
                seed,
                length,
                0.64 * length,
                tilt + angle + 0.92 * (1 - radius),
                SEED,
                time + 1.15 + 1.95 * (1 - radius) + 0.08 * (k % 5),
                0.43,
                self.rng.uniform(0.55, 1.26),
                squash,
            )
        # The near rim curls over the lower edge of the disk.
        for j in range(4):
            angle = pi * 0.5 + (j - 1.5) * 0.32
            p, q = (
                project(unit(angle) * 0.37),
                project(unit(angle + 0.21) * (0.59 + 0.064 * sin(j * 4))),
            )
            self.blade(
                p,
                q,
                0.083 * size,
                0.027 * size,
                GOLD,
                time + 2.35 + j * 0.09,
                0.84,
                1,
                root=center,
            )

    def rose(self, x, y, size, lean, time):
        center = np.array([x, y])
        axis, down = unit(lean), unit(lean + pi / 2)

        def local(a, b):
            return np.array(
                [center[i] + size * (a * axis[i] + b * down[i]) for i in (0, 1)]
            )

        self.oval(local(0, 0.07), size * 0.9, size * 0.89, lean, ROSE, time, 1.25, 0.44)
        # Spiral bands have raised lips and a deep, cupped base.
        for j in range(22):
            radius = 0.95 * 0.879**j
            angle = -1.34 + j * 2.23 + sin(x) * 0.24
            arc = 1.52 + self.rng.uniform(-0.35, 0.32)

            def surface(u, v):
                a = angle + arc * v + 0.32 * (1 - u)
                lip = 1 - 0.235 * v + 0.09 * cos(pi * v) + 0.034 * sin(7 * v + j)
                r = radius * (0.18 + u * 0.82) * lip
                drop = radius * (1 - u) ** 1.4
                return local(
                    r * cos(a),
                    -0.24
                    + 0.63 * r * sin(a)
                    + drop
                    + 0.15 * radius
                    - 0.055 * radius * u * cos(pi * v),
                )

            self.patch(
                surface,
                ROSE,
                time + 0.12 * j,
                1.35,
                center,
                self.rng.uniform(0.8, 1.16),
                (18, 56),
                0.36,
            )
        # Each lip is a separate cubic. Inner and outer folds meet at the corners.
        lips = [
            [
                (-0.79, -0.48),
                (-1.14, -0.31),
                (-0.87, 0.66),
                (-0.05, 0.72),
                (-0.87, 0.33),
                (-0.63, 0.75),
            ],
            [
                (0.77, -0.56),
                (1.23, -0.16),
                (0.5, 0.72),
                (-0.28, 0.68),
                (0.99, 0.38),
                (0.49, 0.94),
            ],
            [
                (-0.98, -0.21),
                (-0.49, -0.08),
                (-0.84, 0.57),
                (0.42, 0.55),
                (-0.79, 0.79),
                (-0.34, 0.89),
            ],
            [
                (0.97, -0.28),
                (0.42, -0.09),
                (0.62, 0.5),
                (-0.61, 0.51),
                (0.84, 0.57),
                (0.34, 1.05),
            ],
            [
                (-0.62, -0.12),
                (-0.25, 0.14),
                (0.19, 0.07),
                (0.49, -0.19),
                (-0.46, 0.46),
                (0.21, 0.5),
            ],
            [
                (-0.67, 0.17),
                (-0.37, 0.02),
                (-0.1, 0.51),
                (0.69, 0.29),
                (-0.6, 0.71),
                (0.09, 0.95),
            ],
            [
                (0.74, 0.12),
                (0.72, 0.48),
                (-0.35, 0.23),
                (-0.61, 0.63),
                (0.67, 0.87),
                (-0.52, 1.19),
            ],
            [
                (-0.57, 0.71),
                (-0.66, 0.16),
                (0.5, 0.86),
                (0.59, 0.55),
                (-0.24, 1.14),
                (0.37, 0.98),
            ],
        ]
        for i, (a, b, c, d, p, q) in enumerate(lips):

            def cup(u, v):
                t = (v + 1) / 2
                return local(
                    *[
                        bezier(t, a[k], p[k], q[k], d[k]) * (1 - u)
                        + bezier(t, a[k], b[k], c[k], d[k]) * u
                        for k in (0, 1)
                    ]
                )

            self.patch(cup, ROSE, time + 0.6 + i * 0.19, 1.32, center, 1.14, (12, 40))

    def violet(self, x, y, radius, angle, time, bud=False, light=1):
        center = np.array([x, y])
        if bud:
            for i in (-1, 1, 0):
                direction = unit(angle + i * 0.34)
                self.blade(
                    center - radius * unit(angle),
                    center + radius * direction,
                    radius * 0.40,
                    i * radius * 0.25,
                    VIOLET if radius > 14 else BUD,
                    time + 0.18 * abs(i),
                    1,
                    light,
                )
            return
        for i in range(5):
            a = angle + tau * i / 5
            d = unit(a) * radius * self.rng.uniform(0.86, 1.14)
            self.blade(
                center,
                center + d,
                radius * 0.36,
                0.13 * radius,
                VIOLET,
                time + 0.15 * i,
                1,
                light,
                0.87,
            )
        for i in range(6):
            d = unit(angle + 0.58 * i) * radius * (0.22 + 0.17 * sin(i * 5) ** 2)
            self.blade(center, center + d, 0.9, 1.4, POLLEN, time + 0.75 + i * 0.075, 0.52)
            self.oval(center + d, 2.4, 1.7, angle, POLLEN, time + 1.13 + i * 0.075, 0.25)

    def spray(self, base, flowers, time, light=1):
        end = flowers[-1][:2]
        self.stem(base, end, 3.2, 0, time, 3.72)
        for i, (x, y, r) in enumerate(flowers):
            progress = i / len(flowers)
            joint = np.add(base, np.subtract(end, base) * progress * 0.82)
            start = time + progress * 3.35
            self.stem(joint, (x, y), 2.6, 12 * (-1) ** i, start, 0.95)
            self.violet(
                x,
                y,
                abs(r),
                np.arctan2(y - joint[1], x - joint[0]),
                start + 0.68,
                r < 0,
                light,
            )

    def fold(self, a, b, c, d, bow, time, light=1, kind=PAPER, duration=2):
        # Two quadratic edges define a sheet with a curved grain.
        def shape(u, v):
            t = 0.5 + 0.5 * v
            return [
                (1 - u) * ((1 - t) * a[k] + t * b[k])
                + u * ((1 - t) * c[k] + t * d[k])
                + 4 * u * (1 - u) * bow[k]
                for k in (0, 1)
            ]

        self.patch(
            shape, kind, time, duration, np.mean([a, b], axis=0), light, (36, 8), 0.08
        )

    def wrapper(self, front):
        for i, (a, b, c, d) in enumerate(
            [
                ((460, 1352), (532, 1373), (497, 1155), (545, 1158)),
                ((532, 1373), (599, 1350), (515, 1158), (566, 1154)),
                ((498, 1366), (570, 1368), (506, 1158), (552, 1152)),
                ((459, 1351), (522, 1311), (501, 1145), (544, 1157)),
                ((508, 1306), (579, 1317), (516, 1159), (549, 1160)),
            ]
        ):
            if front:
                continue
            self.fold(a, b, c, d, (-8, 0), WRAP + 0.16 * i, 0.75 + i * 0.065, duration=1.06)
        for i, (a, b, c, d, bow) in enumerate(
            [
                ((502, 1163), (553, 1150), (70, 846), (273, 786), (-52, -21)),
                ((523, 1160), (568, 1163), (800, 727), (1064, 774), (65, -18)),
                ((510, 1161), (571, 1156), (787, 837), (970, 905), (34, -26)),
                ((487, 1138), (547, 1153), (202, 988), (131, 875), (-22, -22)),
                ((501, 1155), (559, 1158), (307, 987), (542, 1049), (-22, -8)),
                ((523, 1155), (574, 1170), (764, 944), (901, 857), (24, -16)),
                ((521, 1158), (586, 1153), (811, 923), (970, 905), (16, -16)),
                ((467, 1132), (546, 1168), (311, 970), (443, 1039), (-20, -7)),
                ((510, 1160), (564, 1158), (690, 1001), (870, 925), (19, -23)),
                ((522, 1169), (559, 1165), (472, 1077), (648, 1009), (6, -21)),
                ((523, 1169), (547, 1164), (615, 1031), (693, 978), (17, -13)),
                ((492, 1150), (524, 1160), (313, 1037), (431, 1080), (-11, -12)),
            ]
        ):
            if front != (i >= 3):
                continue
            self.fold(a, b, c, d, bow, WRAP + 0.47 + i * 0.18, 0.82 + 0.097 * (i % 4), duration=1.10)

    def ribbon(self):
        knot = (530, 1165)
        for i, sign in enumerate([-1, 1]):

            def tail(u, v):
                t = u * (1 - 0.17 * (1 - abs(v)))
                return (
                    530 + sign * (bezier(t, 0, 66, 105, 119) + v * (11 + 13 * u)),
                    1165 + bezier(t, 0, 61, 67, 157) - 30 * v * u,
                )

            self.patch(tail, SILK, TIE + 0.78 + i * 0.15, 1.72, knot, 1, (44, 16), curl=1)

            def lining(u, v):
                return 530 + sign * (134 * u), 1164 + v * 20 * sin(pi * u) ** 0.7

            self.patch(lining, SILK, TIE + 0.26 + i * 0.12, 1.38, knot, 0.26, curl=2)
            for side in [0, 1]:

                def loop(u, v):
                    edge = 1 if not side else -1
                    x = bezier(u, 0, 39, 136, 138) + 7 * v * u
                    y = bezier(u, 0, 17 * edge, 61 * edge, 4) - 6 * u
                    w = 5 + 14 * u
                    return 530 + sign * x, 1166 + y + w * v

                self.patch(
                    loop,
                    SILK,
                    TIE + 0.26 + i * 0.12 + side * 0.08,
                    1.48,
                    knot,
                    0.50 + 0.58 * side,
                    (50, 16), curl=2,
                )
        self.oval(knot, 18, 15, pi / 2, SILK, TIE, 0.86)
        for j in (-1, 1):
            self.blade(
                (530 + 7 * j, 1181), (530 + 9 * j, 1150), 3, 2 * j, SILK, TIE + 0.37, 0.85, 0.76
            )

    def compose(self):
        self.wrapper(False)
        for i, (x, y) in enumerate(
            [
                (319, 235),
                (688, 316),
                (201, 475),
                (619, 528),
                (370, 335),
                (839, 420),
                (907, 413),
                (145, 632),
                (872, 601),
                (587, 850),
            ]
        ):
            arrival = [28, 24, 16, 18, 23, 20, 20, 11.4, 13, 9.3][i]
            self.stem(
                (527, 1091),
                (x, y),
                8,
                (-1) ** i * 63,
                5 + i * 0.17,
                arrival - 5 - i * 0.17,
            )
        for i, (x, y, t) in enumerate(
            [
                (294, 792, 8.7),
                (887, 663, 11),
                (219, 680, 11.6),
                (463, 716, 16.5),
                (332, 392, 28),
                (346, 495, 18),
                (776, 513, 20),
            ]
        ):
            self.stem(
                (526, 1089), (x, y), 5, 17 * (-1) ** i, 5.08 + i * 0.29, t - 5.08 - i * 0.29
            )
        for i, (a, b, w, k) in enumerate(
            [
                ((528, 1083), (188, 888), 61, 13),
                ((331, 805), (96, 880), 42, 23),
                ((284, 751), (9, 615), 44, -25),
                ((351, 646), (228, 207), 68, 22),
                ((462, 399), (376, 98), 43, 26),
                ((631, 477), (887, 194), 61, -28),
                ((785, 564), (1082, 386), 48, 40),
                ((767, 688), (1105, 737), 53, -42),
                ((668, 829), (1018, 823), 77, -34),
                ((646, 819), (747, 566), 43, 17),
                ((527, 1042), (439, 499), 63, -46),
                ((287, 778), (106, 501), 42, 27),
                ((639, 850), (831, 321), 61, -45),
                ((581, 621), (682, 190), 42, -45),
                ((493, 627), (110, 402), 58, -24),
                ((542, 402), (773, 311), 39, -41),
            ]
        ):
            self.leaf(a, b, w, k, 7.25 + (950 - b[1]) * 0.019, 0.96 if i < 10 else 0.64)
        self.leaf((464, 1011), (267, 838), 53, 28, 9, 0.69)
        self.leaf((571, 1070), (707, 830), 38, 42, 9.5, 0.79)
        self.leaf((419, 724), (268, 307), 52, 61, 17.2, 0.75)
        self.leaf((618, 581), (818, 338), 61, -16, 19.7, 0.71)
        self.spray(
            (346, 495),
            [
                (220, 332, 39),
                (164, 309, 37),
                (236, 273, 39),
                (128, 265, -14),
                (152, 244, -11),
            ],
            18,
            0.84,
        )
        self.spray(
            (776, 513),
            [
                (914, 325, 35),
                (969, 361, -14),
                (1007, 335, -19),
                (938, 274, -22),
                (992, 287, -12),
                (1010, 238, -13),
            ],
            20,
        )
        self.spray(
            (887, 663),
            [(1045, 601, 42), (1061, 560, -15), (1082, 536, -12), (1020, 532, -11)],
            11,
        )
        self.rose(178, 463, 111, -0.68, 17)
        self.rose(558, 195, 100, 0.05, 28.4)
        self.rose(893, 604, 141, 0.72, 13.65)
        self.sunflower(842, 425, 158, 0.64, 0.77, 20.75)
        self.spray(
            (332, 392),
            [
                (322, 202, 39),
                (222, 169, 44),
                (291, 134, 41),
                (243, 90, -22),
                (306, 87, -17),
                (277, 65, -12),
                (309, 39, -11),
            ],
            28.7,
        )
        self.spray(
            (622, 521),
            [
                (684, 376, 53),
                (665, 325, 48),
                (599, 277, -24),
                (723, 283, 31),
                (666, 222, 46),
                (738, 212, 33),
                (684, 159, -17),
                (751, 140, -15),
                (740, 104, -14),
            ],
            23.9,
        )
        self.sunflower(400, 373, 190, -0.4, 0.81, 23.8)
        self.rose(614, 532, 150, 0.04, 18.8)
        self.spray(
            (219, 680),
            [(63, 566, 38), (43, 503, -15), (82, 512, -16), (63, 441, -10)],
            11.6,
        )
        self.spray((294, 792), [(78, 793, 47), (37, 732, -12), (75, 725, -13)], 8.7)
        self.sunflower(249, 659, 177, -1.26, 0.9, 12.3)
        self.spray(
            (521, 1034),
            [
                (374, 950, 43),
                (279, 924, 44),
                (348, 866, 45),
                (310, 833, 39),
                (423, 736, 44),
                (400, 684, 38),
                (434, 651, 50),
            ],
            8.6,
        )
        self.sunflower(614, 818, 203, -0.14, 0.95, 9.6)
        self.spray(
            (463, 716),
            [
                (351, 610, 49),
                (412, 541, 51),
                (287, 529, 44),
                (245, 443, 43),
                (310, 424, -16),
                (302, 387, -20),
            ],
            16.5,
        )
        self.violet(382, 990, 31, -0.28, 12.2, light=0.75)
        self.violet(329, 834, 46, -0.55, 14.1, light=0.8)
        self.violet(410, 709, 45, -0.8, 15, light=0.71)
        self.wrapper(True)
        self.ribbon()
        # Anyone can buy flowers, but not everyone can turn lines of code into something beautiful.
        return np.concatenate(self.vertices), np.concatenate(self.faces)
