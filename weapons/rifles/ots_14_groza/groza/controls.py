"""The safety lever, the trigger ahead of the grip with its wire guard, and the magazine catch."""
import math

from weapon_kit import mesh
from weapon_kit.ak import controls as ak
from weapon_kit.shapes import across, crease, side_slab

from . import frame, shading
from .frame import CATCH, P, SELECTOR, TRIGGER, U, Y, Z, made, mm, pts

LEVER_X = frame.RECEIVER + mm(1.3)
_BACK = [(355 + 33 * math.cos(math.radians(a)), 430 + 33 * math.sin(math.radians(a)), 0) for a in (262, 238, 214, 190, 166, 142, 118, 94, 78)]
PLATE = _BACK + [(545, 418, 0), (600, 405.6, 1), (680, 387.6, 0.8), (678.6, 356, 1), (456, 355.4, 4), (424, 398, 4)]
RIB = [(356, 407, 0), (430, 405, 4), (462, 365, 3.4), (572, 364.4, 1.4), (566, 372, 1), (478, 384, 3), (440, 404, 0), (590, 377, 3), (597, 386, 2.4), (590, 394, 2.4),
       (366, 452, 0)]
RIB = [(356, 407.6, 0), (432, 405.4, 4), (461, 366, 3), (582, 364.4, 1.4), (598, 378, 2.4), (591, 394.6, 2.4), (366, 453, 0)]
PAD = [(620, 360, 1.4), (674, 360, 1.4), (674, 383.6, 1.2), (620, 396, 1)]
PAD_HOLE = P(637, 381)
TAB = [(541, 415.6, 0.4), (597, 402.4, 0.4), (598, 410.6, 0.4), (542, 424, 0.4)]

BLADE = [(676, 212, 0), (676, 224, 0.6), (694, 227.6, 3), (698.6, 238, 7), (704, 250, 8), (714, 259.6, 8), (726, 264.4, 5), (732.4, 266, 0.9), (732.8, 262, 0.9),
         (720, 257.6, 8), (711.6, 249, 8), (707.2, 236, 7), (708.6, 226, 3), (716, 219, 1), (716, 212, 0)]
GUARD = [(671.4, 246, 0), (671.4, 283, 6.4), (751, 283, 6.4), (751, 214, 0)]
LUG = [(752.6, 197, 1), (789, 196.6, 0.6), (789, 203.6, 1), (781, 211.6, 1), (766, 217, 1), (752.6, 217, 0)]
LUG_PIN = U(763.5, 208)
STOP = [(753, 212, 0), (777, 212, 0), (777, 246, 1.6), (773, 249, 1.6), (757, 249, 1.6), (753, 245, 1.6)]
STOP_HOLE = [(757.6, 222, 0.6), (762.4, 222, 0.6), (762.4, 236, 0.6), (757.6, 236, 0.6)]

HOUSING = [(559, 512, 0), (605, 510, 0), (608.6, 536, 1), (616, 564, 1), (618, 588, 5.4), (598, 610, 3.4), (560, 608, 0.8)]
COLLAR = [(553, 500, 0), (582, 500, 0), (582, 517, 0), (605, 517, 0.6), (605, 525.4, 0.6), (560, 526.4, 0.6), (553, 514, 1)]
HOUSING_HALF = mm(8.0)
CATCH_LEVER = [(585, 566, 1), (616, 548, 0), (616, 514, 0.6), (637, 512, 0.6), (638, 541, 1), (631.4, 551, 1), (631, 587, 3), (618, 607, 3), (609.6, 653, 0.7),
               (602, 652.6, 0.7), (606.6, 615, 3), (612, 597, 4), (585, 595, 1)]


def _lever(bm):
    x = LEVER_X
    side_slab(bm, -1, pts(PLATE), x, x + mm(1.3), mm(0.3))
    side_slab(bm, -1, pts(RIB), x + mm(0.6), x + mm(2.5), mm(0.7), 2)
    side_slab(bm, -1, pts(PAD), x + mm(0.6), x + mm(2.6), mm(0.6))
    side_slab(bm, -1, pts(TAB), x + mm(0.6), x + mm(7.0), mm(0.5))


def _lever_cuts(bm):
    across(bm, PAD_HOLE, mm(1.2), -LEVER_X - mm(1.2), -LEVER_X - mm(6), 10)


def _trigger(bm):
    mesh.slab(bm, pts(BLADE, U), -mm(3.6), mm(3.6), mm(0.6), steps=1, segs=4)


def _guard(bm):
    path = mesh.fillet([(*U(c, r), mm(k)) for c, r, k in GUARD], 0.0, segs=8, closed=False)
    mesh.prism(bm, mesh.strip(path, mm(1.7)), -mm(6.5), mm(6.5))


def _lug(bm):
    """The plate and the block behind the guard's front end."""
    mesh.slab(bm, pts(LUG, U), -mm(11.4), mm(11.4), mm(0.8), steps=1)
    mesh.slab(bm, pts(STOP, U), -mm(8.0), mm(8.0), mm(1.2), steps=2)
    for s in (1, -1):
        across(bm, LUG_PIN, mm(2.3), s * mm(9), s * mm(12.7), 14, mm(0.4))


def _lug_cuts(bm):
    mesh.slab(bm, pts(STOP_HOLE, U), -mm(20), mm(20), 0.0)


def _housing(bm):
    mesh.slab(bm, pts(HOUSING), -HOUSING_HALF, HOUSING_HALF, mm(0.8), steps=1, segs=4)
    mesh.slab(bm, pts(COLLAR), -mm(10.2), mm(10.2), mm(0.8), steps=1)
    for s in (1, -1):
        mesh.lathe(bm, [(-mm(1), mm(3.0)), (mm(1.1), mm(3.0)), (mm(1.4), mm(2.6)), (mm(1.4), mm(1.7)), (mm(0.5), mm(1.6))],
                   (s * HOUSING_HALF, *CATCH), (s, 0, 0), 16)


def _housing_cuts(bm):
    mesh.slab(bm, pts([(573, 555, 0), (650, 540, 0), (650, 640, 0), (573, 640, 0)]), -mm(5.4), mm(5.4), 0.0)
    mesh.slab(bm, pts([(612, 530, 0), (640, 530, 0), (640, 560, 0), (606, 560, 0)]), -mm(5.4), mm(5.4), 0.0)


def _catch(bm):
    mesh.slab(bm, pts(CATCH_LEVER), -mm(4.8), mm(4.8), mm(0.6), steps=1, segs=3)


def build():
    steel = shading.STEEL
    at = (-frame.RECEIVER, *SELECTOR)
    lever = made("Selector", _lever, steel, 0.2, at, 179, sharp=40, segments=1, cut=_lever_cuts)
    crease(made("SelectorAxle", lambda bm: ak.selector_axle(bm, SELECTOR, LEVER_X, frame.RECEIVER), shading.RIVETS, 0.2, at, 179, segments=1, parent=lever), 35)
    crease(made("Trigger", _trigger, steel, 0.25, (0.0, *TRIGGER), 179, segments=1), 45)
    crease(made("TriggerGuard", _guard, steel, 0.25, angle=179, segments=1), 45)
    made("GuardLug", _lug, steel, 0.25, angle=179, sharp=40, segments=1, cut=_lug_cuts)
    made("CatchHousing", _housing, steel, 0.25, angle=179, sharp=40, segments=1, cut=_housing_cuts)
    crease(made("MagCatch", _catch, steel, 0.25, (0.0, *CATCH), 179, segments=1), 45)
