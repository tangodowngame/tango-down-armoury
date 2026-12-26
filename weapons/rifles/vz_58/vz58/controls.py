"""The fire selector on the right above the grip, trigger, the thin bent guard and the magazine catch."""
from weapon_kit import mesh
from weapon_kit.shapes import across, crease, side_slab

from . import frame, shading
from .frame import P, RECEIVER, made, mm, pts
from .receiver import PANEL_DEPTH

X = RECEIVER - PANEL_DEPTH
# as in the picture, turned forward to automatic; straight down is safe
SELECTOR = [(714.4, 167.5, 0.5), (713.6, 142, 1.2), (719, 138.6, 2.4), (729, 138.6, 2.4), (741, 145.6, 2.0), (767.4, 145.4, 0.6), (767.8, 152.4, 0.6),
            (741, 153, 1.2)]
SELECTOR_TIP = [(757, 145.2, 0.4), (767.6, 145.2, 0.5), (768, 152.8, 0.5), (757, 153.2, 0.4)]

TRIGGER = [(778, 168, 0), (778, 181.4, 0.8), (785, 184, 2.4), (790.6, 193, 6), (792.6, 206, 14), (799, 218.4, 14), (813.4, 230.6, 0.7), (817.4, 226.4, 0.7),
           (805.4, 216, 13), (798.4, 204, 13), (797.4, 190, 8), (800.6, 180, 1.4), (800.6, 168, 0)]
GUARD = [(760.6, 171, 0), (760.6, 243.6, 12.0), (878.2, 243.6, 12.6), (877.6, 172, 0)]
GUARD_PLATE = [(785, 245, 0.3), (846, 245, 0.3), (843, 248.2, 0.5), (788, 248.2, 0.5)]
GUARD_FOOT = [(842.6, 169, 0), (882.4, 169, 0), (882.4, 178.6, 0.8), (862, 178.6, 0.6), (858, 181.4, 0.8), (850.4, 181.4, 0.8), (846, 177, 0.6)]
SPRING = [(872.4, 175, 0), (872.4, 186.6, 2.0), (864.6, 197, 4), (863.8, 207, 4), (871.8, 222.6, 0)]
# its nose holds up the lug on the magazine's back, and swings clear as the lever is pushed forward
CATCH = [(891, 158, 0), (900.4, 158, 0), (900.4, 170, 0.6), (897, 182, 1.4), (888.2, 211.6, 0.7), (883.4, 210, 0.7), (891.6, 184, 1.4), (889.6, 178.6, 0.8), (889.6, 164, 0)]
CATCH_NOSE = [(893.4, 150.4, 0.5), (905.0, 150.4, 0.5), (905.0, 154.6, 0.5), (897, 163, 0), (893.4, 163, 0)]


def _selector(bm):
    side_slab(bm, -1, pts(SELECTOR), X + mm(1.4), X + mm(3.2), mm(0.4), segs=3)
    side_slab(bm, -1, pts(SELECTOR_TIP), X + mm(2.4), X + mm(6.0), mm(0.5), segs=2)
    y, z = frame.SELECTOR
    mesh.lathe(bm, [(-mm(1), mm(3.0)), (mm(1.6), mm(3.0)), (mm(1.6), 0)], (-X, y, z), (-1, 0, 0), 18)
    mesh.lathe(bm, [(-mm(1), mm(2.3)), (mm(1.3), mm(2.3)), (mm(1.7), mm(1.9)), (mm(1.7), 0)], (X, y, z), (1, 0, 0), 14)


def _guard(bm):
    path = mesh.fillet(pts(GUARD), 0.0, segs=9, closed=False)
    mesh.prism(bm, mesh.strip(path, mm(1.5)), -mm(5.6), mm(5.6))
    mesh.slab(bm, pts(GUARD_PLATE), -mm(4.0), mm(4.0), mm(0.4), steps=1)
    mesh.slab(bm, pts(GUARD_FOOT), -mm(6.8), mm(6.8), mm(0.6), steps=1)


def _spring(bm):
    path = mesh.fillet(pts(SPRING), 0.0, segs=6, closed=False)
    mesh.prism(bm, mesh.strip(path, mm(0.9)), -mm(3.2), mm(3.2))


def _catch(bm):
    mesh.slab(bm, pts(CATCH), -mm(4.4), mm(4.4), mm(0.6), steps=1)
    mesh.slab(bm, pts(CATCH_NOSE), -mm(3.2), mm(3.2), mm(0.5), steps=1)


def build():
    steel = shading.STEEL
    crease(made("Selector", _selector, shading.CARRIER, 0.2, (-RECEIVER, *frame.SELECTOR), 179, segments=1), 38)
    crease(made("Trigger", lambda bm: mesh.slab(bm, pts(TRIGGER), -mm(3.6), mm(3.6), mm(1.0), steps=2, segs=5), shading.CARRIER, 0.2, (0.0, *frame.TRIGGER), 179,
                segments=1), 45)
    crease(made("TriggerGuard", _guard, steel, 0.2, angle=179, segments=1), 40)
    crease(made("CatchSpring", _spring, shading.CARRIER, 0.2, angle=179, segments=1), 50)
    crease(made("MagCatch", _catch, steel, 0.2, (0.0, *frame.CATCH), 179, segments=1), 45)
