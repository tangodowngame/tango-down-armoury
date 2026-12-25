"""The trigger housing with its guard, the pistol grip, the trigger and the push-button safety."""
import math

from weapon_kit import grip, mesh

from . import shading
from .frame import HOUSING, K, made, mm, pts
from .shapes import across, stud

FRONT = [(1268, 824), (1266, 860), (1250, 925), (1224, 985), (1195, 1055), (1170, 1130), (1157, 1172),
         (1158, 1200), (1166, 1226), (1150, 1254)]
BACK = [(1004, 826), (1034, 852), (1053, 880), (1055, 905), (1040, 935), (1000, 1005), (950, 1088), (902, 1163),
        (888, 1186), (903, 1206)]
NECK = (824, 846, 866, 886, 908, 936, 964)
FOOT = [((1157, 1172), (896, 1172), 16.6), ((1158, 1200), (888, 1187), 17.0), ((1166, 1226), (893, 1200), 17.0),
        ((1150, 1254), (912, 1208), 15.8)]
RIBS, PITCH, GROOVE = (978.0, 1158.0), 21.0, mm(0.9)
TRIGGER = [(1297, 800, 0), (1428, 800, 0), (1430, 824, 1), (1362, 858, 5), (1343, 884, 8), (1340, 910, 8),
           (1376, 939, 0.8), (1372, 946, 0.6), (1342, 935, 6), (1312, 902, 8), (1299, 862, 8)]
GUARD = [(1497, 815, 0), (1505, 905, 12), (1482, 955, 13), (1290, 969, 7), (1255, 958, 6), (1254, 860, 0)]
PIVOT = K.P(1360, 787)
SAFETY = K.P(1158, 781)


def _housing(bm):
    mesh.slab(bm, pts([(870, 736, 0), (1508, 736, 0), (1508, 823, 1), (978, 823, 2), (962, 806, 3), (870, 803, 1)]),
              -HOUSING, HOUSING, mm(1.0), steps=1)
    line = mesh.fillet(pts(GUARD), 0.0, 5, closed=False)
    mesh.slab(bm, mesh.strip(line, mm(2.2)), -mm(7.0), mm(7.0), mm(0.6), steps=1)
    for side in (1, -1):
        for col, row, r in ((1262, 746, 13), (1258, 797, 13)):
            stud(bm, side, HOUSING, col, row, r, mm(1.1), 12)
        stud(bm, side, HOUSING, 1357, 793, 8, mm(1.1), 10, hole=4)


def _housing_cuts(bm):
    y0, y1 = K.Y(1436), K.Y(1290)
    mesh.box(bm, (-mm(5.4), y0, K.Z(840)), (mm(5.4), y1, K.Z(770)))
    across(bm, 1460, 787, 27, -mm(40), mm(40), 20)


def _edge(line, row):
    for a, b in zip(line, line[1:]):
        if a[1] <= row <= b[1]:
            return a[0] + (b[0] - a[0]) * (row - a[1]) / max(1e-6, b[1] - a[1])
    return line[-1][0]


def _grip(bm):
    """Moulded ribs run level round the sides and back between the two rows of RIBS."""
    stations = [(K.P(_edge(FRONT, r), r), K.P(_edge(BACK, r), r), mm(15.3)) for r in NECK]
    row = RIBS[0]
    while row < RIBS[1]:
        for d, inset in ((0.0, 0.0), (4.5, GROOVE), (10.0, 0.0)):
            r = row + d
            f, b = _edge(FRONT, r), _edge(BACK, r)
            half = mm(15.4 + 1.0 * (r - RIBS[0]) / (RIBS[1] - RIBS[0])) - inset
            y0, z = K.P(f, r)
            y1, _ = K.P(b, r)
            stations.append(((y0, z), (y1 - inset, z), half))
        row += PITCH
    stations += [(K.P(*f), K.P(*b), mm(h)) for f, b, h in FOOT]
    grip.grip(bm, stations, square=2.7, egg=0.14, count=16)
    # the raised shield at the top of each side
    for side in (1, -1):
        shield = pts([(1018, 832, 0), (1040, 846, 5), (1222, 846, 5), (1244, 832, 0)])
        mesh.slab(bm, shield, *sorted((side * mm(12), side * mm(16.9))), mm(0.9), steps=1)


def _trigger(bm):
    mesh.slab(bm, pts(TRIGGER), -mm(4.4), mm(4.4), mm(1.5), steps=1, segs=4)


def _safety(bm):
    """A button right through the housing, ringed on its end."""
    for side in (1, -1):
        r = [K.px(p) for p in (25, 19, 16, 9)]
        x = [mm(p) for p in (2.4, 2.4, 1.2, 1.2)]
        line = [(-mm(2), 0), (-mm(2), r[0])] + [(a, b) for a, b in zip(x, r)] 
        mesh.lathe(bm, line, (side * HOUSING, *SAFETY), (side, 0, 0), 16)


def build():
    made("TriggerHousing", _housing, shading.HOUSING, 0.3, segments=1, cut=_housing_cuts, sharp=50.0)
    made("Grip", _grip, shading.POLYMER, 0.3, angle=179.0)
    made("Trigger", _trigger, shading.STEEL, 0.25, (0.0, *PIVOT), segments=1)
    made("Safety", _safety, shading.STEEL, 0.2, (0.0, *SAFETY), angle=179.0)
