"""The trigger and its guard, the safety and the magazine catch."""
from weapon_kit import mesh
from weapon_kit.shapes import crease, side_slab, stud

from . import frame, shading
from .frame import MIDDLE, P, REAR, Y, Z, made, mm, pts

GUARD = MIDDLE([(384, 425, 0), (384, 446, 3), (360, 492, 8), (363, 548, 12), (382, 590, 14), (430, 601, 10),
                (550, 601, 12), (607, 576, 14), (626, 535, 10), (630, 450, 3), (643, 437, 2), (830, 437, 0)])
BRACKET = [(652.7, 224, 0), (652.7, 268, 1), (679.2, 268, 2.5), (681.2, 258, 1.5), (681.2, 224, 0)]
BRACKET_HALF = mm(8.0)
CATCH_PIVOT = P(670.2, 255.2)
CATCH = MIDDLE([(850, 470, 4), (890, 470, 4), (890, 520, 3), (880, 540, 2), (850, 588, 1), (838, 601, 0.8),
                (831, 594, 0.8), (853, 555, 2), (858, 530, 2)])
TRIGGER = MIDDLE([(466, 415, 0), (466, 436, 3), (453, 468, 8), (446, 497, 8), (446, 527, 8), (455, 553, 4),
                  (465, 571, 0.9), (477, 569, 0.9), (467, 548, 4), (460, 520, 8), (462, 492, 8), (478, 465, 6),
                  (498, 436, 3), (498, 415, 0)])
TRIGGER_PIVOT = P(543, 224)

SAFETY_PIVOT = P(552.8, 203.2)
PLATE = REAR([(800, 440, 10), (850, 402, 9), (1135, 404, 5), (1235, 336, 6), (1330, 346, 8), (1590, 392, 3),
              (1640, 396, 1), (1655, 420, 2), (1706, 424, 1), (1706, 470, 2), (1680, 536, 2), (1600, 520, 3),
              (1470, 494, 4), (1335, 455, 8), (1265, 458, 8), (1185, 535, 8), (850, 572, 9), (792, 525, 10)])
RIB = REAR([(930, 455), (1145, 452), (1268, 372), (1330, 372), (1540, 432)])
LIP = REAR([(1462, 486, 0.6), (1500, 484, 1), (1668, 520, 1), (1668, 540, 1), (1600, 530, 2)])
SAFETY_X = frame.RECEIVER + mm(1.15)


def _guard(bm):
    line = mesh.fillet(pts(GUARD), 0.0, segs=7, closed=False)
    mesh.prism(bm, mesh.strip(line, mm(1.9)), -mm(5.6), mm(5.6))
    mesh.slab(bm, pts(BRACKET), -BRACKET_HALF, BRACKET_HALF, mm(0.8), steps=1)
    for side in (1, -1):
        stud(bm, side, BRACKET_HALF, CATCH_PIVOT, mm(2.7), mm(1.2), 12)


def _guard_cuts(bm):
    mesh.box(bm, (-mm(5.4), Y(690), Z(275)), (mm(5.4), Y(656), Z(227.6)))


def _trigger(bm):
    mesh.slab(bm, pts(TRIGGER), -mm(3.1), mm(3.1), mm(0.8), steps=2)


def _catch(bm):
    mesh.slab(bm, pts(CATCH), -mm(4.6), mm(4.6), mm(0.5), steps=1)


def _safety(bm):
    """A pressed plate with a rib along it and a finger ledge at the front."""
    x = SAFETY_X
    side_slab(bm, -1, pts(PLATE), x, x + mm(1.5), mm(0.3))
    line = mesh.fillet([(*P(c, r), mm(5)) for c, r in RIB], 0.0, segs=4, closed=False)
    widths = [mm(6.4)] * (len(line) - 1) + [mm(3.6)]
    side_slab(bm, -1, mesh.strip(line, widths), x + mm(1.15), x + mm(3.1), mm(0.9), 2)
    side_slab(bm, -1, pts(LIP), x + mm(1.15), x + mm(6.4), mm(0.6))


def _safety_axle(bm):
    y, z = SAFETY_PIVOT
    x = frame.RECEIVER
    mesh.lathe(bm, [(0, mm(6.6)), (mm(5.0), mm(6.6)), (mm(5.8), mm(5.8)), (mm(5.8), mm(4.4)), (mm(4.9), mm(4.0)),
                    (mm(4.9), mm(2.6)), (mm(6.0), mm(2.3))], (-x + mm(1), y, z), (-1, 0, 0), 20)
    stud(bm, 1, x, (y, z), mm(3.4), mm(1.3), 12)


def build():
    steel = shading.STEEL
    made("TriggerGuard", _guard, steel, 0.25, angle=50, segments=1, cut=_guard_cuts)
    crease(made("Trigger", _trigger, steel, 0.25, (0.0, *TRIGGER_PIVOT), 179, segments=1), 50)
    crease(made("MagCatch", _catch, steel, 0.25, (0.0, *CATCH_PIVOT), 179, segments=1), 50)
    safety = crease(made("Safety", _safety, steel, 0.2, (0.0, *SAFETY_PIVOT), 179, segments=1), 40)
    crease(made("SafetyAxle", _safety_axle, steel, 0.2, (0.0, *SAFETY_PIVOT), 179, segments=1, parent=safety), 35)
