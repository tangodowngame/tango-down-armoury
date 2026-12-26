"""Selector, trigger and guard, magazine catch."""
from weapon_kit import mesh
from weapon_kit.ak import controls as ak
from weapon_kit.shapes import across, crease, stud

from . import frame, shading
from .frame import CATCH, P, Z, made, mm, pts

GUARD = [(308.2, 128, 0), (308.4, 152, 4), (315, 163.2, 9), (328, 164.6, 0), (352, 163.2, 9), (364, 152, 4), (364, 124, 0)]
HOUSING = [(365, 124, 0), (383.2, 124, 0), (383.2, 151.8, 3.5), (377.4, 157, 2.5), (365, 157, 0.6)]
HOUSING_HALF = mm(7.4)
SELECTOR_X = frame.RECEIVER + mm(1.3)
STOP = (368.6, 96.2)  # the round dent near the lever's end


def _guard(bm):
    ak.guard(bm, pts(GUARD))
    mesh.slab(bm, pts(HOUSING), -HOUSING_HALF, HOUSING_HALF, mm(0.7), steps=1)
    for s in (1, -1):
        across(bm, CATCH, mm(2.8), s * mm(5), s * (HOUSING_HALF + mm(1.2)), 10, mm(0.4))


def _guard_cuts(bm):
    y, z = CATCH
    mesh.box(bm, (-mm(5.2), y - mm(9.4), z - mm(16.5)), (mm(5.2), y + mm(6.0), z + mm(8.4)))
    mesh.box(bm, (-mm(9), y - mm(9.4), z + mm(7.5)), (mm(9), y - mm(3.6), Z(118)))
    for s in (1, -1):
        across(bm, CATCH, mm(1.4), s * mm(7), s * mm(12), 10)


def _selector(bm):
    ak.selector(bm, frame.SELECTOR, SELECTOR_X)
    stud(bm, -1, SELECTOR_X + mm(1.6), P(*STOP), mm(3.9), mm(2.0), 12)


def _axle(bm):
    """The lever's round head on the right, small enough for the folded stock to pass under it, and the
    axle's end on the left."""
    y, z = frame.SELECTOR
    mesh.lathe(bm, [(mm(1.2), mm(5.0)), (mm(3.7), mm(5.0)), (mm(4.2), mm(4.5)), (mm(4.2), mm(3.6)), (mm(3.6), mm(3.4)),
                    (mm(3.6), mm(2.8)), (mm(5.4), mm(2.5)), (mm(5.9), mm(1.3))], (-SELECTOR_X, y, z), (-1, 0, 0), 14)
    stud(bm, 1, frame.RECEIVER, frame.SELECTOR, mm(2.6), mm(2.1), 10)


def build():
    steel = shading.STEEL
    made("TriggerGuard", _guard, steel, 0.25, angle=179, sharp=40, segments=1, cut=_guard_cuts)
    crease(made("Trigger", lambda bm: ak.trigger(bm, frame.TRIGGER), steel, 0.25, (0.0, *frame.TRIGGER), 179,
                segments=1), 50)
    crease(made("MagCatch", lambda bm: ak.catch(bm, CATCH), steel, 0.25, (0.0, *CATCH), 179, segments=1), 50)
    at = (-frame.RECEIVER, *frame.SELECTOR)
    lever = made("Selector", _selector, steel, 0.2, at, 179, sharp=40, segments=1,
                 cut=lambda bm: ak.selector_cuts(bm, frame.SELECTOR, SELECTOR_X))
    crease(made("SelectorAxle", _axle, shading.PINS, 0.2, at, 179, segments=1, parent=lever), 35)
