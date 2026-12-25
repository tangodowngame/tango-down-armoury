"""The receiver, the bolt, the operating rod with its handle, and the bolt lock on the left."""
import math

from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.shapes import crease, side_slab, turned

from . import frame, magazine, shading
from .frame import BORE_Z, BREECH_Y, LEFT, P, RIGHT, Y, Z, made, mm, pts

RACE = mm(11.2)
FRONT = 2244.0
# column, top row of the left wall and the ring behind the handguard
RING = [(1978, 128.5, 10.9), (2030, 116, 13.8), (2084, 103, 15.6), (2212, 102, 15.7), (FRONT, 104, 15.4)]
HEEL = [(1371, 226), (1388, 147.5), (1495, 138.5), (1526, 132), (1537, 118), (1665, 118), (1665, 268), (1376, 268)]
EAR = [(1546, 132, 0), (1546, 58, 7), (1564, 39, 8), (1602, 37, 10), (1630, 53, 9), (1645, 79, 7), (1704, 90, 10), (1745, 91, 0),
       (1745, 124, 0), (1665, 128, 0), (1640, 134, 0)]
EAR_X = (8.6, 13.6)
BRIDGE = [(1604, 100, 1), (1664, 92, 3), (1802, 91, 1.5), (1808, 119, 1), (1604, 121, 0)]
GUIDE = [(1733, 95, 0), (1734, 74, 1.4), (1743, 65, 1.6), (1828, 64.5, 0.6), (1848, 69, 1), (1850, 117, 0.8), (1812, 118, 0.6), (1796, 101, 0.5)]

BOLT_FRONT, BOLT_REAR, TAIL = 2130.0, 1764.0, 1884.0
BOLT_R, TAIL_R, TAIL_LOW = mm(8.7), mm(5.2), mm(3.2)
ROD = [(2028, 150, 0), (2092, 149, 5), (2116, 136, 6), (2132, 102, 3.5), (2142, 95.5, 1.2), (2221, 95, 0.7), (2228, 122, 3), (2246, 153.5, 3),
       (2252, 155, 0), (2252, 201.5, 0), (2241, 202, 0), (2241, 235.5, 0.8), (2168, 235.5, 2), (2136, 226, 4), (2112, 216, 3), (2028, 216, 0)]
ROD_IN, ROD_OUT = 17.6, 21.6
HUMP = [(2098, 150, 0), (2116, 137, 5), (2132, 102.5, 3.5), (2142, 96, 1.2), (2220, 95.5, 0.7), (2227, 122, 3), (2240, 150, 0)]
HUMP_IN = 12.2
NOTCH = [(2199, 198, 0), (2197, 172, 2), (2206, 158, 2), (2224, 154.5, 2), (2240, 157, 1), (2246, 172, 1), (2241, 190, 0.5), (2228, 176, 2.5),
         (2210, 174, 2), (2204, 198, 0)]
BAR = (155.0, 201.5)
# across the handle: x in mm, the columns of its front and rear edges, its top and foot rows, how far it is hollowed in columns
HANDLE = [(18.8, 2035, 2004, 150, 214, 0), (22.5, 2033, 2002, 150, 214, 3), (28.0, 2024, 1999, 153, 212, 6), (33.5, 2015, 1995, 157, 209, 8),
          (37.0, 2009, 1994, 163, 204, 7), (38.4, 2005, 1996, 170, 198, 4)]
LOCK_AT = (1818, 206)


def _ring(c, top, up):
    """Half a round top, cut away on the right for the operating rod."""
    k = mm(up)
    side = [(LEFT, -mm(1)), (LEFT, k * 0.30), (LEFT - mm(0.7), k * 0.52), (LEFT - mm(3.2), k * 0.76), (LEFT - mm(7.4), k * 0.93),
            (LEFT - mm(12.0), k), (mm(1.0), k * 1.01), (-mm(5.0), k * 0.985), (-mm(9.2), k * 0.90), (-mm(11.4), k * 0.80), (-mm(11.4), -mm(1))]
    return [(x, Y(c), BORE_Z + z) for x, z in side]


def _receiver(bm):
    # the body below the bore line, the left wall and the ring round the breech
    mesh.box(bm, (-RIGHT, Y(FRONT), Z(296)), (LEFT, Y(1500), Z(155.5)))
    wall = [(mm(8), Z(158)), (LEFT, Z(158)), (LEFT, Z(133)), (LEFT - mm(1.1), Z(128.5)), (mm(11.0), Z(128.5)), (mm(8), Z(132))]
    mesh.extrude_y(bm, wall, Y(2040), Y(1560))
    mesh.loft(bm, [_ring(*r) for r in RING])
    # the heel, its top rounded across
    mesh.slab(bm, [(*P(c, r), 0.0) for c, r in HEEL], -mm(16.4), mm(16.4), mm(3.2), steps=3)
    for side in (1, -1):
        side_slab(bm, side, pts(EAR), mm(EAR_X[0]), mm(EAR_X[1]), mm(0.9), steps=1, segs=4)
    mesh.slab(bm, pts(BRIDGE), -mm(10.6), mm(13.2), mm(2.4), steps=2)
    mesh.box(bm, (mm(10), Y(1800), Z(140)), (mm(13.0), Y(1640), Z(112)))
    mesh.slab(bm, pts(GUIDE), -mm(10.8), mm(10.8), mm(0.8), steps=1)


def _receiver_cuts(bm):
    turned(bm, [(Y(2085), mm(12.4)), (Y(2076), RACE), (Y(1534), RACE)], BORE_Z, 28)
    turned(bm, [(Y(1540), TAIL_R + mm(0.5)), (Y(1406), TAIL_R + mm(0.5))], BORE_Z - TAIL_LOW, 20)  # the heel, where only the bolt's tail goes
    turned(bm, [(BREECH_Y, mm(12.4)), (Y(2084), mm(12.4))], BORE_Z, 28)
    turned(bm, [(Y(2260), mm(7.25)), (Y(2120), mm(7.25))], BORE_Z, 24)
    magazine.well(bm, mm(0.4))
    # the track the operating rod runs in, and the opening under the bridge
    mesh.box(bm, (-mm(40), Y(2260), Z(202)), (-mm(14.2), Y(1546), Z(152)))
    mesh.box(bm, (-mm(40), Y(1794), Z(155.0)), (-mm(6), Y(1650), Z(120.5)))
    mesh.slab(bm, pts([(1642, 112, 0), (1642, 158, 4), (1812, 158, 0), (1812, 112, 0)]), -mm(40), -mm(9.0), 0.0, segs=4)
    # let in where the end of the handguard lies over it
    mesh.box(bm, (mm(16.8), Y(2262), Z(186)), (mm(40), Y(2217), Z(60)))
    # the clip guide's channel, open to the front
    mesh.box(bm, (-mm(5.6), Y(1870), Z(125)), (mm(5.6), Y(1812), Z(50)))
    mesh.box(bm, (-mm(7.4), Y(1836), Z(125)), (mm(7.4), Y(1822), Z(50)))
    # the seat of the rear sight between the ears
    mesh.box(bm, (-mm(EAR_X[0]), Y(1652), Z(126)), (mm(EAR_X[0]), Y(1500), Z(40)))
    # flutes in the left wall round the mount's screw hole, and the step in the heel's right side
    for c in (2002, 2028, 2104, 2130):
        mesh.cylinder(bm, (LEFT + mm(1.0), Y(c), Z(232)), (LEFT + mm(1.0), Y(c), Z(108)), mm(1.7), 10)
    mesh.cylinder(bm, (mm(13.4), *P(2058, 160)), (mm(20), *P(2058, 160)), mm(2.9), 16)
    mesh.box(bm, (-mm(20), Y(1500), Z(190)), (-mm(15.4), Y(1494), Z(148)))


def _bolt(bm):
    f = Y(BOLT_FRONT)
    turned(bm, [(f + mm(1.0), 0.0), (f + mm(1.0), mm(5.8)), (f, mm(6.2)), (f, mm(8.2)), (f + mm(0.5), BOLT_R),
                (Y(TAIL + 8), BOLT_R), (Y(TAIL), mm(7.6)), (Y(TAIL), 0.0)], BORE_Z, 24)
    turned(bm, [(Y(TAIL + 6), TAIL_R), (Y(BOLT_REAR + 4), TAIL_R), (Y(BOLT_REAR), TAIL_R - mm(0.8))], BORE_Z - TAIL_LOW, 20)
    for a in (20, 200):  # the locking lugs
        u = Vector((math.cos(math.radians(a)), 0, math.sin(math.radians(a))))
        v = Vector((-u.z, 0, u.x))
        ring = [u * mm(6) + v * mm(-4), u * mm(10.1) + v * mm(-3.6), u * mm(10.5), u * mm(10.1) + v * mm(3.6), u * mm(6) + v * mm(4)]
        mesh.loft(bm, [[(p.x, Y(c), BORE_Z + p.z) for p in ring] for c in (2124.5, 2096)])
    # the extractor along the top
    with mesh.material(1):
        sec = [(-mm(5.6), mm(6.0)), (-mm(5.2), mm(8.0)), (-mm(1.8), mm(9.7)), (mm(0.8), mm(9.7)), (mm(1.0), mm(6.0))]
        mesh.extrude_y(bm, [(x, BORE_Z + z) for x, z in sec], Y(2124.5), Y(2046))


def _rod(bm):
    side_slab(bm, -1, pts(ROD), mm(ROD_IN), mm(ROD_OUT), mm(0.7), steps=1)
    side_slab(bm, -1, pts(HUMP), mm(HUMP_IN), mm(ROD_OUT - 1.0), mm(0.6), steps=1)
    side_slab(bm, -1, pts([(2034, 162, 0), (2240, 162, 0), (2240, 198, 0), (2034, 198, 0)]), mm(15.6), mm(ROD_OUT - 1.2))
    top, foot = BAR
    rings = []
    for c, x0, x1, t, b in ((2246, 14.6, ROD_OUT, top, foot), (2732, 14.6, ROD_OUT, top, foot), (2790, 14.0, 17.0, 172, 198), (2793, 14.2, 16.4, 175, 196)):
        rings.append([(-mm(x), Y(c), Z(r)) for x, r in ((x0, b), (x1 - 0.5, b), (x1, b - 2.5), (x1, t + 2.5), (x1 - 0.5, t), (x0, t))])
    mesh.loft(bm, rings)
    rings = []
    for x, c1, c0, t, b, hollow in HANDLE:
        ring = []
        for k in range(7):  # the hollow front, for a finger
            v = k / 6
            ring.append((-mm(x), Y(c1 - hollow * math.sin(math.pi * v)), Z(t + (b - t) * v)))
        for k in range(7):
            v = 1 - k / 6
            ring.append((-mm(x), Y(c0 - hollow * 0.5 * math.sin(math.pi * v)), Z(t + (b - t) * v)))
        rings.append(ring)
    mesh.loft(bm, rings)


def _rod_cuts(bm):
    side_slab(bm, -1, pts(NOTCH), mm(ROD_OUT - 1.6), mm(40))
    # the cam cut that the bolt's lug rides in
    mesh.box(bm, (-mm(13.8), Y(2204), Z(190)), (-mm(10), Y(2092), Z(118)))


def _lock(bm):
    """A plate against the receiver with a ribbed pad for the thumb."""
    side_slab(bm, 1, pts([(1772, 186, 1.5), (1866, 186, 1.5), (1866, 226, 2), (1850, 236, 2), (1786, 236, 2), (1772, 226, 2)]),
              LEFT + mm(0.3), LEFT + mm(2.4), mm(0.4))
    side_slab(bm, 1, pts([(1788, 216, 1), (1848, 216, 1), (1848, 247, 1.5), (1788, 247, 1.5)]), LEFT + mm(1.6), LEFT + mm(5.6), mm(0.7))
    for c in (1776, 1860):
        mesh.lathe(bm, [(mm(1.4), mm(1.7)), (mm(3.0), mm(1.7)), (mm(3.4), mm(1.2))], (LEFT, *P(c, 200)), (1, 0, 0), 10)


def _lock_cuts(bm):
    for k in range(5):
        r = 221.0 + 5.2 * k
        mesh.prism(bm, [P(1780, r - 1.3), P(1856, r - 1.3), P(1856, r + 1.3), P(1780, r + 1.3)], LEFT + mm(4.9), LEFT + mm(8))


def build():
    steel = shading.PHOSPHATE
    made("Receiver", _receiver, shading.RECEIVER, 0.3, angle=179, sharp=36, merge=mm(0.12), segments=1, cut=_receiver_cuts)
    rod = made("OperatingRod", _rod, shading.STEEL, 0.3, (0.0, Y(2016), BORE_Z), 179, sharp=40, segments=1, cut=_rod_cuts)
    # it travels with the rod
    crease(made("Bolt", _bolt, [shading.BOLT, shading.STEEL], 0.2, (0.0, Y(1950), BORE_Z), 179, segments=1, parent=rod), 38)
    made("BoltLock", _lock, steel, 0.2, (LEFT, *P(*LOCK_AT)), 179, sharp=38, segments=1, cut=_lock_cuts)
