"""The green plastic: handguard with its hinged cover, grip, butt and cheek piece."""
import math

from weapon_kit import grip as grip_kit
from weapon_kit import mesh
from weapon_kit.shapes import side_slab

from . import frame, shading
from .frame import P, Y, Z, capsule, made, mm, pts, section

FRONT = 1666
# col, upper half width and the row it holds to, lower half width and the row it starts at, bottom
# row, top row, how far the top corner is rounded across (mm) and down (rows)
GUARD = ((1085.5, 22.6, 290, 17.2, 319, 334, 221.5, 1, 3), (1126, 23.4, 290, 17.2, 320, 334, 221.5, 1, 3),
         (1144, 24.0, 293, 18.0, 323, 341.5, 221.5, 1, 3),
         (1162, 24.6, 301, 20.4, 327, 356.5, 221.5, 1, 3),
         (1172, 24.9, 304, 21.3, 329, 359, 221.5, 1, 3), (1192, 25, 307, 21.6, 330, 358, 221.5, 1, 3),
         (1431, 25, 305, 21.6, 328, 348.5, 221.5, 1, 3), (1434, 25, 305, 21.6, 328, 348.4, 185, 10, 36),
         (1478, 25, 304, 21.6, 327, 346.3, 185, 10, 36), (1486, 25, 304, 21.6, 327, 346, 204, 11, 26),
         (1600, 25, 302, 21.6, 325, 341, 204, 11, 26))
NOSE = ((1640, 0.0), (1650, 1.0), (1658, 3.0), (1663, 5.6), (FRONT, 9.0))
LEAN = 0.07  # how far the nose falls back towards its top, columns a row
RIGHT_SLOTS = ((1122, 1177), (1196, 1249), (1269, 1323), (1340, 1394))
LEFT_SLOTS = ((1103, 1158), (1177, 1304), (1323, 1378))
SLOT_ROWS = (231, 247.5)
SCREW = (1469, 296)


def _half(w1, k1, w2, k2, bottom, top, across, down, rb=8.5, steps=3):
    out = []
    reach = frame.px(1) * 1000
    for k in range(steps + 1):
        a = math.pi / 2 * k / steps
        out.append((w2 - rb + rb * math.sin(a), bottom - (rb - rb * math.cos(a)) / reach * 0.62))
    out += [(w2, k2 if k2 < out[-1][1] - 1 else out[-1][1] - 1), (w1, k1)]
    for k in range(steps + 1):
        a = math.pi / 2 * k / steps
        out.append((w1 - across + across * math.cos(a), top + down - down * math.sin(a)))
    return out


def _guard(bm):
    rings = [[(x, Y(s[0]), z) for x, z in section(*_half(*s[1:]))] for s in GUARD]
    last = section(*_half(25, 302, 21.6, 325, 339.5, 204, 11, 26))
    mid = (Z(204) + Z(341)) / 2
    for col, inset in NOSE:
        x1, z1 = 1 - inset / 25, 1 - mm(inset) / (Z(204) - mid)
        ring = [(x * x1, mid + (z - mid) * z1) for x, z in last]
        rings.append([(x, Y(col - LEAN * (z - Z(339.5)) / frame.px(1)), z) for x, z in ring])
    mesh.loft(bm, rings)
    for side in (1, -1):
        side_slab(bm, side, pts((1185, 291, 2.4), (1445, 282, 0.8), (1445, 295, 0.8), (1185, 305, 2.4)),
                  mm(22), mm(26.4), mm(1.0), steps=1, segs=2)
        # the tabs that lap over the receiver's front
        side_slab(bm, side, pts((1066, 226, 1.5), (1100, 226), (1100, 267), (1066, 267, 1.5)), mm(14), mm(21.4),
                  mm(1.2), steps=1)


def _guard_hollow(bm):
    rings = []
    for col, w in ((1060, 13.4), (1090, 13.4), (1094, 19.2), (1180, 21.2), (1427, 21.2)):
        low = min(w, 19.5)
        rings.append([(x, Y(col), z) for x, z in section((12.5, 317), (low, 288), (w, 280), (w, 140))])
    mesh.loft(bm, rings)


def _guard_cuts(bm):
    for side, slots in ((-1, RIGHT_SLOTS), (1, LEFT_SLOTS)):
        for a, b in slots:
            side_slab(bm, side, pts(*((c, r, 2.4) for c, r in ((a, SLOT_ROWS[0]), (b, SLOT_ROWS[0]), (b, SLOT_ROWS[1]), (a, SLOT_ROWS[1])))),
                      mm(10), mm(32), segs=2)
        mesh.cylinder(bm, (side * mm(19), *P(*SCREW)), (side * mm(32), *P(*SCREW)), mm(6.0), 14)
        side_slab(bm, side, pts((1433, 243, 1.8), (1441, 239, 1.8), (1450, 255, 1.8), (1442, 260, 1.8)), mm(18.5), mm(32), segs=2)
    mesh.cylinder(bm, (0, Y(1700), frame.BORE_Z), (0, Y(1500), frame.BORE_Z), mm(8.1), 20)


COVER = section((17.5, 210.5), (17.5, 178), (16.7, 170.5), (14.6, 164.5), (11.2, 161.5))
COVER_IN = section((15.0, 220), (15.0, 180), (14.2, 172.5), (12.4, 168.6), (10.2, 167.6))
COVER_SLOTS = ((1172, 1215), (1240, 1283), (1308, 1351), (1375, 1418))
STRAP = (1218, 1273)
HINGE = (mm(26.6), Y(1245), Z(249))
# the strap down the left side that the cover turns on: (x mm, row)
STRAP_LINE = ((14.5, 188), (17.0, 190), (19.0, 200), (27.0, 216), (27.6, 220), (27.6, 251.5), (26.8, 253.5), (25.6, 253.5), (25.4, 246.5),
              (21.5, 245), (21.5, 239), (25.4, 236), (25.4, 222), (16.0, 207), (14.5, 205))


def _cover(bm):
    mesh.extrude_y(bm, COVER, Y(1428), Y(1138))
    mesh.extrude_y(bm, [(mm(x), Z(r)) for x, r in STRAP_LINE], Y(STRAP[1]), Y(STRAP[0]))


def _cover_first(bm):
    mesh.extrude_y(bm, [(x, z) for x, z in COVER_IN], Y(1419), Y(1100))


def _cover_nose(bm):
    """Room under the front edge for the gas block and the steel frame."""
    mesh.box(bm, (-mm(14.6), Y(1440), Z(230)), (mm(14.6), Y(1404), Z(186)))


def _cover_cuts(bm):
    for a, b in COVER_SLOTS:
        for side in (1, -1):
            side_slab(bm, side, capsule(a, b, 174, 191), mm(13), mm(30), segs=2)
    mesh.prism(bm, [P(*p) for p in ((1130, 173), (1147.5, 173), (1147.5, 230), (1130, 230))], -mm(30), mm(30))
    mesh.prism(bm, [P(*p) for p in ((1420.5, 155), (1427, 215), (1440, 215), (1440, 155))], -mm(30), mm(30))
    for a, b in ((1140, 1178.5), (1341.5, 1394.5)):
        side_slab(bm, -1, pts((a, 197), (b, 197, 1), (b, 230), (a, 230)), mm(11), mm(30))


# front (col, row), back (col, row), half width in mm, squareness
GRIP = (((1005, 327.5), (841, 327.5), 19.4, 7), ((1008.5, 330), (838, 330), 20.0, 7), ((1009, 358), (838.5, 356), 20.0, 7),
        ((1009, 372), (846, 368), 19.0, 6), ((1009, 392), (862, 382), 17.9, 5), ((1009, 408), (869, 396), 16.6, 4.4),
        ((1007, 422), (870.5, 408), 15.6, 3.8), ((1000, 430), (867.5, 420), 14.9, 3.3), ((984, 434), (860, 433), 14.4, 3.0),
        ((968, 442), (850, 448), 14.2, 2.8), ((955, 462), (837, 468), 14.3, 2.6), ((944, 495), (819, 500), 14.8, 2.5),
        ((933, 528), (805, 538), 15.4, 2.5), ((922, 565), (793.5, 571), 16.0, 2.5), ((917, 588), (788, 590), 16.4, 2.5),
        ((919, 600), (790.5, 600.5), 16.5, 2.5), ((928, 612), (800, 607.5), 16.3, 2.5), ((934, 626), (832, 619.5), 15.2, 2.5),
        ((932, 638), (868, 632), 12.6, 2.4), ((921, 645.5), (896, 641.5), 8.0, 2.2))
GRIP_CAP = pts((796, 604, 1), (800, 614, 2), (813, 621.5, 6), (880, 645.5, 4), (890, 646.5, 1.5), (896, 641, 0.5), (850, 622))


def _grip(bm):
    mesh.loft(bm, [grip_kit.ring(P(*f), P(*b), mm(w), square=n, egg=0.05 if n > 4 else 0.12, count=20) for f, b, w, n in GRIP])


def _grip_cap(bm):
    mesh.slab(bm, GRIP_CAP, -mm(11.5), mm(11.5), mm(1.6), steps=1, segs=2)


BUTT = pts((64, 168, 0.8), (22, 167.5, 5), (6, 176, 8), (1, 195, 8), (4, 211, 10), (12, 232, 40), (20, 258, 50), (26, 292, 60),
           (28.5, 340, 60), (26.5, 392, 60), (22.5, 430, 30), (22, 458, 8), (31, 474, 5), (60, 473.5, 4), (70, 464, 1.5), (70, 285), (64, 268))
WEDGE = pts((58, 411), (168.5, 405, 0.6), (155, 427, 3), (128, 440, 20), (88, 466, 4), (58, 471))
SLOT = pts((45.5, 270.5, 1), (100, 270.5), (100, 368, 0), (45.5, 368, 1))


def _butt(bm):
    mesh.slab(bm, BUTT, -mm(21), mm(21), mm(5.5), steps=2, segs=3)
    mesh.slab(bm, WEDGE, -mm(15.5), mm(15.5), mm(3.4), steps=1)


def _butt_slot(bm):
    for side in (1, -1):
        side_slab(bm, side, SLOT, mm(12.4), mm(30))


def _loops(bm):
    """The sling loops in the slot, one on either side."""
    for side in (1, -1):
        x = side * mm(17.2)
        line = [(side * mm(11), 275, 52), (x - side * mm(1.6), 275, 50.5), (x, 281, 50), (x, 357, 50), (x - side * mm(1.6), 363, 50.5), (side * mm(11), 363, 52)]
        mesh.sweep(bm, [(a, Y(c), Z(r)) for a, r, c in line], mm(1.6), 6)


def _butt_grooves(bm):
    """The grip lines across the shoulder end."""
    for k in range(9):
        row = 302 + 16.2 * k
        col = 27.6 - 0.00045 * (row - 345) ** 2 - 7.6
        mesh.cylinder(bm, (-mm(18.1), *P(col, row)), (mm(18.1), *P(col, row)), mm(3.7), 8)


# half section over the left side and the top: (x mm, row)
CHEEK = ((14.7, 271), (20.4, 271), (21.8, 265), (22.1, 215), (21.7, 196), (20.3, 183), (17.2, 173.5), (12.8, 168), (7.0, 165.5),
         (-5.0, 166.0), (-10.0, 169.5), (-12.6, 175), (-13.2, 184), (14.7, 184))
CHEEK_ENDS = ((132, 9, 2.0), (138, 7, 0.8), (150, 4, 0), (166, 0, 0), (470, 0, 0), (490, 2, 0), (503, 6, 0), (511, 9, 0), (529, 9, 0.8), (535, 11, 2.0))


def _cheek(bm):
    rings = []
    for col, fall, tuck in CHEEK_ENDS:
        rings.append([(mm(x - tuck if x > 15 else x), Y(col), Z(max(r, 165.5 + fall + (r - 165.5) * 0.3) if r < 184 else r))
                      for x, r in CHEEK])
    mesh.loft(bm, rings)


def _cheek_cuts(bm):
    mesh.prism(bm, [P(*p) for p in ((110, 243), (172, 243), (181, 249), (188, 262), (207, 268), (207, 290), (110, 290))], mm(12), mm(30))
    mesh.prism(bm, [P(*p) for p in ((508, 100), (508, 187), (560, 187), (560, 100))], -mm(30), mm(13.1))


def build():
    made("Handguard", _guard, shading.GREEN, 0.5, segments=1, angle=55, first=(_guard_hollow,), cut=_guard_cuts)
    made("TopCover", _cover, shading.GREEN, 0.4, HINGE, segments=1, angle=55, first=(_cover_first, _cover_nose), cut=_cover_cuts)
    made("Grip", _grip, shading.GREEN, 0.4, segments=1)
    made("GripCap", _grip_cap, shading.GREEN, 0.3, segments=1)
    made("Butt", _butt, shading.BROWN, 0.5, segments=1, first=(_butt_slot,), cut=_butt_grooves)
    made("CheekPiece", _cheek, shading.BROWN, 0.9, segments=1, angle=40, cut=_cheek_cuts)
    made("SlingLoops", _loops, shading.PHOSPHATE, 0.2, segments=1)
