"""The receiver with its rear trunnion, magazine well and front channel, the pins in it, the
charging handle, and the bolt behind the ejection port with the port's cover."""
import math

from mathutils import Matrix

from weapon_kit import mesh
from weapon_kit.belt_fed import feed

from . import frame, shading
from .frame import BODY, BORE, BORE_Z, HINGE, K, made, mm, pts
from .shapes import across, along, block, hole, side_slab, stud

TRUNNION = [(716, 440, 1), (765, 422, 1), (786, 454, 0), (858, 454, 2), (860, 615, 0),
            (871, 636, 4), (945, 632, 6), (974, 655, 6), (962, 694, 5), (870, 724, 1),
            (872, 806, 1), (832, 806, 3), (797, 792, 3), (748, 625, 0)]
LUG = [(1417, 716, 1.5), (1430, 707, 2), (1500, 705, 0), (1541, 719, 1.5), (1543, 741, 1.5),
       (1528, 757, 1), (1510, 760, 2), (1505, 800, 4), (1488, 828, 5), (1432, 828, 5),
       (1416, 800, 3)]
PORT = (1530, 1850, 628, 704)
FLAP = [(1503, 672, 8), (1515, 628, 6), (1880, 624, 4), (1911, 640, 6), (1907, 700, 7), (1870, 711, 4),
        (1545, 709, 8)]
CAVITY = mm(16.5)
TRAVEL = mm(102)
WELL_TURN, WELL_AT = 42.0, (mm(25.6), K.Y(1695), K.Z(606))


def _well(bm, half_y, half_v, d0, d1, r):
    """A tube from the receiver's left side, facing down and out; `d0` to `d1` along it."""
    turn = Matrix.Translation(WELL_AT) @ Matrix.Rotation(math.radians(WELL_TURN), 4, "Y").inverted()
    with mesh.transformed(bm, turn):
        ring = mesh.fillet([(-half_v, -half_y), (half_v, -half_y), (half_v, half_y),
                            (-half_v, half_y)], r, 2)
        mesh.loft(bm, [[(x, y, -d) for x, y in ring] for d in (d0, d1)])


def _receiver(bm):
    mesh.slab(bm, pts([(862, 512, 0), (1880, 512, 0), (1880, 541, 0), (1960, 541, 0),
                       (1960, 738, 0), (862, 738, 0)]), -BODY, BODY, mm(1.6), steps=1)
    # the head of the trunnion, behind the cover
    mesh.slab(bm, pts([(714, 447, 0), (763, 427, 2), (783, 420, 0.5), (784, 448, 0), (866, 448, 0), (866, 560, 0), (742, 560, 0)]),
              -mm(21.2), mm(21.2), mm(1.0), steps=1)
    # the front channel: full above, drawn in below its shoulder
    line = [(17.6, 738), (19.2, 731), (19.4, 622), (21.8, 611), (22.0, 548), (21.0, 541.5)]
    ring = [(mm(x), K.Z(r)) for x, r in line]
    mesh.extrude_y(bm, ring + [(-x, z) for x, z in reversed(ring)], K.Y(2872), K.Y(1940))
    block(bm, 2850, 2904, 556, 742, -mm(18.4), mm(18.4), mm(1.4))
    for side in (1, -1):
        side_slab(bm, side, [(2745, 541.5, 0), (2850, 541.5, 9), (2878, 570, 9), (2878, 641, 2),
                             (2745, 612, 0)], mm(15), mm(23.4), mm(0.8))
        side_slab(bm, side, TRUNNION, mm(14), mm(24.6), mm(1.0))
        side_slab(bm, side, LUG, mm(16), mm(24.8), mm(1.0))
        # the rails the charging handle runs in, and the roll of the upper edge
        for r0, r1, out in ((510, 521, 23.6), (541, 556, 25.2), (597, 610, 25.2)):
            block(bm, 868, 1872 if out > 24 else 1535, r0, r1,
                  *sorted((side * mm(18), side * mm(out))), r=mm(0.7))
        # the walls carry on up inside the cover
        block(bm, 893, 1504, 488, 530, *sorted((side * CAVITY, side * mm(20.6))), r=0.0)
        # hinge ears
        side_slab(bm, side, [(1815, 541, 0), (1822, 470, 6), (1835, 418, 7), (1870, 418, 7),
                             (1894, 470, 3), (1960, 500, 2), (1960, 541, 0)], mm(26.0), mm(29.4),
                  mm(0.6))
        block(bm, 1815, 1960, 520, 540, *sorted((side * mm(18), side * mm(29.2))), r=mm(0.8))
    mesh.slab(bm, pts([(1893, 541, 0), (1893, 412, 2), (1904, 398, 1), (1908, 364, 0.8),
                       (1936, 364, 0.8), (1964, 404, 2), (1970, 560, 0), (1893, 560, 0)]),
              -mm(19), mm(19), mm(2.2), steps=2)
    # the tripod bush under the channel
    across(bm, 2650, 770, 60, -mm(17), mm(17), 22)
    across(bm, 2650, 770, 45, -mm(19.2), mm(19.2), 22)
    block(bm, 2585, 2715, 700, 752, -mm(13), mm(13))
    for col, half in ((2822, 10.8), (2850, 12)):
        across(bm, col, 768, 25, -mm(half), mm(half), 14)
    block(bm, 2800, 2872, 715, 765, -mm(11.6), mm(11.6))
    _well(bm, mm(35.0), mm(13.4), -mm(14), mm(8.0), mm(2.5))
    # the lever on the left that locks the barrel
    side_slab(bm, 1, [(1893, 392, 3), (1926, 380, 3), (1942, 410, 4), (2034, 566, 3),
                      (2018, 596, 3), (1908, 450, 4)], mm(24.0), mm(28.4), mm(1.0))


def _receiver_cuts(bm):
    hole(bm, 884, 1868, 470, 724, -CAVITY, CAVITY)
    hole(bm, *PORT, -mm(30), 0)
    # the barrel's seat and the trough it slides out along
    mesh.cylinder(bm, (0, K.Y(1860), BORE_Z), (0, K.Y(1985), BORE_Z), mm(11.2), 20)
    mesh.cylinder(bm, (0, K.Y(1974), BORE_Z), (0, K.Y(2930), BORE_Z), mm(13.5), 24)
    hole(bm, 1976, 2926, 500, 547, -mm(13.3), mm(13.3))
    # the feed tray's seat, and the way through for the piston
    hole(bm, 1541, 1842, 476, 521, -mm(34), mm(66))
    across_y = K.Z(640)
    mesh.cylinder(bm, (0, K.Y(1858), across_y), (0, K.Y(2110), across_y), mm(7.4), 14)
    across(bm, 1460, 787, 22, -mm(40), mm(40), 16)
    across(bm, 2817, 575, 20, -mm(40), mm(40), 14)
    across(bm, 2770, 655, 23, -mm(40), mm(40), 14)
    across(bm, 2650, 770, 29, -mm(40), mm(40), 18)
    _well(bm, mm(32.4), mm(11.2), -mm(6), mm(20), mm(1.5))


def _pins(bm):
    for side in (1, -1):
        stud(bm, side, mm(24.6), 758, 562, 15, mm(2.2), 10, hole=6)
        stud(bm, side, mm(24.6), *frame.REAR_PIN, 15, mm(3.0), 12)
        stud(bm, side, mm(24.6), 806, 470, 13, mm(1.4), 8)
        for col, row, r in ((830, 562, 21), (850, 705, 21), (902, 680, 21), (948, 663, 17)):
            stud(bm, side, mm(24.6), col, row, r, mm(1.2), 10)
        stud(bm, side, mm(29.2), 1852, 440, 17, mm(1.6), 12, seat=mm(2.0), hole=6)
        stud(bm, side, mm(18.3), 2850, 768, 17, -mm(4.4), 12, seat=mm(9))
    for col in (1444, 1174, 923):
        stud(bm, 1, BODY, col, 578, 15, mm(1.3), 10)
    across(bm, 1852, 440, 12, -mm(26.6), mm(26.6), 14)


def _handle(bm):
    """The charging handle: a slide in the right-hand rails with its hollow knob."""
    slide = [(1493, 503, 2), (1537, 503, 2), (1539, 535, 6), (1560, 563, 5), (1590, 567, 0),
             (1758, 567, 0), (1758, 591, 0), (1493, 593, 1)]
    side_slab(bm, -1, slide, mm(25.7), mm(29.4), mm(1.0), 1)
    block(bm, 1500, 1800, 563, 590, -mm(27.0), -mm(21.9), mm(0.6), 1)
    block(bm, 1745, 1870, 559, 594, -mm(31.0), -mm(21.9), mm(1.2), 2)
    y, z = K.P(1788, 584)
    rings = []
    for x, h, r in ((-26, 6.4, 2.6), (-31, 6.4, 2.6), (-35, 6.0, 2.4), (-49.4, 6.4, 2.4),
                    (-50.6, 5.6, 1.8)):
        h, r = mm(h), mm(r)
        loop = mesh.fillet([(-h, -h), (h, -h), (h, h), (-h, h)], r, 3)
        rings.append([(mm(x), y + a, z + b) for a, b in loop])
    mesh.loft(bm, rings)


def _handle_cuts(bm):
    y, z = K.P(1788, 584)
    mesh.cylinder(bm, (-mm(56), y, z), (-mm(33), y, z), mm(3.9), 16)


def _bolt(bm):
    along(bm, BORE, [(1490, 5.4), (1500, 6.0), (1752, 6.0), (1756, 5.2), (1764, 5.2), (1768, 6.0),
                     (1846, 6.0), (1850, 5.4)], 20)
    mesh.slab(bm, pts([(1312, 590, 2), (1500, 590, 0), (1500, 560, 1), (1700, 560, 1),
                       (1740, 596, 2), (1846, 600, 2), (1846, 700, 2), (1312, 700, 2)]),
              -mm(11.4), mm(11.4), mm(1.4), steps=1)
    along(bm, 640, [(1840, 6.6), (2100, 6.6)], 14)


def _flap(bm):
    """The spring cover over the ejection port, with the ridges pressed into it."""
    side_slab(bm, -1, FLAP, BODY + mm(0.4), BODY + mm(2.0), mm(0.5))
    across_ = [[(1540, 655), (1605, 640), (1690, 660), (1875, 660)],
               [(1556, 632), (1580, 636)], [(1650, 638), (1676, 633)]]
    for line in across_:
        strip = mesh.strip([K.P(*p) for p in line], mm(2.4))
        mesh.slab(bm, strip, -BODY - mm(3.1), -BODY - mm(1.6), mm(0.6), steps=1)
    for col in (1738, 1776):
        stud(bm, -1, BODY + mm(2.0), col, 630, 9, mm(1.2), 10, seat=mm(0.4))


def _tray(bm):
    y0, y1 = K.Y(1838), K.Y(1545)
    feed.tray(bm, y0, y1, frame.TRAY_Z, -mm(24), frame.LIP_X, frame.LIP_R, mm(1.8))
    feed.tray_guides(bm, mm(9), mm(33), frame.TRAY_Z, mm(1.2),
                     [frame.HEAD_Y - mm(d) for d in (4, 40, 50)])
    for col in (1822, 1552):
        mesh.slab(bm, pts([(col - 9, 520, 0), (col + 9, 520, 0), (col + 9, 478, 1), (col - 9, 478, 1)]),
                  -mm(21), mm(34), mm(0.8), steps=1)


def _tray_cuts(bm):
    y0, y1 = K.Y(1806), K.Y(1590)
    slot = mesh.fillet([(-mm(6), y0), (mm(6), y0), (mm(6), y1), (-mm(6), y1)], mm(2), 2)
    z = frame.TRAY_Z
    mesh.loft(bm, [[(x, y, h) for x, y in slot] for h in (z - mm(8), z + mm(5))])


def build():
    steel = shading.STEEL
    made("Receiver", _receiver, steel, 0.4, segments=1, cut=_receiver_cuts, merge=mm(0.15), sharp=50.0)
    made("Pins", _pins, shading.WORN, 0.25, angle=179.0)
    made("FeedTray", _tray, steel, 0.25, segments=1, cut=_tray_cuts, sharp=35.0)
    made("ChargingHandle", _handle, steel, 0.3, (-BODY, *K.P(1788, 584)), segments=1,
         cut=_handle_cuts)
    made("Bolt", _bolt, shading.BRIGHT, 0.3, (0.0, K.Y(1850), BORE_Z), segments=1)
    made("PortCover", _flap, steel, 0.2, (-BODY - mm(1.2), *K.P(1700, 626)), segments=1)
