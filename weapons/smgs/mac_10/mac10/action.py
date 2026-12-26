"""What a hand works: the bolt with its cocking knob, trigger, selector, safety, magazine catch and the
stock's button."""
import math

from weapon_kit import mesh
from weapon_kit.pistol import attach, fuse
from weapon_kit.shapes import across, crease, side_slab

from . import frame, shading
from .frame import BORE_Z, BREECH, FLOOR, HALF, KNOB_Y, TOP, P, Y, Z, made, mm, pts

BOLT_HALF, BOLT_TOP, BOLT_FOOT = mm(19.6), TOP - mm(2.2), BORE_Z - mm(11.5)
BOLT_BACK, BOLT_FRONT = Y(262, BOLT_HALF), Y(600, BOLT_HALF)
CUT = (Y(545, BOLT_HALF), Y(414, BOLT_HALF))  # where the bolt is open, for the cases to leave and the rounds to rise

KNOB_TOP, KNOB_FOOT = Z(39.6), TOP + mm(0.5)
RIBS = 30
NOTCH = mm(2.2)

TRIGGER = ((429.5, 226, 0), (428, 236, 0), (430.5, 250, 0), (434.5, 266, 0), (440.5, 283, 0), (448.5, 298, 0), (451.5, 301.8, 0), (455, 301.8, 0), (457, 298.6, 0),
           (456, 293.5, 0), (452.5, 285, 0), (450, 274, 0), (449.6, 264, 0), (451.6, 253, 0), (456, 243, 0), (458.6, 234, 0), (459, 226, 0))
SAFETY = ((477, 230.6, 0), (477, 236, 0.4), (494, 246.6, 1.2), (511, 246.6, 1.2), (527, 236, 0.4), (527, 230.6, 0))
SAFETY_THROW = mm(6.2)
LEVER = mm(19.6)  # the selector's reach
CATCH = ((240, 457.6, 0.6), (231, 459.4, 1.0), (227.6, 465.5, 1.6), (230.8, 475.6, 0.8), (256, 475.6, 0.6), (256, 457.6, 0.6))


def _bolt(bm):
    r = mm(2.4)
    x, z0, z1 = BOLT_HALF, BOLT_FOOT, BOLT_TOP
    mesh.loft(bm, [mesh.rounded_rect(y, x - mm(k), z0 + mm(k), z1 - mm(k), r, r, 3)
                   for y, k in ((BOLT_BACK, 1.0), (BOLT_BACK - mm(1), 0.0), (BOLT_FRONT + mm(1), 0.0), (BOLT_FRONT, 1.0))])


def _bolt_bore(bm):
    """The bolt reaches forward round the barrel."""
    length = BREECH - BOLT_FRONT
    mesh.lathe(bm, [(-mm(4), mm(10.0)), (length + mm(0.15), mm(10.0)), (length + mm(0.15), mm(6.4)), (length + mm(2.5), mm(6.4))], (0, BOLT_FRONT, BORE_Z), (0, 1, 0), 24)


def _bolt_cuts(bm):
    y0, y1 = CUT
    r = mm(1.6)
    side = mesh.fillet([(y0, BORE_Z + mm(17), r), (y0, BOLT_FOOT - mm(3), 0), (y1, BOLT_FOOT - mm(3), 0), (y1, BORE_Z + mm(17), r)], 0.0, 3)
    mesh.prism(bm, side, -mm(24), -mm(6.8))
    mesh.box(bm, (-mm(8), y0, BOLT_FOOT - mm(4)), (mm(9), BREECH - mm(0.5), BORE_Z - mm(2)))
    # the groove that passes over the top round
    mesh.box(bm, (-mm(6.8), BREECH - mm(1), BOLT_FOOT - mm(4)), (mm(6.8), BOLT_BACK + mm(2), BOLT_FOOT + mm(2.4)))
    across(bm, P(318, 125, BOLT_HALF), mm(1.1), -mm(17.5), -mm(22), 10)


def _knob(bm):
    n = 2 * RIBS
    z0, z1 = KNOB_FOOT, KNOB_TOP
    # height, radius, how deep the grooves between the ribs are
    line = ((z0, 9.0, 0.0), (z0 + mm(0.4), 9.1, 0.75), (z1 - mm(2.4), 9.1, 0.75), (z1 - mm(0.9), 8.5, 0.6), (z1 - mm(0.2), 7.5, 0.25), (z1, 6.8, 0.0))
    rings = []
    for z, r, deep in line:
        rings.append([((mm(r - (deep if i % 2 else 0.0))) * math.cos(2 * math.pi * i / n), KNOB_Y + mm(r - (deep if i % 2 else 0.0)) * math.sin(2 * math.pi * i / n), z)
                      for i in range(n)])
    mesh.loft(bm, rings)
    mesh.lathe(bm, [(0, mm(3.9)), (z0 - BOLT_TOP + mm(2.0), mm(3.9))], (0, KNOB_Y, BOLT_TOP - mm(1.5)), (0, 0, 1), 16)


def _notch(bm):
    """The notch the sights are seen through."""
    foot = frame.SIGHT_Z - mm(2.3)
    mesh.box(bm, (-NOTCH, KNOB_Y - mm(14), foot), (NOTCH, KNOB_Y + mm(14), KNOB_TOP + mm(4)))


def _trigger(bm):
    half = mm(3.4)
    mesh.slab(bm, [p[:2] for p in pts(TRIGGER)], -half, half, mm(1.1), steps=2)


def _trigger_hub(bm):
    y, z = frame.TRIGGER
    mesh.box(bm, (-mm(2.4), y - mm(4), FLOOR - mm(1.0)), (mm(2.4), y + mm(3), z))


def _selector(bm):
    """The shaft, its flush end on the right, and the lever on the left with its round boss."""
    y, z = frame.SELECTOR
    across(bm, (y, z), mm(4.05), 0.0, -HALF + mm(0.1), 24, mm(0.35))
    across(bm, (y, z), mm(3.6), -mm(1), HALF + mm(1), 20)


def _lever(bm):
    y, z = frame.SELECTOR
    boss = mm(6.0)
    x0, x1 = HALF + mm(0.15), HALF + mm(2.9)
    a0 = math.acos(mm(3.1) / boss)
    out = []
    for k in range(15):
        a = a0 - (math.pi + 2 * a0) * k / 14  # round the back, from the lever's upper edge to its lower one
        out.append((y - boss * math.sin(a), z + boss * math.cos(a)))
    tip, r = y - LEVER + mm(3.1), mm(3.1)
    out += [(tip - r * math.sin(a), z - r * math.cos(a)) for a in (math.pi * k / 8 for k in range(9))]
    mesh.slab(bm, out, x0, x1, mm(0.7), steps=2)


def _safety(bm):
    """The plate on the guard's right."""
    line = [(y, min(z, FLOOR - mm(0.15)), r) for y, z, r in pts(SAFETY, mm(8))]
    side_slab(bm, -1, line, mm(6.8), mm(9.6), mm(0.3))


def _safety_slide(bm):
    """The slide itself, which crosses the gun behind the guard's front leg."""
    line = ((482, 0.35), (522.5, 0.35), (521, 2.3), (509, 4.3), (497, 4.3), (484, 2.3))
    mesh.prism(bm, [(Y(c, mm(8)), FLOOR - mm(d)) for c, d in line], -mm(8.3), mm(8.6))


def _catch(bm):
    mesh.slab(bm, pts(CATCH, mm(6)), -mm(5.6), mm(5.6), mm(0.7), steps=1)


def _button(bm):
    foot = Z(246)
    mesh.lathe(bm, [(0, mm(3.7)), (mm(0.5), mm(4.2)), (FLOOR + mm(0.5) - foot, mm(4.2))], (0, Y(168), foot), (0, 0, 1), 20)


def build():
    pivot = (0.0, KNOB_Y, BOLT_TOP)
    bolt = made("Bolt", _bolt, shading.BOLT, 0.35, pivot, angle=40, segments=1, first=(_bolt_bore,), cut=_bolt_cuts)
    attach(made("CockingKnob", _knob, shading.KNOB, 0.2, pivot, angle=179, sharp=38, segments=1, cut=_notch), bolt)
    crease(made("Trigger", fuse(_trigger, _trigger_hub), shading.CONTROLS, 0.2, (0.0, *frame.TRIGGER), 179, segments=1), 40)
    crease(made("Selector", fuse(_selector, _lever), shading.PLUM, 0.2, (0.0, *frame.SELECTOR), 179, segments=1), 38)
    crease(made("Safety", fuse(_safety, _safety_slide), shading.CONTROLS, 0.2, (0.0, Y(502), FLOOR), 179, segments=1), 38)
    crease(made("MagCatch", _catch, shading.CONTROLS, 0.2, (0.0, *frame.MAG_CATCH), 179, segments=1), 38)
    crease(made("StockButton", _button, shading.CONTROLS, 0.2, (0.0, Y(168), FLOOR), 179, segments=1), 35)
