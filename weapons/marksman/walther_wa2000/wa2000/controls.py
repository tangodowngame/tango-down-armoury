"""The trigger's housing and guard, the trigger, the sliding safety and the magazine catch."""
from weapon_kit import mesh, shapes

from . import shading
from .frame import P, Y, Z, made, mm, pts

HOUSING, GUARD_HALF = 17.0, 8.6
GUARD = [(503.6, 248, 0), (503.6, 297.4, 0.8), (511.0, 299.6, 1.0), (529.5, 314.4, 2.2), (598.0, 314.4, 1.6), (616.4, 283.0, 1.0), (627.0, 262.0, 0), (627.0, 248, 0)]
OPENING = [(520.4, 262.4, 13.4), (598.0, 262.4, 10.8), (598.0, 306.4, 10.0), (520.4, 306.4, 13.4)]
SAFETY, SAFETY_X = (571.0, 601.0, 241.4, 257.2), (13.8, 18.6)
SAFETY_SLOT = (570.0, 611.4, 238.0, 258.2)
TRIGGER = [(531, 252, 0), (541, 252, 0), (538.4, 268, 12), (537.0, 282, 12), (541.0, 292, 9), (549.6, 300.0, 1.2), (546.0, 303.0, 1.2), (533.0, 294, 9), (525.6, 284, 6), (525.4, 272, 8)]
TRIGGER_PIN = (533.0, 256.0)
CATCH = [(235.0, 288, 0), (229.4, 288, 0), (225.6, 300, 2), (218.4, 316.6, 0.6), (231.4, 322.0, 0.6), (234.6, 306.0, 3)]
CATCH_PIN = (232.6, 291.0)


def _housing(bm):
    mesh.slab(bm, pts([(503.6, 236, 0), (640, 236, 0), (640, 254.4, 0.6), (503.6, 254.4, 0.6)]), -mm(HOUSING), mm(HOUSING), mm(0.6), steps=1, segs=1)
    mesh.slab(bm, pts(GUARD), -mm(GUARD_HALF), mm(GUARD_HALF), mm(1.6), steps=2, segs=3)


def _opening(bm):
    # its edges are eased, narrower in the middle than at the sides
    line = pts(OPENING)
    for side in (1, -1):
        mesh.flared_cut(bm, line, -side * mm(0.01), side * mm(GUARD_HALF), mm(2.0), steps=2, segs=7)


def _safety_slot(bm):
    c0, c1, r0, r1 = SAFETY_SLOT
    for side in (1, -1):
        x0, x1 = sorted((side * mm(12.6), side * mm(30)))
        mesh.box(bm, (x0, Y(c1), Z(r1)), (x1, Y(c0), Z(r0)))


def _safety(bm):
    c0, c1, r0, r1 = SAFETY
    for side in (1, -1):
        shapes.side_slab(bm, side, pts([(c0, r0, 0.6), (c1, r0, 0.6), (c1, r1, 0.6), (c0, r1, 0.6)]), mm(SAFETY_X[0]), mm(SAFETY_X[1]), mm(0.5), segs=1)


def _trigger(bm):
    mesh.slab(bm, pts(TRIGGER), -mm(3.6), mm(3.6), mm(0.9), steps=2, segs=9)


def _catch(bm):
    mesh.slab(bm, pts(CATCH), -mm(6.4), mm(6.4), mm(0.9), steps=2, segs=2)


def build():
    made("TriggerHousing", _housing, shading.PLATES, 0.3, segments=1, first=(_opening,), cut=_safety_slot)
    made("Trigger", _trigger, shading.STEEL, 0.2, (0.0, *P(*TRIGGER_PIN)), segments=1)
    made("Safety", _safety, shading.SAFETY, 0.2, (0.0, *P(586.0, 249.0)), segments=1)
    made("MagCatch", _catch, shading.STEEL, 0.2, (0.0, *P(*CATCH_PIN)), segments=1)
