"""The fixed stock, stepped down to a deep square toe, with its rubber pad and the sling plate."""
import math

from weapon_kit import mesh
from weapon_kit.hk_rifle import TURNED
from weapon_kit.hk_rifle.furniture import at
from weapon_kit.shapes import crease

from . import shading
from .frame import K, made, mm, pts

Y, Z = K.Y, K.Z
TOP = [(3168, 266), (3178, 268), (3190, 277), (3205, 294), (3225, 313), (3250, 330), (3280, 344), (3315, 354), (3350, 359.5), (3390, 361), (4040, 348), (4070, 345)]
FLOOR = [(3168, 539), (3180, 541), (3200, 545), (3240, 554), (3540, 616), (3556, 620), (3566, 625), (3574, 634), (3578, 645), (3580, 658), (3581, 712), (3583, 728), (3588, 742),
         (3597, 751), (3610, 755), (4070, 807)]
# half widths under the comb and at the middle, and the middle's row; the sides draw in below it
HALVES = [(3168, 13.0, 18.2, 402), (3205, 12.7, 17.4, 425), (3260, 12.6, 16.8, 444), (3390, 13.4, 16.6, 462), (3560, 14.2, 17.4, 470), (3700, 14.8, 18.2, 470), (4070, 16.0, 19.8, 470)]
DRAW = 0.042
COLS = (3168, 3178, 3190, 3205, 3225, 3250, 3280, 3315, 3350, 3390, 3540, 3556, 3566, 3574, 3578, 3580, 3581, 3583, 3588, 3597, 3610, 3800, 4066)
STEPS = (4, 2, 5)
SEAM = 4067.0
HEEL = [(316, 4163), (322, 4178), (331, 4187), (346, 4193), (362, 4195), (380, 4194), (420, 4187), (470, 4178), (530, 4166), (590, 4159), (640, 4157), (700, 4159), (750, 4164), (785, 4169),
        (804, 4170), (816, 4167), (825, 4156), (831, 4142)]
PAD_TOP = [(0.0, 345.5), (0.12, 343), (0.35, 335), (0.6, 326), (0.82, 319.5), (1.0, 318)]
PAD_FLOOR = [(0.0, 806), (0.12, 808.5), (0.35, 816), (0.6, 823), (0.82, 828), (1.0, 829.5)]
PLATE = [(3697, 502, 3), (3782, 442, 5), (3800, 438, 5), (3930, 438, 5), (3946, 442, 5), (4034, 502, 3), (4034, 528, 3), (3946, 588, 5), (3930, 592, 5), (3800, 592, 5), (3782, 588, 5),
         (3697, 528, 3)]
OPENING = (3795.0, 3918.0, 460.0, 570.0)
RIVETS = ((3733, 515), (3985, 515), (3978, 653))


def _section(top, floor, halves, grow=0.0):
    ht, hb = (mm(h) + grow for h in halves[:2])
    middle = Z(halves[2])
    hf = hb - DRAW * (middle - floor)
    side = [(hf, floor - grow, mm(9)), (hb, middle, mm(60)), (ht, top + grow, mm(12.5))]
    poly = side + [(-x, z, r) for x, z, r in reversed(side)]
    return mesh.fillet(poly, 0.0, steps=list(STEPS) + list(reversed(STEPS)))


def _ring(col, grow=0.0, at_col=None):
    halves = [at(HALVES, col, k) for k in (1, 2, 3)]
    y = Y(col if at_col is None else at_col)
    return [(x, y, z) for x, z in _section(Z(at(TOP, col)), Z(at(FLOOR, col)), halves, grow)]


def cap_edge(z):
    """The half width the end cap's rear edge comes out to."""
    line = sorted((h, x) for x, _, h in _ring(COLS[0], mm(0.9)) if x > 0)
    return at(line, z)


def _body(bm):
    rings = [_ring(COLS[0], -mm(1.8), COLS[0] - 34), _ring(COLS[0], -mm(0.6), COLS[0] - 8)]
    mesh.loft(bm, rings + [_ring(c) for c in COLS])


def _side(col, z):
    line = sorted((h, x) for x, _, h in _ring(col) if x > 0)
    return at(line, z)


FACE = _side(3850, Z(500))


def _body_cuts(bm):
    c0, c1, r0, r1 = OPENING
    mesh.slab(bm, pts([(c0, r0, 1.5), (c1, r0, 1.5), (c1, r1, 1.5), (c0, r1, 1.5)]), FACE - mm(16), FACE + mm(8), 0.0)
    for c, r in RIVETS:
        y, z = K.P(c, r)
        for side in (1, -1):
            mesh.cylinder(bm, (side * mm(8), y, z), (side * mm(30), y, z), mm(5.2), 12)


def _pad(bm):
    """The rubber pad: flared to the shoulder and hollowed along its back."""
    halves = [at(HALVES, 4066, k) for k in (1, 2, 3)]
    rings = []
    for t, inset in ((-0.06, 1.6), (0.0, 0.0), (0.35, -0.3), (0.6, -0.6), (0.82, -0.6), (0.92, 0.3), (0.975, 1.8), (1.0, 4.2)):
        top, floor = Z(at(PAD_TOP, t)), Z(at(PAD_FLOOR, t))
        ring = []
        for x, z in _section(top, floor, halves, -mm(inset)):
            row = K.grip_row - z / K.px(1)
            heel = at(HEEL, row)
            ring.append((x, Y(SEAM + (heel - SEAM) * t), z))
        rings.append(ring)
    last = rings[-1]
    mid = sum(p[2] for p in last) / len(last)
    for k in (0.62, 0.24):
        ring = []
        for x, _, z in last:
            h = mid + (z - mid) * (0.35 + 0.65 * k if k < 0.5 else 0.93)
            row = K.grip_row - h / K.px(1)
            ring.append((x * k, Y(at(HEEL, row)) - mm(0.6) * (1 - k), h))
        rings.append(ring)
    mesh.loft(bm, rings)


def _fittings(bm):
    """The sling plate round its opening, its bar, and the bushes through the stock."""
    c0, c1, r0, r1 = OPENING
    x = FACE
    outer = mesh.fillet(pts(PLATE), 0.0, 2)
    n = len(outer)
    hole = _around(c0 + 5, c1 - 5, r0 + 5, r1 - 5, outer)
    inner = mesh.offset(outer, mm(1.0))
    rows = [[(x - mm(1.0), *p) for p in outer], [(x + mm(1.0), *p) for p in outer], [(x + mm(1.8), *p) for p in inner],
            [(x + mm(1.8), *p) for p in hole], [(x - mm(9), *p) for p in hole]]
    mesh.loft(bm, rows, cap=False)
    mesh.cylinder(bm, (x - mm(4), Y(3876), Z(r0 - 4)), (x - mm(4), Y(3876), Z(r1 + 4)), mm(1.6), 8)
    for c, r in RIVETS:
        y, z = K.P(c, r)
        for side in (1, -1):
            face = FACE + mm(1.8) if side > 0 and r < 600 else _side(c, z)
            mesh.lathe(bm, [(-mm(9.0), mm(6.2)), (mm(0.8), mm(6.2)), (mm(1.6), mm(5.2)), (mm(1.6), mm(4.4)), (-mm(8), mm(3.4)), (-mm(8), 0)], (side * face, y, z), (side, 0, 0), 10)
    y, z = K.P(3222, 504)
    for side in (1, -1):
        mesh.lathe(bm, [(-mm(2), mm(5.0)), (mm(1.8), mm(5.0)), (mm(2.6), mm(4.2)), (mm(2.6), 0)], (side * _side(3222, z), y, z), (side, 0, 0), 14)


def _around(c0, c1, r0, r1, outer):
    """A point on the square opening's edge for each point of the plate's outline."""
    ym, zm = (Y(c0) + Y(c1)) / 2, (Z(r0) + Z(r1)) / 2
    hy, hz = (Y(c1) - Y(c0)) / 2, (Z(r0) - Z(r1)) / 2
    out = []
    for y, z in outer:
        u, v = y - ym, z - zm
        k = 1.0 / max(abs(u) / hy, abs(v) / hz)
        out.append((ym + u * k, zm + v * k))
    return out


def build():
    made("Stock", _body, shading.PLASTIC, 0.4, segments=1, cut=_body_cuts, sharp=40.0)
    crease(made("ButtPad", _pad, shading.RUBBER, 0.3, angle=TURNED), 45)
    crease(made("StockFittings", _fittings, shading.PLATE, 0.3, angle=TURNED), 35)
