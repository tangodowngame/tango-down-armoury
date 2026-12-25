"""The trigger, its guard and housing, the safety in the guard's front, the magazine latch and the
selector's lock."""
from weapon_kit import mesh
from weapon_kit.shapes import crease, side_slab

from . import shading
from .frame import P, RIGHT, Y, Z, made, mm, pts

GUARD = [(1427.5, 410, 0), (1427.5, 466, 9), (1436, 498, 10), (1462, 527, 11), (1498, 544.5, 12), (1545, 545.5, 12), (1580, 531, 12), (1601, 500, 10),
         (1605.5, 460, 9), (1605.5, 432, 3), (1613, 421, 2), (1682, 421, 0)]
GUARD_HALF = mm(6.6)
PLATE = [(1395, 405, 0), (1395, 420.2, 0.6), (1700, 424.1, 0.6), (1758, 430.6, 3), (1800, 435, 3), (1822, 433.5, 1), (1822, 405, 0)]
TRIGGER = [(1504, 400, 0), (1503, 428, 4), (1490, 449, 9), (1484, 478, 12), (1488.5, 504, 5), (1497.5, 516, 0.8), (1505, 513.5, 0.8), (1498, 496, 5),
           (1496, 474, 9), (1503, 452, 9), (1522, 431, 8), (1548, 423, 4), (1566, 421, 0), (1566, 400, 0)]
TRIGGER_PIVOT, SAFETY_PIVOT = P(1545, 396), P(1640, 380)
SAFETY = [(1614, 400, 0), (1614, 495, 0.8), (1652, 495, 1.8), (1660, 486, 1.8), (1662, 400, 0)]
HOLE = (1635, 461)
LATCH = [(1794, 424, 0), (1799, 444, 1.5), (1794, 487, 0.5), (1796, 491, 0.5), (1811, 491, 0.8), (1818, 440, 1), (1818, 424, 0)]
LATCH_PIVOT = P(1808, 420)
LOCK_AT = P(1498, 243)


def _housing(bm):
    line = mesh.fillet(pts(GUARD), 0.0, segs=8, closed=False)
    mesh.slab(bm, [(*p, 0.0) for p in mesh.strip(line, mm(2.1))], -GUARD_HALF, GUARD_HALF, mm(0.6), steps=1)
    mesh.slab(bm, pts(PLATE), -mm(11.0), mm(11.0), mm(0.7), steps=1)


def _housing_cuts(bm):
    # slots for the trigger, for the safety through the guard's front, and for the latch
    mesh.box(bm, (-mm(4.4), Y(1572), Z(440)), (mm(4.4), Y(1492), Z(400)))
    mesh.box(bm, (-mm(3.0), Y(1668), Z(500)), (mm(3.0), Y(1596), Z(400)))
    mesh.box(bm, (-mm(7.4), Y(1830), Z(440)), (mm(7.4), Y(1788), Z(400)))


def _trigger(bm):
    mesh.slab(bm, pts(TRIGGER), -mm(3.7), mm(3.7), mm(0.9), steps=2, segs=5)


def _safety(bm):
    mesh.slab(bm, pts(SAFETY), -mm(2.3), mm(2.3), mm(0.5), steps=1)


def _safety_hole(bm):
    y, z = P(*HOLE)
    mesh.cylinder(bm, (-mm(5), y, z), (mm(5), y, z), mm(4.0), 28)


def _latch(bm):
    mesh.slab(bm, pts(LATCH), -mm(6.6), mm(6.6), mm(0.7), steps=1)


def _selector_lock(bm):
    """The plug fitted in place of the selector, so that the rifle fires single shots only."""
    y, z = LOCK_AT
    mesh.lathe(bm, [(mm(8), mm(4.2)), (mm(24.0), mm(4.2)), (mm(24.5), mm(3.7)), (mm(24.5), mm(2.1)), (mm(23.6), mm(1.8))], (0, y, z), (-1, 0, 0), 20)
    y, z = P(1504, 200)
    mesh.lathe(bm, [(RIGHT, mm(3.3)), (RIGHT + mm(2.2), mm(3.3)), (RIGHT + mm(2.7), mm(2.8))], (0, y, z), (-1, 0, 0), 16)
    side_slab(bm, -1, pts([(1484, 196, 1), (1524, 196, 1), (1520, 246, 1.5), (1484, 246, 1.5)]), RIGHT - mm(1.2), RIGHT + mm(1.4), mm(0.5))


def build():
    steel = shading.STEEL
    made("TriggerHousing", _housing, steel, 0.2, angle=179, sharp=48, segments=1, cut=_housing_cuts)
    crease(made("Trigger", _trigger, steel, 0.2, (0.0, *TRIGGER_PIVOT), 179, segments=1), 50)
    made("Safety", _safety, steel, 0.2, (0.0, *SAFETY_PIVOT), 179, sharp=40, segments=1, cut=_safety_hole)
    crease(made("MagLatch", _latch, steel, 0.2, (0.0, *LATCH_PIVOT), 179, segments=1), 45)
    crease(made("SelectorLock", _selector_lock, steel, 0.2, angle=179, segments=1), 38)
