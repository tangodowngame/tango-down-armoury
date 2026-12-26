"""Selector, trigger and guard, magazine catch."""
from weapon_kit import mesh
from weapon_kit.ak import controls as ak
from weapon_kit.shapes import across, crease, side_slab

from . import frame, shading
from .frame import CATCH, SELECTOR, TRIGGER, P, curve, made, mm, pts

GUARD = [(595.0, 158, 0), (595.2, 224.2, 12.2), (693.8, 221.2, 6.8), (693.0, 156, 0)]
# what the guard's front end is riveted to, and the catch's housing
BRACKET = [(692.6, 150, 0), (711.6, 150, 0), (711.6, 165, 0.6), (706, 172, 0.8), (694, 182, 0.6), (692.2, 178, 0.4)]
BOLT = (700.8, 162.6)
HOUSING = [(724.4, 150, 0), (746.4, 150, 0), (745, 160, 0.8), (742, 167.6, 1.0), (731.4, 168.2, 1.4), (726.4, 160, 0.8)]
HOUSING_HALF = mm(7.4)
# column, row, width in mm: the trigger's middle line from its pin down to the tip
BLADE = [(619.4, 156, 7.6), (619.2, 164, 5.6), (619.5, 172, 4.4), (619.9, 180, 4.2), (621.2, 188, 4.0), (623.9, 196, 3.7), (628.2, 204, 3.2),
         (632.4, 209.8, 2.5), (635.4, 212.9, 1.5)]
LEVER = [(739.6, 160, 4.4), (740.2, 167, 2.0), (738.8, 175, 1.25), (737.4, 184, 1.2), (736.6, 194, 1.2), (735.8, 206.6, 1.2)]
SELECTOR_X = frame.RECEIVER + mm(1.8)
SELECTOR_UP = -1.9  # degrees: this lever's front end is held a little higher than the AK's, and its thumb piece is longer
THUMB = [(725.4, 81.4, 1.2), (756.8, 80.2, 1.2), (757.6, 89.0, 0.8), (725.4, 96.4, 0.6)]
THUMB_HOLE = (752.6, 85.6)
THUMB_TAB = [(736, 91.6, 0.4), (756.8, 87.6, 0.4), (757.4, 91.8, 0.4), (736, 96.4, 0.4)]


def _guard(bm):
    ak.guard(bm, pts(GUARD), thick=mm(1.7))
    mesh.slab(bm, pts(BRACKET), -mm(5.4), mm(5.4), mm(0.6), steps=1)
    mesh.slab(bm, pts(HOUSING), -HOUSING_HALF, HOUSING_HALF, mm(0.7), steps=1)
    for s in (1, -1):
        across(bm, P(*BOLT), mm(2.9), s * mm(4), s * mm(6.8), 14, mm(0.5))
        across(bm, CATCH, mm(2.0), s * mm(6), s * (HOUSING_HALF + mm(1.3)), 12, mm(0.4))


def _guard_cuts(bm):
    """The catch swings in a slot through its housing."""
    y, z = CATCH
    mesh.box(bm, (-mm(5.0), y - mm(9.0), z - mm(12)), (mm(5.0), y + mm(3.0), z + mm(9)))


def _band(bm, points, half, r):
    """A flat curved part as wide across the gun as 2 * half, its outline smooth."""
    path = curve(points, 3)
    mesh.slab(bm, mesh.strip([P(c, r) for c, r, _ in path], [mm(w) for _, _, w in path]), -half, half, r, steps=1)


def _trigger(bm):
    _band(bm, BLADE, mm(3.6), mm(0.6))


def _catch(bm):
    _band(bm, LEVER, mm(4.6), mm(0.3))


def _raised(shape):
    def turned(bm):
        with mesh.transformed(bm, mesh.about((0.0, *SELECTOR), (1, 0, 0), SELECTOR_UP)):
            shape(bm, SELECTOR, SELECTOR_X)
    return turned


def _thumb(bm):
    side_slab(bm, -1, pts(THUMB), SELECTOR_X + mm(0.6), SELECTOR_X + mm(2.8), mm(0.6))
    side_slab(bm, -1, pts(THUMB_TAB), SELECTOR_X + mm(0.6), SELECTOR_X + mm(7.0), mm(0.5))


def _thumb_cuts(bm):
    across(bm, P(*THUMB_HOLE), mm(1.2), -SELECTOR_X - mm(1.4), -SELECTOR_X - mm(6), 10)


def _selector(bm):
    _raised(ak.selector)(bm)
    _thumb(bm)


def build():
    steel = shading.STEEL
    made("TriggerGuard", _guard, steel, 0.25, angle=179, sharp=40, segments=1, cut=_guard_cuts)
    crease(made("Trigger", _trigger, steel, 0.25, (0.0, *TRIGGER), 179, segments=1), 50)
    crease(made("MagCatch", _catch, steel, 0.25, (0.0, *CATCH), 179, segments=1), 50)
    at = (-frame.RECEIVER, *SELECTOR)
    lever = made("Selector", _selector, steel, 0.2, at, 179, sharp=40, segments=1,
                 cut=_thumb_cuts)
    crease(made("SelectorAxle", lambda bm: ak.selector_axle(bm, SELECTOR, SELECTOR_X), shading.PINS, 0.2, at,
                179, segments=1, parent=lever), 35)
