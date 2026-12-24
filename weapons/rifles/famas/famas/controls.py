"""The moving parts, each with its origin on its pivot or where it slides from."""
from weapon_kit import mesh

from . import frame, shading
from .frame import P, Y, Z, made, mm, pts

LEVER = pts((1136, 198.4, 0.5), (1137, 184, 0.5), (1142, 152, 4), (1150, 130, 6), (1163, 117.5, 6),
            (1180, 110.5, 1.0), (1189, 111, 0.8), (1188.5, 116, 0.8), (1178, 120, 3),
            (1167, 131, 5), (1161, 147, 6), (1163, 162, 6), (1170, 174, 4), (1181, 182, 1),
            (1181, 198.4, 0.5))
SLIDE = pts((1172, 182, 0.5), (1249, 186.5, 1.5), (1254, 194, 1), (1249, 201.8, 0.5), (1172, 201.8, 0.5))
TRIGGER = pts((1005, 352), (1027, 352), (1026, 365, 1), (1015, 383, 6), (1009.5, 401, 6),
              (1012, 416, 5), (1020, 431.5, 0.5), (1017, 434.5, 0.5), (1009, 425, 5),
              (1003.5, 408, 6), (1002.5, 386, 6), (1006, 367, 3))
SELECTOR = pts((1062, 352), (1094, 352), (1093, 369, 0.8), (1078, 376, 3), (1064, 389, 4),
               (1056, 404, 1.5), (1050, 407, 1), (1031, 406.5, 1), (1029, 400, 1), (1035.5, 375.5, 1),
               (1059, 367, 2))
BURST = pts((262, 432), (331, 410), (333, 428, 2), (327, 441, 2.5), (301, 451, 3), (288, 463, 3),
            (274, 467, 1.5), (268, 461, 2))
CATCH = pts((620.0, 462), (636, 458), (640, 436), (650, 420, 0.6), (659.5, 424, 0.6),
            (654.5, 444, 2), (652, 456, 3), (657.5, 468, 1.5), (658, 476, 1), (652, 486, 1.2),
            (633, 488, 0.8))
BOLT = pts((391.8, 268, 3), (396, 288, 1), (643, 288, 1), (643, 226, 2), (419, 226, 3))
BOLT_AT = Y(643)


def _lever(bm):
    mesh.slab(bm, LEVER, -mm(5.5), mm(5.5), mm(1.0), steps=2, segs=4)
    mesh.slab(bm, SLIDE, -mm(6.8), mm(6.8), mm(0.7), steps=1)
    mesh.slab(bm, pts((1142, 196), (1246, 196), (1246, 213, 0.5), (1142, 213, 0.5)), -mm(2.6), mm(2.6),
              mm(0.4), steps=1)
    for side in (1, -1):
        mesh.lathe(bm, [(-mm(1), 0), (-mm(1), mm(3.3)), (mm(1.5), mm(3.3)), (mm(1.5), 0)],
                   (side * mm(6.8), *P(1198, 193.5)), (side, 0, 0), 8)


def _trigger(bm):
    mesh.slab(bm, TRIGGER, -mm(2.8), mm(2.8), mm(1.0), steps=1, segs=4)


def _selector(bm):
    mesh.slab(bm, SELECTOR, -mm(3.8), mm(3.8), mm(0.8), steps=1)
    for side in (1, -1):  # the chequered pads a finger pushes from either side
        x0, x1 = sorted((side * mm(3.0), side * mm(5.4)))
        mesh.slab(bm, pts((1038, 380, 0.8), (1056, 380, 0.8), (1051, 404, 0.8), (1033, 404, 0.8)),
                  x0, x1, mm(0.5), steps=1)


def _burst(bm):
    mesh.slab(bm, BURST, -mm(6.0), mm(6.0), mm(1.2), steps=2)


def _catch(bm):
    mesh.slab(bm, CATCH, -mm(8.0), mm(8.0), mm(0.8), steps=1)


def _bolt(bm):
    half = mm(11.6)
    mesh.slab(bm, BOLT, -half, half, mm(2.4), steps=2)


def _bolt_cuts(bm):
    mesh.flared_cut(bm, pts((425, 256, 3), (437, 247, 2), (464, 292, 1), (432, 292, 1)),
                    -mm(6.0), -mm(11.6), mm(0.6), past=mm(3), steps=1)
    mesh.cylinder(bm, (-mm(14), *P(468, 268)), (-mm(8), *P(468, 268)), mm(2.0), 10)
    mesh.cylinder(bm, (0, Y(650), frame.BORE_Z), (0, Y(638), frame.BORE_Z), mm(5.2), 16)


def build():
    steel = shading.STEEL
    made("CockingLever", _lever, steel, 0.2, (0.0, Y(1254), Z(204)), segments=1)
    made("Trigger", _trigger, steel, 0.2, (0.0, *P(1016, 352)), segments=1)
    made("Selector", _selector, steel, 0.2, (0.0, *P(1080, 352)), segments=1)
    made("BurstSelector", _burst, shading.POLYMER, 0.2, (0.0, *P(297, 424)), segments=1)
    made("MagCatch", _catch, shading.POLYMER, 0.2, (0.0, *P(646, 446)), segments=1)
    made("Bolt", _bolt, shading.CARRIER, 0.3, (0.0, BOLT_AT, frame.BORE_Z), segments=1,
         cut=_bolt_cuts)
