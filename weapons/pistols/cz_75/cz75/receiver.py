"""The frame, with its trigger guard, handle and tang."""
import math

import bmesh

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, controls, fine_cut, magazine

from . import frame, relief, shading
from .frame import COLUMN, P, Y, Z, made, mm

HALF = 12.8
WEB = 5.0  # half the trigger guard's thickness
SLOPE = 0.0636  # how fast the frame thins below the flat, in mm a column

# the lower edge of the flat: over the hollow in the dust cover, and over the trigger guard
OVER_HOLLOW = ((374, 289), (470, 289.5), (550, 290.5), (580, 294), (605, 303), (625, 315), (640, 327))
OVER_GUARD = ((650, 338), (672, 341), (690, 346), (705, 353), (722, 361), (742, 365), (900, 365), (1050, 364.5), (1100, 367.5),
              (1150, 383), (1190, 403), (1225, 430), (1255, 462), (1280, 502), (1300, 548), (1316, 592), (1328, 632),
              (1342, 662), (1354, 682))


def _thinned(col, row):
    """Half the frame's width on the slope from the flat down to the trigger guard."""
    best = 1e9
    for (a, b), (c, d) in zip(OVER_GUARD, OVER_GUARD[1:]):
        t = max(0.0, min(1.0, ((col - a) * (c - a) + (row - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2)))
        best = min(best, math.hypot(col - a - t * (c - a), row - b - t * (d - b)))
    return max(WEB, HALF - SLOPE * best)


def _on_slope(points):
    return [(c, r, _thinned(c, r)) for c, r in points]


# the outline, clockwise from the top of the dust cover: (col, row, half width in mm, how far in
# the edge's rounding reaches in mm, how much it takes off the half width in mm)
RAIL = ((377, 211, HALF, 1.2, 0.8), (384, 208.6, HALF, 1.6, 0.9), (1768, 214, HALF, 1.6, 0.9), (1772, 218, HALF, 1.1, 1.1), (1772, 256, HALF, 1.0, 1.2))
REAR = ((1791, 261, HALF, 2.8, 3.6), (1794, 280, HALF, 2.9, 3.6), (1799, 300, 12.5, 3.0, 3.6), (1808, 321, 11.5, 3.0, 3.3),
        (1820, 338, 10.7, 3.0, 3.0), (1836, 353, 10.2, 2.7, 2.7), (1857, 365, 9.9, 2.4, 2.5), (1883, 374, 9.7, 2.0, 2.2),
        (1912, 380, 9.6, 1.6, 1.8), (1942, 384.5, 9.5, 1.2, 1.4), (1966, 387.5, 9.4, 0.8, 1.0))
TIP = ((1972, 393, 9.3, 0.8, 1.2), (1971.5, 410, 9.3, 0.9, 1.4), (1969, 426, 9.3, 0.9, 1.2))
BACK = ((1962, 431, 9.4, 1.2, 1.8), (1925, 431, 9.6, 2.0, 3.0), (1890, 430.8, 9.8, 2.5, 3.8), (1862, 432, 10.0, 2.7, 4.2),
        (1838, 437, 10.1, 2.8, 4.5), (1815, 446, 10.2, 2.8, 4.7), (1795, 459, 10.2, 2.8, 4.8), (1778, 477, 10.3, 2.8, 4.9),
        (1766, 499, 10.4, 2.8, 5.0), (1758, 523, 10.6, 2.9, 5.0), (1755, 550, 10.9, 2.9, 5.0), (1757, 577, 11.3, 3.0, 5.0),
        (1763, 602, 11.7, 3.1, 5.0), (1774, 628, 12.1, 3.1, 5.0), (1789, 653, 12.5, 3.2, 5.0), (1805, 677, 12.7, 3.2, 5.0),
        (1837, 725, HALF, 3.2, 5.0), (1874, 800, HALF, 3.2, 5.0), (1897, 852, HALF, 3.2, 5.0), (1933, 950, HALF, 3.2, 5.0),
        (1965, 1050, HALF, 3.2, 5.0), (1981, 1105, HALF, 3.2, 5.0), (1991, 1155, HALF, 3.2, 5.0), (1995, 1205, HALF, 3.2, 5.0),
        (1995, 1240, HALF, 3.2, 5.0), (1989, 1272, HALF, 3.0, 4.6), (1976, 1297, HALF, 2.4, 3.6), (1956, 1311, HALF, 1.4, 2.0))
FOOT = ((1928, 1316.5, HALF, 0.9, 0.9), (1750, 1322, HALF, 0.9, 0.9), (1602, 1327, HALF, 0.9, 0.9))
# the front strap, each point with the one on the edge of the flat it is rounded over to
STRAP = ((1562, 1329, 1592, 1318), (1538, 1326, 1586, 1311), (1512, 1318.5, 1581, 1303), (1494, 1309, 1578, 1293),
         (1485, 1296, 1576.5, 1280), (1484.5, 1265, 1576, 1250), (1484.5, 1230, 1573, 1220), (1480, 1185, 1564, 1182),
         (1470, 1143, 1551, 1140), (1441, 1050, 1517, 1055), (1408, 950, 1483, 955), (1376, 850, 1451, 858),
         (1360, 800, 1434, 812), (1349, 775, 1421, 776), (1337, 757, 1403, 742), (1322, 741, 1382, 714), (1303, 727.5, 1348, 692))
STRAP_DROP = 8.6
GUARD_REAR = ((1278, 718, 8.6, 3.8, 4.3), (1255, 715.5, 7.2, 2.6, 2.8), (1232, 717.5, 6.0, 1.6, 1.7), (1205, 725, 5.2, 1.1, 1.1),
              (1175, 734.5, WEB, 1.0, 1.0), (1140, 745, WEB, 1.0, 1.0), (1100, 754.5, WEB, 1.0, 1.0), (1060, 760, WEB, 1.0, 1.0),
              (1025, 761.3, WEB, 1.0, 1.0), (990, 759, WEB, 1.0, 1.0), (950, 752.5, WEB, 1.0, 1.0), (910, 743, WEB, 1.0, 1.0),
              (870, 731.5, WEB, 1.0, 1.0), (830, 716, WEB, 1.0, 1.0), (795, 700.5, WEB, 0.9, 0.9), (772, 688, WEB, 0.7, 0.7))
PAD = ((766.5, 681, WEB, 0.5, 0.5), (766, 640, WEB, 0.5, 0.5), (766, 590, WEB, 0.5, 0.5), (767, 547, WEB, 0.4, 0.4),
       (770, 544.5, WEB, 0.4, 0.4), (775.5, 543, WEB, 0.5, 0.5))
FRONT_LEG = ((776, 520, WEB, 0.8, 0.8), (770.5, 498, WEB, 0.9, 0.9), (760.5, 475, WEB, 1.0, 1.0), (748, 456.5, 5.2, 1.0, 1.0),
             (733, 441, 5.7, 1.0, 1.1), (715, 427, 6.7, 1.0, 1.2), (694, 416.5, 7.7, 1.0, 1.3), (668, 410.5, 8.2, 1.0, 1.4))
CHIN = ((640, 409, 8.4, 0.9, 1.4), (520, 408.6, 8.4, 0.9, 1.4), (398, 408, 8.4, 0.9, 1.4), (387, 403.5, 8.6, 0.8, 1.2))
NOSE = ((381.5, 391, 9.3, 0.5, 0.6), (380, 377, 9.9, 0.4, 0.4), (379, 350, 10.0, 0.4, 0.4), (378, 331, 10.05, 0.4, 0.4),
        (376.8, 313, 10.5, 0.4, 0.4), (375.8, 299, 11.35, 0.4, 0.4), (375, 290, 12.75, 0.4, 0.4), (374, 265, HALF, 0.4, 0.4),
        (372.5, 228, HALF, 0.5, 0.5), (373.5, 217, HALF, 0.8, 0.6))
HOLE = ((797, 560), (800, 530), (808, 505), (820, 483), (836, 464), (856, 450), (881, 440), (910, 436), (940, 439), (970, 445),
        (1005, 452), (1045, 457.5), (1085, 463), (1120, 469), (1150, 478), (1177, 491), (1200, 508), (1217, 530), (1228, 555),
        (1233, 580), (1234, 605), (1230, 630), (1221, 654), (1208, 676), (1190, 697), (1163, 715), (1130, 729), (1090, 738),
        (1050, 741.5), (1010, 740.5), (970, 735.5), (930, 726), (890, 712), (860, 696), (838, 676), (819, 650), (805, 620),
        (798.5, 590))

# lines the sides bend along: (col, row, half width in mm)
HOLLOW = ([(c, r, HALF) for c, r in OVER_HOLLOW[1:]],
          ((470, 297.5, 11.35), (548, 298.5, 11.35), (575, 303, 11.35), (598, 312, 11.35), (616, 324, 11.35), (629, 337, 11.4)),
          ((470, 310.5, 10.5), (545, 312, 10.5), (568, 317, 10.5), (587, 326, 10.5), (602, 338, 10.5), (612, 351, 10.55)),
          ((470, 328, 10.05), (540, 330, 10.05), (560, 335, 10.05), (576, 344, 10.05), (587, 356, 10.05), (590, 369, 10.05)),
          ((470, 382, 10.0), (565, 383, 10.0), (597, 380.5, 10.05), (619, 372, 10.5), (636, 358, 11.4)))
FILLET = (((700, 397, 9.8), (730, 397, 10.6), (800, 398, 10.7), (880, 398, 10.7), (940, 402, 10.4), (972, 410, 9.9), (992, 424, 9.0)),
          ((718, 409, 8.0), (742, 410, 7.2), (800, 410, 7.2), (880, 410, 7.2), (932, 413.5, 7.1), (958, 420, 7.1), (975, 431, 7.0)),
          ((752, 428, 5.4), (780, 422, WEB), (870, 420.5, WEB), (915, 422, WEB), (942, 426, 5.05)))
TANG = (((1764, 313, HALF), (1744, 320, HALF), (1722, 331, HALF), (1700, 349, HALF), (1683, 371, HALF), (1668, 398, HALF),
         (1656, 425, HALF), (1650, 444, HALF), (1668, 453, HALF), (1682, 469, HALF), (1691, 500, HALF), (1694, 550, HALF),
         (1699, 596, HALF), (1719, 648, HALF), (1748, 700, HALF)),
        ((1782, 364, 10.75), (1768, 378, 10.5), (1748, 396, 10.3), (1721, 420, 10.2), (1713, 450, 10.2), (1711, 500, 10.3),
         (1711, 545, 10.7), (1715, 585, 11.3), (1732, 634, 11.9), (1758, 684, 12.6)))

FLOOR = 260.0
CHANNEL_HALF = frame.SLIDE_HALF + frame.GAP
TUNNEL_ROOM = (905, 379, mm(7.85))
LUG_ROOM = (1008, 1262, 366, mm(4.4))
WELL_HALF = mm(11.2)
HAMMER_SLOT = ((1668, 230), (1880, 230), (1880, 345), (1826, 343), (1800, 338), (1690, 338), (1668, 316))
HAMMER_SLOT_HALF = mm(4.5)
TRIGGER_SLOT = ((982, 335), (1100, 335), (1100, 480), (982, 480))
TRIGGER_SLOT_HALF = mm(4.2)
TRIGGER_POCKET, PEG_POCKET, CATCH_POCKET = mm(2.5), mm(2.3), mm(3.75)
GROOVES = tuple(553.5 + 14.2 * i for i in range(9))


def _outer():
    pts = []
    for run in (RAIL, REAR, TIP, BACK, FOOT):
        pts += run
    strap = [(c, r, a, b, HALF, STRAP_DROP) for c, r, a, b in STRAP]
    rest = []
    for run in (GUARD_REAR, PAD, FRONT_LEG, CHIN, NOSE):
        rest += run
    whole = pts + [(c, r, HALF, 1.0, STRAP_DROP) for c, r, *_ in strap] + rest
    points = relief.inset(whole)
    points[len(pts):len(pts) + len(strap)] = strap
    return relief.Edge(points, 3)


def _hole():
    pts = []
    for c, r in HOLE:
        x = WEB if c < 950 or r > 700 else max(WEB, _thinned(c, r))
        pts.append((c, r, x, 0.8, 0.8))
    return relief.Edge(relief.inset(pts, -1.0), 1)


def _body(bm):
    lines = [*HOLLOW, _on_slope(OVER_GUARD), *FILLET, *TANG]
    relief.both(bm, [_outer(), _hole()], lines)


def _channel(bm):
    """Room for the slide between the rails, open at both ends."""
    mesh.box(bm, (-CHANNEL_HALF, Y(300), Z(FLOOR)), (CHANNEL_HALF, Y(1850), Z(120)))


def _tunnel_room(bm):
    col, foot, half = TUNNEL_ROOM
    side = Z(SIDE_ROW)
    arc = [(half * math.cos(a), side - (side - Z(foot)) * math.sin(a)) for a in (math.pi * k / 12 for k in range(13))]
    mesh.extrude_y(bm, [(half, Z(200))] + arc + [(-half, Z(200))], Y(300), Y(col))


SIDE_ROW = 312.0


def _lug_room(bm):
    c0, c1, row, half = LUG_ROOM
    mesh.box(bm, (-half, Y(c0), Z(row)), (half, Y(c1), Z(200)))


def _well(bm):
    magazine.well(bm, COLUMN, Z(1400), Z(200), WELL_HALF, mm(0.35), mm(5.6), mm(2.4))


def _slots(bm):
    mesh.prism(bm, [P(*p) for p in TRIGGER_SLOT], -TRIGGER_SLOT_HALF, TRIGGER_SLOT_HALF)


def _hammer_slot(bm):
    mesh.prism(bm, [P(*p) for p in HAMMER_SLOT], -HAMMER_SLOT_HALF, HAMMER_SLOT_HALF)


def _pockets(bm):
    y, z = frame.TRIGGER_PIN
    r = TRIGGER_POCKET
    foot = Z(425)
    shape = controls.ring((y, z), r, 0, 180, 8) + [(y - r, foot), (y + r, foot)]
    for side in (1, -1):
        lo, hi = sorted((side * mm(10.1), side * mm(20)))
        mesh.prism(bm, shape, lo, hi)
        controls_y, controls_z = frame.HAMMER_PEG
        mesh.cylinder(bm, (side * mm(9.0), controls_y, controls_z), (side * mm(20), controls_y, controls_z), PEG_POCKET, 14)
        y1, z1 = frame.MAG_BUTTON
        mesh.cylinder(bm, (side * mm(8.6), y1, z1), (side * mm(20), y1, z1), CATCH_POCKET, 18)


def _grooves(bm):
    """The grooves across the squared front of the trigger guard."""
    for row in GROOVES:
        y, z = P(765.5, row)
        mesh.prism(bm, [(y - mm(0.3), z + mm(0.62)), (y - mm(0.3), z - mm(0.62)), (y + mm(0.45), z)], -mm(8), mm(8))


def _turns(edge):
    """Along the edge of the flat sides, in the dust cover's hollow or over the trigger guard,
    where the sides turn sharply."""
    if all(abs(v.co.x) > mm(HALF - 0.05) for v in edge.verts):
        return True
    at = (edge.verts[0].co + edge.verts[1].co) / 2
    col, row = frame.raw(at.y, at.z)
    return 280 < row < 388 if col < 640 else col < 1000 and 330 < row < 420


def _crease(me, angle, turns):
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.dissolve_degenerate(bm, dist=mm(0.05), edges=bm.edges)
    for e in bm.edges:
        most = turns if _turns(e) else angle
        e.smooth = e.is_manifold and e.calc_face_angle(math.pi) < math.radians(most)
    bm.to_mesh(me)
    bm.free()


def build():
    body = made("Frame", _body, shading.FRAME, 0.3, angle=TURNED, segments=1)
    for cut in (_channel, _tunnel_room, _lug_room, _well, _slots, _hammer_slot, _pockets, _grooves):
        fine_cut(body, cut)
    _crease(body.data, 34, 24)
