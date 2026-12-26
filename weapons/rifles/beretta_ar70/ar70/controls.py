"""The trigger, its guard, the selector, the magazine catch and the bolt catch."""
import math

from weapon_kit import mesh
from weapon_kit.maker import TURNED
from weapon_kit.shapes import crease, side_slab

from . import frame, shading
from .frame import LOWER, P, made, mm, pts

TRIGGER = pts((646.5, 134), (657.5, 134), (658.6, 146, 5), (658.6, 152, 6), (655.4, 162, 8), (652.2, 168.2, 0.8), (649.8, 168.2, 0.8),
              (652.4, 160.5, 8), (652, 152, 14), (647.6, 142, 6))
TRIGGER_PIN = (654.6, 137.5)
GUARD = pts((603, 170.6), (668, 170.8, 40), (686, 175.6))
POST = pts((597.4, 132), (602.4, 132), (602.4, 160, 1), (607, 170, 1), (606, 173.2, 1), (598.4, 173.2, 1.5), (597.4, 168, 1))
GUARD_PIN = (604, 165.4)
SELECTOR = (672.6, 116.0)
DISC = mm(12.6)
CATCH = pts((570.6, 107.6, 0.8), (611.6, 107.6, 0.8), (611.6, 119.6, 0.8), (570.6, 119.6, 0.8))
CATCH_PIN = (604.2, 112.8)


def _trigger(bm):
    mesh.slab(bm, TRIGGER, -mm(3.5), mm(3.5), mm(1.5), steps=2, segs=4)


def _guard(bm):
    line = mesh.fillet(GUARD, 0.0, segs=8, closed=False)
    mesh.slab(bm, mesh.strip(line, mm(3.0)), -mm(6.6), mm(6.6), mm(0.9), steps=1)
    mesh.slab(bm, POST, -mm(5.4), mm(5.4), mm(0.8), steps=1, segs=2)
    y, z = P(*GUARD_PIN)
    mesh.lathe(bm, [(0, 0), (0, mm(3.0)), (mm(0.7), mm(3.7)), (mm(15.3), mm(3.7)), (mm(16), mm(3.0)), (mm(16), 0)], (-mm(8), y, z),
               (1, 0, 0), 16)


def _selector(bm):
    """A disc and a short lever on either side of one axle."""
    y, z = P(*SELECTOR)
    for side in (1, -1):
        high = mm(2.0)
        mesh.lathe(bm, [(-mm(1), DISC), (high - mm(0.5), DISC), (high, DISC - mm(0.5)), (high, mm(5.2)), (high + mm(1.0), mm(4.6)),
                        (high + mm(1.0), mm(2.2)), (high - mm(0.6), mm(2.0)), (high - mm(0.6), 0)], (side * LOWER, y, z), (side, 0, 0), 28)
        with mesh.material(1):
            lever = pts((681.6, 111.2, 1), (685.2, 109.6, 1), (694.6, 119.4, 1.5), (694.0, 124.2, 1.5), (689.4, 124.6, 1.5))
            side_slab(bm, side, lever, LOWER - mm(2.4), LOWER + (mm(4.6) if side > 0 else mm(3.6)), mm(0.9), steps=1, segs=2)


def _catch(bm):
    side_slab(bm, 1, CATCH, LOWER + mm(1.4), LOWER + mm(4.6), mm(0.7), steps=1)
    side_slab(bm, 1, pts((571.6, 108.6, 0.5), (579.4, 108.6, 0.5), (579.4, 118.6, 0.5), (571.6, 118.6, 0.5)), LOWER + mm(4), LOWER + mm(5.7), mm(0.4))
    y, z = P(*CATCH_PIN)
    mesh.lathe(bm, [(-mm(0.5), mm(3.4)), (mm(1.6), mm(3.4)), (mm(2.0), mm(3.0)), (mm(2.0), mm(1.7)), (mm(1.15), mm(1.5)), (mm(1.15), 0)],
               (LOWER + mm(4.6), y, z), (1, 0, 0), 14)
    mesh.cylinder(bm, (-LOWER + mm(1.2), y, z), (LOWER + mm(2.7), y, z), mm(2.0), 10)
    mesh.lathe(bm, [(-mm(1.4), 0), (-mm(1.4), mm(4.9)), (mm(2.8), mm(4.9)), (mm(3.6), mm(4.1)), (mm(3.6), mm(2.4)), (mm(3.1), mm(2.0)), (mm(3.1), 0)],
               (-LOWER, y, z), (-1, 0, 0), 18)


def _catch_seat(bm):
    """The plate the magazine catch works on, with the round tongue below it."""
    line = pts((567, 105.6, 1), (596, 105.6), (613.4, 105.6, 1), (613.4, 122.8, 1), (595.4, 122.8), (595.4, 134.0, 5.8),
               (583.4, 134.0, 5.8), (583.4, 122.8), (567, 122.8, 1))
    side_slab(bm, 1, line, LOWER - mm(1), LOWER + mm(1.5), mm(0.4), segs=6)
    mesh.lathe(bm, [(-mm(1), mm(2.7)), (mm(1.4), mm(2.7)), (mm(2.0), mm(2.0)), (mm(2.0), 0)], (LOWER, *P(562.2, 116)), (1, 0, 0), 12)


def _bolt_catch(bm):
    line = pts((598.6, 97.2, 1), (614.4, 97.2, 1), (615, 101, 1), (610.4, 106.6, 1), (602, 106.6, 1), (597.8, 101, 1))
    side_slab(bm, 1, line, LOWER - mm(1), LOWER + mm(2.6), mm(0.6), segs=2)
    side_slab(bm, 1, pts((603.4, 88.8, 1), (609.8, 88.8, 1), (609.8, 107.2, 1), (603.4, 107.2, 1)), LOWER + mm(1.4), LOWER + mm(5.4), mm(0.9),
              steps=1, segs=2)


def build():
    steel = shading.STEEL
    made("Trigger", _trigger, steel, 0.2, (0.0, *P(*TRIGGER_PIN)), segments=1)
    crease(made("TriggerGuard", _guard, steel, 0.1, angle=TURNED, segments=1), 34)
    crease(made("Selector", _selector, [shading.BRIGHT, shading.PHOSPHATE], 0.1, (0.0, *P(*SELECTOR)), angle=TURNED, segments=1), 34)
    made("CatchSeat", _catch_seat, steel, 0.2, segments=1)
    crease(made("MagRelease", _catch, steel, 0.1, (0.0, *P(*CATCH_PIN)), angle=TURNED, segments=1), 34)
    made("BoltCatch", _bolt_catch, steel, 0.2, (LOWER, *P(606.6, 102)), segments=1)
