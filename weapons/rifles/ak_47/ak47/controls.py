"""Selector, trigger and guard, magazine catch."""
from weapon_kit import mesh
from weapon_kit.ak import controls as ak
from weapon_kit.shapes import across, crease

from . import frame, shading
from .frame import P, made, mm, pts

GUARD = [(696, 244, 0), (708, 257, 3), (728, 271.2, 9), (770, 270.6, 0), (808, 268.4, 9), (827.6, 253, 4),
         (826.6, 192, 0)]
HOUSING = [(828, 190, 0), (869, 190, 0), (868.5, 246, 3.5), (859, 252, 2.5), (828, 252, 0.6)]
HOUSING_HALF = mm(7.4)
SELECTOR_X = frame.RECEIVER + mm(1.2)  # it swings down over the pins


def _guard(bm):
    ak.guard(bm, pts(GUARD))
    mesh.slab(bm, pts(HOUSING), -HOUSING_HALF, HOUSING_HALF, mm(0.7), steps=1)
    for s in (1, -1):
        across(bm, frame.CATCH, mm(2.8), s * mm(5), s * (HOUSING_HALF + mm(1.2)), 14, mm(0.4))


def _guard_cuts(bm):
    y0, y1 = P(872, 0)[0], P(838, 0)[0]
    mesh.box(bm, (-mm(5.2), y0, P(0, 270)[1]), (mm(5.2), y1, P(0, 214)[1]))
    y0, y1 = P(872, 0)[0], P(856, 0)[0]
    mesh.box(bm, (-mm(6.6), y0, P(0, 216)[1]), (mm(6.6), y1, P(0, 180)[1]))
    for s in (1, -1):
        across(bm, frame.CATCH, mm(1.4), s * mm(7), s * mm(12), 10)


def build():
    steel = shading.STEEL
    made("TriggerGuard", _guard, steel, 0.25, angle=50, segments=1, cut=_guard_cuts)
    crease(made("Trigger", lambda bm: ak.trigger(bm, frame.TRIGGER), steel, 0.25, (0.0, *frame.TRIGGER), 179,
                segments=1), 50)
    crease(made("MagCatch", lambda bm: ak.catch(bm, frame.CATCH), steel, 0.25, (0.0, *frame.CATCH), 179,
                segments=1), 50)
    at = (-frame.RECEIVER, *frame.SELECTOR)
    lever = made("Selector", lambda bm: ak.selector(bm, frame.SELECTOR, SELECTOR_X), steel, 0.2, at, 50, merge=mm(0.12), segments=1,
                 cut=lambda bm: ak.selector_cuts(bm, frame.SELECTOR, SELECTOR_X))
    crease(made("SelectorAxle", lambda bm: ak.selector_axle(bm, frame.SELECTOR, SELECTOR_X, frame.RECEIVER),
                shading.CARRIER, 0.2, at, 179, segments=1, parent=lever), 35)
