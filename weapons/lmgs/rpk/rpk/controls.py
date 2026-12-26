"""Selector, trigger and guard, magazine catch."""
from weapon_kit import mesh
from weapon_kit.ak import controls as ak
from weapon_kit.shapes import across, crease

from . import frame, shading
from .frame import CATCH, made, mm, pts

GUARD = [(1212, 166, 0), (1211.5, 184, 4), (1201, 200, 9), (1180, 201.4, 0), (1137, 198.8, 9), (1120.5, 188, 4),
         (1120.5, 136, 0)]
HOUSING = [(1119, 134.6, 0), (1088.6, 134.6, 0), (1088.6, 178, 3.5), (1098, 186.4, 2.5), (1119, 186.4, 0.6)]
HOUSING_HALF = mm(7.4)
SELECTOR_X = frame.RECEIVER + mm(1.2)  # it swings down over the pins


def _guard(bm):
    ak.guard(bm, pts(GUARD))
    mesh.slab(bm, pts(HOUSING), -HOUSING_HALF, HOUSING_HALF, mm(0.7), steps=1)
    for s in (1, -1):
        across(bm, CATCH, mm(2.8), s * mm(5), s * (HOUSING_HALF + mm(1.2)), 14, mm(0.4))


def _guard_cuts(bm):
    y, z = CATCH
    mesh.box(bm, (-mm(5.2), y - mm(9.4), z - mm(16.5)), (mm(5.2), y + mm(6.0), z + mm(8.4)))
    mesh.box(bm, (-mm(9), y - mm(9.4), z + mm(7.5)), (mm(9), y - mm(3.6), z + mm(24)))
    for s in (1, -1):
        across(bm, CATCH, mm(1.4), s * mm(7), s * mm(12), 10)


def build():
    steel = shading.STEEL
    made("TriggerGuard", _guard, steel, 0.25, angle=50, segments=1, cut=_guard_cuts)
    crease(made("Trigger", lambda bm: ak.trigger(bm, frame.TRIGGER), steel, 0.25, (0.0, *frame.TRIGGER), 179,
                segments=1), 50)
    crease(made("MagCatch", lambda bm: ak.catch(bm, CATCH), steel, 0.25, (0.0, *CATCH), 179, segments=1), 50)
    at = (-frame.RECEIVER, *frame.SELECTOR)
    lever = made("Selector", lambda bm: ak.selector(bm, frame.SELECTOR, SELECTOR_X), steel, 0.2, at, 50,
                 merge=mm(0.12), segments=1, cut=lambda bm: ak.selector_cuts(bm, frame.SELECTOR, SELECTOR_X))
    crease(made("SelectorAxle", lambda bm: ak.selector_axle(bm, frame.SELECTOR, SELECTOR_X, frame.RECEIVER),
                shading.CARRIER, 0.2, at, 179, segments=1, parent=lever), 35)
