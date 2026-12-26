"""The frame, with its round trigger guard, handle and tang."""
import math

import bmesh

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, controls, fine_cut, magazine

from . import frame, shading
from .frame import COLUMN, RELIEF, P, Y, Z, made, mm, outline, right

F, G = frame.FRAME_HALF, frame.GUARD_HALF

# the outline, from the top of the dust cover back and round: (column, row, half width in mm, how
# far in the edge's rounding reaches in mm, how much it takes off the half width in mm). Where the
# rounding does not reach straight in: (column, row, inner column, inner row, half width, drop)
TOP = tuple((c, frame.FRAME_TOP, F, 0.3, 0.3) for c in (482, 800, 1250, 1700, 1993))
REAR = ((1996, 303, F, 0.6, 0.6), (1997, 330, F, 0.6, 0.8), (1995.4, 358, F, 0.6, 0.9))
BACK = ((1992, 383, 1984, 384, F, 1.6), (1986.5, 402, 1976, 394, F, 4.4), (1979, 418, 1960, 399, F, 7.4), (1971, 430, 1944, 404.5, F, 9.0),
        (1960, 438, 1929, 411, F, 9.0), (1946, 443.5, 1914, 419, F, 9.0), (1930, 451, 1899, 428.5, F, 9.0), (1912, 461, 1884, 439.5, F, 9.0),
        (1897, 471.5, 1870, 452, F, 9.0), (1882, 485, 1856.5, 467.5, F, 9.0), (1868, 499.5, 1844, 484.5, F, 9.0), (1856, 514.5, 1833, 502, F, 9.0),
        (1846, 530, 1823.5, 520, F, 9.0), (1838, 546, 1816, 538.5, F, 9.0), (1831.6, 563, 1810.5, 558, F, 9.0), (1827, 582, 1806, 580, F, 9.0),
        (1825, 602, 1804, 602, F, 9.0), (1825.4, 624, 1804.4, 625, F, 9.0), (1828.6, 655, 1807.6, 657, F, 9.0), (1836.6, 700, 1816, 703, F, 9.0),
        (1866.6, 850, 1846.6, 854, F, 9.0), (1907, 1050, 1888, 1054, F, 9.0), (1928, 1152, 1908.6, 1154, F, 9.0), (1936, 1196, 1916, 1196, F, 9.0),
        (1939, 1226, 1919.6, 1226, F, 8.6), (1938, 1250, 1919.4, 1247, F, 7.4), (1935.4, 1262, 1918, 1257.4, F, 6.2), (1931.4, 1272.5, 1916, 1267, F, 4.8), (1926, 1280.4, 1913, 1275, F, 3.0))
FOOT = ((1800, 1279.6, F, 0.35, 0.7), (1530, 1277.4, F, 0.35, 0.7))
# the front strap, each point with the one on the edge of the flat side it is rounded over to
STRAP = ((1480, 1276, 1522, 1270, 9.0), (1466.4, 1273.6, 1519.6, 1262, 9.6), (1461, 1250, 1515, 1240, 9.6), (1431, 1100, 1486, 1090, 9.6),
         (1391, 890, 1444, 880, 9.6), (1383, 853, 1437, 842, 9.6), (1376.4, 826, 1430.4, 813, 9.6), (1369, 805, 1423, 789, 9.6),
         (1360, 787, 1413, 767, 9.6), (1349, 771, 1399, 748, 9.4))
STRAP_END = ((1335, 756, 1379, 731, 10.9, 8.5), (1320, 743.4, 1349, 724.6, 9.2, 5.5), (1302, 732, 1320, 723.6, 6.8, 2.9), (1283, 723, 1287, 714.6, 5.5, 1.6))
GUARD = tuple((c, r, G, 0.9, 1.1) for c, r in (
    (1262, 717.4), (1238, 714.6), (1180, 713.6), (1100, 712.6), (1034, 711), (1008, 708.6), (985, 704), (965, 697), (947, 688), (930, 677.4),
    (915, 665.4), (901.6, 651.6), (890, 636), (880, 618), (872, 599.6), (865.6, 580), (860, 558), (855.4, 532), (851.8, 506), (847.6, 483), (841.4, 463.4)))
CHIN = ((834, 449, 842, 420, 5.3, 1.3), (826, 438, 837, 399, 7.3, 3.5), (817, 429.6, 829, 379, 10.6, 8.0), (805, 422.6, 814, 364, 11.0, 9.4),
        (790, 417, 794, 356, F, 10.2), (765, 413.8, 766, 351.4, F, 10.4), (640, 412.4, 640, 350, F, 10.4), (506, 411, 506, 350, F, 10.4))
# straight up the face of the dust cover, so that its front closes flat
NOSE = ((495, 407.6, 495, 349.6, F, 10.4), (486.6, 399.6, 486.6, 349, F, 10.4), (482, 386, 482, 348, F, 10.4), (481.4, 345, F, 0.4, 0.4), (481.4, 289, F, 0.4, 0.4))
HOLE = tuple((c, r, G, 0.4, 0.7) for c, r in (
    (1120, 427), (1060, 427), (1012, 428), (990, 432), (970, 440), (951, 451.6), (935, 466), (922, 483), (911.4, 503), (904, 524), (900, 545),
    (899, 564), (900.4, 584), (904.4, 603.6), (911.6, 622), (921.6, 638), (935, 652), (951.4, 664), (970, 674), (991, 681.6), (1016, 686.8),
    (1050, 688.6), (1100, 688.6), (1138, 687), (1165, 682), (1190, 673), (1212, 660), (1232, 642), (1247, 622), (1259, 599.6), (1266, 575),
    (1268, 549), (1265.4, 522), (1258, 498), (1246, 475.6), (1229, 455), (1213, 443), (1195, 434.3), (1174, 428.8), (1150, 427.2)))

# where the sides turn in to the trigger guard, and the foot of that slope
SHOULDER = ((840, 375), (905, 376), (990, 377), (1070, 377.5), (1130, 378), (1163, 381.5), (1197, 390.5), (1228, 406), (1254, 427), (1275, 452), (1290, 480),
            (1299, 506), (1303, 534), (1303, 562), (1299.5, 590), (1293, 611), (1290, 628), (1290.6, 642), (1295, 655), (1303, 665.5), (1316, 675), (1340, 688),
            (1366, 706), (1388, 726))
SLOPE = ((843, 409), (905, 410), (990, 412), (1070, 414), (1128, 415), (1158, 416), (1187, 420), (1213, 429.6), (1236, 445), (1254, 468), (1267.4, 493),
         (1275.4, 519), (1278.4, 545), (1277, 572), (1270.6, 598), (1262, 618), (1257.6, 636), (1257.4, 650), (1261, 665), (1269, 680), (1284, 697), (1303, 709),
         (1324, 714), (1345, 719))
SLOPE_END = (5.4, 7.2, 9.1)  # half widths at its last points, where it runs out into the front strap

TUNNEL_ROOM = 1034.0
CRADLE = (700, 1262, 318.0, mm(8.2))
LUG_ROOM = (840, 1200, 372.0, mm(5.0))
WELL_HALF = mm(6.75)
HAMMER_SLOT = ((1768, 250), (2030, 250), (2030, 357), (1905, 357), (1885, 370), (1768, 370))
HAMMER_SLOT_HALF = mm(4.1)
TRIGGER_SLOT = ((1157, 418), (1250, 418), (1332, 470), (1332, 676), (1240, 684), (1157, 684))
TRIGGER_SLOT_HALF = mm(3.95)
STOP_ROOM = ((1330, 270), (1330, 314), (1396, 314), (1396, 270))

# the spring clip's bed, in the right side picture
BED = ((243.6, 113.6, 0.6), (330, 113.6, 0.6), (342.6, 119.4, 0.8), (342.6, 134.4, 0.8), (333, 142.2, 0.6), (243.6, 142.2, 0.6))
BED_X = F - 1.8


def _lines():
    """The slope from the shoulder down to the guard, bent along a line between them."""
    out = []
    for t, share in ((0.0, 0.0), (0.55, 0.42), (1.0, 1.0)):
        line = []
        for a, b, low in zip(SHOULDER, SLOPE, (*[G] * (len(SLOPE) - len(SLOPE_END)), *SLOPE_END)):
            line.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, F + (low - F) * share))
        out.append(line)
    return out


def _body(bm):
    strap = [(c, r, a, b, F, drop) for c, r, a, b, drop in STRAP]
    pts = [*TOP, *REAR, *BACK, *FOOT, *strap, *STRAP_END, *GUARD, *CHIN, *NOSE]
    RELIEF.both(bm, [RELIEF.edge(pts, 2), RELIEF.edge(HOLE, 1, -1.0)], _lines())


def _tunnel_room(bm):
    """Room for the slide's tunnel, open at the front."""
    half = frame.TUNNEL_HALF + 0.25
    mesh.extrude_y(bm, [(mm(half), Z(270))] + frame.belly(half, 5.5) + [(-mm(half), Z(270))], Y(470), Y(TUNNEL_ROOM))


def _cradle(bm):
    """The barrel drops into this as it unlocks."""
    c0, c1, row, half = CRADLE
    mesh.box(bm, (-half, Y(c0), Z(row)), (half, Y(c1), Z(270)))


def _lug_room(bm):
    c0, c1, row, half = LUG_ROOM
    mesh.box(bm, (-half, Y(c0), Z(row)), (half, Y(c1), Z(270)))


def _well(bm):
    magazine.well(bm, COLUMN, Z(1330), Z(270), WELL_HALF, mm(0.35), mm(4.0), mm(1.9))


def _hammer_slot(bm):
    mesh.prism(bm, [P(*p) for p in HAMMER_SLOT], -HAMMER_SLOT_HALF, HAMMER_SLOT_HALF)


def _trigger_slot(bm):
    mesh.prism(bm, [P(*p) for p in TRIGGER_SLOT], -TRIGGER_SLOT_HALF, TRIGGER_SLOT_HALF)


def _stop_room(bm):
    mesh.prism(bm, [P(*p) for p in STOP_ROOM], mm(9.5), mm(14))


def _bed(bm):
    mesh.prism(bm, mesh.fillet(outline(BED, right), 0.0, 2), -mm(14), -mm(BED_X))


def _catch_holes(bm):
    controls.across(bm, frame.MAG_BUTTON, mm(3.1), mm(9.0), mm(16), 20)
    y, z = frame.MAG_BUTTON
    mesh.lathe(bm, [(0.0, mm(2.75)), (mm(1.6), mm(2.75)), (mm(4), mm(3.6))], (-mm(F - 1.5), y, z), (-1, 0, 0), 18)


def _crease(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.dissolve_degenerate(bm, dist=mm(0.05), edges=bm.edges)
    for e in bm.edges:
        e.smooth = e.is_manifold and e.calc_face_angle(math.pi) < math.radians(26)
    bm.to_mesh(me)
    bm.free()


def build():
    body = made("Frame", _body, shading.FRAME, 0.3, angle=TURNED, segments=1)
    for cut in (_tunnel_room, _cradle, _lug_room, _well, _hammer_slot, _trigger_slot, _stop_room, _bed, _catch_holes):
        fine_cut(body, cut)
    _crease(body.data)
