"""PASGT-pattern combat helmet (Polish wz.2005, the US PASGT shape) with its cloth cover.

Stage 1: the high source of the shell under its cover, as one solid skin, matched to a
reference model with tools/modelstudy.py. Stage 2 (suspension, chinstrap, band, low mesh, bake,
QA, export) builds on skin("low") and the same surface functions.

Reference (measured, never copied): "PASGT helmet" (helm_wz2005.fbx) by miloko73, CC0,
part Sphere.001:0 (cover and shell are one solid skin there). Study in
out/armour/study/helm_wz2005_shell/ (report.md, sections.json). Shapes here are numbers taken
from it: MERIDIANS below are its outer profile in vertical half-planes through the crown axis.

Frame used in this file: millimetres, X to the wearer's right, Y forward, Z up (the modelstudy
frame). P() turns that into game axes (up +Y, forward -Z), so in Blender the front is +Y.

    blender -b --factory-startup --python-exit-code 1 --python armour/helmets/pasgt/build.py -- --out-dir out --tag v1
"""
import argparse
import json
import math
import os
import struct
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'lib')))
import kit_common as kc

kc.ITEM_DIR = os.path.dirname(os.path.abspath(__file__))
kc.category("armour")

NAME = "pasgt_helmet"
MM = 0.001
WIP = os.path.join(kc.ROOT, "out", "armour", NAME + "_wip.blend")

# Crown axis: the vertical line through the apex, x 0, y +11.4 (sagittal outer_profile centre).
AXIS_Y = 11.4

# Outer profile of the reference skin in the half-plane at azimuth PHI (degrees from the front,
# +Y, towards the right, +X; the helmet is mirror-symmetric), as (r from the crown axis, z) in mm
# at these fractions of the arc length from the apex to the outer rim corner. Measured from
# helm_wz2005.fbx Sphere.001:0 (meridian half-plane sections, out/armour/scratch/meridians.py).
# Rim height along the length (y slices): flat at z -90.7 from the back to y +10, then the ear
# cut and brow: z -87.5 at y 22, -74 at 45, -45 at 67, -27 at 89, -16 at 111, -5 at 134.
ARC = [0, .1, .2, .3, .4, .5, .6, .7, .78, .85, .9, .94, .97, 1]
MERIDIANS = {
    0: [(0.0, 100.0), (19.1, 99.1), (37.7, 96.5), (55.8, 91.5), (72.5, 82.6), (87.1, 70.7), (99.9, 56.8), (111.2, 41.7), (120.0, 29.4), (127.3, 18.4), (131.7, 10.0), (132.2, 3.1), (128.8, -1.0), (124.1, -4.2)],
    10: [(0.0, 100.0), (18.7, 99.1), (37.4, 96.5), (55.6, 91.3), (72.3, 82.5), (87.0, 70.5), (99.7, 56.5), (110.8, 41.0), (119.3, 28.5), (126.1, 17.2), (130.3, 8.7), (130.7, 1.6), (127.3, -2.6), (122.6, -5.8)],
    20: [(0.0, 100.0), (18.6, 99.0), (37.3, 96.2), (55.4, 90.5), (72.0, 81.3), (86.4, 69.0), (99.0, 54.6), (109.7, 38.9), (117.8, 26.0), (123.8, 14.2), (127.6, 5.4), (128.1, -1.7), (124.8, -6.0), (120.1, -9.2)],
    30: [(0.0, 100.0), (18.7, 99.0), (37.6, 95.6), (55.7, 89.1), (72.1, 79.0), (86.2, 65.8), (98.2, 50.7), (108.7, 34.5), (116.8, 21.3), (122.7, 9.2), (126.3, 0.2), (125.5, -7.1), (122.1, -11.4), (117.3, -14.8)],
    40: [(0.0, 100.0), (18.9, 98.9), (38.2, 94.8), (56.4, 87.3), (72.5, 76.0), (86.1, 61.7), (97.4, 45.6), (107.2, 28.4), (114.9, 14.6), (121.9, 2.6), (124.5, -6.8), (123.1, -14.3), (119.5, -18.7), (114.7, -22.1)],
    50: [(0.0, 100.0), (19.6, 98.7), (39.2, 93.9), (57.3, 85.3), (72.9, 72.7), (86.0, 57.4), (96.6, 40.3), (105.4, 22.1), (112.8, 7.9), (118.5, -5.0), (122.6, -14.2), (122.7, -21.9), (119.3, -26.5), (114.3, -29.9)],
    60: [(0.0, 100.0), (20.6, 98.4), (41.0, 92.5), (59.5, 81.9), (75.0, 67.3), (87.4, 50.1), (96.7, 31.0), (103.1, 10.7), (109.5, -5.0), (115.6, -18.7), (119.0, -28.7), (118.4, -36.9), (114.9, -41.8), (109.9, -45.8)],
    70: [(0.0, 100.0), (22.5, 97.5), (44.5, 89.6), (63.8, 76.4), (79.7, 59.1), (91.5, 38.8), (98.8, 16.5), (105.3, -6.0), (112.8, -23.2), (117.0, -39.2), (119.7, -50.6), (117.9, -59.7), (113.9, -65.1), (108.5, -69.6)],
    80: [(0.0, 100.0), (23.2, 97.0), (45.5, 88.3), (64.9, 74.2), (80.6, 56.1), (91.3, 34.6), (97.9, 11.5), (105.4, -11.2), (112.4, -29.1), (115.9, -45.6), (118.2, -57.4), (119.4, -66.9), (120.3, -74.0), (117.1, -80.4)],
    90: [(0.0, 100.0), (23.6, 96.6), (46.4, 87.3), (66.2, 72.6), (81.8, 53.5), (92.1, 31.2), (98.6, 7.3), (107.6, -15.6), (113.6, -34.4), (116.9, -51.3), (118.7, -63.6), (119.9, -73.4), (119.9, -80.8), (116.9, -87.3)],
    100: [(0.0, 100.0), (24.6, 96.3), (47.5, 86.8), (67.6, 72.2), (83.2, 53.0), (93.7, 30.4), (100.3, 6.4), (109.7, -16.6), (115.2, -35.6), (117.9, -52.8), (119.1, -65.3), (120.0, -75.2), (120.1, -82.7), (116.2, -88.7)],
    110: [(0.0, 100.0), (24.7, 96.3), (47.8, 87.0), (68.3, 72.6), (84.3, 53.5), (95.1, 30.9), (101.9, 6.8), (111.3, -16.4), (116.9, -35.4), (119.6, -52.8), (120.6, -65.3), (121.1, -75.3), (120.9, -82.8), (116.6, -88.7)],
    120: [(0.0, 100.0), (24.9, 96.4), (48.4, 87.4), (69.4, 73.4), (86.2, 54.8), (97.5, 32.2), (104.8, 8.0), (113.8, -15.6), (119.1, -34.8), (121.3, -52.4), (121.9, -65.0), (122.4, -75.2), (122.2, -82.7), (118.0, -88.7)],
    130: [(0.0, 100.0), (25.3, 96.6), (49.3, 88.1), (70.9, 74.5), (88.8, 56.3), (100.9, 33.9), (108.7, 9.5), (117.2, -14.6), (122.2, -34.2), (123.7, -52.1), (123.8, -64.9), (123.9, -75.1), (123.6, -82.8), (119.1, -88.7)],
    140: [(0.0, 100.0), (25.6, 96.8), (50.3, 88.7), (72.7, 75.8), (91.5, 58.0), (104.9, 35.9), (113.2, 11.3), (121.1, -13.5), (125.6, -33.5), (126.6, -51.7), (126.3, -64.7), (126.0, -75.1), (125.6, -82.9), (120.8, -88.7)],
    150: [(0.0, 100.0), (26.0, 97.0), (51.2, 89.4), (74.3, 76.9), (94.0, 59.6), (108.6, 37.8), (117.3, 12.9), (124.9, -12.3), (128.8, -32.9), (129.4, -51.3), (128.9, -64.5), (128.3, -75.0), (127.9, -82.9), (122.9, -88.7)],
    160: [(0.0, 100.0), (26.4, 97.2), (52.0, 90.0), (75.8, 78.0), (96.3, 61.0), (112.0, 39.6), (121.4, 14.6), (128.1, -11.2), (131.2, -32.2), (131.7, -50.9), (131.1, -64.3), (130.4, -74.9), (129.9, -82.9), (124.8, -88.7)],
    170: [(0.0, 100.0), (26.6, 97.3), (52.7, 90.4), (76.9, 78.7), (98.0, 62.1), (114.4, 40.9), (124.5, 16.0), (130.3, -10.3), (132.7, -31.7), (132.9, -50.6), (132.4, -64.1), (131.8, -74.9), (131.5, -82.9), (126.2, -88.7)],
    180: [(0.0, 100.0), (26.8, 97.4), (52.9, 90.6), (77.3, 79.0), (98.6, 62.5), (115.3, 41.4), (125.7, 16.5), (130.9, -10.0), (133.1, -31.5), (133.4, -50.5), (133.0, -64.0), (132.5, -74.8), (132.2, -82.9), (126.9, -88.7)],
}

# Wall, outer face of the cover to the inner face of the shell. The cover wraps the rim and
# tucks TUCK mm up the inside, so the wall is a cloth layer thicker there, with a hem at its edge.
WALL = 8.8
WALL_TUCK = 10.0
TUCK = 16.0
HEM = 0.6
# The outer face stops at ARC 0.97, before the reference's own rim chamfer (the last 6 mm, where
# the outline turns in to the flat underside); a rolled bead ROLL mm deep and the wall wide
# replaces that chamfer and comes down to the reference's rim height.
RIM_T = 0.97
ROLL = 8.6

# Cover seams (Sphere.001:1, :2): a welt each side where the centre panel is sewn on, near the
# plane x = +-62 (57.5 at the brow and nape), over the crown from rim to rim and tucked inside.
# A cord 2.4 mm across, standing about 2 mm proud.
SEAM_X, SEAM_PINCH = 62.4, 5.0
SEAM_R, SEAM_OUT = 1.2, 0.85
SEAM_TUCK = 12.0   # how far up the inside the seam runs, mm

# Cloth (high source only, all well inside a 3 mm bake cage): the cover gathers into radial
# puckers where it wraps the rim, wrinkles fan out from the seams, and it is not quite taut.
GATHER, GATHER_WAVES, GATHER_REACH = 0.45, 44, 9.0
FAN, FAN_PITCH, FAN_REACH = 0.35, 16.0, 7.0
SLACK = 0.25

DETAIL = {
    # around, outer rows (apex excluded), roll rows, inner tuck rows (arc mm from the rim),
    # inner rows above the tuck
    "high": dict(around=288, outer=[k / 96 for k in range(1, 97)], roll=12,
                 tuck=[0, 1, 2.5, 4.5, 7, 10, 13, 14.5, 15.5, 16.5, 17.5, 19, 21, 24], inner=36),
    "low": dict(around=64, outer=[.12, .24, .36, .48, .6, .7, .78, .85, .9, .94, .97, 1], roll=4,
                tuck=[0, 13, 16, 18, 22], inner=6),
}


def P(x, y, z):
    """Study frame (mm, X right, Y forward, Z up) to Blender, in game axes."""
    return kc.game(x * MM, z * MM, -y * MM)


def _hermite(xs, ys, x, start=None):
    """Piecewise cubic through (xs, ys), finite-difference tangents, clamped at the ends; start
    overrides the first tangent."""
    n = len(xs)
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    i = max(k for k in range(n - 1) if xs[k] <= x)

    def slope(k):
        if k == 0 and start is not None:
            return start
        a, b = max(k - 1, 0), min(k + 1, n - 1)
        return (ys[b] - ys[a]) / (xs[b] - xs[a])

    h = xs[i + 1] - xs[i]
    s = (x - xs[i]) / h
    h00, h10 = 2 * s ** 3 - 3 * s ** 2 + 1, s ** 3 - 2 * s ** 2 + s
    h01, h11 = -2 * s ** 3 + 3 * s ** 2, s ** 3 - s ** 2
    return h00 * ys[i] + h10 * h * slope(i) + h01 * ys[i + 1] + h11 * h * slope(i + 1)


_PHIS = sorted(MERIDIANS)
_KNOTS = [-_PHIS[1]] + _PHIS + [360 - _PHIS[-2]]      # mirrored either side of 0 and 180


def meridian(phi):
    """The outer profile knots, (r, z) at ARC, at any azimuth (degrees)."""
    a = phi % 360.0
    a = 360.0 - a if a > 180.0 else a
    rows = [MERIDIANS[abs(k) if k <= 180 else 360 - k] for k in _KNOTS]
    return [(_hermite(_KNOTS, [row[i][0] for row in rows], a),
             _hermite(_KNOTS, [row[i][1] for row in rows], a)) for i in range(len(ARC))]


class Meridian:
    """One azimuth: the outer surface point at arc fraction t, its normal and arc length."""

    def __init__(self, phi):
        self.phi = phi
        self.knots = meridian(phi)
        self.sin, self.cos = math.sin(math.radians(phi)), math.cos(math.radians(phi))
        pts = [self.rz(RIM_T * k / 200) for k in range(201)]
        self.length = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))

    def rz(self, t):
        # z leaves the apex level (the crown axis is the top of the dome): with the one-sided
        # difference there it left as a shallow cone, a kink that lit up as a V ahead of the apex.
        r = _hermite(ARC, [k[0] for k in self.knots], t)
        z = _hermite(ARC, [k[1] for k in self.knots], t, start=0.0)
        return r, z

    def point(self, t):
        r, z = self.rz(t)
        return Vector((r * self.sin, AXIS_Y + r * self.cos, z))


_CACHE = {}


def column(phi):
    if phi not in _CACHE:
        _CACHE[phi] = Meridian(phi)
    return _CACHE[phi]


def outer(phi, t):
    return column(phi).point(t)


def normal(phi, t):
    """Outward normal of the outer surface (numerical)."""
    if t <= 1e-6:
        return Vector((0, 0, 1))
    e, d = 0.002, 0.25
    ta, tb = max(t - e, 0.0), min(t + e, 1.0)
    dt = outer(phi, tb) - outer(phi, ta)
    dp = outer(phi + d, t) - outer(phi - d, t)
    n = dp.cross(dt)
    n.normalize()
    return n


def tangent(phi, t):
    """Unit tangent down the meridian (towards the rim)."""
    ta, tb = max(t - 0.002, 0.0), min(t + 0.002, 1.0)
    v = outer(phi, tb) - outer(phi, ta)
    v.normalize()
    return v


def smoothstep(a, b, x):
    s = max(0.0, min(1.0, (x - a) / (b - a)))
    return s * s * (3 - 2 * s)


def wall(s):
    """Wall thickness at arc distance s (mm) from the rim, on the inside: the tuck, its hem."""
    hem = HEM * math.exp(-((s - TUCK + 0.8) / 0.9) ** 2)
    return WALL + (WALL_TUCK - WALL) * (1 - smoothstep(TUCK - 0.5, TUCK + 0.8, s)) + hem


def pucker(phi, u, p):
    """Cloth displacement (mm, along the skin normal) at (phi, u), skin point p."""
    length = column(phi).length
    s = (1.0 - u) * length if u <= 1.0 else (0.0 if u <= 2.0 else (u - 2.0) * length)
    a = math.radians(phi)
    d = GATHER * math.exp(-s / GATHER_REACH) * (0.6 + 0.4 * math.sin(5 * a + 1.0)) * \
        math.sin(GATHER_WAVES * a + 1.3 * math.sin(7 * a))
    if u <= 1.0:
        off = abs(abs(p.x) - seam_x(p.y))
        along = math.atan2(p.z + 40.0, p.y - AXIS_Y) * 130.0
        phase = 0.0 if p.x > 0 else 1.7
        d += FAN * math.exp(-off / FAN_REACH) * (1 - math.exp(-off / 1.5)) * \
            math.sin(2 * math.pi * (along + 0.5 * off) / FAN_PITCH + phase)
        d += SLACK * math.sin(p.x / 23 + 0.7) * math.sin(p.y / 29) * math.sin(p.z / 19 + 1.1) * u
    return d


def skin_frame(phi, u, cloth=False):
    """Point and outward normal (study mm) anywhere on the closed skin, by one parameter u down
    the meridian at azimuth phi: 0..1 the outer face (arc fraction from the apex), 1..2 round the
    rolled rim, 2..3 back up the inside (arc fraction from the rim). cloth adds the puckers."""
    if cloth:
        p, n = skin_frame(phi, u)
        return p + n * pucker(phi, u, p), n
    if u <= 1.0:
        return outer(phi, u * RIM_T), normal(phi, u * RIM_T)
    if u <= 2.0:
        a = math.pi * (u - 1.0)
        A, N, T = outer(phi, RIM_T), normal(phi, RIM_T), tangent(phi, RIM_T)
        half = WALL_TUCK / 2
        p = A - N * half + N * half * math.cos(a) + T * ROLL * math.sin(a)
        n = N * ROLL * math.cos(a) + T * half * math.sin(a)
        n.normalize()
        return p, n
    length = column(phi).length
    s = (u - 2.0) * length
    t = max(1.0 - s / length, 0.0) * RIM_T
    n = normal(phi, t)
    return outer(phi, t) - n * wall(s), -n


def skin_rows(detail, phi):
    """The u of every row of the skin grid at azimuth phi (same count at every azimuth)."""
    cfg = DETAIL[detail]
    length = column(phi).length
    rows = list(cfg["outer"])
    rows += [1.0 + k / cfg["roll"] for k in range(1, cfg["roll"])]
    rows += [2.0 + s / length for s in cfg["tuck"]]
    top = cfg["tuck"][-1] + 4.0
    rows += [2.0 + (top + (length - top) * (1 - k / (cfg["inner"] + 1))) / length
             for k in range(cfg["inner"], 0, -1)]
    return rows


def skin_columns(detail):
    """Rings of points (study mm) for the closed skin: outer apex, outer rows, rolled rim,
    inner rows, inner apex. Returns (apex_out, rings, apex_in); rings[row][col]. The high
    skin has the cloth puckers; the low one is the plain surface."""
    n = DETAIL[detail]["around"]
    phis = [360.0 * j / n for j in range(n)]
    cloth = detail == "high"
    cols = [[skin_frame(p, u, cloth)[0] for u in skin_rows(detail, p)] for p in phis]
    rings = [list(r) for r in zip(*cols)]
    apex = outer(0.0, 0.0)
    return apex, rings, apex - Vector((0, 0, WALL))


def seam_x(y):
    return SEAM_X - SEAM_PINCH * ((y - AXIS_Y) / 115.0) ** 4


def _seam_gap(phi, t):
    q = outer(phi, t)
    return q.x - seam_x(q.y)


def _bisect(f, a, b, steps=40):
    fa = f(a)
    for _ in range(steps):
        m = (a + b) / 2
        if (f(m) > 0) == (fa > 0):
            a, fa = m, f(m)
        else:
            b = m
    return (a + b) / 2


def seam_path(step=2.0):
    """(phi, u) along the right-hand seam, from inside the brow tuck, over the crown, to inside
    the nape tuck. The left seam is its mirror (phi -> 360 - phi)."""
    front = _bisect(lambda p: _seam_gap(p, RIM_T), 10.0, 60.0)
    back = _bisect(lambda p: _seam_gap(p, RIM_T), 175.0, 120.0)
    crown = []
    n = 160
    for k in range(n + 1):
        phi = front + (back - front) * k / n
        t = RIM_T
        for j in range(1, 98):
            if _seam_gap(phi, j / 100) > 0:
                t = _bisect(lambda tt: _seam_gap(phi, tt), (j - 1) / 100, j / 100)
                break
        crown.append((phi, min(t / RIM_T, 1.0)))
    tuck = lambda phi: [2.0 + SEAM_TUCK / column(phi).length * (1 - k / 8) for k in range(8)] + \
        [1.0 + k / 8 for k in range(8, 0, -1)]
    path = [(front, u) for u in tuck(front)] + crown + [(back, u) for u in reversed(tuck(back))]
    # resample evenly along the length
    pts = [skin_frame(p, u)[0] for p, u in path]
    acc = [0.0]
    for a, b in zip(pts, pts[1:]):
        acc.append(acc[-1] + (b - a).length)
    out, i = [], 0
    for k in range(int(acc[-1] / step) + 1):
        d = acc[-1] * k / int(acc[-1] / step)
        while i < len(acc) - 2 and acc[i + 1] < d:
            i += 1
        f = (d - acc[i]) / max(acc[i + 1] - acc[i], 1e-9)
        (p0, u0), (p1, u1) = path[i], path[i + 1]
        out.append((p0 + (p1 - p0) * f, u0 + (u1 - u0) * f))
    return out


def tube(bm, frames, radius, sides=8, mirror=False):
    """A capped tube through study-frame (point, surface normal) pairs."""
    sign = -1.0 if mirror else 1.0
    pts = [Vector((sign * p.x, p.y, p.z)) for p, _ in frames]
    nrm = [Vector((sign * n.x, n.y, n.z)) for _, n in frames]
    rings = []
    for i, (p, n) in enumerate(zip(pts, nrm)):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        t.normalize()
        b = t.cross(n)
        b.normalize()
        n2 = b.cross(t)
        rings.append([bm.verts.new(P(*(p + (n2 * math.cos(a) + b * math.sin(a)) * radius)))
                      for a in (2 * math.pi * k / sides for k in range(sides))])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))


def seams(name, mat=None):
    bm = bmesh.new()
    frames = []
    for phi, u in seam_path():
        p, n = skin_frame(phi, u)
        frames.append((p + n * SEAM_OUT, n))
    for mirror in (False, True):
        tube(bm, frames, SEAM_R, mirror=mirror)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = kc._link(name, bm, mat)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def surface_tree(obj):
    """BVH of a skin object in the study frame (Blender metres are study mm * MM)."""
    mesh = obj.data
    return BVHTree.FromPolygons([v.co / MM for v in mesh.vertices], [p.vertices for p in mesh.polygons])


def project(tree, p, n, reach=40.0):
    """The outer skin under p, looking back along -n from outside: (point, normal)."""
    hit, normal_, _, _ = tree.ray_cast(p + n * reach, -n, reach * 3)
    if hit is None:
        raise ValueError("project: missed the skin at %s" % tuple(round(c, 1) for c in p))
    return hit, normal_


def _finish(obj, smooth=True):
    """Smooth shading; closed parts get their normals turned out, open strips lose stray verts."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    loose = [v for v in bm.verts if not v.link_edges]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
    if all(len(e.link_faces) == 2 for e in bm.edges):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    for poly in obj.data.polygons:
        poly.use_smooth = smooth
    return obj


# Low skin UV: the outer face is cut into four petals along the meridians at 45, 135, 225 and
# 315 degrees and off the rolled rim; the inside (rim, tuck, wall) likewise.
PETALS = (45.0, 135.0, 225.0, 315.0)
INSIDE_DENSITY = 45   # percent of the outer face's texel density for the inside of the shell


def skin(name, detail, mat=None):
    apex_out, rings, apex_in = skin_columns(detail)
    bm = bmesh.new()
    weight = bm.faces.layers.int.new("uvw")
    n = len(rings[0])
    rim = len(DETAIL[detail]["outer"]) - 1          # ring index of the outer face's last row (u = 1)
    vr = [[bm.verts.new(P(*q)) for q in ring] for ring in rings]
    top, bottom = bm.verts.new(P(*apex_out)), bm.verts.new(P(*apex_in))
    for j in range(n):
        k = (j + 1) % n
        bm.faces.new((top, vr[0][j], vr[0][k]))[weight] = 100
        bm.faces.new((bottom, vr[-1][k], vr[-1][j]))[weight] = INSIDE_DENSITY
        for row, (a, b) in enumerate(zip(vr, vr[1:])):
            bm.faces.new((a[j], b[j], b[k], a[k]))[weight] = INSIDE_DENSITY if row >= rim else 100
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if detail == "low":
        cuts = {round(p * n / 360.0) % n for p in PETALS}
        for j in cuts:
            bm.edges.get((top, vr[0][j])).seam = True
            bm.edges.get((bottom, vr[-1][j])).seam = True
            for a, b in zip(vr, vr[1:]):
                bm.edges.get((a[j], b[j])).seam = True
        for j in range(n):
            bm.edges.get((vr[rim][j], vr[rim][(j + 1) % n])).seam = True
    else:
        bm.faces.layers.int.remove(weight)
    return _finish(kc._link(name, bm, mat))


# ---------------------------------------------------------------- stage 2: suspension, chinstrap

# Suspension, measured from helm_wz2005.fbx (study out/armour/study/helm_wz2005/): headband
# Sphere:1, crown pad Sphere:9. The headband's outer face at stations round the crown axis, right
# half (mirrored): (azimuth, r and z of its lower edge, r and z of its upper edge). Tilted as the
# reference's is: high at the brow (z 0.6 to 29), low at the nape (z -85 to -57).
HEADBAND = [(0.0, 105.1, 0.6, 93.1, 29.1), (18.6, 104.9, -1.5, 93.7, 27.0), (37.1, 104.5, -7.5, 95.0, 20.9),
            (55.5, 103.8, -17.0, 97.0, 11.4), (73.7, 102.9, -29.0, 99.5, -0.5), (91.7, 102.0, -42.2, 102.3, -13.8),
            (109.5, 100.9, -55.4, 104.9, -27.0), (127.3, 100.1, -67.4, 107.3, -39.0),
            (144.9, 99.4, -76.9, 109.2, -48.4), (162.4, 98.9, -83.0, 110.3, -54.5), (180.0, 98.8, -85.1, 110.7, -56.6)]
HEADBAND_T = 6.0      # band and padding (the reference's is 6 to 8)
GAP_MIN = 2.0         # mm: no suspension face nearer the inner wall (QA's back-to-back rule wants 1.2)
# Crown pad: an oval ring of padding under the crown, (azimuth, r from the crown axis) of its
# middle line; the reference's sits 3 mm off the shell.
CROWN = [(0.0, 19.7), (52.6, 24.3), (88.6, 34.8), (114.0, 47.6), (134.0, 60.3), (150.7, 71.2), (165.8, 78.4),
         (180.0, 81.0)]
CROWN_W, CROWN_T, CROWN_GAP = 10.0, 5.0, 2.0
# Sling: four webbing straps from the crown pad down into the top of the headband. They run inside
# the pad's thickness (a face nearer than 1 mm to a face of the pad would z-fight).
SLING_PHI, SLING_W, SLING_T, SLING_GAP = (52.6, 134.0), 18.0, 2.0, 3.5
# Rivets (the reference has none): the suspension hangs from bolts through the shell, in pairs at
# the front, the sides (which carry the chinstrap too) and the rear. Each is a spacer block from
# the headband to the shell, a black head on the band inside and a small bump in the cover outside.
RIVET_PHI, RIVET_AT = (30.0, 91.7, 144.9), 0.5

# Chinstrap (Sphere:2 strap, :6 chin cup, :7/:8 nape straps, :16-:19 buckles and D-rings, :12/:13
# with :20/:21 adjusters) in the worn shape the reference hangs in. Right side, mirrored.
WEB_W, WEB_T = 18.6, 2.4
# Front strap: from the side rivet, down past the ear and under the chin. Middle line; its width
# runs along CHIN_ACROSS (forward and up) the whole way, as the reference's does.
CHIN = [(85.3, 27.2, -107.2), (78.2, 32.2, -126.9), (69.6, 44.0, -142.3), (58.0, 56.7, -156.6),
        (43.9, 66.4, -169.6), (29.2, 70.9, -180.8), (11.7, 73.2, -185.5)]
CHIN_ACROSS = (0.0, 0.936, 0.352)
CHIN_TOP_AT = 0.3     # it starts inside the headband at the side rivet, this far up the band
# Nape straps: from the D-ring back under the rim into the back of the headband. (middle point,
# width vector) along it; the last point is moved into the band.
NAPE = [((84.7, 3.8, -115.0), (6.4, 2.9, 17.3)), ((85.6, -5.4, -112.7), (6.4, 2.9, 17.3)),
        ((85.7, -14.6, -110.3), (6.4, 2.9, 17.3)), ((81.5, -23.0, -105.8), (6.2, 3.3, 17.3)),
        ((80.5, -31.7, -102.4), (5.9, 3.7, 17.2)), ((75.5, -38.4, -98.4), (5.7, 4.0, 17.2)),
        ((67.1, -55.3, -92.0), (6.7, 2.5, 17.2)), ((55.5, -71.6, -85.2), (8.1, -0.2, 16.8)),
        ((41.3, -84.3, -78.9), (6.8, -3.2, 16.6)), ((15.5, -90.9, -72.5), (3.9, -5.8, 17.3))]
# Chin cup: (top, bottom) of its outer face from the middle out to where it meets the strap.
CUP = [((0.0, 116.6, -152.7), (0.0, 112.7, -170.8)), ((10.6, 116.5, -152.7), (10.7, 112.6, -170.8)),
       ((22.0, 111.0, -152.7), (22.0, 107.0, -170.8)), ((35.4, 99.2, -151.0), (35.5, 92.8, -168.4)),
       ((51.2, 83.8, -149.5), (43.1, 76.4, -166.1)), ((62.4, 58.4, -148.0), (51.7, 50.9, -162.9))]
CUP_T = 2.5
# Hardware, matte black wire WIRE across (a diamond in the low mesh, so no face lies parallel to
# the webbing through it): a D-ring where the nape strap ends (centre, along half, across half),
# a buckle on the front strap halfway from CHIN[0] to CHIN[1], an adjuster on the nape strap at NAPE[4].
WIRE = 3.0
D_RING = ((85.5, 7.4, -116.1), 9.0, 12.5)
BUCKLE = (0.5, 10.0, 12.6)
ADJUSTER = (4, 11.0, 12.6)

# Sockets. socket.head is the wearer's head point: the middle of the headband ring at headband
# height, -Z forward, +Y up; the glb's origin. socket.goggles is where goggles ride pushed up on
# the cover above the brow (goggles study, reference frame): their own socket.head (head centre,
# -Z forward) goes there, pitched back GOGGLES_PITCH so the lens looks forward and up; lens centre
# about (0, 126, 50), frame bottom 37 mm above the rim at the nose. To mount them, parent the
# goggles' root to socket.goggles with an identity local transform: the goggles' origin is their
# socket.head, so their head point and axes then coincide with the socket's.
GOGGLES_HEAD, GOGGLES_PITCH = (0.0, 8.0, -15.0), 28.6

# Bake: each group is baked apart from the others (moved BAKE_APART along X meanwhile) so a
# strap's cage cannot catch the shell or the headband and leave a stripe on it.
GROUPS = ("shell", "suspension", "chinstrap")
BAKE_APART = 0.6
LOW_TRIS = (4000, 6000)
TEXTURE = 2048


def periodic(table, phi):
    """Mirror-symmetric interpolation round the crown axis of a right-half table of rows
    (azimuth 0..180, values...)."""
    a = phi % 360.0
    a = 360.0 - a if a > 180.0 else a
    rows = [table[1]] + list(table) + [table[-2]]
    knots = [-table[1][0]] + [row[0] for row in table] + [360.0 - table[-2][0]]
    return [_hermite(knots, [row[i] for row in rows], a) for i in range(1, len(table[0]))]


def at_azimuth(phi, r, z):
    a = math.radians(phi)
    return Vector((r * math.sin(a), AXIS_Y + r * math.cos(a), z))


def inner_wall(phi, t):
    """Inner face of the shell above the tuck, at arc fraction t: point and inward normal."""
    n = normal(phi, t)
    return outer(phi, t) - n * WALL, -n


def wall_at_radius(phi, r):
    """Arc fraction t where the inner wall is r from the crown axis (the crown, t < 0.6)."""
    def radius(t):
        p, _ = inner_wall(phi, t)
        return math.hypot(p.x, p.y - AXIS_Y)
    lo, hi = 0.002, 0.6
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if radius(mid) < r else (lo, mid)
    return (lo + hi) / 2


class Headband:
    """The headband's frame at any azimuth, kept GAP_MIN off the shell's inner wall."""

    def __init__(self, tree):
        self.tree = tree
        self.cache = {}

    def wall(self, q, n):
        hit = self.tree.ray_cast(q + n * 20.0, -n, 200.0)
        return hit[3] - 20.0 if hit[0] is not None else 99.0

    def frame(self, phi):
        """(lower outer corner, upper outer corner, inward normal)."""
        key = round(phi % 360.0, 6)
        if key not in self.cache:
            edges = lambda p: [at_azimuth(p, r, z) for r, z in zip(*[iter(periodic(HEADBAND, p))] * 2)]
            low, up = edges(phi)
            ahead, behind = edges(phi + 0.5), edges(phi - 0.5)
            t = (ahead[0] + ahead[1] - behind[0] - behind[1]).normalized()
            n = (up - low).normalized().cross(t).normalized()
            mid = (low + up) / 2
            if n.dot(Vector((0, AXIS_Y, mid.z)) - mid) < 0:
                n = -n
            d = min(self.wall(q, n) for q in (low, mid, up))
            if d < GAP_MIN:
                low, up = low + n * (GAP_MIN - d), up + n * (GAP_MIN - d)
            self.cache[key] = (low, up, n)
        return self.cache[key]

    def point(self, phi, f, depth=0.5):
        """f up the band from its lower edge, depth through it from the outer face."""
        low, up, n = self.frame(phi)
        return low.lerp(up, f) + n * HEADBAND_T * depth

    def frames(self, count):
        out = []
        for k in range(count):
            low, up, n = self.frame(360.0 * k / count)
            out.append(((low + up) / 2 + n * HEADBAND_T / 2, (up - low).normalized(), n,
                        (up - low).length, HEADBAND_T))
        return out


def section(c, a, n, w, t, shape):
    """Cross-section corners round a path point: "rect" (w across a, t along n) or a k-gon."""
    if shape == "rect":
        return [c - a * w / 2 - n * t / 2, c + a * w / 2 - n * t / 2, c + a * w / 2 + n * t / 2,
                c - a * w / 2 + n * t / 2]
    return [c + a * (w / 2) * math.cos(2 * math.pi * k / shape) + n * (t / 2) * math.sin(2 * math.pi * k / shape)
            for k in range(shape)]


def sweep(bm, frames, shape="rect", closed=False, mirror=False, weave=False):
    """A tube through frames (centre, across, normal, width, thickness), study mm; capped
    unless closed. weave (high webbing): a UV layer "weave" in metres, u round the section,
    v along the path, so the webbing's twill runs along and across the strap."""
    sign = -1.0 if mirror else 1.0
    rings = [[bm.verts.new(P(sign * q.x, q.y, q.z)) for q in section(*f, shape)] for f in frames]
    k = len(rings[0])
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    uv = (bm.loops.layers.uv.get("weave") or bm.loops.layers.uv.new("weave")) if weave else None
    corners = [c.co for c in rings[0]]
    around = [0.0]
    for i in range(k):
        around.append(around[-1] + (corners[(i + 1) % k] - corners[i]).length)
    along = [0.0]
    for r0, r1 in pairs:
        along.append(along[-1] + (sum((v.co for v in r1), Vector()) - sum((v.co for v in r0), Vector())).length / k)
    made = []
    for row, (r0, r1) in enumerate(pairs):
        for i in range(k):
            j = (i + 1) % k
            face = bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
            made.append(face)
            if uv:
                for loop, (a, b) in zip(face.loops, ((i, row), (i + 1, row), (i + 1, row + 1), (i, row + 1))):
                    loop[uv].uv = (around[a], along[b])
    if not closed:
        made.append(bm.faces.new(list(reversed(rings[0]))))
        made.append(bm.faces.new(rings[-1]))
    return made


def spline(points, step):
    """Catmull-Rom through points (Vectors of any size), about every step mm of the first three
    components; step None keeps only the points."""
    if step is None:
        return list(points)
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1:i + 3]
        n = max(1, int(math.ceil(Vector((p2 - p1)[:3]).length / step)))
        for k in range(n):
            s = k / n
            out.append(0.5 * (2 * p1 + (p2 - p0) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s * s +
                              (3 * p1 - p0 - 3 * p2 + p3) * s ** 3))
    out.append(points[-1])
    return out


def path_frames(points, across, w, t, closed=False):
    """Frames along points with the width laid along across (per point, made square to the path)."""
    n = len(points)
    out = []
    for i, p in enumerate(points):
        if closed:
            tan = points[(i + 1) % n] - points[i - 1]
        else:
            tan = points[min(i + 1, n - 1)] - points[max(i - 1, 0)]
        tan.normalize()
        a = across[i] - tan * across[i].dot(tan)
        a.normalize()
        out.append((p, a, tan.cross(a).normalized(), w, t))
    return out


def webbing(points_across, step, w, t):
    """Frames for a strap through (point, across) pairs, splined for the high mesh."""
    rows = spline([Vector((*p, *a)) for p, a in points_across], step)
    return path_frames([Vector(r[:3]) for r in rows], [Vector(r[3:]) for r in rows], w, t)


def headband_obj(name, band, detail, mat):
    bm = bmesh.new()
    sweep(bm, band.frames(96 if detail == "high" else 24), closed=True)
    return _finish(kc._link(name, bm, mat))


def crown_frames(count):
    pts = []
    for k in range(count):
        phi = 360.0 * k / count
        p, nin = inner_wall(phi, wall_at_radius(phi, periodic(CROWN, phi)[0]))
        pts.append((p + nin * (CROWN_GAP + CROWN_T / 2), nin))
    out = []
    for i, (p, nin) in enumerate(pts):
        tan = (pts[(i + 1) % count][0] - pts[i - 1][0]).normalized()
        out.append((p, nin.cross(tan).normalized(), nin, CROWN_W, CROWN_T))
    return out


def crown_obj(name, detail, mat):
    bm = bmesh.new()
    sweep(bm, crown_frames(72 if detail == "high" else 16), closed=True, weave=detail == "high")
    return _finish(kc._link(name, bm, mat))


def sling_frames(band, phi, detail):
    """From the crown pad down the inside of the shell into the top of the headband."""
    t0 = wall_at_radius(phi, periodic(CROWN, phi)[0])
    top = band.frame(phi)[1]
    # the last arc fraction whose inner wall is still above the headband's top edge
    t1 = t0
    while inner_wall(phi, t1 + 0.005)[0].z > top.z + 3.0:
        t1 += 0.005
    count = 24 if detail == "high" else 4
    pts = []
    for k in range(count + 1):
        p, nin = inner_wall(phi, t0 + (t1 - t0) * k / count)
        pts.append((p + nin * (SLING_GAP + SLING_T / 2), nin))
    pts.append((band.point(phi, 0.78), band.frame(phi)[2]))
    out = []
    for i, (p, nin) in enumerate(pts):
        tan = (pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0]).normalized()
        a = nin.cross(tan).normalized()
        out.append((p, a, tan.cross(a).normalized(), SLING_W, SLING_T))
    return out


def rivet_points(band):
    """(azimuth, point on the band's outer face, inward normal, across) of each rivet."""
    out = []
    for phi in RIVET_PHI:
        for p in (phi, 360.0 - phi):
            low, up, n = band.frame(p)
            out.append((p, low.lerp(up, RIVET_AT), n, (up - low).normalized()))
    return out


def spacers(bm, band, tree):
    """A block from the middle of the band to 3 mm inside the shell wall at each rivet."""
    for _, q, n, a in rivet_points(band):
        reach = band.wall(q, n) + 3.0
        start = q + n * HEADBAND_T / 2
        frames = [(start - n * d, a, a.cross(n).normalized(), 12.0, 12.0) for d in (0.0, HEADBAND_T / 2 + reach)]
        sweep(bm, frames)


def dome(bm, centre, n, radius, height, segments=12, rings=6):
    """A flattened half-buried sphere (a rivet head), study mm."""
    e1 = n.orthogonal().normalized()
    e2 = n.cross(e1)
    basis = Matrix((e1 * radius, e2 * radius, n * height)).transposed().to_4x4()
    basis.translation = centre
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings, radius=1.0,
                              matrix=Matrix.Diagonal((MM, MM, MM, 1.0)) @ basis)


def suspension(band, tree, detail, m):
    hi = detail == "high"
    parts = [headband_obj("pasgt_headband_" + detail, band, detail, m and m["band"]),
             crown_obj("pasgt_crown_pad_" + detail, detail, m and m["web"])]
    bm = bmesh.new()
    for phi in SLING_PHI:
        for p in (phi, 360.0 - phi):
            sweep(bm, sling_frames(band, p, detail), weave=hi)
    parts.append(_finish(kc._link("pasgt_sling_" + detail, bm, m and m["web"])))
    bm = bmesh.new()
    spacers(bm, band, tree)
    parts.append(_finish(kc._link("pasgt_rivet_spacers_" + detail, bm, m and m["band"]), smooth=False))
    if hi:
        bm = bmesh.new()
        for _, q, n, a in rivet_points(band):
            dome(bm, q + n * (HEADBAND_T - 0.4), n, 4.5, 1.6)
        parts.append(_finish(kc._link("pasgt_rivet_heads_high", bm, m["metal"])))
    return parts


def cover_rivets(tree, band, mat):
    """The bolt heads under the cover, outside: small soft bumps (high source only)."""
    bm = bmesh.new()
    for _, q, n, _ in rivet_points(band):
        hit, hn = project(tree, q, -n, reach=60.0)
        dome(bm, hit - hn * 0.3, hn, 5.5, 1.3)
    return _finish(kc._link("pasgt_cover_rivets_high", bm, mat))


# The goggle retainer: a rubber block on the cover on the back meridian, its lower edge just above
# the goggles band's top edge (study z -48.2 at the outer face, from the goggles build's strap at
# x 0), so the band cannot ride up. Rounded corners; the lower edge lipped (its face stands LIP
# lower than its foot, an undercut the band tucks under); two small rivets through it.
RETAINER_W, RETAINER_H, RETAINER_T, RETAINER_R = 50.0, 22.0, 3.0, 5.0
RETAINER_Z0 = -46.5          # its lower edge: 1.7 mm above the strap's top edge
RETAINER_LIP, RETAINER_SINK = 1.0, 0.5
RETAINER_RIVETS = (-17.0, 17.0)


def _rounded_rect(n):
    """n points round the retainer's outline (x, z), counter-clockwise seen from behind, with how
    much each belongs to the lower edge (0..1)."""
    w, h, r = RETAINER_W / 2, RETAINER_H, RETAINER_R
    corners = [(w - r, h - r, 0), (-(w - r), h - r, 90), (-(w - r), r, 180), (w - r, r, 270)]
    pts = []
    per = n // 4
    for cx, cz, start in corners:
        for k in range(per):
            a = math.radians(start + 90.0 * k / per)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    # spread the points evenly along the outline (long straight sides otherwise get none)
    length = [0.0]
    for i in range(len(pts)):
        x0, z0 = pts[i]
        x1, z1 = pts[(i + 1) % len(pts)]
        length.append(length[-1] + math.hypot(x1 - x0, z1 - z0))
    out = []
    for k in range(n):
        d = length[-1] * k / n
        i = max(j for j in range(len(pts)) if length[j] <= d)
        t = (d - length[i]) / max(length[i + 1] - length[i], 1e-9)
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % len(pts)]
        x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
        out.append((x, RETAINER_Z0 + z, smoothstep(r, 0.0, z)))
    return out


def _on_back(tree, x, z):
    q, qn = project(tree, Vector((x, AXIS_Y, z)), Vector((0, -1, 0)), reach=220.0)
    return q, (qn if qn.y < 0 else -qn)


def retainer(tree, detail, mat=None, metal=None):
    """The retainer's block (conformed to the cover) and, high only, its two rivet heads."""
    hi = detail == "high"
    n, rings = (96, 10) if hi else (24, 2)
    outline = _rounded_rect(n)
    zc = RETAINER_Z0 + RETAINER_H / 2
    bm = bmesh.new()
    top = []
    for k in range(rings):
        s = 1.0 - k / rings
        row = []
        for x, z, lower in outline:
            # the face's outline: the foot's, its lower edge let down by the lip
            px, pz = x * s, zc + (z - zc) * s
            q, qn = _on_back(tree, px, pz)
            row.append(bm.verts.new(P(*(q + qn * RETAINER_T))))
        top.append(row)
    q, qn = _on_back(tree, 0.0, zc)
    centre = bm.verts.new(P(*(q + qn * RETAINER_T)))
    foot = []
    for x, z, lower in outline:
        q, qn = _on_back(tree, x, z + RETAINER_LIP * lower)
        foot.append(bm.verts.new(P(*(q - qn * RETAINER_SINK))))
    for a, b in zip(top, top[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((top[-1][i], top[-1][j], centre))
        bm.faces.new((foot[i], foot[j], top[0][j], top[0][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # an open shell: make sure the face points away from the cover (-y)
    if sum(f.normal.y for f in bm.faces) > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    block = _finish(kc._link("pasgt_retainer_" + detail, bm, mat))
    if not hi:
        return [block]
    bm = bmesh.new()
    for x in RETAINER_RIVETS:
        q, qn = _on_back(tree, x, zc)
        dome(bm, q + qn * (RETAINER_T - 0.3), qn, 2.4, 1.0)
    return [block, _finish(kc._link("pasgt_retainer_rivets_high", bm, metal))]


def chin_points(band):
    """(point, across) along the front strap from the left rivet, under the chin, to the right."""
    right = [(band.point(91.7, CHIN_TOP_AT), Vector(CHIN_ACROSS))] + \
        [(Vector(p), Vector(CHIN_ACROSS)) for p in CHIN]
    left = [(Vector((-p.x, p.y, p.z)), a) for p, a in right]
    middle = (Vector((0.0, 73.3, -187.1)), Vector(CHIN_ACROSS))
    return left + [middle] + list(reversed(right))


def nape_points(band, mirror=False):
    pts = [(Vector(p), Vector(a)) for p, a in NAPE]
    last = pts[-1][0]
    phi = math.degrees(math.atan2(last.x, last.y - AXIS_Y)) % 360.0
    pts[-1] = (band.point(phi, 0.45), pts[-1][1])
    if mirror:
        pts = [(Vector((-p.x, p.y, p.z)), Vector((-a.x, a.y, a.z))) for p, a in pts]
    return pts


def cup_frames(detail):
    tops = [Vector(t) for t, _ in CUP]
    bots = [Vector(b) for _, b in CUP]
    tops = [Vector((-p.x, p.y, p.z)) for p in reversed(tops[1:])] + tops
    bots = [Vector((-p.x, p.y, p.z)) for p in reversed(bots[1:])] + bots
    rows = spline([Vector((*t, *b)) for t, b in zip(tops, bots)], 3.0 if detail == "high" else None)
    chin = Vector((0.0, 75.0, -160.0))
    out = []
    for i, r in enumerate(rows):
        t, b = Vector(r[:3]), Vector(r[3:])
        a = (t - b).normalized()
        nxt, prv = rows[min(i + 1, len(rows) - 1)], rows[max(i - 1, 0)]
        tan = (Vector(nxt[:3]) + Vector(nxt[3:]) - Vector(prv[:3]) - Vector(prv[3:])).normalized()
        n = a.cross(tan).normalized()
        c = (t + b) / 2
        if n.dot(chin - c) < 0:
            n = -n
        out.append((c + n * CUP_T / 2, a, n, (t - b).length, CUP_T))
    return out


def rounded_rect(a, b, r, k):
    """Closed path (u, v) round a rectangle of half sizes a, b with corners of radius r, k points each."""
    pts = []
    for cu, cv, start in ((a - r, b - r, 0), (-(a - r), b - r, 90), (-(a - r), -(b - r), 180), (a - r, -(b - r), 270)):
        for i in range(k):
            ang = math.radians(start + 90.0 * i / max(k - 1, 1))
            pts.append((cu + r * math.cos(ang), cv + r * math.sin(ang)))
    return pts


def d_path(a, b, k):
    """A D: a straight bar at u = -a, the bow out to u = +a, k points on the bow."""
    return [(-a + 2 * a * math.cos(math.radians(th)), b * math.sin(math.radians(th)))
            for th in (90.0 - 180.0 * i / (k - 1) for i in range(k))]


def frame_ring(bm, centre, along, across, path, shape, mirror=False, bar=None):
    """A wire loop in the plane (along, across) through path points (u, v), mm; bar adds a
    centre bar across at u = 0, v from -bar to +bar."""
    plane = along.cross(across).normalized()
    pts = [centre + along * u + across * v for u, v in path]
    frames = []
    for i, p in enumerate(pts):
        tan = (pts[(i + 1) % len(pts)] - pts[i - 1]).normalized()
        frames.append((p, plane, tan.cross(plane).normalized(), WIRE, WIRE))
    sweep(bm, frames, shape, closed=True, mirror=mirror)
    if bar:
        frames = [(centre + across * v, plane, along, WIRE, WIRE) for v in (-bar, bar)]
        sweep(bm, frames, shape, mirror=mirror)


def strap_axes(p0, p1, across):
    along = (Vector(p1) - Vector(p0)).normalized()
    a = Vector(across) - along * Vector(across).dot(along)
    return along, a.normalized()


def hardware(bm, detail):
    hi = detail == "high"
    shape = 8 if hi else 4
    corner = 5 if hi else 2
    for mirror in (False, True):
        centre, a, b = D_RING
        across = Vector(NAPE[0][1]).normalized()
        along = Vector((0, 1, 0)) - across * across.y
        frame_ring(bm, Vector(centre), along.normalized(), across, d_path(a, b, 13 if hi else 5), shape, mirror)
        f, a, b = BUCKLE
        along, across = strap_axes(CHIN[0], CHIN[1], CHIN_ACROSS)
        centre = Vector(CHIN[0]).lerp(Vector(CHIN[1]), f)
        frame_ring(bm, centre, along, across, rounded_rect(a, b, 3.0, corner), shape, mirror, bar=b)
        i, a, b = ADJUSTER
        along, across = strap_axes(NAPE[i - 1][0], NAPE[i + 1][0], NAPE[i][1])
        frame_ring(bm, Vector(NAPE[i][0]), along, across, rounded_rect(a, b, 3.0, corner), shape, mirror, bar=b)


def chinstrap(band, detail, m):
    hi = detail == "high"
    step = 2.0 if hi else None
    bm = bmesh.new()
    sweep(bm, webbing(chin_points(band), step, WEB_W, WEB_T), weave=hi)
    parts = [_finish(kc._link("pasgt_chinstrap_" + detail, bm, m and m["web"]))]
    bm = bmesh.new()
    for mirror in (False, True):
        sweep(bm, webbing(nape_points(band, mirror), step, WEB_W, WEB_T), weave=hi)
    parts.append(_finish(kc._link("pasgt_nape_straps_" + detail, bm, m and m["web"])))
    bm = bmesh.new()
    sweep(bm, cup_frames(detail))
    parts.append(_finish(kc._link("pasgt_chin_cup_" + detail, bm, m and m["cup"])))
    bm = bmesh.new()
    hardware(bm, detail)
    parts.append(_finish(kc._link("pasgt_hardware_" + detail, bm, m and m["metal"]), smooth=hi))
    return parts


def soften(objects, width, segments=2):
    """Round the box edges of high straps (bevel, applied)."""
    for obj in objects:
        kc.bevel(obj, width, segments=segments, angle=40.0)
        obj.modifiers[-1].harden_normals = False
        kc.apply_modifiers(obj)
        kc.smooth_by_angle(obj, 35.0)


# ---------------------------------------------------------------- materials, finishes

# The surface is the shipping operative helmet's (tango-down
# blender/tools/character/kit/build_helmet_pasgt.py, paint() for the 'od' finish, packed into
# tango-down-assets/characters/kit/helmet_pasgt.blend as helmet_pasgt.od): a 1K atlas painted
# in numpy at 0.8 mm a pixel. Its recipe is ported here to shader nodes in object space (metres),
# each size its pixel count x 0.8 mm, so the bake draws it onto this helmet's own UVs instead of
# stretching the old atlas:
# - pebbled grain: cellular bumps, exp(-(d / 0.55)^2) x a random 0.6..1 per cell, cells of
#   3.2 mm plus 0.45 of a 1.6 mm set;
# - a 34 mm mottle (tone +-5%, roughness +-1.5%) and a 26 mm swell (height only);
# - faint scuffs: short strokes round the helmet, 3 to 13 mm long, low on the shell, lighter
#   (towards linear 0.075, 0.075, 0.050 over its 0.024, 0.026, 0.011 paint at 0.35, kept as that
#   ratio to the base so a lighter OD still shows them) and a little glossier;
# - roughness 0.84 + 0.08 (grain - 0.4) + 0.03 (mottle - 0.5) - 0.10 scuff;
# - height 0.8 grain + 0.5 swell - 0.3 scuff, at its normal strength 0.42 a 0.8 mm pixel;
# - webbing a shade off the cover (old OD_WEB / OD_PAINT), roughness 0.88; black hardware at
#   roughness 0.42.
# Since then (owner, 9 Dec): the cover reads as cloth, a ripstop weave over that shell surface
# (cover_cloth: grain at half strength; scuffs at 0.45, longer and several times as many), and the
# webbing is a herringbone twill along the strap (old_webbing).
OLD_PX = 0.0008                     # metres per pixel of the old atlas
OLD_BUMP = 0.42 * OLD_PX            # its normal strength as a Bump distance
OLD_SCUFF = (0.075 / 0.024, 0.075 / 0.026, 0.050 / 0.011)   # linear, over the old paint (a tint)
SCUFF_MIX = 0.45                    # the old 0.35, raised: scuffs plain to see on the cover
OLD_WEB_TINT = (0.026 / 0.024, 0.027 / 0.026, 0.013 / 0.011)


def _object_coords(nt):
    return nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]


def _noise(nt, vec, size, detail, seed):
    node = nt.nodes.new("ShaderNodeTexNoise")
    node.noise_dimensions = "4D"
    node.inputs["W"].default_value = seed
    node.inputs["Scale"].default_value = 1.0 / size
    node.inputs["Detail"].default_value = detail
    nt.links.new(vec, node.inputs["Vector"])
    return node.outputs["Fac"]


def _voronoi(nt, vec, scale, seed, dims="4D"):
    node = nt.nodes.new("ShaderNodeTexVoronoi")
    node.voronoi_dimensions = dims
    if dims == "4D":
        node.inputs["W"].default_value = seed
    node.inputs["Scale"].default_value = scale
    nt.links.new(vec, node.inputs["Vector"])
    rgb = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(node.outputs["Color"], rgb.inputs["Color"])
    return node.outputs["Distance"], rgb.outputs


def _pebbles(nt, vec, cell, seed):
    """The old pebbles(): round bumps, one per jittered cell, each its own height."""
    m = kc._math
    dist, rgb = _voronoi(nt, vec, 1.0 / cell, seed)
    d = m(nt, "DIVIDE", dist, 0.55)
    bump = m(nt, "EXPONENT", m(nt, "MULTIPLY", m(nt, "MULTIPLY", d, d), -1.0))
    return m(nt, "MULTIPLY", bump, m(nt, "MULTIPLY_ADD", rgb[0], 0.4, 0.6))


def _scuffs(nt, vec, seed):
    """The old strokes(): sparse thin horizontal streaks, only below the crown."""
    m = kc._math
    stretch = nt.nodes.new("ShaderNodeVectorMath")
    stretch.operation = "MULTIPLY"
    stretch.inputs[1].default_value = (1 / 0.070, 1 / 0.070, 1 / 0.008)
    nt.links.new(vec, stretch.inputs[0])
    shift = nt.nodes.new("ShaderNodeVectorMath")
    shift.operation = "ADD"
    shift.inputs[1].default_value = (seed * 7.1, seed * 3.3, 0.0)
    nt.links.new(stretch.outputs["Vector"], shift.inputs[0])
    # 3D, not 4D: a fourth jitter axis would hide most strokes from the surface
    dist, rgb = _voronoi(nt, shift.outputs["Vector"], 1.0, seed, dims="3D")
    core = nt.nodes.new("ShaderNodeMapRange")
    core.inputs["From Min"].default_value = 0.13
    core.inputs["From Max"].default_value = 0.03
    nt.links.new(dist, core.inputs["Value"])
    # (a surface cuts a cell's stroke only about a quarter of the time, so most cells carry one)
    gate = m(nt, "GREATER_THAN", rgb[0], 0.15)
    strength = m(nt, "MULTIPLY_ADD", rgb[1], 0.6, 0.4)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vec, sep.inputs["Vector"])
    low = nt.nodes.new("ShaderNodeMapRange")
    low.inputs["From Min"].default_value = 0.04
    low.inputs["From Max"].default_value = -0.02
    nt.links.new(sep.outputs["Z"], low.inputs["Value"])
    return m(nt, "MULTIPLY", m(nt, "MULTIPLY", core.outputs["Result"], gate),
             m(nt, "MULTIPLY", strength, low.outputs["Result"]))


def _height(mat, height, distance):
    nt, shader = mat.node_tree, kc._principled(mat)
    node = nt.nodes.new("ShaderNodeBump")
    node.inputs["Distance"].default_value = distance
    nt.links.new(height, node.inputs["Height"])
    nt.links.new(node.outputs["Normal"], shader.inputs["Normal"])


def _ridge(nt, t, pitch, half, soft):
    """1 on lines every pitch along t (half wide), falling to 0 over soft."""
    m = kc._math
    d = m(nt, "MULTIPLY", m(nt, "ABSOLUTE", m(nt, "SUBTRACT", m(nt, "FRACT", m(nt, "MULTIPLY_ADD", t, 1.0 / pitch, 0.5)), 0.5)), pitch)
    node = nt.nodes.new("ShaderNodeMapRange")
    node.interpolation_type = "SMOOTHSTEP"
    node.inputs["From Min"].default_value = half + soft
    node.inputs["From Max"].default_value = half
    nt.links.new(d, node.inputs["Value"])
    return node.outputs["Result"]


def _panel_coords(nt, vec):
    """Cloth coordinates (metres) of the cover's panels: the centre panel between the seams wraps
    round the X axis, the side panels round the Y axis, switching under the seam cords
    (|x| = seam_x(y)), so the weave runs as the panels are cut."""
    m = kc._math
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vec, sep.inputs["Vector"])
    x, y, z = sep.outputs
    r = 0.11
    yc = m(nt, "SUBTRACT", y, AXIS_Y * MM)
    centre_v = m(nt, "MULTIPLY", m(nt, "ARCTAN2", yc, z), r)
    side_v = m(nt, "MULTIPLY", m(nt, "ARCTAN2", x, z), r)
    q = m(nt, "DIVIDE", yc, 0.115)
    q2 = m(nt, "MULTIPLY", q, q)
    seam = m(nt, "MULTIPLY_ADD", m(nt, "MULTIPLY", q2, q2), -SEAM_PINCH * MM, SEAM_X * MM)
    side = m(nt, "GREATER_THAN", m(nt, "ABSOLUTE", x), seam)
    _, u = kc._mix(nt, "FLOAT", side, x, y)
    _, v = kc._mix(nt, "FLOAT", side, centre_v, side_v)
    return u, v


# The cover's cloth: a plain weave of WEAVE pitch (threads crossing, sin x sin) in a ripstop grid of
# raised double threads every RIPSTOP; 1.5 mm is five texels at the cover's 3.37 px/mm (a real
# cover's 0.5 mm canvas would only ring as moire), the grid is helmet-cover ripstop scale.
WEAVE, RIPSTOP = 0.0015, 0.006


def cover_cloth(mat, base, seed=41.0, scuff_mix=SCUFF_MIX):
    """The cover as cloth (ripstop weave) over the old helmet's shell: its grain and swell show
    through faintly, and its scuffs (rubbed, lighter, glossier cloth) stay plain to see. base is
    the print: a linear colour or a colour socket (a camouflage pattern)."""
    nt, shader, m = mat.node_tree, kc._principled(mat), kc._math
    vec = _object_coords(nt)
    u, v = _panel_coords(nt, vec)
    w = 2 * math.pi / WEAVE
    plain = m(nt, "MULTIPLY_ADD", m(nt, "MULTIPLY", m(nt, "SINE", m(nt, "MULTIPLY", u, w)),
                                    m(nt, "SINE", m(nt, "MULTIPLY", v, w))), 0.5, 0.5)
    rip = m(nt, "MAXIMUM", _ridge(nt, u, RIPSTOP, 0.00025, 0.0002), _ridge(nt, v, RIPSTOP, 0.00025, 0.0002))
    grain = m(nt, "MULTIPLY_ADD", _pebbles(nt, vec, 2 * OLD_PX, seed + 5), 0.45,
              _pebbles(nt, vec, 4 * OLD_PX, seed))
    mottle = _noise(nt, vec, 1024 / 24 * OLD_PX, 3.0, seed + 1)
    swell = _noise(nt, vec, 32 * OLD_PX, 1.0, seed + 6)
    scuff = _scuffs(nt, vec, seed + 3)

    # old tone 1 + 0.10 (mottle - 0.5), the grain's share halved under cloth; threads +-4%,
    # ripstop threads 2.5% lighter
    tone = m(nt, "MULTIPLY_ADD", grain, -0.03, m(nt, "MULTIPLY_ADD", mottle, 0.10, 0.962))
    tone = m(nt, "MULTIPLY", tone, m(nt, "MULTIPLY_ADD", plain, 0.08, 0.96))
    tone = m(nt, "MULTIPLY", tone, m(nt, "MULTIPLY_ADD", rip, 0.025, 1.0))
    grey = nt.nodes.new("ShaderNodeCombineColor")
    for channel in ("Red", "Green", "Blue"):
        nt.links.new(tone, grey.inputs[channel])
    if not isinstance(base, bpy.types.NodeSocket):
        base = tuple(base)[:3] + (1.0,)
    toned, out = kc._mix(nt, "RGBA", 1.0, base, grey.outputs["Color"])
    toned.blend_type = "MULTIPLY"
    rubbed, worn = kc._mix(nt, "RGBA", 1.0, base, OLD_SCUFF + (1.0,))
    rubbed.blend_type = "MULTIPLY"
    rubbed.clamp_result = True
    _, out = kc._mix(nt, "RGBA", m(nt, "MULTIPLY", scuff, scuff_mix), out, worn)
    nt.links.new(out, shader.inputs["Base Color"])

    rough = m(nt, "ADD", m(nt, "MULTIPLY_ADD", grain, 0.04, 0.86 - 0.016),
              m(nt, "MULTIPLY_ADD", mottle, 0.03, -0.015))
    rough = m(nt, "MULTIPLY_ADD", plain, 0.04, rough)
    nt.links.new(m(nt, "MULTIPLY_ADD", scuff, -0.14, rough, clamp=True), shader.inputs["Roughness"])

    shell = m(nt, "MULTIPLY_ADD", grain, 0.35, m(nt, "MULTIPLY", swell, 0.5))
    cloth = m(nt, "MULTIPLY_ADD", rip, 0.22, m(nt, "MULTIPLY", plain, 0.22))
    height = m(nt, "MULTIPLY_ADD", scuff, -0.4, m(nt, "ADD", shell, cloth))
    _height(mat, height, OLD_BUMP)
    return mat


# Webbing: a herringbone twill, its diagonal ribs TWILL apart along the strap, reversing every
# HERRING across it, on the high straps' "weave" UVs (metres; see sweep()).
TWILL, HERRING = 0.0018, 0.004


def old_webbing(mat, seed=2.0):
    """Woven webbing, colour x (0.85 + 0.3 rib), roughness 0.86..0.90 (the old webbing's 0.88)."""
    nt, shader, m = mat.node_tree, kc._principled(mat), kc._math
    node = nt.nodes.new("ShaderNodeUVMap")
    node.uv_map = "weave"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(node.outputs["UV"], sep.inputs["Vector"])
    across, along = sep.outputs[0], sep.outputs[1]
    flip = m(nt, "MULTIPLY_ADD", m(nt, "FLOORED_MODULO", m(nt, "FLOOR", m(nt, "DIVIDE", across, HERRING)), 2.0), 2.0, -1.0)
    phase = m(nt, "MULTIPLY_ADD", m(nt, "MULTIPLY", across, flip), 1.0, along)
    rib = m(nt, "MULTIPLY_ADD", m(nt, "SINE", m(nt, "MULTIPLY", phase, 2 * math.pi / TWILL)), 0.5, 0.5)
    tone = m(nt, "MULTIPLY_ADD", rib, 0.3, 0.85)
    grey = nt.nodes.new("ShaderNodeCombineColor")
    for channel in ("Red", "Green", "Blue"):
        nt.links.new(tone, grey.inputs[channel])
    mix, out = kc._mix(nt, "RGBA", 1.0, kc._current(shader, "Base Color"), grey.outputs["Color"])
    mix.blend_type = "MULTIPLY"
    nt.links.new(out, shader.inputs["Base Color"])
    nt.links.new(m(nt, "MULTIPLY_ADD", rib, 0.04, 0.86), shader.inputs["Roughness"])
    _height(mat, m(nt, "MULTIPLY_ADD", _noise(nt, _object_coords(nt), 0.0016, 2.0, seed), 0.15,
                   m(nt, "MULTIPLY", rib, 0.6)), OLD_BUMP)
    return mat


def cover_od(cover, colour=None):
    """Plain olive drab cloth cover (the owner's operative kit) over the old helmet's shell."""
    colour = colour or OD
    kc._principled(cover).inputs["Base Color"].default_value = kc.hex_colour(colour) + (1.0,)
    return cover_cloth(cover, kc.hex_colour(colour))


# --finish picks the cover colour of the high source (stills, wip). The bake is always OD; every
# other finish (COVERS) is painted from it afterwards, see paint_finishes().
# OD is the game's olive drab (owner, 9 Dec): albedo for the game's light, as tango-down-assets'
# camo.yaml and helmet_pasgt.finishes.yaml give it (the old helmet's colour; od_old, which was
# this colour, is retired).
FINISHES = {"od": cover_od}
OD = "#2b2d1b"
OD_WEB = tuple(c * t for c, t in zip(kc.hex_colour(OD), OLD_WEB_TINT))
OD_CUP = "#3d3e2c"

# The goggle retainer's rubber: matt black, a fine stipple.
RUBBER = "#161616"


def materials(finish="od"):
    cover = kc.pbr("pasgt_cover", kc.hex_colour(OD), 0.0, 0.88)
    FINISHES[finish](cover)
    paint = tuple(kc._principled(cover).inputs["Base Color"].default_value)[:3]
    web = kc.pbr("pasgt_webbing", tuple(c * t for c, t in zip(paint, OLD_WEB_TINT)), 0.0, 0.88)
    old_webbing(web)
    cup = kc.pbr("pasgt_chin_cup", kc.hex_colour(OD_CUP), 0.0, 0.8)
    kc.variation(cup, scale=0.02, colour=0.1, roughness=0.05, seed=7.0)
    band = kc.pbr("pasgt_headband", kc.hex_colour("#33342a"), 0.0, 0.75)
    kc.variation(band, scale=0.02, colour=0.1, roughness=0.08, seed=5.0)
    metal = kc.pbr("pasgt_hardware", kc.hex_colour("#1c1c1a"), 0.0, 0.42)
    kc.variation(metal, scale=0.01, colour=0.08, roughness=0.04, seed=3.0)
    rubber = kc.pbr("pasgt_rubber", kc.hex_colour(RUBBER), 0.0, 0.7)
    kc.variation(rubber, scale=0.008, colour=0.1, roughness=0.05, seed=9.0)
    kc.bump(rubber, kind="noise", pitch=0.0006, depth=0.00012)
    return {"cover": cover, "web": web, "band": band, "cup": cup, "metal": metal, "rubber": rubber}


# ---------------------------------------------------------------- camouflage covers
#
# The game's own camouflage, sampled by position on the helmet as the old helmet's covers were
# (tango-down blender/tools/character/kit/helmet_finishes.py cover() -> camo.sample()), so its
# shapes run on across texture seams. The pattern code below is tango-down
# blender/tools/materials/camo.py (noise, fbm, warp, cut, ridge, lay, spots and the four patterns),
# ported unchanged; the colours, seeds and tile are tango-down-assets/materials/camo.yaml's, as
# they are (albedo for the game's light). Woodland takes the M81 uniform's own colours and shape
# (tango-down-assets/materials/uniforms.yaml, entry m81) so the helmet matches the uniform.
# Covers are the old helmet's (tango-down-assets/characters/kit/helmet_pasgt.finishes.yaml:
# woodland, desert = dcu, chocolate_chip, urban, dpm) plus snow, which the library lacks: ours, a
# light grey-white with a faint grey cloud.

def _c_hash(ix, iy, iz, seed):
    h = (ix * 73856093) ^ (iy * 19349663) ^ (iz * 83492791) ^ (seed * 2654435761)
    h &= 0xFFFFFFFF
    h ^= h >> 13
    h = (h * 1274126177) & 0xFFFFFFFF
    h ^= h >> 16
    return h / 4294967295.0


def _c_noise(q, period, seed):
    i = np.floor(q).astype(np.int64)
    f = q - i
    f = f * f * (3 - 2 * f)
    out = np.zeros(len(q))
    for dx in (0, 1):
        wx = f[:, 0] if dx else 1 - f[:, 0]
        for dy in (0, 1):
            wy = f[:, 1] if dy else 1 - f[:, 1]
            for dz in (0, 1):
                wz = f[:, 2] if dz else 1 - f[:, 2]
                out += wx * wy * wz * _c_hash((i[:, 0] + dx) % period[0], (i[:, 1] + dy) % period[1],
                                              (i[:, 2] + dz) % period[2], seed)
    return out


def _c_fbm(pos, size, tile, seed, octaves=4):
    size = np.broadcast_to(np.asarray(size, dtype=float), (3,))
    out, amp, total = np.zeros(len(pos)), 1.0, 0.0
    for o in range(octaves):
        cells = np.maximum(1, np.round(tile * 2 ** o / size)).astype(np.int64)
        out += amp * _c_noise(pos * cells / tile, cells, seed + 101 * o)
        total += amp
        amp *= 0.5
    return out / total


def _c_warp(pos, size, amount, tile, seed):
    d = np.stack([_c_fbm(pos, size, tile, seed + 7 * k, 3) - 0.5 for k in range(3)], axis=1)
    return pos + d * 2 * amount


def _c_cut(field, level, soft=0.005):
    return np.clip((field - level) / soft + 0.5, 0, 1)


def _c_ridge(field):
    return 1 - np.abs(2 * field - 1)


def _c_lay(colour, mask, over):
    return colour * (1 - mask[:, None]) + over[None, :] * mask[:, None]


def _c_lin(hex_colour):
    return np.array(kc.hex_colour(hex_colour))


def _c_spots(pos, cell, tile, seed, keep, radius):
    cells = max(1, int(round(tile / cell)))
    q = pos * cells / tile
    base = np.floor(q).astype(np.int64)
    best = np.full(len(pos), 1e9)
    rad = np.zeros(len(pos))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = base + np.array([dx, dy, dz])
                w = c % cells
                there = _c_hash(w[:, 0], w[:, 1], w[:, 2], seed + 9) < keep
                centre = c + np.stack([_c_hash(w[:, 0], w[:, 1], w[:, 2], seed + k) for k in range(3)], 1)
                d = np.linalg.norm(q - centre, axis=1) * tile / cells
                r = radius[0] + (radius[1] - radius[0]) * _c_hash(w[:, 0], w[:, 1], w[:, 2], seed + 5)
                closer = there & (d - r < best - rad)
                best = np.where(closer, d, best)
                rad = np.where(closer, r, rad)
    return best, rad


def camo_woodland(colours, pos, tile, seed, shape=None):
    s = dict({"scale": 1.0, "rough": 0.0, "branch": 0.93, "keep": 0.50}, **(shape or {}))
    k = 1.0 / float(s["scale"])
    q = _c_warp(pos, (0.10 * k, 0.10 * k, 0.07 * k), 0.022 * k, tile, seed)
    if s["rough"]:
        q = _c_warp(q, (0.025 * k, 0.025 * k, 0.02 * k), float(s["rough"]) * k, tile, seed + 8)
    c = np.repeat(_c_lin(colours["base"])[None], len(pos), axis=0)
    c = _c_lay(c, _c_cut(_c_fbm(q, (0.14 * k, 0.14 * k, 0.10 * k), tile, seed + 1), 0.53), _c_lin(colours["brown"]))
    if "khaki" in colours:
        c = _c_lay(c, _c_cut(_c_fbm(q, (0.10 * k, 0.10 * k, 0.07 * k), tile, seed + 2), 0.64), _c_lin(colours["khaki"]))
    branch = _c_ridge(_c_fbm(_c_warp(q, (0.07 * k, 0.07 * k, 0.05 * k), 0.012 * k, tile, seed + 3),
                             (0.15 * k, 0.15 * k, 0.11 * k), tile, seed + 4, 3))
    keep = _c_fbm(q, (0.12 * k, 0.12 * k, 0.09 * k), tile, seed + 5, 2)
    return _c_lay(c, _c_cut(branch, float(s["branch"]), 0.01) * _c_cut(keep, float(s["keep"]), 0.01),
                  _c_lin(colours["black"]))


def camo_dcu(colours, pos, tile, seed):
    q = _c_warp(pos, (0.12, 0.12, 0.08), 0.02, tile, seed)
    c = np.repeat(_c_lin(colours["base"])[None], len(pos), axis=0)
    c = _c_lay(c, _c_cut(_c_fbm(q, (0.22, 0.22, 0.11), tile, seed + 1), 0.47), _c_lin(colours["light"]))
    wiggle = _c_warp(q, (0.04, 0.04, 0.03), 0.006, tile, seed + 2)
    streak = _c_ridge(_c_fbm(wiggle, (0.18, 0.18, 0.06), tile, seed + 3, 3))
    keep = _c_fbm(q, (0.14, 0.14, 0.09), tile, seed + 4, 2)
    return _c_lay(c, _c_cut(streak, 0.935, 0.01) * _c_cut(keep, 0.50, 0.01), _c_lin(colours["dark"]))


def camo_chocolate_chip(colours, pos, tile, seed):
    q = _c_warp(pos, (0.10, 0.10, 0.07), 0.02, tile, seed)
    c = np.repeat(_c_lin(colours["base"])[None], len(pos), axis=0)
    c = _c_lay(c, _c_cut(_c_fbm(q, (0.18, 0.18, 0.10), tile, seed + 1), 0.55), _c_lin(colours["light"]))
    brown = _c_fbm(q, (0.15, 0.15, 0.09), tile, seed + 2)
    c = _c_lay(c, _c_cut(brown, 0.55), _c_lin(colours["brown"]))
    core = brown + 0.08 * (_c_fbm(q, 0.03, tile, seed + 3, 2) - 0.5)
    c = _c_lay(c, _c_cut(core, 0.615), _c_lin(colours["dark"]))
    shadow = pos + np.array([0.0012, 0.0012, -0.0016])
    d, r = _c_spots(shadow, 0.020, tile, seed + 4, 0.85, (0.0028, 0.0050))
    c = _c_lay(c, _c_cut(r - d, 0.0, 0.0006), _c_lin(colours["rock_dark"]))
    d, r = _c_spots(pos, 0.020, tile, seed + 4, 0.85, (0.0028, 0.0050))
    return _c_lay(c, _c_cut(r * 0.9 - d, 0.0, 0.0006), _c_lin(colours["rock_light"]))


def camo_dpm(colours, pos, tile, seed):
    s = pos + np.stack([pos[:, 2], np.zeros(len(pos)), np.zeros(len(pos))], axis=1)
    q = _c_warp(s, (0.06, 0.06, 0.05), 0.016, tile, seed)
    c = np.repeat(_c_lin(colours["base"])[None], len(pos), axis=0)
    c = _c_lay(c, _c_cut(_c_fbm(q, (0.10, 0.10, 0.06), tile, seed + 1), 0.50), _c_lin(colours["green"]))
    c = _c_lay(c, _c_cut(_c_fbm(q, (0.11, 0.11, 0.07), tile, seed + 2), 0.47), _c_lin(colours["brown"]))
    stroke = _c_ridge(_c_fbm(_c_warp(q, (0.04, 0.04, 0.03), 0.008, tile, seed + 3),
                             (0.10, 0.10, 0.05), tile, seed + 4, 3))
    keep = _c_fbm(q, (0.09, 0.09, 0.06), tile, seed + 5, 2)
    return _c_lay(c, _c_cut(stroke, 0.91, 0.01) * _c_cut(keep, 0.47, 0.01), _c_lin(colours["black"]))


def camo_snow(colours, pos, tile, seed):
    """Ours (the library has no snow): light grey-white with a faint grey cloud."""
    c = np.repeat(_c_lin(colours["base"])[None], len(pos), axis=0)
    cloud = np.clip((_c_fbm(pos, 0.09, tile, seed, 3) - 0.45) / 0.30, 0, 1) * 0.7
    return _c_lay(c, cloud, _c_lin(colours["grey"]))


# name: (pattern, seed, tile, colours, shape, webbing colour). Webbing (and the chin cup, 0.7 of
# it): OD for the green covers, coyote for the desert ones, near black for urban, light grey snow.
COYOTE = "#6e5a42"
COVERS = {
    "woodland": (camo_woodland, 11, 0.6, {"base": "#3a3f22", "brown": "#352618", "khaki": "#5d533e",
                                          "black": "#13110f"},
                 {"scale": 1.6, "rough": 0.006, "branch": 0.94, "keep": 0.45}, None),
    "desert": (camo_dcu, 23, 0.6, {"base": "#907f6a", "light": "#746c53", "dark": "#593529"}, None, COYOTE),
    "chocolate_chip": (camo_chocolate_chip, 31, 0.6, {"base": "#82745e", "light": "#8e8779", "brown": "#623c2e",
                                                      "dark": "#46281f", "rock_dark": "#0b0808",
                                                      "rock_light": "#95928f"}, None, COYOTE),
    "urban": (camo_woodland, 37, 0.6, {"base": "#656562", "brown": "#373739", "black": "#111113"}, None, "#2a2a2b"),
    "dpm": (camo_dpm, 43, 0.6, {"base": "#5c563d", "green": "#28361d", "brown": "#312118", "black": "#110e0b"},
            None, None),
    "snow": (camo_snow, 5, 0.6, {"base": "#cbccc8", "grey": "#a2a4a1"}, None, "#a7a8a4"),
}
BAKED = ("od",) + tuple(COVERS)


# ---------------------------------------------------------------- builds

def build_high(m):
    """The high source by group (see GROUPS)."""
    shell = skin("pasgt_shell_high", "high", m["cover"])
    tree = surface_tree(shell)
    band = Headband(tree)
    cover = [shell, seams("pasgt_cover_seams_high", m["cover"]),
             cover_rivets(tree, band, m["cover"])] + retainer(tree, "high", m["rubber"], m["metal"])
    soften(cover[-2:-1], 0.8)
    susp = suspension(band, tree, "high", m)
    soften([o for o in susp if not o.name.startswith("pasgt_rivet_heads")], 1.2)
    chin = chinstrap(band, "high", m)
    soften(chin[:3], 0.7)
    return {"shell": cover, "suspension": susp, "chinstrap": chin}, tree, band


def build_low(tree, band):
    shell = [skin("pasgt_shell_low", "low")] + retainer(tree, "low")
    return {"shell": shell, "suspension": suspension(band, tree, "low", None),
            "chinstrap": chinstrap(band, "low", None)}


# Texel density by part, percent of the outer cover's (the inside of the shell is set in skin()).
DENSITY = {"pasgt_retainer_low": 100, "pasgt_headband_low": 55,
           "pasgt_crown_pad_low": 45, "pasgt_sling_low": 45, "pasgt_rivet_spacers_low": 25,
           "pasgt_chinstrap_low": 80, "pasgt_nape_straps_low": 70, "pasgt_chin_cup_low": 80,
           "pasgt_hardware_low": 70}


def prepare_low(lows):
    """UV each low part, tag its faces with its group and density, join them for the bake."""
    parts = []
    for gi, group in enumerate(GROUPS):
        for obj in lows[group]:
            mesh = obj.data
            if obj.name.startswith("pasgt_shell"):
                bpy.ops.object.select_all(action="DESELECT")
                obj.select_set(True)
                bpy.context.view_layer.objects.active = obj
                bpy.ops.object.mode_set(mode="EDIT")
                bpy.ops.mesh.select_all(action="SELECT")
                bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0.0)
                bpy.ops.object.mode_set(mode="OBJECT")
            else:
                kc._ensure_uv(obj, TEXTURE, 4)
                layer = mesh.attributes.new("uvw", "INT", "FACE")
                layer.data.foreach_set("value", [DENSITY[obj.name]] * len(mesh.polygons))
            layer = mesh.attributes.new("group", "INT", "FACE")
            layer.data.foreach_set("value", [gi] * len(mesh.polygons))
            parts.append(obj)
    low = kc.join(parts, NAME + "_bake")
    kc.smooth_by_angle(low, 50.0)
    pack_uvs(low)
    return low


def pack_uvs(low, size=TEXTURE, margin_px=6):
    """Scale every UV island to its texel density (face attribute uvw, percent), then let
    Blender pack them (concave shapes, any rotation) as large as they fit."""
    bm = bmesh.new()
    bm.from_mesh(low.data)
    bm.faces.ensure_lookup_table()
    uv = bm.loops.layers.uv.active
    weight = bm.faces.layers.int["uvw"]
    parent = list(range(len(bm.faces)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for e in bm.edges:
        if len(e.link_loops) != 2:
            continue
        l1, l2 = e.link_loops
        if (l1[uv].uv - l2.link_loop_next[uv].uv).length < 1e-6 and \
                (l1.link_loop_next[uv].uv - l2[uv].uv).length < 1e-6:
            parent[find(l1.face.index)] = find(l2.face.index)
    islands = {}
    for f in bm.faces:
        islands.setdefault(find(f.index), []).append(f)

    def uv_area(face):
        pts = [l[uv].uv for l in face.loops]
        return abs(sum(pts[i].x * pts[i - 1].y - pts[i - 1].x * pts[i].y for i in range(len(pts)))) / 2

    for faces in islands.values():
        a3 = sum(f.calc_area() for f in faces)
        a2 = sum(uv_area(f) for f in faces)
        if a2 <= 1e-14 or a3 <= 1e-14:
            continue
        scale = min(f[weight] for f in faces) / 100.0 * math.sqrt(a3 / a2)
        for f in faces:
            for l in f.loops:
                l[uv].uv = l[uv].uv * scale
    bm.to_mesh(low.data)
    bm.free()
    bpy.ops.object.select_all(action="DESELECT")
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, rotate_method="ANY", scale=True, margin_method="FRACTION",
                            margin=margin_px / size, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    mesh = low.data
    weights = [0] * len(mesh.polygons)
    mesh.attributes["uvw"].data.foreach_get("value", weights)
    data = mesh.uv_layers.active.data
    area3 = area2 = used = 0.0
    for poly, w in zip(mesh.polygons, weights):
        pts = [data[i].uv for i in poly.loop_indices]
        a2 = abs(sum(pts[i].x * pts[i - 1].y - pts[i - 1].x * pts[i].y for i in range(len(pts)))) / 2
        used += a2
        if w == 100:
            area3 += poly.area
            area2 += a2
    density = math.sqrt(area2 / area3) * size / 1000.0
    print("%s: UV %d islands, sheet use %.0f%%, cover %.2f px/mm (%.2f mm a texel)" % (
        NAME, len(islands), 100 * used, density, 1.0 / density))
    return density


def fill_missed(images, floor=0.3, passes=6):
    """Texels a bake ray missed are left at roughness 0 and black (a glint at a strap's leaning
    end wall). Nothing on this helmet is smoother than 0.5, so fill every texel under floor
    from its baked neighbours, in all four maps. Returns how many were filled inside the
    islands' first pass (the rest only widens the margin)."""
    import numpy as np
    size = images["roughness"].size
    maps = {k: np.array(img.pixels[:], dtype=np.float32).reshape(size[1], size[0], 4) for k, img in images.items()}
    good = maps["roughness"][:, :, 0] >= floor
    first = 0
    for step in range(passes):
        weight = np.zeros(good.shape, np.float32)
        sums = {k: np.zeros_like(m) for k, m in maps.items()}
        for axis, shift in ((0, 1), (0, -1), (1, 1), (1, -1)):
            g = np.roll(good, shift, axis).astype(np.float32)
            weight += g
            for k, m in maps.items():
                sums[k] += np.roll(m, shift, axis) * g[:, :, None]
        grow = (~good) & (weight > 0)
        if step == 0:
            first = int(grow.sum())
        for k, m in maps.items():
            m[grow] = sums[k][grow] / weight[grow][:, None]
        good = good | grow
    for k, img in images.items():
        img.pixels.foreach_set(maps[k].ravel())
        img.update()
        img.pack()
    return first


def _emitter(name, colour=None, coords=False):
    """A flat emission material for a data bake: a colour, or the object position + 1 m (kept
    positive through the bake)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    if coords:
        add = nt.nodes.new("ShaderNodeVectorMath")
        add.operation = "ADD"
        add.inputs[1].default_value = (1.0, 1.0, 1.0)
        nt.links.new(nt.nodes.new("ShaderNodeTexCoord").outputs["Object"], add.inputs[0])
        nt.links.new(add.outputs["Vector"], emit.inputs["Color"])
    else:
        emit.inputs["Color"].default_value = tuple(colour) + (1.0,)
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def bake_data(low, high_objs, name, assign, default, float_buffer=False, swap=None):
    """An EMIT bake of the high objects with their materials swapped for data emitters (assign:
    material name -> emitter, anything else default), or with swap set, of their own materials'
    swap input (kc._Swap), on the low mesh's UVs with the main bake's settings. Returns the image
    (unpacked: it is not a texture of the asset)."""
    scene = bpy.context.scene
    engine = scene.render.engine
    scene.render.engine = "CYCLES"
    kc._use_gpu(scene)
    scene.cycles.samples = 16
    img = bpy.data.images.new(name, TEXTURE, TEXTURE, alpha=False, float_buffer=float_buffer)
    img.colorspace_settings.name = "Non-Color"
    kept = list(low.data.materials)
    target = kc._target_material(name + "_target")
    low.data.materials.clear()
    low.data.materials.append(target)
    undo = []
    for o in high_objs if not swap else []:
        for slot in o.material_slots:
            undo.append((slot, slot.material))
            slot.material = assign.get(slot.material.name if slot.material else "", default)
    sampled = list({sl.material.name: sl.material for o in high_objs for sl in o.material_slots if sl.material}.values())
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in high_objs:
        o.select_set(True)
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    kc._set_target([target], img)
    with kc._Swap(sampled if swap else [], swap or "Base Color"):
        bpy.ops.object.bake(type="EMIT", use_selected_to_active=True, margin=4, margin_type="EXTEND",
                            use_clear=True, target="IMAGE_TEXTURES", uv_layer=low.data.uv_layers.active.name,
                            cage_extrusion=0.003, max_ray_distance=0.0075)
    for slot, mat in undo:
        slot.material = mat
    low.data.materials.clear()
    for mat in kept:
        low.data.materials.append(mat)
    bpy.data.materials.remove(target)
    scene.render.engine = engine
    return img


def bake_finish_data(low, high_objs, m):
    """Where each texel lies on the helmet (cover position, metres), which part it is (R cover,
    G webbing, B chin cup) and the OD base colour again in floating point (linear): what
    paint_finishes() needs. The dark OD in an 8-bit picture keeps too few levels of the cloth's
    shading to divide by."""
    black = _emitter("pasgt_data_black", (0.0, 0.0, 0.0))
    pos = bake_data(low, high_objs, NAME + "_data_position", {m["cover"].name: _emitter("pasgt_data_pos", coords=True)},
                    black, float_buffer=True)
    mask = bake_data(low, high_objs, NAME + "_data_mask", {
        m["cover"].name: _emitter("pasgt_data_r", (1.0, 0.0, 0.0)),
        m["web"].name: _emitter("pasgt_data_g", (0.0, 1.0, 0.0)),
        m["cup"].name: _emitter("pasgt_data_b", (0.0, 0.0, 1.0))}, black)
    shade = bake_data(low, high_objs, NAME + "_data_shade", {}, None, float_buffer=True, swap="Base Color")
    return pos, mask, shade


def _to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def paint_finishes(shade_img, pos_img, mask_img):
    """Every camouflage cover's base-colour map from the OD bake: the cover material is linear in
    its print (cloth tone, weave, grain and scuffs all multiply it), so a texel's finish colour is
    the print there times the OD bake over the OD colour; the webbing and chin cup likewise with
    the finish's webbing colour. Returns {finish: image}."""
    import time
    w, h = shade_img.size
    od = np.array(shade_img.pixels[:], dtype=np.float64).reshape(-1, 4)[:, :3]
    pos = np.array(pos_img.pixels[:], dtype=np.float64).reshape(-1, 4)[:, :3] - 1.0
    mask = np.array(mask_img.pixels[:], dtype=np.float64).reshape(-1, 4)[:, :3]
    cover, web, cup = mask[:, 0], mask[:, 1], mask[:, 2]
    tone = od / np.array(kc.hex_colour(OD))[None]
    web_tone = od / np.array(OD_WEB)[None]
    cup_tone = od / np.array(kc.hex_colour(OD_CUP))[None]
    at = np.flatnonzero(cover > 0.01)
    out = {}
    for finish, (pattern, seed, tile, colours, shape, webbing) in COVERS.items():
        began = time.time()
        extra = {"shape": shape} if shape else {}
        lin = od.copy()
        printed = pattern(colours, pos[at], tile, seed, **extra)
        lin[at] = od[at] + (printed * tone[at] - od[at]) * cover[at, None]
        if webbing:
            wc = np.array(kc.hex_colour(webbing))
            lin = lin + (wc[None] * web_tone - lin) * web[:, None]
            lin = lin + (0.7 * wc[None] * cup_tone - lin) * cup[:, None]
        img = bpy.data.images.new("%s_basecolor_%s" % (NAME, finish), w, h, alpha=False)
        img.colorspace_settings.name = "sRGB"
        rgba = np.ones((w * h, 4))
        rgba[:, :3] = _to_srgb(lin)
        img.pixels.foreach_set(rgba.ravel().astype(np.float32))
        img.update()
        img.pack()
        img.use_fake_user = True
        out[finish] = img
        print("%s: painted %s (%d cover texels) in %.1f s" % (NAME, finish, len(at), time.time() - began))
    return out


def swap_basecolour(objects, image):
    """Point the baked material's base-colour texture at image (one finish); returns the old one."""
    mats = {s.material.name: s.material for o in objects for s in o.material_slots if s.material}
    old = None
    for mat in mats.values():
        for node in mat.node_tree.nodes:
            if node.type == "TEX_IMAGE" and node.label == "basecolor":
                old, node.image = node.image, image
    return old


FINISH_STILLS = os.path.join(kc.ROOT, "out", "armour", NAME, "finishes")


def finish_still(finish, objects):
    """The baked quarter still of one finish, copied to FINISH_STILLS/<finish>_quarter.png."""
    import glob
    import shutil
    kc.render_iteration(NAME, "finish-" + finish, objects)
    frames = os.path.join(kc.OUT_DIR, NAME, "iterations", "frames")
    latest = max(glob.glob(os.path.join(frames, "*_finish-%s_quarter.png" % finish)), key=os.path.getmtime)
    os.makedirs(FINISH_STILLS, exist_ok=True)
    shutil.copy(latest, os.path.join(FINISH_STILLS, finish + "_quarter.png"))


def bake_apart(low, high, sign):
    """Move each group's low faces and high objects BAKE_APART * index along X (sign -1 undoes it)."""
    groups = [0] * len(low.data.polygons)
    low.data.attributes["group"].data.foreach_get("value", groups)
    shift = {}
    for poly, gi in zip(low.data.polygons, groups):
        for v in poly.vertices:
            shift[v] = gi
    for v in low.data.vertices:
        v.co.x += sign * BAKE_APART * shift.get(v.index, 0)
    for gi, group in enumerate(GROUPS):
        for obj in high[group]:
            obj.location.x += sign * BAKE_APART * gi
    bpy.context.view_layer.update()


def split_low(low):
    """The baked mesh into the helmet (shell and cover) and its suspension and chinstrap children."""
    made = {}
    for gi, suffix in ((1, ".suspension"), (2, ".chinstrap")):
        bpy.ops.object.select_all(action="DESELECT")
        low.select_set(True)
        bpy.context.view_layer.objects.active = low
        before = set(bpy.data.objects.keys())
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_mode(type="FACE")
        bpy.ops.mesh.select_all(action="DESELECT")
        bm = bmesh.from_edit_mesh(low.data)
        layer = bm.faces.layers.int["group"]
        for face in bm.faces:
            face.select_set(face[layer] == gi)
        bmesh.update_edit_mesh(low.data)
        bpy.ops.mesh.separate(type="SELECTED")
        bpy.ops.object.mode_set(mode="OBJECT")
        new = bpy.data.objects[next(iter(set(bpy.data.objects.keys()) - before))]
        new.name = new.data.name = NAME + suffix
        made[gi] = new
    low.name = low.data.name = NAME
    for child in made.values():
        child.parent = low
        child.matrix_parent_inverse = Matrix.Identity(4)
    for obj in [low] + list(made.values()):
        for name in ("group", "uvw"):
            if name in obj.data.attributes:
                obj.data.attributes.remove(obj.data.attributes[name])
    return low, made[1], made[2]


def head_point(band):
    pts = [band.point(360.0 * k / 360, 0.5) for k in range(360)]
    c = sum(pts, Vector()) / len(pts)
    return Vector((0.0, round(c.y, 1), round(c.z, 1)))


def orientation(name, study_mm, up, back):
    """An empty at a study-frame point with game axes +Y = up, +Z = back (study-frame vectors)."""
    y, z = Vector(up).normalized(), Vector(back).normalized()
    x = y.cross(z)
    g = lambda v: Vector(P(*v)).normalized()
    empty = bpy.data.objects.new(name, None)
    empty.empty_display_type = "ARROWS"
    empty.empty_display_size = 0.03
    bpy.context.scene.collection.objects.link(empty)
    # Blender's columns: game X, game -Z (Blender +Y), game Y (Blender +Z)
    empty.matrix_world = Matrix.Translation(P(*study_mm)) @ Matrix((g(x), g(-z), g(y))).transposed().to_4x4()
    game = lambda v: (v.x, v.z, -v.y)
    return empty, (game(x), game(y), game(z))


def make_sockets(band):
    """socket.head and socket.goggles; expected glb positions (m, relative to socket.head) and axes."""
    head = head_point(band)
    a = math.radians(GOGGLES_PITCH)
    made, expected = {}, {}
    for name, where, up, back in (
            ("socket.head", head, (0, 0, 1), (0, -1, 0)),
            ("socket.goggles", Vector(GOGGLES_HEAD), (0, -math.sin(a), math.cos(a)), (0, -math.cos(a), -math.sin(a)))):
        empty, axes = orientation(name, where, up, back)
        d = (Vector(where) - head) * MM
        made[name] = empty
        expected[name] = ((d.x, d.z, -d.y), axes)
        print("%s: %s at %s mm (study frame), axes x %s y %s z %s (game)" % (
            NAME, name, tuple(round(c, 1) for c in where), *[tuple(round(c, 3) for c in v) for v in axes]))
    return made, expected


def export_glb(objects, name=NAME):
    for o in kc._sockets():
        if o.parent is None:
            world = o.matrix_world.copy()
            o.parent = objects[0]
            o.matrix_parent_inverse = Matrix.Identity(4)
            o.matrix_world = world
    return kc.export_glb(name, objects, origin="socket.head")


def verify_glb(path, expected):
    with open(path, "rb") as handle:
        data = handle.read()
    length, _ = struct.unpack("<II", data[12:20])
    doc = json.loads(data[20:20 + length])
    nodes = doc["nodes"]
    parent = {c: i for i, n in enumerate(nodes) for c in n.get("children", [])}

    def local(node):
        if "matrix" in node:
            m = node["matrix"]
            return Matrix([[m[c * 4 + r] for c in range(4)] for r in range(4)])
        t = node.get("translation", [0, 0, 0])
        x, y, z, w = node.get("rotation", [0, 0, 0, 1])
        s = node.get("scale", [1, 1, 1])
        return (Matrix.Translation(t) @ Quaternion((w, x, y, z)).to_matrix().to_4x4()
                @ Matrix.Diagonal((s[0], s[1], s[2], 1.0)))

    def world(i):
        m = local(nodes[i])
        while i in parent:
            i = parent[i]
            m = local(nodes[i]) @ m
        return m

    meshes = (NAME, NAME + ".suspension", NAME + ".chinstrap")
    by_name = {n.get("name"): i for i, n in enumerate(nodes)}
    problems = ["node %s is missing" % n for n in meshes + tuple(expected) if n not in by_name]
    if problems:
        raise SystemExit("%s: GLB check failed: %s" % (NAME, "; ".join(problems)))
    for name in meshes[1:] + tuple(expected):
        if parent.get(by_name[name]) != by_name[NAME]:
            problems.append("%s is not a child of %s" % (name, NAME))
    counts = {}
    for name in meshes:
        if "mesh" not in nodes[by_name[name]]:
            problems.append("%s has no mesh" % name)
            continue
        mesh = doc["meshes"][nodes[by_name[name]]["mesh"]]
        counts[name] = sum(doc["accessors"][p["indices"]]["count"] // 3 for p in mesh["primitives"])
    total = sum(counts.values())
    if not LOW_TRIS[0] <= total <= LOW_TRIS[1]:
        problems.append("%d triangles outside %s" % (total, LOW_TRIS))
    if (world(by_name[NAME]).translation).length > 1e-6:
        problems.append("%s is not at the origin" % NAME)
    for name, (position, axes) in expected.items():
        m = world(by_name[name])
        if (m.translation - Vector(position)).length > 2e-5:
            problems.append("%s at %s, expected %s" % (name, tuple(round(c, 5) for c in m.translation), position))
        rot = m.to_3x3()
        for label, column, want in zip("XYZ", range(3), axes):
            got = rot.col[column].normalized()
            if (got - Vector(want).normalized()).length > 1e-3:
                problems.append("%s %s axis is %s, expected %s" % (
                    name, label, tuple(round(c, 3) for c in got), tuple(round(c, 3) for c in want)))
    if problems:
        raise SystemExit("%s: GLB check failed: %s" % (NAME, "; ".join(problems)))
    print("%s: GLB check passed: %s tris (%d), sockets %s" % (NAME, counts, total, {
        n: (tuple(round(c * 1000, 2) for c in world(by_name[n]).translation),
            tuple(tuple(round(c, 3) for c in world(by_name[n]).to_3x3().col[k]) for k in range(3)))
        for n in expected}))


# ---------------------------------------------------------------- stills

UNDER_CAMERA = (120.0, -230.0, -560.0)   # study mm: behind, right and below, looking up inside


def render_under(tag, objects):
    """An underside still beside the iteration's (render_iteration's floor would hide it)."""
    frames = os.path.join(kc.OUT_DIR, NAME, "iterations", "frames")
    index = max(kc._next_index(frames) - 1, 1)
    scene = bpy.data.scenes.new("pasgt_under")
    made = []
    try:
        scene.render.engine = "BLENDER_EEVEE"
        scene.render.resolution_x, scene.render.resolution_y = 960, 720
        scene.view_settings.view_transform = "Standard"
        scene.eevee.taa_render_samples = 48
        world = bpy.data.worlds.new("pasgt_under")
        world.use_nodes = True
        world.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.45, 0.45, 1)
        scene.world = world
        made.append(world)
        for obj in objects:
            chain = obj
            while chain is not None:
                if chain.name not in scene.collection.objects:
                    scene.collection.objects.link(chain)
                chain = chain.parent
        cam = bpy.data.objects.new("pasgt_under_cam", bpy.data.cameras.new("pasgt_under_cam"))
        scene.collection.objects.link(cam)
        scene.camera = cam
        cam.data.lens = 58
        cam.location = P(*UNDER_CAMERA)
        cam.rotation_euler = (Vector(P(0, 15, -25)) - cam.location).to_track_quat("-Z", "Z").to_euler()
        made += [cam, cam.data]
        for direction, energy in (((0.3, -0.5, -0.6), 3.0), ((-0.4, 0.2, 0.5), 2.0), ((0.0, 0.6, -0.4), 1.2)):
            light = bpy.data.objects.new("pasgt_sun", bpy.data.lights.new("pasgt_sun", "SUN"))
            light.data.energy = energy
            light.data.angle = math.radians(20.0)   # soft shadows: hard ones read as gloss inside
            light.rotation_euler = (-Vector(direction)).to_track_quat("-Z", "Z").to_euler()
            scene.collection.objects.link(light)
            made += [light, light.data]
        path = os.path.join(frames, "%02d_%s_under.png" % (index, tag))
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True, scene=scene.name)
    finally:
        bpy.data.scenes.remove(scene)
        for block in made:
            try:
                kind = {bpy.types.Object: bpy.data.objects, bpy.types.Camera: bpy.data.cameras,
                        bpy.types.SunLight: bpy.data.lights, bpy.types.World: bpy.data.worlds}[type(block)]
                kind.remove(block)
            except (ReferenceError, KeyError):
                pass
    return path


def stills(tag, objects, sockets=False):
    kc.render_iteration(NAME, tag, objects, sockets=sockets)
    render_under(tag, objects)


def save_wip():
    os.makedirs(os.path.dirname(WIP), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=WIP, copy=True)
    print("%s: wrote %s" % (NAME, WIP))


def report(result):
    print("%s: QA pass=%s" % (NAME, result["pass"]))
    for line in result["errors"]:
        print("%s: QA error: %s" % (NAME, line))
    for line in result["warnings"]:
        print("%s: QA warning: %s" % (NAME, line))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default="v1")
    parser.add_argument("--out-dir", help="read by lib/outdir.py")
    parser.add_argument("--layout", help="read by lib/outdir.py")
    parser.add_argument("--finish", default="od", choices=sorted(FINISHES), help="the cover's print")
    parser.add_argument("--low", action="store_true", help="also build and render the unbaked low mesh")
    parser.add_argument("--qa", action="store_true", help="QA the unbaked low mesh (with --low)")
    parser.add_argument("--bake", action="store_true", help="bake, QA, export the glb, verify it, save the .blend")
    parser.add_argument("--no-render", action="store_true")
    args = parser.parse_args(argv)

    kc.reset_scene()
    m = materials(args.finish)
    high, tree, band = build_high(m)
    every_high = [o for group in GROUPS for o in high[group]]
    sockets, expected = make_sockets(band)
    for group in GROUPS:
        print("%s: high %s %d tris" % (NAME, group, kc.tris(high[group])))
    print("%s: high %d tris, %s mm (x/y/z)" % (NAME, kc.tris(every_high), kc.dimensions_mm(every_high)))
    save_wip()
    if not args.no_render:
        stills(args.tag, every_high, sockets=True)
    if not (args.low or args.bake):
        return

    lows = build_low(tree, band)
    every_low = [o for group in GROUPS for o in lows[group]]
    for obj in every_low:
        print("%s: low part %s %d tris" % (NAME, obj.name, kc.tris([obj])))
    total = kc.tris(every_low)
    print("%s: low %d tris, %s mm (x/y/z)" % (NAME, total, kc.dimensions_mm(every_low)))
    if not LOW_TRIS[0] <= total <= LOW_TRIS[1]:
        raise SystemExit("%s: %d low tris outside the budget %s" % (NAME, total, LOW_TRIS))
    if args.low and not args.bake:
        if args.qa:
            report(kc.qa(every_low))
        if not args.no_render:
            stills(args.tag + "-low", every_low)
        return

    low = prepare_low(lows)
    bake_apart(low, high, +1)
    if args.finish != "od":
        raise SystemExit("%s: --bake bakes the od cover (the camouflage covers are painted from it)" % NAME)
    images = kc.bake_high_to_low(low, every_high, NAME, size=TEXTURE, extrusion=0.003, max_ray_distance=0.0075)
    pos_img, mask_img, shade_img = bake_finish_data(low, every_high, m)
    bake_apart(low, high, -1)
    filled = fill_missed(dict(images, position=pos_img, mask=mask_img, shade=shade_img))
    print("%s: filled %d missed texels" % (NAME, filled))
    prints = paint_finishes(shade_img, pos_img, mask_img)
    for img in (pos_img, mask_img, shade_img):
        bpy.data.images.remove(img)
    parts = split_low(low)
    for obj in parts:
        print("%s: %s %d tris" % (NAME, obj.name, kc.tris([obj])))
    for obj in every_high:
        obj.hide_set(True)
        obj.hide_render = True
    result = kc.qa(list(parts))
    report(result)
    if not result["pass"]:
        raise SystemExit("%s: QA failed" % NAME)
    path = export_glb(list(parts))
    verify_glb(path, expected)
    for finish, img in prints.items():
        od = swap_basecolour(parts, img)
        verify_glb(export_glb(list(parts), "%s_%s" % (NAME, finish)), expected)
        if not args.no_render:
            finish_still(finish, list(parts))
        swap_basecolour(parts, od)
    kc.save_blend(NAME)
    if not args.no_render:
        stills("baked", list(parts))
        finish_still(BAKED[0], list(parts))


main()
