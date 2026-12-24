"""The trigger housing with its guard, trigger, cocking hammer and push-through safety."""
from weapon_kit import mesh

from . import frame, shading
from .frame import Y, made, mm
from .shapes import crop, outline, screw, turned

HALF, LUG_HALF, GUARD_HALF, SLOT_HALF = mm(13.0), mm(10.0), mm(6.5), mm(4.2)
HOUSING = [(624, 535, 2), (916, 535, 2), (915, 625, 1), (912, 700, 6), (918, 738, 8), (934, 760, 5),
           (966, 773, 1.2), (946, 784, 2), (926, 800, 8), (905, 837, 1), (745, 837, 1),
           (728, 806, 6), (714, 796, 2), (714, 652, 3), (674, 640, 5), (652, 618, 5), (624, 611, 1)]
FRONT_LUG = [(566, 535, 0), (630, 535, 0), (630, 613, 1), (568, 613, 2)]
REAR_LUG = [(908, 535, 0), (996, 535, 0), (995, 604, 3), (974, 614, 2), (908, 614, 1)]
GUARD = [(668, 619, 0), (594, 619, 5), (577, 640, 10), (578, 738, 16), (605, 760, 14), (735, 799, 0)]
TRIGGER = [(688, 628, 1), (738, 628, 1), (738, 676, 2), (716, 690, 6), (714, 722, 12), (696, 746, 3),
           (668, 750, 0.5), (667, 744, 0.5), (686, 724, 8), (694, 690, 14), (690, 655, 4)]
TRIGGER_AXIS = (728, 646)
HAMMER = [(884, 634, 2), (962, 617, 1), (963, 655, 3), (989, 681, 0.6), (956, 679, 2),
          (948, 698, 3), (913, 724, 3), (884, 716, 4)]
HAMMER_AXIS = (897, 704)
TRIGGER_SLOT = [(660, 600), (746, 600), (746, 760), (660, 760)]
HAMMER_SLOT = [(872, 604), (1000, 604), (1000, 748), (872, 748)]
SAFETY = (760, 740)
SCREWS = ((700, 600), (883, 578), (728, 778), (876, 768))
LUG_SCREWS = ((592, 592), (947, 589))


def _housing(bm):
    mesh.slab(bm, outline(HOUSING), -HALF, HALF, mm(1.6), steps=2)
    for lug in (FRONT_LUG, REAR_LUG):
        mesh.slab(bm, outline(lug), -LUG_HALF, LUG_HALF, mm(0.8), steps=1)
    line = mesh.fillet(outline(GUARD), 0.0, segs=5, closed=False)
    mesh.slab(bm, mesh.strip(line, mm(4.7)), -GUARD_HALF, GUARD_HALF, mm(1.4), steps=2)


def _housing_cuts(bm):
    turned(bm, [(Y(600), frame.TUBE_R - mm(0.5)), (Y(765), frame.TUBE_R - mm(0.5))])
    for slot in (TRIGGER_SLOT, HAMMER_SLOT):
        mesh.prism(bm, [crop(*p) for p in slot], -SLOT_HALF, SLOT_HALF)


def _screws(bm):
    for side in (1, -1):
        for at in SCREWS:
            screw(bm, side, HALF, *crop(*at), mm(3.1))
        for at in LUG_SCREWS:
            screw(bm, side, LUG_HALF, *crop(*at), mm(3.1))


def _pivot(at):
    return (0.0, *crop(*at))


def _trigger(bm):
    mesh.slab(bm, outline(TRIGGER), -mm(3.4), mm(3.4), mm(1.0), steps=2)


def _hammer(bm):
    mesh.slab(bm, outline(HAMMER), -mm(3.6), mm(3.6), mm(0.8), steps=1)


def _safety(bm):
    y, z = crop(*SAFETY)
    mesh.lathe(bm, [(0, mm(2.9)), (mm(0.5), mm(3.4)), (mm(30.6), mm(3.4)), (mm(31.1), mm(2.9))],
               (-mm(14.6), y, z), (1, 0, 0), 14)


def build():
    made("TriggerHousing", _housing, shading.BLACK, 0.3, sharp=32, segments=1, cut=_housing_cuts)
    made("HousingScrews", _screws, shading.STEEL, 0.2, angle=179.0, segments=1)
    made("Trigger", _trigger, shading.STEEL, 0.2, _pivot(TRIGGER_AXIS), segments=1)
    made("Hammer", _hammer, shading.STEEL, 0.2, _pivot(HAMMER_AXIS), segments=1)
    made("Safety", _safety, shading.STEEL, 0.2, _pivot(SAFETY), angle=179.0, segments=1)
