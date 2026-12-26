"""Selector, trigger and guard, magazine catch."""
from weapon_kit import mesh
from weapon_kit.ak import controls as ak
from weapon_kit.shapes import across, crease

from . import frame, shading
from .frame import CATCH, SELECTOR, TRIGGER, Z, made, mm, pts

GUARD = [(602.5, 184, 0), (603, 248.8, 11.4), (703.6, 242.2, 6.6), (704.4, 182, 0)]
BLADE = [(616, 160, 0), (617, 182, 0.8), (624, 185.4, 2.4), (625.6, 197, 5), (629.6, 210.6, 9), (639, 222, 9), (650.6, 228, 1),
         (653.6, 226.4, 0.8), (652, 224.6, 0.6), (643, 219.6, 8), (636, 210.4, 8), (632.6, 199, 5), (632.4, 188, 2.4), (639, 181.6, 1), (640, 160, 0)]
HOUSING = [(704, 172, 0), (739.4, 172, 0), (739, 205, 1.5), (731.4, 228.6, 2.5), (704, 227.4, 0.6)]
HOUSING_HALF = mm(7.6)
SELECTOR_X = frame.RECEIVER + mm(1.3)


def _guard(bm):
    ak.guard(bm, pts(GUARD), thick=mm(1.8))
    # the flat front end under the grip, riveted to the receiver
    mesh.slab(bm, pts([(704, 178, 0), (742, 177, 0), (742, 182.6, 0.8), (704, 183.6, 0.8)]), -mm(9.4), mm(9.4), mm(0.6), steps=1)
    mesh.slab(bm, pts(HOUSING), -HOUSING_HALF, HOUSING_HALF, mm(0.7), steps=1)
    for s in (1, -1):
        across(bm, CATCH, mm(3.0), s * mm(5), s * (HOUSING_HALF + mm(1.3)), 12, mm(0.4))


def _trigger(bm):
    mesh.slab(bm, pts(BLADE), -mm(3.4), mm(3.4), mm(0.8), steps=1, segs=2)


def _guard_cuts(bm):
    y, z = CATCH
    mesh.box(bm, (-mm(5.2), y - mm(9.8), z - mm(16.5)), (mm(5.2), y + mm(6.0), z + mm(8.4)))
    mesh.box(bm, (-mm(9.8), y - mm(9.8), z + mm(7.5)), (mm(9.8), y - mm(3.6), Z(160)))
    for s in (1, -1):
        across(bm, CATCH, mm(1.5), s * mm(7), s * mm(12), 10)


def build():
    steel = shading.STEEL
    made("TriggerGuard", _guard, steel, 0.25, angle=179, sharp=40, segments=1, cut=_guard_cuts)
    crease(made("Trigger", _trigger, steel, 0.25, (0.0, *TRIGGER), 179, segments=1), 50)
    crease(made("MagCatch", lambda bm: ak.catch(bm, CATCH), steel, 0.25, (0.0, *CATCH), 179, segments=1), 50)
    at = (-frame.RECEIVER, *SELECTOR)
    lever = made("Selector", lambda bm: ak.selector(bm, SELECTOR, SELECTOR_X), steel, 0.2, at, 179, sharp=40, segments=1,
                 cut=lambda bm: ak.selector_cuts(bm, SELECTOR, SELECTOR_X))
    crease(made("SelectorAxle", lambda bm: ak.selector_axle(bm, SELECTOR, SELECTOR_X, frame.RECEIVER), shading.PINS, 0.2, at,
                179, segments=1, parent=lever), 35)
