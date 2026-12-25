"""The tubular stock, its cast butt, and the hinge it folds to the right about; and the grip."""
import math

from weapon_kit import grip as kit_grip
from weapon_kit import mesh
from weapon_kit.shapes import crease, side_slab

from . import shading
from .frame import HINGE, P, Y, Z, made, mm, pts

UPPER = [(30, 85.8), (247.3, 81.8)]
UPPER_R, LOWER_R = mm(8.9), mm(7.35)
LOWER = [(248.9, 111.4, 0), (150, 112.0, 66), (34, 197.0, 0)]
SPACER = [(166.4, 86, 0), (189.4, 86, 0), (189.4, 112, 0), (166.4, 112, 0)]
SPACER_BACK = [(189, 86, 0), (193, 86, 0), (193, 108, 0), (189, 108, 0)]

BUTT = [(3.6, 84, 0), (2.4, 78.6, 2.4), (7.4, 74.2, 4), (16, 72.9, 12), (34.4, 74.8, 1.4), (35, 90, 2), (39.2, 97, 2), (43.6, 128, 40), (47, 155, 30), (50.6, 171.4, 2),
        (47.4, 184, 2), (53, 194.2, 2), (35, 208.6, 5), (22.6, 210.0, 4), (19.4, 204, 3), (19.4, 195.6, 0), (19.2, 176, 60), (12.6, 126, 80)]
PANEL = [(16.4, 99, 1.6), (34.6, 99, 1.6), (37.6, 126, 40), (42.4, 163.4, 1.6), (24.0, 163.4, 1.6), (18.0, 126, 50)]
STRIP = [(3.4, 84.4), (6.6, 97), (10.6, 112), (13.6, 130), (16.0, 150), (17.2, 172), (17.4, 197.4)]
RIVETS = ((23.6, 86.4), (37.4, 190.8))
KNUCKLE = (67.6, 105.0)
KNUCKLE_R = mm(6.4)

# front strap, back strap, half width in mm
GRIP = [((398.6, 120.4), (333.8, 122.4), 13.4), ((398.4, 134), (336.4, 134), 13.6), ((398.6, 145.8), (339.2, 143.4), 13.6), ((391.4, 151.4), (338.0, 151), 13.6),
        ((385.2, 157.6), (335.6, 157.6), 13.6), ((379.8, 168), (331.6, 166), 13.6), ((374.6, 182.4), (326.0, 180), 13.8), ((368.2, 200.4), (319.2, 197), 14.2),
        ((362.6, 216.6), (312.4, 214), 14.6), ((360.2, 228), (307.8, 225.6), 15.0), ((360.4, 238.6), (305.6, 229.6), 15.4), ((361.8, 246.0), (304.2, 232.0), 15.8)]
SOLE = [((361.6, 245.2), (304.6, 231.2), 15.4), ((362.6, 246.4), (303.4, 232.2), 16.2), ((362.8, 251.8), (304.8, 236.0), 16.2), ((360.8, 254.0), (309.0, 238.4), 14.8)]


def _x_slab(bm, points, half, r, steps=2, segs=4):
    mesh.slab(bm, pts(points), -half, half, r, steps=steps, segs=segs)


def _tubes(bm):
    (c0, r0), (c1, r1) = UPPER
    a, b = P(c0, r0), P(c1, r1)
    mesh.cylinder(bm, (0, *a), (0, *b), UPPER_R, 28)
    path = mesh.fillet(pts(LOWER), 0.0, segs=12, closed=False)
    mesh.sweep(bm, [(0, y, z) for y, z in path], LOWER_R, 24)
    _x_slab(bm, SPACER, mm(6.6), mm(0.5), steps=1)
    _x_slab(bm, SPACER_BACK, mm(4.0), mm(0.4), steps=1)


def _yoke(bm):
    """The casting on the ends of the tubes, and the knuckle on its right that turns on the pin."""
    x, y = HINGE
    for (c0, c1), row, tilt, r in (((246.4, 270.6), 81.9, -0.018, UPPER_R + mm(0.45)), ((248, 270.6), 111.4, 0.0, LOWER_R + mm(0.6))):
        e = mm(0.6)
        ends = [(c0, r - e), (c0 + 0.8, r), (c1 - 0.8, r), (c1, r - e)]
        mesh.loft(bm, [[(k * math.cos(a), Y(c), Z(row + tilt * (c - 258)) + k * math.sin(a)) for a in (2 * math.pi * i / 28 for i in range(28))] for c, k in ends])
    block = [(-mm(19.2), Y(258)), (-mm(19.2), Y(279.4)), (mm(12.4), Y(279.4)), (mm(12.4), Y(258))]
    e = mm(0.7)

    def ring(z, i):
        (x0, y0), (x1, y1) = block[0], block[2]
        lo, hi = min(y0, y1) + i, max(y0, y1) - i
        return [(x0 + i, lo, z), (x1 - i, lo, z), (x1 - i, hi, z), (x0 + i, hi, z)]
    foot, top = Z(KNUCKLE[1]), Z(78.6)
    mesh.loft(bm, [ring(foot, e), ring(foot + e, 0), ring(top - e, 0), ring(top, e)])
    # it reaches down to the lower tube behind the pin
    mesh.box(bm, (-mm(5.6), Y(270.4), Z(112)), (mm(5.2), Y(257), Z(103)))
    r, n = KNUCKLE_R, mm(0.6)
    high = Z(KNUCKLE[0]) - foot
    mesh.lathe(bm, [(0, r - n), (n, r), (high - n, r), (high, r - n)], (x, y, foot), (0, 0, 1), 24)


def _yoke_cuts(bm):
    x, y = HINGE
    mesh.cylinder(bm, (x, y, Z(120)), (x, y, Z(60)), mm(3.25), 18)


def _butt(bm):
    _x_slab(bm, BUTT, mm(11.6), mm(3.4), steps=2, segs=3)
    strip = [(*P(c, r), 0.0) for c, r in STRIP]
    # the plate at the back, wider than the casting and cut with teeth along its edges
    back, teeth = [], 11
    n = teeth * 2
    line = mesh.resample([p[:2] for p in strip], n + 1)
    for i, (py, pz) in enumerate(line):
        back.append((py + mm(0.9 if i % 2 else 0.0), pz))
    inner = [(py - mm(5.4), pz) for py, pz in line]
    mesh.slab(bm, back + inner[::-1], -mm(13.4), mm(13.4), mm(0.45), steps=1)


def _butt_cuts(bm):
    for s in (1, -1):
        mesh.flared_cut(bm, pts(PANEL), s * mm(4.6), s * mm(11.6), mm(2.6), steps=2, segs=3)
        for c, r in RIVETS:
            mesh.lathe(bm, [(-mm(0.9), mm(3.3)), (mm(4), mm(3.3))], (s * mm(11.6), *P(c, r)), (s, 0, 0), 14)


def _rivets(bm):
    for s in (1, -1):
        for c, r in RIVETS:
            mesh.lathe(bm, [(-mm(1.6), mm(2.7)), (-mm(0.2), mm(2.7)), (mm(0.2), mm(2.2)), (mm(0.3), 0)], (s * mm(11.6), *P(c, r)), (s, 0, 0), 14)


def _bracket(bm):
    """On the receiver's back: a web, an arm over and under the pin, and a stop the yoke shuts against."""
    x, y = HINGE
    back = [(-mm(11.4), Y(294.6)), (-mm(11.4), Y(281)), (mm(14.6), Y(281)), (mm(14.6), Y(308.6)), (-mm(14.6), Y(308.6)), (-mm(14.6), Y(296.0))]
    mesh.loft(bm, [[(a, b, Z(r)) for a, b in back] for r in (119.6, 73.8)])
    for r0, r1, c0 in ((66.6, 60.2, 278.8), (121.0, 115.2, 278.8)):
        plan = mesh.fillet([(-mm(26.0), y - mm(2), 0), (-mm(26.0), Y(c0), mm(5.6)), (-mm(11.6), Y(c0), mm(3)), (-mm(5), Y(290), mm(2)), (-mm(5), Y(298.6), 0),
                            (-mm(17), Y(298.6), mm(1)), (-mm(24), Y(294.0), mm(3))], 0.0, segs=5)
        mesh.loft(bm, [[(a, b, z) for a, b in plan] for z in (Z(r0), Z(r1))])
    mesh.box(bm, (-mm(13.8), Y(298.4), Z(78)), (-mm(5.6), Y(294.8), Z(62.4)))


def _bracket_cuts(bm):
    # the hollow in its left side
    side_slab(bm, 1, pts([(285.6, 80, 2), (302.6, 80, 2), (302.6, 112.6, 2.6), (285.6, 112.6, 2.6)]), mm(9.4), mm(30))
    x, y = HINGE
    # room for the knuckle and the yoke's face
    mesh.lathe(bm, [(0, mm(7.0)), (Z(66.7) - Z(115.1), mm(7.0))], (x, y, Z(115.1)), (0, 0, 1), 28)
    mesh.box(bm, (-mm(30), Y(294.2), Z(115.1)), (mm(6.4), Y(270), Z(66.7)))


def _pin(bm):
    x, y = HINGE
    foot = Z(122.6)
    high = Z(58.6) - foot
    prof = [(0, 3.6), (0.5, 4.4), (1.2, 4.4), (1.2, 2.9), (high * 1000 - 2.4, 2.9), (high * 1000 - 2.4, 5.2), (high * 1000 - 0.7, 5.2), (high * 1000, 4.4)]
    mesh.lathe(bm, [(mm(t), mm(r)) for t, r in prof], (x, y, foot), (0, 0, 1), 18)
    # the spring that lifts the stock off its catch
    turns, per, wire = 3.5, 10, mm(0.8)
    z0, z1 = Z(114.4), Z(106.8)
    n = round(turns * per)
    mesh.sweep(bm, [(x + mm(4.6) * math.cos(2 * math.pi * k / per), y + mm(4.6) * math.sin(2 * math.pi * k / per), z0 + (z1 - z0) * k / n)
                    for k in range(n + 1)], wire, 5)


def _grip(bm):
    kit_grip.grip(bm, [(P(*a), P(*b), mm(h)) for a, b, h in GRIP], square=3.5, egg=0.03, count=32)


def _sole(bm):
    kit_grip.grip(bm, [(P(*a), P(*b), mm(h)) for a, b, h in SOLE], square=3.5, egg=0.03, count=32)


def build():
    steel = shading.STEEL
    x, y = HINGE
    at = (x, y, Z(86))
    made("StockHinge", _bracket, steel, 0.3, angle=40, segments=1, cut=_bracket_cuts, merge=mm(0.12))
    crease(made("HingePin", _pin, shading.CARRIER, 0.1, angle=179, segments=1), 35)
    stock = made("Stock", _yoke, steel, 0.1, at, 179, sharp=34, segments=1, cut=_yoke_cuts)
    crease(made("StockTubes", _tubes, steel, 0.1, at, 179, segments=1, parent=stock), 34)
    made("StockButt", _butt, steel, 0.1, at, 179, sharp=38, segments=1, parent=stock, cut=_butt_cuts)
    crease(made("ButtRivets", _rivets, shading.CARRIER, 0.1, at, 179, segments=1, parent=stock), 35)
    crease(made("Grip", _grip, shading.POLYMER, 0.1, angle=179, segments=1), 50)
    crease(made("GripSole", _sole, shading.POLYMER, 0.1, angle=179, segments=1), 40)
