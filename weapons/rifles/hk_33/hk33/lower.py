"""The G3's trigger group in a plastic housing, moulded in one with its grip and guard."""
from weapon_kit import hk, mesh
from weapon_kit.hk_rifle import lower as group
from weapon_kit.hk_rifle import points

from . import frame, shading
from .frame import GROUP, made, mm

HALF = frame.HOUSING_HALF
FRONT_STRAP = [(1291, 244)] + group.FRONT_STRAP[1:]
BACK_STRAP = [(1418, 204), (1411, 211), (1402, 222), (1396, 234), (1393.5, 247)] + \
    group.BACK_STRAP[1:]
HOUSING = [(1163, 158, 1), (1420, 158, 2), (1420, 205, 2), (1409, 217, 1), (1325, 250, 1), (1138, 250, 3), (1138, 226, 6), (1161, 208, 6)]
GUARD = [(1184, 243, 0), (1188, 262, 12), (1199, 300, 12), (1214, 320.5, 8), (1278, 320.5, 14),
         (1333, 292, 0)]
ARM_PINS = (frame.P(606.5, 82.5),)
GRIP = hk.Grip([GROUP.P(*p) for p in FRONT_STRAP], [GROUP.P(*p) for p in BACK_STRAP],
               HALF + mm(0.15), **group.GRIP_SHAPE)


def _housing(bm):
    mesh.slab(bm, points(GROUP, HOUSING), -HALF, HALF, mm(1.8), steps=2)
    GRIP.build(bm)
    line = mesh.fillet(points(GROUP, GUARD), 0.0, segs=5, closed=False)
    widths = [mm(4.6)] * (len(line) - 1) + [mm(12)]  # flared where it runs into the grip
    mesh.slab(bm, mesh.strip(line, widths), -mm(5.5), mm(5.5), mm(1.6), steps=2)


def _housing_cuts(bm):
    group.pin_hole(bm, GROUP.P(*group.HOUSING_PIN), mm(3.4))
    group.trigger_slot(bm, GROUP)


def build():
    made("TriggerHousing", _housing, shading.FURNITURE, 0.3, segments=1, cut=_housing_cuts)
    group.build(made, shading.STEEL, GROUP, HALF, frame.WELL_HALF, ARM_PINS, frame.ARM_HALF,
                stub=group.SELECTOR_AXIS)
