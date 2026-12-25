"""The feed cover, which opens on the hinge in front of it, and the rear sight that rides on it."""
from weapon_kit import mesh

from . import frame, shading
from .frame import COVER, K, made, mm, pts
from .shapes import across, block, hole, side_slab, stud

OUTLINE = [(787, 446, 0), (787, 418, 3), (862, 400, 12), (1845, 401, 4), (1872, 420, 4),
           (1874, 462, 4), (1852, 474, 2), (1812, 478, 0), (1812, 506, 0.5), (872, 506, 0.5),
           (872, 446, 0)]
PLATE = [(872, 434, 1), (1128, 405, 1), (1178, 408, 1), (1245, 462, 2), (1312, 462, 2),
         (1370, 419, 1), (1408, 419, 1), (1484, 470, 1), (1484, 484, 1), (1440, 501, 1), (872, 477, 1)]
# the ears stand further forward than on K, whose rail pushes its sight back
SHIFT = 200.0
EAR = [(792, 402, 0), (796, 368, 8), (812, 330, 8), (842, 296, 10), (905, 280, 12), (1005, 308, 8), (1044, 330, 8),
       (1049, 360, 2), (1049, 402, 0)]
EYE = (920, 330)


def _cover(bm):
    mesh.slab(bm, pts(OUTLINE), -COVER, COVER, mm(2.6), steps=2, segs=2)
    # the raised plate over the feed pawls, and the box on the right that closes the feedway
    mesh.slab(bm, pts([(1580, 408, 0), (1592, 379, 1.2), (1698, 379, 1.2), (1710, 408, 0)]),
              -mm(17), mm(17), mm(2.0), steps=2)
    side_slab(bm, -1, [(1525, 409, 1), (1710, 409, 1), (1710, 500, 1), (1525, 500, 1)], mm(20),
              mm(28.4), mm(1.2), 2)
    side_slab(bm, -1, PLATE, mm(22), COVER + mm(1.5), mm(0.5))
    side_slab(bm, 1, [(872, 500, 0.5), (872, 488, 0.5), (1530, 488, 0.5), (1530, 500, 0.5)], mm(22),
              COVER + mm(1.3), mm(0.5))
    # the roll of the cover over the belt
    block(bm, 1540, 1806, 414, 437, COVER - mm(3), COVER + mm(6.0), mm(2.0), 2)


def _cover_cuts(bm):
    hole(bm, 884, 1512, 418, 530, -mm(21.4), mm(21.4))
    hole(bm, 1530, 1838, 440, 534, -mm(21.2), mm(60))
    hole(bm, 1562, 1680, 474, 538, -mm(55), 0)
    hole(bm, 1522, 1846, 501, 542, -mm(64), mm(66))


def _pawls(bm):
    """The feed lever and pawls under the cover."""
    line = [(1010, -4.0), (1240, -9.0), (1450, -2.0), (1600, 10.0)]
    strip = mesh.strip([(K.Y(c), mm(x)) for c, x in line], [mm(9), mm(10), mm(10), mm(8)])
    mesh.loft(bm, [[(x, y, K.Z(r)) for y, x in strip] for r in (434, 410)])
    block(bm, 1585, 1800, 416, 452, mm(4), mm(17), mm(1.2))
    block(bm, 1600, 1790, 416, 448, -mm(14), -mm(2), mm(1.2))
    for col in (1570, 1815):
        block(bm, col - 7, col + 7, 421, 462, -mm(20), mm(20), mm(0.6))


def _fittings(bm):
    for col in (1140, 1400):
        stud(bm, -1, COVER + mm(1.5), col, 447, 12, mm(3.2), 14)
    wire = [(1168, 432), (1142, 430), (1118, 447), (1130, 459), (1268, 449), (1390, 456), (1424, 454),
            (1430, 440), (1412, 432)]
    x = -COVER - mm(2.7)
    mesh.sweep(bm, [(x, *K.P(*p)) for p in wire], mm(0.65), 5)
    block(bm, 1258, 1280, 440, 461, -COVER - mm(4.8), -COVER, mm(0.5))
    for side in (1, -1):
        # the thumb pieces of the latch
        stud(bm, side, COVER, 808, 444, 20, mm(4.6), 16, seat=mm(6))
    rod = [(1700, 462), (1800, 462), (1822, 452), (1836, 428), (1862, 420)]
    mesh.sweep(bm, [(-mm(25.2), *K.P(*p)) for p in rod], mm(1.1), 6)


def _at(points):
    return pts([(c + SHIFT, r, k) for c, r, k in points])


def _sight(bm):
    for side in (1, -1):
        mesh.slab(bm, _at(EAR), *sorted((side * mm(14.6), side * mm(17.2))), mm(0.7), steps=1, segs=8)
    mesh.slab(bm, _at([(800, 392, 0), (1042, 392, 0), (1042, 403.5, 0), (800, 403.5, 0)]),
              -mm(17), mm(17), mm(0.5), steps=1)
    # the slide with its aperture, on the cross screw between the ears
    mesh.slab(bm, _at([(842, 398, 0), (842, 364, 2), (950, 352, 1), (1010, 372, 1), (1010, 398, 0)]),
              -mm(8), mm(8), mm(1.0), steps=1)
    y = K.Y(872 + SHIFT)
    mesh.lathe(bm, [(-mm(1.6), mm(1.4)), (-mm(1.6), mm(5.4)), (-mm(1.0), mm(6.0)), (mm(1.0), mm(6.0)),
                    (mm(1.6), mm(5.4)), (mm(1.6), mm(1.4))], (0, y, K.Z(331)), (0, 1, 0), 16,
               closed=True)
    mesh.slab(bm, _at([(864, 372, 0), (864, 350, 0), (880, 350, 0), (880, 372, 0)]), -mm(3.4),
              mm(3.4), mm(0.4), steps=1)
    across(bm, 1006 + SHIFT, 360, 9, -mm(16), mm(16), 12)
    # elevation and windage knobs on the left, their screw heads on the right
    for col, row in ((840, 362), (1006, 362)):
        y, z = K.P(col + SHIFT, row)
        r = mm(5.3)
        mesh.lathe(bm, [(0, 0), (0, r - mm(0.8)), (mm(1.0), r), (mm(4.4), r), (mm(5.2), r - mm(0.8)),
                        (mm(5.2), 0)], (mm(17.0), y, z), (1, 0, 0), 16)
    stud(bm, -1, mm(17.2), 1006 + SHIFT, 361, 15, mm(1.2), 16)
    stud(bm, -1, mm(17.2), 836 + SHIFT, 354, 8, mm(1.2), 12)


def _sight_cuts(bm):
    across(bm, EYE[0] + SHIFT, EYE[1], 37, -mm(30), -mm(11), 20)
    across(bm, EYE[0] + SHIFT, EYE[1], 37, mm(11), mm(30), 20)


def build():
    origin = (0.0, *frame.HINGE)
    cover = made("FeedCover", _cover, shading.STEEL, 0.35, origin, segments=1, cut=_cover_cuts, merge=mm(0.15))
    made("CoverFittings", _fittings, shading.WORN, 0.2, origin, angle=179.0, parent=cover)
    made("FeedPawls", _pawls, shading.BRIGHT, 0.3, origin, segments=1, parent=cover)
    made("RearSight", _sight, shading.STEEL, 0.25, (0.0, *K.P(1120, 400)), segments=1,
         cut=_sight_cuts, sharp=50.0, parent=cover)
