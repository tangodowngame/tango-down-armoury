"""In front of the receiver: the slotted handguard, open on the right for the barrel, with the ring the
barrel bears in; the cocking tube and handle; the front sight; and the collar with the barrel's catch."""
import math

from weapon_kit import hk, mesh
from weapon_kit.hk_rifle import TURNED
from weapon_kit.hk_rifle import receiver as rifle
from weapon_kit.shapes import crease, oval, smooth, turned

from . import frame, shading
from .frame import BORE_Z, F, JACKET_R, K, TUBE_Z, made, mm, pts

Y, Z = K.Y, K.Z
OPEN = Y(424)
TUBE_END = 1944  # inside the receiver
REAR = Y(1770)
# (row, first col, last col) of the pressed flutes, each FLUTE wide
FLUTES = ((335, 230, 1766, 1.1), (391, 440, 1766, 1.1), (418, 440, 1766, 1.1), (478, 470, 1766, 0.9))
FLUTE = 3.6
DIP = (764.0, 988.0, 306.0, 405.0, 3.0)  # pressed in to clear the hand on the cocking handle
UPPER = (458, 640, 1035, 1217, 1400, 1583)
LOWER = (493, 675, 857, 1036, 1219)
SLOT = 129.0
STATIONS = (298, 440, 470, 755, 764, 770, 777, 784, 968, 975, 982, 988, 1002, 1740, 1766)


def _angles():
    out = {}
    for row, c0, c1, deep in FLUTES:
        mid = math.degrees(math.asin((K.Z(row) - BORE_Z) / JACKET_R))
        half = math.degrees(mm(FLUTE) / 2 / JACKET_R)
        for k, d in ((-1, 0.0), (-0.5, 1.0), (0.5, 1.0), (1, 0.0)):
            out[mid + half * k] = (row, d)
    for a in (-90, 90, 24, 17, 31, 10, -20, -28, -36, -45, 58, 68, 79, -76):
        out[float(a)] = None
    for a in range(110, 261, 21):
        out[float(a)] = None
    return sorted(out.items())


ANGLES = _angles()


def _fade(col, c0, c1, run):
    return smooth((col - c0) / run) * smooth((c1 - col) / run)


def _ring(col):
    flutes = {row: (c0, c1, deep) for row, c0, c1, deep in FLUTES}
    c0, c1, r0, r1, deep = DIP
    ring = []
    for a, flute in ANGLES:
        t = math.radians(a)
        z = JACKET_R * math.sin(t)
        row = K.grip_row - (BORE_Z + z) / K.px(1)
        cut = 0.0
        dip = _fade(col, c0, c1, 20.0) * _fade(row, r0, r1, 16.0) if a < 78 else 0.0
        if flute:
            f0, f1, d = flutes[flute[0]]
            cut = d * flute[1] * _fade(col, f0, f1, 30.0) * (1 - (dip > 0.01) * 1.0)
        r = JACKET_R - mm(max(cut, deep * dip))
        ring.append((r * math.cos(t), Y(col), BORE_Z + r * math.sin(t)))
    return ring


def _jacket(bm):
    mesh.loft(bm, [_ring(c) for c in STATIONS])
    # the lip the barrel slides in over, and the plate and latch riveted low on the left
    mesh.slab(bm, pts([(640, 456, 2), (1764, 456, 0), (1764, 474, 0), (640, 474, 0)]), -mm(20.6), -mm(14), mm(0.8), steps=1)
    mesh.slab(bm, pts([(1360, 423, 3), (1572, 423, 0), (1572, 472, 0), (1376, 472, 2)]), mm(14.0), mm(21.6), mm(0.9), steps=1)
    mesh.slab(bm, pts([(1572, 432, 4), (1640, 432, 4), (1658, 452, 5), (1652, 484, 2), (1590, 484, 2), (1578, 470, 4)]), mm(10.0), mm(23.0), mm(0.9), steps=1)


def _jacket_cuts(bm):
    y0 = Y(230)
    at = lambda c: Y(c) - y0
    r, thick = mm(19.8), mm(18.0)
    mesh.lathe(bm, [(0, 0), (0, r), (at(755), r), (at(770), thick), (at(985), thick), (at(1000), r), (at(1800), r), (at(1800), 0)],
               (0, y0, BORE_Z), (0, 1, 0), 32)
    window = [(OPEN, Z(456), mm(13)), (OPEN, Z(339), mm(13)), (Y(1800), Z(339), 0), (Y(1800), Z(456), 0)]
    mesh.prism(bm, mesh.fillet(window, 0.0, 6), -mm(40), -mm(6))
    for rows, cols in (((351, 380), UPPER), ((437, 460), LOWER)):
        half = (rows[1] - rows[0]) / 2 * 0.249
        for c in cols:
            slot = pts([(c, rows[0], half), (c + SLOT, rows[0], half), (c + SLOT, rows[1], half), (c, rows[1], half)])
            mesh.prism(bm, mesh.fillet(slot, 0.0, 5), mm(8), mm(30))


def _nose(bm):
    """The ring the barrel bears in, belling out to the handguard."""
    y = F.Y
    line = [(598, 11.4), (598, 12.6), (601, 13.2), (640, 13.2), (649, 15.6), (656, 20.6), (657, 22.0),
            (659, 22.6), (668, 22.6), (670, 22.1), (674, 22.1), (674, 19.6), (668, 19.6), (642, 11.8), (636, 11.4)]
    turned(bm, [(y(c), mm(r)) for c, r in line], BORE_Z, 30, closed=True)


def _tube(bm):
    y0 = F.Y(650)
    mesh.lathe(bm, [(0, 0), (0, frame.TUBE_R), (Y(TUBE_END) - y0, frame.TUBE_R), (Y(TUBE_END) - y0, 0)], (0, y0, TUBE_Z), (0, 1, 0), 28)


def _tube_cuts(bm):
    """The handle's long slot, with the wide notch at its rear where it is hooked back."""
    mesh.cylinder(bm, (0, Y(940), TUBE_Z), (0, Y(TUBE_END + 20), TUBE_Z), mm(6.6), 18)
    slot = [(Y(955), Z(307), mm(2.8)), (Y(1782), Z(307), mm(4)), (Y(1782), Z(262), mm(4)), (Y(1716), Z(262), mm(2)),
            (Y(1716), Z(284), mm(0.6)), (Y(955), Z(284), mm(2.8))]
    mesh.prism(bm, mesh.fillet(slot, 0.0, 4), mm(2), mm(14))


PIVOT = (mm(6.0), Y(1050), Z(295))


def _handle(bm):
    """Folded forward along the tube: a flat steel arm and a big moulded grip."""
    x, y, z = PIVOT
    mesh.cylinder(bm, (x, y, z - mm(2.7)), (x, y, z + mm(2.5)), mm(2.2), 12)
    mesh.loft(bm, [[(mm(cx) + u, Y(c), w) for u, _, w in oval(0, mm(h), z - mm(v), z + mm(v), 4.0, 12)]
                   for c, cx, h, v in ((1062, 7.4, 0.8, 1.6), (1058, 7.6, 1.5, 2.3), (1000, 9.8, 1.6, 2.4), (940, 13.4, 1.6, 2.4))])
    with mesh.material(1):
        rings = []
        for c, k, lift in ((982, 0.72, 0), (979, 0.90, 0), (972, 1.0, 0), (860, 1.0, 0), (800, 1.0, 0), (784, 0.96, 0), (774, 0.84, 0.3),
                           (769, 0.62, 0.6)):
            mid, reach = (Z(255) + Z(334)) / 2, (Z(255) - Z(334)) / 2
            rings.append([(mm(15.4) + u, Y(c), v) for u, _, v in oval(0, mm(5.6) * k, mid - reach * k, mid + reach * k, 3.2, 24)])
        mesh.loft(bm, rings)


def _piece(bm):
    """The cocking piece in the tube, seen through the slot."""
    mesh.lathe(bm, [(0, 0), (0, mm(3.4)), (mm(1), mm(4.3)), (Y(1950) - Y(1140), mm(4.3)), (Y(1950) - Y(1140), 0)], (0, Y(1140), TUBE_Z), (0, 1, 0), 16)
    mesh.cylinder(bm, (0, Y(1036), TUBE_Z), (0, Y(1141), TUBE_Z), mm(3.0), 12)


HOOD_ROW, HOOD_R = 190.5, mm(11.2)
NECK = ((268, 612, 662, 8.4), (254, 615, 668, 7.2), (241, 617, 675, 6.2))
_SOFT = [(math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)), math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a)))
         for a in (2 * math.pi * (k + 0.5) / 16 for k in range(16))]


def _sight(bm):
    y, z = F.Y, F.Z
    turned(bm, [(y(603), 0.0), (y(603), mm(8.2)), (y(605), mm(9.4)), (y(609), mm(10.6)), (y(616), mm(11.2)), (y(655), mm(11.2)), (y(658), mm(10.6)),
                (y(658), 0.0)], TUBE_Z, 22)
    mesh.slab(bm, [(y(608), z(351), 0), (y(651), z(351), 0), (y(651), z(320), 0), (y(608), z(320), 0)], -mm(5.5), mm(5.5), mm(1.5), steps=1)
    hood = z(HOOD_ROW)
    hk.sight_hood(bm, y(613), y(679) - y(613), hood, HOOD_R, mm(9.2), 28, lip=mm(0.9))
    rings = []
    for row, c0, c1, half in NECK:
        a, b = y(c0), y(c1)
        rings.append([(u * mm(half), (a + b) / 2 + v * (b - a) / 2, z(row)) for u, v in _SOFT])
    seat = HOOD_R - mm(0.3)
    rings.append([(x, q, hood - math.sqrt(seat ** 2 - x ** 2)) for x, q, _ in rings[-1]])
    mesh.loft(bm, rings)
    mid = y(646)
    hk.sight_post(bm, (mid, z(224), mm(1.7), mm(3.0)), (mid, z(191.8), mm(0.9), mm(1.2)))


def _sight_fittings(bm):
    """The pin through the sight, and the eye of the catch below it on the left."""
    for side in (1, -1):
        hk.pin_head(bm, side, mm(10.6), F.Y(637), F.Z(279), r=mm(3.0), proud=mm(2.0), segs=12)
    mesh.lathe(bm, [(mm(2.4) * math.cos(a), mm(3.4) + mm(1.5) * math.sin(a)) for a in (2 * math.pi * k / 6 for k in range(6))],
               (mm(12.0), F.Y(608), F.Z(364)), (1, 0, 0), 12, closed=True)
    mesh.slab(bm, pts([(620, 356, 1), (652, 356, 1), (652, 374, 1), (620, 372, 1)], F), mm(9.5), mm(13.6), mm(0.8), steps=1)


def _collar(bm):
    """The ring the barrel locks in, turned with its beads, and the two ribs a bipod can hook on."""
    line = [(1767, 11.8), (1767, 21.4), (1791, 21.4), (1795, 22.6), (1806, 22.6), (1810, 21.6),
            (1879, 21.6), (1883, 22.6), (1889, 22.6), (1893, 21.6), (1916, 21.6), (1919, 20.8), (1938, 20.8), (1938, 11.8)]
    turned(bm, [(Y(c), mm(r)) for c, r in line], BORE_Z, 30, closed=True)
    for c0, c1 in ((1808, 1838), (1884, 1914)):
        ring = []
        for k in range(8):
            a = math.radians(-90 - 34 + 68 * k / 7)
            ring.append((mm(28.4) * math.cos(a), BORE_Z + mm(28.4) * math.sin(a)))
        ring = [(ring[0][0], BORE_Z - mm(17))] + ring + [(ring[-1][0], BORE_Z - mm(17))]
        with mesh.transformed(bm, mesh.SWAP_XY):
            mesh.slab(bm, ring, Y(c0), Y(c1), mm(1.0), steps=1)


def _catch(bm):
    """The barrel's catch on the left of the tube: a pin with its spring under a sheet cover, and the
    loop over the tube that works it."""
    x, z, y0 = mm(14.4), Z(317), Y(1784)
    at = lambda c: Y(c) - y0
    line = [(0, 0), (0, mm(4.2)), (mm(0.6), mm(4.8)), (at(1807), mm(4.8)), (at(1807), mm(3.4)), (at(1812), mm(3.4)), (at(1812), mm(4.4)), (at(1833), mm(4.4)),
            (at(1833), mm(2.4)), (at(1838), mm(2.4))]
    for k in range(5):
        c = 1839 + 8.6 * k
        line += [(at(c), mm(2.7)), (at(c + 3.6), mm(3.6)), (at(c + 7.2), mm(2.7))]
    line += [(at(1884), mm(2.4)), (at(1896), mm(2.4)), (at(1896), mm(4.6)), (at(1917), mm(4.6)), (at(1917), mm(2.4)), (at(1926), mm(2.4)), (at(1926), mm(4.0)),
             (at(1953), mm(4.0)), (at(1953), mm(2.6)), (at(1961), mm(2.2)), (at(1961), 0)]
    mesh.lathe(bm, line, (x, y0, z), (0, 1, 0), 10)
    mesh.slab(bm, pts([(1809, 300, 0), (1822, 281, 3), (1838, 276, 3), (1936, 272, 4), (1949, 298, 0)]), mm(8.0), mm(18.6), mm(1.2), steps=1)
    loop = [(12.5, 1826, 276), (12.5, 1826, 246), (11.0, 1829, 226), (5.0, 1838, 214.5), (-2.0, 1848, 218), (-6.6, 1855, 232), (-8.4, 1858, 256), (-8.6, 1858, 268)]
    line = mesh.fillet([(mm(a), Z(r)) for a, c, r in loop], mm(6), 4, closed=False)
    lo, hi = mm(12.5), -mm(8.6)
    path = [(a, Y(1826) + (Y(1858) - Y(1826)) * (a - lo) / (hi - lo), h) for a, h in line]
    mesh.sweep(bm, path, mm(2.1), 8)


def _wires(bm):
    """The wire loops under the handguard's two ends."""
    for f, c0, c1 in ((F, 800, 872), (K, 1744, 1800)):
        line = [(c0 + 36, 479), (c0, 486), (c0 + 10, 501), (c1 + 20, 499)] if f is K else [(c1 - 36, 479), (c1, 486), (c1 - 10, 501), (c0 - 26, 495)]
        path = mesh.fillet([f.P(*p) for p in line], mm(2.4), 3, closed=False)
        mesh.sweep(bm, [(0.0, *p) for p in path], mm(1.1), 5)
    # the rivets of the plate on the left
    for c in (1373, 1556):
        hk.pin_head(bm, 1, mm(21.6), Y(c), Z(449), r=mm(1.9), proud=mm(1.1), segs=10)


def build():
    lacquer = shading.LACQUER
    made("Handguard", _jacket, lacquer, 0.3, segments=1, cut=_jacket_cuts, merge=mm(0.12), sharp=34.0)
    crease(made("HandguardNose", _nose, lacquer, 0.3, angle=TURNED), 40)
    made("HandguardFittings", _wires, shading.STEEL, 0.3, angle=TURNED)
    made("CockingTube", _tube, lacquer, 0.4, segments=1, cut=_tube_cuts, sharp=40.0)
    made("CockingPiece", _piece, shading.BRIGHT, 0.3, (0.0, Y(1140), TUBE_Z), TURNED)
    made("CockingHandle", _handle, [shading.BRIGHT, shading.PLASTIC], 0.2, PIVOT, TURNED)
    made("FrontSight", _sight, lacquer, 0.4, segments=1)
    crease(made("FrontSightFittings", _sight_fittings, shading.STEEL, 0.25, angle=TURNED), 40)
    crease(made("Collar", _collar, lacquer, 0.3, angle=TURNED), 32)
    crease(made("BarrelCatch", _catch, shading.STEEL, 0.25, angle=TURNED), 36)
