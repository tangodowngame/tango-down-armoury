"""What a player sees move on the receivers: the carrier, its handle and dust cover, the trigger, selector and catches."""
import math

import bmesh

from weapon_kit import mesh
from weapon_kit.shapes import crease, side_slab

from . import frame, shading, shared
from .frame import BORE_Z, P, UPPER_HALF, WELL_HALF, Y, Z, made, mm, pts, up
from .receiver import BUTTON

COVER = [(1646, 397, 4.5), (1989, 397, 4.5), (1989, 489, 0.5), (1646, 489, 0.5)]
HINGE_ROW = 486.5
HINGE = (-(UPPER_HALF - mm(0.1)), Y(1817), Z(HINGE_ROW, 1817))
TRIGGER_PIN = P(1523, 627)
SELECTOR_AT, M4_SELECTOR = P(1407, 603), (-0.00905, 0.03505)
CATCH_PIN = P(1640, 560)


def _carrier(bm):
    f, rear = frame.BOLT_FACE_Y, Y(1492)
    line = [(f, mm(8.4)), (f + mm(1.0), mm(9.2)), (f + mm(7), mm(9.2)), (f + mm(7.2), mm(12.6)), (f + mm(8), mm(13.1)), (rear - mm(0.8), mm(13.1)), (rear, mm(12.3))]
    mesh.lathe(bm, [(y - f, r) for y, r in line], (0, f, BORE_Z), (0, 1, 0), 24)
    # the two gas vents
    for c in (1840, 1880):
        mesh.lathe(bm, [(mm(11), mm(2.0)), (mm(13.35), mm(2.0)), (mm(13.35), mm(1.2)), (mm(12.9), mm(1.0)), (mm(12.9), 0.0)], (0, Y(c), BORE_Z), (-1, 0, 0.18), 12)


def _cover(bm):
    out, inn = UPPER_HALF + mm(0.25), UPPER_HALF - mm(1.35)
    side_slab(bm, -1, pts(COVER), inn, out, mm(0.5), steps=1, segs=3)
    z = HINGE[2]
    for c0, c1 in ((1648, 1777), (1855, 1987)):
        mesh.cylinder(bm, (HINGE[0], Y(c1), z), (HINGE[0], Y(c0), z), mm(1.55), 10)
    # the latch that holds it shut
    side_slab(bm, -1, pts([(1794, 405, 0.6), (1842, 405, 0.6), (1839, 449, 0.6), (1796, 449, 0.6)]), out - mm(0.4), out + mm(1.4), mm(0.5), steps=1, segs=2)


def _panels(bm):
    """The two sunk panels, each with a sloping border."""
    out = UPPER_HALF + mm(0.25)
    for c0, c1 in ((1668, 1778), (1857, 1967)):
        rows = [(out + mm(1), -2.0, 0), (out + mm(0.02), -2.0, 0), (out - mm(0.75), 1.5, 0)]
        rings = []
        for x, k, _ in rows:
            line = mesh.fillet(pts([(c0 + k, 409 + k, 2.6), (c1 - k, 409 + k, 2.6), (c1 - k, 468 - k, 0.8), (c0 + k, 468 - k, 0.8)]), 0.0, 3)
            rings.append([(-x, *p) for p in line])
        mesh.loft(bm, rings)
    mesh.box(bm, (-mm(30), Y(1855), Z(500, 1817)), (-(UPPER_HALF - mm(3)), Y(1777), Z(475, 1817)))


def _spring(bm):
    z = HINGE[2]
    mesh.cylinder(bm, (HINGE[0], Y(1853), z), (HINGE[0], Y(1779), z), mm(1.4), 12)


TRIGGER = [(1549, 640), (1543, 668), (1536, 688), (1534, 708), (1539, 732), (1547, 750), (1557, 766)]
TRIGGER_WIDE = [7.4, 7.2, 6.4, 5.4, 4.3, 3.4, 2.4]


def _trigger(bm):
    line = mesh.resample(mesh.fillet([(*P(c, r), mm(12)) for c, r in TRIGGER], 0.0, 6, closed=False), 15)
    n, rings = len(line), []
    for i, p in enumerate(line):
        a, b = line[max(0, i - 1)], line[min(n - 1, i + 1)]
        dy, dz = b[0] - a[0], b[1] - a[1]
        k = math.hypot(dy, dz)
        t = i / (n - 1) * (len(TRIGGER_WIDE) - 1)
        j = min(int(t), len(TRIGGER_WIDE) - 2)
        w = mm(TRIGGER_WIDE[j] + (TRIGGER_WIDE[j + 1] - TRIGGER_WIDE[j]) * (t - j)) / 2
        ring = []
        for q in range(14):
            v = 2 * math.pi * q / 14
            c, s = math.cos(v), math.sin(v)
            x, e = mm(3.5) * math.copysign(abs(c) ** 0.7, c), w * math.copysign(abs(s) ** 0.7, s)
            ring.append((x, p[0] + dz / k * e, p[1] - dy / k * e))
        rings.append(ring)
    mesh.loft(bm, rings)


def _selector(bm):
    y, z = SELECTOR_AT
    shared.fitted("M4_Selector", (0.0, y - M4_SELECTOR[0], z - M4_SELECTOR[1]))(bm)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    mesh.lathe(bm, [(-mm(4), mm(4.7)), (mm(1.0), mm(4.7)), (mm(1.4), mm(4.3)), (mm(1.4), 0.0)], (-frame.LOWER_HALF, y, z), (-1, 0, 0), 20)


def _mark(bm):
    """The line on the selector's right end that points at FIRE or SAFE."""
    y, z = SELECTOR_AT
    x = -frame.LOWER_HALF - mm(1.4)
    mesh.box(bm, (x - mm(1), y - mm(3.9), z - mm(0.45)), (x + mm(0.33), y - mm(0.2), z + mm(0.45)))


def _bolt_catch(bm):
    x = WELL_HALF
    paddle = [(1618, 494, 4.5), (1662, 494, 4.5), (1663, 540, 3), (1650, 556, 2), (1650, 590, 2), (1628, 590, 2), (1628, 556, 2), (1617, 540, 3)]
    side_slab(bm, 1, pts(paddle), x + mm(0.85), x + mm(4.0), mm(0.9), steps=1, segs=3)
    for r in (506, 517, 528):
        side_slab(bm, 1, [(*P(a, b), 0) for a, b in ((1625, r), (1655, r), (1655, r + 5.5), (1625, r + 5.5))], x + mm(3.4), x + mm(5.1), mm(0.35), steps=1, segs=1)
    y, z = CATCH_PIN
    mesh.cylinder(bm, (x - mm(3), y, z), (x + mm(2), y, z), mm(1.8), 10)


def _mag_catch(bm):
    c, r = BUTTON
    at = P(c, r)
    mesh.lathe(bm, [(-mm(8), mm(3.9)), (mm(0.1), mm(3.9)), (mm(0.6), mm(3.4)), (mm(0.6), mm(1.9)), (mm(0.2), mm(1.6)), (mm(0.2), 0.0)], (-WELL_HALF, *at), (-1, 0, 0), 14)
    # its bar on the left
    side_slab(bm, 1, pts([(1650, 600, 2.4), (1728, 616, 2.0), (1728, 634, 2.0), (1650, 622, 2.4)]), WELL_HALF - mm(1.5), WELL_HALF + mm(1.3), mm(0.7), steps=1)


def build(upper, lower):
    crease(made("BoltCarrier", _carrier, shading.CARRIER, 0.2, (0.0, frame.BOLT_FACE_Y, BORE_Z), 179, segments=1, parent=upper), 32)
    cover = made("PortCover", _cover, shading.COVER, 0.2, HINGE, 40, segments=1, parent=upper, cut=_panels)
    crease(made("CoverSpring", _spring, shading.SPRING, 0.2, HINGE, 179, segments=1, parent=upper), 40)
    y, z = Y(1157) - 0.0314, BORE_Z + mm(2.0) - shared.M4_BORE
    shared.tidy(made("ChargingHandle", shared.fitted("M4_ChargingHandle", (0, y, z)), shading.HANDLE, 0.2, (0, Y(1200), up(27)), parent=upper))
    crease(made("Trigger", _trigger, shading.STEEL, 0.2, (0.0, *TRIGGER_PIN), 179, segments=1, parent=lower), 50)
    made("Selector", _selector, shading.STEEL, 0.2, (0.0, *SELECTOR_AT), 179, sharp=40, segments=1, parent=lower, cut=_mark)
    made("BoltCatch", _bolt_catch, shading.STEEL, 0.2, (WELL_HALF, *CATCH_PIN), 50, segments=1, parent=lower)
    made("MagCatch", _mag_catch, shading.STEEL, 0.2, (-WELL_HALF, *P(*BUTTON)), 50, segments=1, parent=lower)
    return cover
