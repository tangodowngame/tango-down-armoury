"""The G3A4's sliding stock and the end cap that goes with it.

To collapse it: move SlideStock TRAVEL towards the muzzle (-Y). Its struts run in the receiver's
side channels. The photographs show 14 mm of strut where the channel is 10 mm high, so each has a
web in the channel and a taller flange outside it; that section is a reading of the side views,
not a measurement."""
import math

from weapon_kit import mesh
from weapon_kit.hk_rifle import points
from weapon_kit.hk_rifle import lower as group
from weapon_kit.hk_rifle import receiver as rifle

from . import frame, lower, shading
from .frame import FRAME, Y, Z, mm, sliding
from .receiver import PRESS

TRAVEL = mm(185)
BUTT_Y = frame.MUZZLE_Y + frame.OVERALL
STRUT_Z = Z(128.5)
STRUT_TIP = Y(1370)
# half the strut's section, (x, z) in mm: the web in the channel, then the flange over it
WEB = [(15.3, 2.2), (17.1, 4.5), (18.8, 4.5)]
FLANGE = [(18.8, 7.0), (21.0, 7.0)]
PLAY = 0.35
SLEEVE = (Y(1433), Y(1553) + mm(2.4), mm(23.1), mm(9.1))
SLEEVE_IN = 14.0

ARMS = [(1421, 157, 1), (1535, 157, 1), (1535, 198, 5), (1421, 198, 2)]
# the cap's rear face in side view: (mm above the bore, col)
REAR = [(-20, 1537), (-9, 1553), (11, 1553), (35.0, 1530), (37.9, 1526)]
SLING = [(1545, 160, 5), (1522, 198, 5), (1522, 205, 5), (1561, 205, 5)]
SLING_HOLE = [(1544, 178, 1.5), (1532, 196.5, 1.5), (1551, 196.5, 1.5)]

STUB_Z, STUB_R, STUB_END = STRUT_Z + mm(5.0), mm(12.5), Y(1553) + mm(21.5)
LEVER = [(1543, -7.8), (1570, -7.8), (1585, -10.2), (1586, -13.0), (1570, -13.2), (1543, -11.4)]
LEVER_PIVOT = (0.0, Y(1549), STRUT_Z - mm(9.5))

# the butt from the top down: mm above the struts, then from the rubber's rearmost point forward
# to its front and to its back, and its half width
BUTT = [(20.2, 34.0, 8.5, 16.5), (19.6, 37.5, 5.5, 19.5), (17.5, 40.2, 3.6, 22.0),
        (14.0, 41.0, 2.6, 23.2), (-9.0, 41.0, 2.6, 23.4), (-11.0, 40.0, 2.7, 23.2),
        (-13.5, 36.5, 2.8, 22.6), (-17.0, 31.5, 3.0, 21.6), (-21.0, 28.4, 3.3, 20.8),
        (-28.0, 25.8, 4.2, 19.8), (-42.0, 24.6, 6.8, 18.8), (-55.0, 25.6, 11.0, 17.8),
        (-64.0, 27.2, 15.0, 17.2), (-69.0, 28.2, 18.2, 16.6), (-71.6, 27.4, 20.4, 15.2),
        (-72.4, 26.0, 21.8, 13.6)]
BORE_R, BORE_END = mm(13.3), 20.0
GROOVE = [(-27, 20.5, 5), (-42, 19.8, 40), (-56, 21.2, 4), (-62, 22.6, 2), (-60, 17.6, 2),
          (-42, 11.6, 30), (-27, 9.4, 3)]
RIB_PITCH, RIB = 3.6, 0.82
RIB_EDGE = 46.5  # the ribs' edges stay sharp, those of a bevelled corner (45) smooth


def _along(table, x):
    table = sorted(table)
    x = min(max(x, table[0][0]), table[-1][0])
    for a, b in zip(table, table[1:]):
        if x <= b[0]:
            t = (x - a[0]) / (b[0] - a[0])
            return [p + (q - p) * t for p, q in zip(a[1:], b[1:])]


def _strut_section(side, play=0.0, out=0.0):
    half = [(x - (play if i == 0 else 0.0), z + play) for i, (x, z) in enumerate(WEB)]
    (xa, za), (xb, zb) = FLANGE
    half += [(xa - play, za + play), (xb + play + out, zb + play)]
    half[2] = (half[3][0], half[2][1])
    line = half + [(x, -z) for x, z in reversed(half)]
    return [(side * mm(x), STRUT_Z + mm(z)) for x, z in line]


def _swelled(ring, full):
    """The cap loses the receiver's waist towards the rear: `full` of the way out to the straight
    line across it."""
    (xa, za), (xb, zb) = (12.9, 25.0), (18.1, 5.6)
    out = []
    for x, y, z in ring:
        h = (z - frame.BORE_Z) * 1000
        if zb < h < za:
            line = mm(xb + (xa - xb) * (h - zb) / (za - zb))
            x = math.copysign(abs(x) + max(0.0, line - abs(x)) * full, x)
        out.append((x, y, z))
    return out


def _rear(z, forward=0.0):
    return Y(_along(REAR, (z - frame.BORE_Z) * 1000)[0]) - forward


def _cap(bm):
    lip = PRESS.ring(rifle.cap_front(FRAME), rifle.CAP_GROW)
    rings = [PRESS.core(lip, mm(2.0)), PRESS.core(lip), lip]
    for col, full in ((1474, 0.0), (1490, 0.5), (1508, 1.0)):
        rings.append(_swelled(PRESS.ring(rifle.flat(Y(col)), rifle.CAP_GROW), full))
    for forward, grow in ((1.8, rifle.CAP_GROW), (0.5, mm(0.3)), (0.0, -mm(1.0))):
        rings.append(_swelled(PRESS.ring(lambda z, d=forward: _rear(z, mm(d)), grow), 1.0))
    vs = mesh.loft(bm, rings, cap=False)
    mesh._face(bm, vs[0][::-1])
    last, n = vs[-1], len(vs[-1])
    for i in range(n // 2):
        a, b = last[n - 1 - i], last[n - 2 - i]
        mesh._face(bm, (last[i], b, a) if last[i + 1] is b else (last[i], last[i + 1], b, a))
    mesh.slab(bm, points(FRAME, ARMS), -frame.ARM_HALF, frame.ARM_HALF, mm(1.2), steps=1)
    y0, y1, out, high = SLEEVE
    for side in (1, -1):
        sec = [(mm(SLEEVE_IN), STRUT_Z - high, 0), (out, STRUT_Z - high, mm(2.6)),
               (out, STRUT_Z + high, mm(2.6)), (mm(SLEEVE_IN), STRUT_Z + high, 0)]
        mesh.extrude_y(bm, [(side * x, z) for x, z in mesh.fillet(sec, 0.0, 3)], y0, y1)
    end = STUB_END - Y(1540)
    mesh.lathe(bm, [(0, 0), (0, STUB_R), (end - mm(0.8), STUB_R), (end, STUB_R - mm(0.8)),
                    (end, mm(8.0)), (end - mm(1.6), mm(7.2)), (end - mm(1.6), 0)],
               (0, Y(1540), STUB_Z), (0, 1, 0), 24)


def _cap_cuts(bm):
    for side in (1, -1):
        mesh.extrude_y(bm, _strut_section(side, PLAY), Y(1400), Y(1600))
    for at in lower.ARM_PINS:
        group.pin_hole(bm, at, mm(4.4))
    rifle.cap_dimples(bm, FRAME)


def _sling(bm):
    mesh.slab(bm, points(FRAME, SLING), -mm(3.0), mm(3.0), mm(1.2), steps=2)


def _sling_cuts(bm):
    mesh.prism(bm, mesh.fillet(points(FRAME, SLING_HOLE), 0.0, 3), -mm(8), mm(8))


def _lever(bm):
    line = [(Y(c), STRUT_Z + mm(z), mm(1.0)) for c, z in LEVER]
    mesh.slab(bm, line, -mm(4.5), mm(4.5), mm(0.8), steps=1)


def _butt_ring(z, front, back, half):
    f, b = BUTT_Y - mm(front), BUTT_Y - mm(back)
    r = min(mm(4.0), mm(half) * 0.4, mm(front - back) * 0.3)
    right = [(mm(half) - r, f), (mm(half) - r * 0.3, f + r * 0.3), (mm(half), f + r), (mm(half), b)]
    return [(x, y, STRUT_Z + mm(z)) for x, y in right + [(-x, y) for x, y in reversed(right)]]


def _pad(bm):
    """The rubber, ribbed across; its ribs are shallow enough to do without bevels."""
    top, foot = 18.6, -71.0
    n = 2 * round((top - foot) / RIB_PITCH)
    rings = []
    for k in range(n + 1):
        z = top + (foot - top) * k / n
        _, back, half = _along(BUTT, z)
        rear = back - 2.6 + (0.0 if k % 2 else RIB)
        if k in (0, n):
            rear += 0.9
        h = mm(half - 0.5)
        right = [(h, BUTT_Y - mm(back + 1.0)), (h, BUTT_Y - mm(rear + 1.3)),
                 (h - mm(2.4), BUTT_Y - mm(rear))]
        rings.append([(x, y, STRUT_Z + mm(z)) for x, y in
                      right + [(-x, y) for x, y in reversed(right)]])
    with mesh.material(1):
        mesh.loft(bm, rings)


def _stock(bm):
    mesh.loft(bm, [_butt_ring(*level) for level in BUTT])
    for side in (1, -1):
        mesh.extrude_y(bm, _strut_section(side), STRUT_TIP, BUTT_Y - mm(12.0))
    _pad(bm)


def _stock_cuts(bm):
    mesh.cylinder(bm, (0, BUTT_Y - mm(50), STUB_Z), (0, BUTT_Y - mm(BORE_END), STUB_Z), BORE_R, 24)
    mesh.box(bm, (-mm(5.6), BUTT_Y - mm(50), STRUT_Z - mm(16)),
             (mm(5.6), BUTT_Y - mm(24.5), STRUT_Z))
    groove = [(BUTT_Y - mm(d), STRUT_Z + mm(z), mm(r)) for z, d, r in GROOVE]
    for side in (1, -1):
        x0, x1 = sorted((side * mm(15.4), side * mm(30)))
        mesh.slab(bm, groove, x0, x1, mm(1.0), steps=1)


def build():
    steel = shading.STEEL
    sliding("SlideCap", _cap, steel, 0.5, merge=mm(0.2), segments=1, cut=_cap_cuts)
    sliding("SlideSling", _sling, steel, 0.2, segments=1, cut=_sling_cuts)
    sliding("SlideLever", _lever, steel, 0.2, LEVER_PIVOT, segments=1)
    sliding("SlideStock", _stock, [steel, shading.RUBBER], 0.4, (0.0, BUTT_Y, STRUT_Z),
            sharp=RIB_EDGE, segments=1, cut=_stock_cuts)
