from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, mm
from .shading import name

KNOB = ((252, 312), (262, 301), (300, 301), (307, 308), (307, 327), (296, 335), (262, 335),
        (252, 326))
KNOB_OUT = mm(4.5)
TRIGGER = ((432, 360), (444, 360), (446, 381), (444, 414), (434, 414), (433, 390))
TRIGGER_HALF = mm(3.5)
SELECTOR_R = mm(16.5)
SELECTOR_T = mm(3.0)
RELEASE = ((848, 245), (912, 245), (912, 268), (848, 268))
RELEASE_HALF = mm(24.0)


def _poly(cols_rows):
    return [P(c, r) for c, r in cols_rows]


def _knob(side):
    def build(bm):
        x0 = side * frame.RAIL_HALF
        x1 = side * (frame.RAIL_HALF + KNOB_OUT)
        mesh.slab(bm, _poly(KNOB), min(x0, x1), max(x0, x1), mm(1.2))
    return build


def _trigger(bm):
    mesh.slab(bm, _poly(TRIGGER), -TRIGGER_HALF, TRIGGER_HALF, mm(1.0))


def _selector(bm):
    y, z = frame.SELECTOR_AXIS
    mesh.cylinder(bm, (0, y, z - SELECTOR_T / 2), (0, y, z + SELECTOR_T / 2), SELECTOR_R, 32)


def _release(bm):
    mesh.slab(bm, _poly(RELEASE), -RELEASE_HALF, RELEASE_HALF, mm(1.5))


def build():
    rec = name("Receiver")
    left = finish(part("P90_ChargingHandle_L", "Base", _knob(1), rec,
                       origin=(frame.RAIL_HALF,) + frame.CHARGING_PIVOT), mm(0.4))
    right = finish(part("P90_ChargingHandle_R", "Base", _knob(-1), rec,
                        origin=(-frame.RAIL_HALF,) + frame.CHARGING_PIVOT), mm(0.4))
    trigger = finish(part("P90_Trigger", "Base", _trigger, rec,
                          origin=(0.0,) + frame.TRIGGER_PIN), mm(0.3))
    selector = finish(part("P90_Selector", "Base", _selector, rec,
                           origin=(0.0,) + frame.SELECTOR_AXIS), mm(0.3))
    release = finish(part("P90_MagRelease", "Base", _release, rec,
                          origin=(0.0,) + frame.MAG_RELEASE_PIN), mm(0.4))
    return left, right, trigger, selector, release
