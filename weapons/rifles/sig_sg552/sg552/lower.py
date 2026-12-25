"""The lower receiver with its pins, controls, trigger guard and raked grip."""
import math

from magazines import sg550_30
from weapon_kit import grip, mesh
from weapon_kit.shapes import across, crease, side_slab

from . import frame, shading
from .frame import HINGE, K, LOWER, Y, Z, made, mm, pts
from .receiver import _section

P = K.P
OUTLINE = [(462, 180.7, 0), (470, 181.2, 20), (497, 187.6, 20), (757, 187.4, 1), (800.6, 170.5, 7), (800.6, 141.6, 8.5),
           (636, 141.6, 0.4), (636, 128.5, 0.4), (457.5, 128.5, 0.4), (457.5, 180.6, 0)]
BLOCK = [(0, 68.6), (10.2, 68.6), (12.0, 69.8), (12.7, 73), (14.6, 102.6), (17.0, 107.6), (17.0, 179.4), (15.8, 180.6)]
PANEL = [(650, 152.6, 2.6), (735.5, 152.6, 2.6), (735.5, 173.0, 2.6), (650, 173.0, 2.6)]
PANEL_FLOOR = mm(15.0)
RECESS = [(430, 121.3, 0), (462.2, 121.3, 0), (462.2, 167.4, 0), (430, 167.4, 0)]
KNUCKLES = ((110.4, 120.4), (168.4, 178.6))
KNUCKLE_R = mm(4.6)

TRIGGER_PIN = P(554, 147)
TRIGGER = [(556.2, 178, 0), (555.6, 200, 20), (558.4, 213, 20), (564.6, 226, 16), (570.6, 233.6, 1.2), (575.4, 232.8, 1),
           (572.2, 220, 14), (572, 200, 0), (572, 178, 0)]
GUARD = [(622.6, 186, 0), (623.4, 214, 0), (616.5, 237.4, 11), (545, 237.4, 7), (533.6, 224, 9), (533.8, 186, 0)]
CATCH_PIN = P(636, 199.5)
SELECTOR = P(521, 154.6)
# front strap, back strap, half width in mm
GRIP = [((536, 184), (437, 176), 14.8), ((535, 194), (447.4, 192), 15.2), ((534.4, 208), (453.0, 206), 15.0),
        ((533.8, 221), (452.8, 218), 14.8), ((531.0, 233.5), (449.4, 229), 14.8), ((525.4, 244.5), (442, 238.6), 15.0),
        ((515.0, 262), (427.6, 255.4), 15.3), ((503.4, 282), (410.2, 275.2), 15.7), ((493.4, 299.4), (397.6, 289.4), 16.1),
        ((486.2, 312.4), (391.8, 296.6), 16.4), ((481.6, 321.6), (390.6, 300.4), 16.6), ((484.4, 328.6), (391.0, 304.6), 16.8),
        ((484.0, 335.0), (393.0, 308.4), 16.0), ((479.6, 340.0), (398, 312.0), 13.6)]


def _lower(bm):
    mesh.slab(bm, pts(OUTLINE), -LOWER, LOWER, mm(1.4), steps=2, segs=4)
    section = _section(BLOCK)
    mesh.extrude_y(bm, section, Y(459.3), Y(437.3))
    mesh.extrude_y(bm, _section([(0, 130.0), (17.0, 130.0), (17.0, 179.4), (15.8, 180.6)]), Y(480), Y(440))
    for r0, r1 in KNUCKLES:
        mesh.lathe(bm, [(0, KNUCKLE_R), (Z(r0) - Z(r1), KNUCKLE_R)], (*HINGE, Z(r1)), (0, 0, 1), 20)
        mesh.box(bm, (HINGE[0], HINGE[1] - mm(4.3), Z(r1)), (-mm(12), HINGE[1] + mm(3.7), Z(r0)))
    # the magazine catch's bracket
    mesh.slab(bm, pts([(624.6, 184, 0), (645.4, 184, 0), (645.4, 202, 2), (639, 208.4, 2), (624.6, 209.6, 1)]), -mm(6.8),
              mm(6.8), mm(0.6), steps=1)


def _lower_cuts(bm):
    side_slab(bm, -1, pts(RECESS), mm(10.4), mm(40))
    mesh.lathe(bm, [(0, mm(7.0)), (Z(121.3) - Z(167.4), mm(7.0))], (*HINGE, Z(167.4)), (0, 0, 1), 20)
    for side in (1, -1):
        mesh.flared_cut(bm, pts(PANEL), side * PANEL_FLOOR, side * LOWER, mm(2.4), steps=3, segs=4)
    sg550_30.pocket(bm, frame.MAG_CATCH, mm(47), mm(6))
    mesh.box(bm, (-mm(4.2), Y(577), Z(196)), (mm(4.2), Y(543), Z(170)))
    mesh.box(bm, (-mm(4.4), Y(650), Z(214)), (mm(4.4), Y(627.4), Z(182)))


def _pins(bm):
    """Pin heads on both sides, the rib in the stamped panel, and the hinge pin."""
    for side in (1, -1):
        for (c, r), rad, high in (((784, 158.5), 4.1, 2.1), ((478, 145), 3.8, 2.1), ((615, 162.4), 2.7, 1.3), ((554, 147), 2.3, 1.2)):
            at = P(c, r)
            across(bm, at, mm(rad), side * (LOWER - mm(1)), side * (LOWER + mm(high)), 12, mm(0.6))
            if rad > 3:
                mesh.lathe(bm, [(-mm(1), mm(rad + 0.4)), (-mm(1), mm(rad + 1.9)), (mm(1.0), mm(rad + 1.9)),
                                (mm(1.0), mm(rad + 0.4))], (side * LOWER, *at), (side, 0, 0), 14, closed=True)
        side_slab(bm, side, pts([(662, 161.4, 0.8), (724, 161.4, 0.8), (724, 164.4, 0.8), (662, 164.4, 0.8)]),
                  PANEL_FLOOR - mm(0.6), PANEL_FLOOR + mm(1.3), mm(0.6), steps=1, segs=2)
    side_slab(bm, -1, [(*P(589.6 + 5.4 * math.cos(a), 140.6 + 5.4 * math.sin(a)), 0) for a in
                       (math.pi / 6 * k for k in range(12))], LOWER - mm(1), LOWER + mm(1.8), mm(1.2), steps=2)
    mesh.lathe(bm, [(0, mm(2.0)), (mm(0.5), mm(2.7)), (Z(108.9) - Z(181), mm(2.7)), (Z(108.2) - Z(181), mm(2.0))],
               (*HINGE, Z(181)), (0, 0, 1), 14)


def _left(c, r):
    """A point of the close picture of the left side, which is tilted a little."""
    along = (c - 16) * 0.3181
    return (784 - along, 158.5 + (r - 240) * 0.318 + 0.0222 * along)


def _left_fittings(bm):
    """The bolt catch, and the plate that locks out burst fire."""
    catch = pts([(615.6, 128.4, 1), (634.6, 128.4, 1), (634.6, 141, 1), (615.6, 141, 1)])
    side_slab(bm, 1, catch, LOWER - mm(1), LOWER + mm(3.4), mm(0.8))
    for k in range(6):
        c = 617.4 + 2.75 * k
        side_slab(bm, 1, pts([(c, 129.6, 0), (c + 1.4, 129.6, 0), (c + 1.4, 140, 0), (c, 140, 0)]), LOWER + mm(3), LOWER + mm(4.6))
    plate = [(881, 162, 3), (899, 144, 3), (933, 141, 2), (940, 127, 1.5), (955, 142, 1.5), (944, 183, 1.5), (888, 183, 2)]
    side_slab(bm, 1, pts([(*_left(c, r), k) for c, r, k in plate]), LOWER - mm(2.2), LOWER + mm(2.2), mm(0.4))
    mesh.lathe(bm, [(-mm(0.3), mm(2.2)), (mm(2.0), mm(2.2)), (mm(2.4), mm(1.8)), (mm(2.4), mm(0.9)), (mm(1.7), mm(0.8)),
                    (mm(1.7), 0)], (LOWER + mm(1.9), *P(*_left(903.5, 167))), (1, 0, 0), 14)
    side_slab(bm, 1, pts([(*_left(c, r), 1) for c, r in ((768, 214), (782, 214), (782, 241), (768, 241))]), LOWER - mm(1),
              LOWER + mm(2), mm(0.4))


def _selector(bm):
    """One axle, a disc and a lever on each side; both levers point back for safe."""
    y, z = SELECTOR
    for side, tooth in ((1, (529.5, 147.4)), (-1, (530, 163))):
        x = LOWER
        mesh.lathe(bm, [(-mm(1), mm(7.6)), (mm(0.9), mm(7.6)), (mm(1.3), mm(7.2)), (mm(1.3), 0)], (side * x, y, z), (side, 0, 0), 20)
        mesh.lathe(bm, [(mm(0.1), mm(5.2)), (mm(4.1), mm(4.9)), (mm(4.9), mm(4.1)), (mm(4.9), 0)], (side * x, y, z), (side, 0, 0), 20)
        lever = [(521, 148.6, 0), (504, 150.0, 6), (492, 150.6, 2.2), (490.2, 155, 2), (492, 159.4, 2.2), (504, 159.8, 6), (521, 161, 0)]
        side_slab(bm, side, pts(lever), x + mm(1.2), x + mm(3.7), mm(0.9), steps=2)
        t, c = P(*tooth), P(521, 154.6)
        d = (t[0] - c[0], t[1] - c[1])
        n = math.hypot(*d)
        u, v = (d[0] / n, d[1] / n), (-d[1] / n, d[0] / n)
        point = [(c[0] + v[0] * mm(3.6), c[1] + v[1] * mm(3.6), 0), (t[0], t[1], mm(0.8)), (c[0] - v[0] * mm(3.6), c[1] - v[1] * mm(3.6), 0)]
        side_slab(bm, side, point, x - mm(2.1), x + mm(2.5), mm(0.4))


def _trigger(bm):
    mesh.slab(bm, pts(TRIGGER), -mm(3.4), mm(3.4), mm(1.6), steps=2, segs=4)


def _guard(bm):
    line = mesh.fillet(pts(GUARD), 0.0, segs=7, closed=False)
    mesh.slab(bm, mesh.strip(line, mm(2.5)), -mm(5.6), mm(5.6), mm(0.9), steps=2)
    mesh.slab(bm, pts([(618.6, 184, 0), (622.8, 184, 0), (622.8, 206, 1), (618.6, 206, 1)]), -mm(4.4), mm(4.4), mm(0.6), steps=1)
    y0, z = P(533, 199.8)
    mesh.lathe(bm, [(mm(0.9), mm(1.7)), (mm(5.4), mm(1.7)), (mm(5.4), mm(3.3)), (mm(8.4), mm(3.3)), (mm(8.9), mm(2.8)), (mm(8.9), 0)],
               (0, y0, z), (0, -1, 0), 14)


def _catch(bm):
    mesh.slab(bm, pts([(629.4, 194, 2), (642, 194, 2), (642, 206, 3), (638.6, 214, 3), (637.4, 225.35, 0), (632, 225.35, 0), (632, 206, 3)]),
              -mm(3.0), mm(3.0), mm(0.6), steps=1)
    mesh.slab(bm, pts([(629.0, 211, 0.8), (638.8, 211, 0.8), (637.2, 247.6, 1.4), (632.0, 247.6, 1.2)]), -mm(5.4), mm(5.4), mm(0.9), steps=2)
    for k in range(9):
        c, r = 629.6 + 0.31 * k, 215 + 3.5 * k
        mesh.box(bm, (-mm(4.2), Y(c + 1.5), Z(r + 1.6)), (mm(4.2), Y(c - 1.2), Z(r)))
    across(bm, CATCH_PIN, mm(1.7), -mm(2), -mm(8.0), 12, mm(0.3))
    across(bm, CATCH_PIN, mm(1.7), mm(2), mm(8.0), 12, mm(0.3))


def _grip(bm):
    grip.grip(bm, [(P(*a), P(*b), mm(h)) for a, b, h in GRIP], square=2.7, egg=0.05, count=26)


def build():
    steel = shading.RECEIVER
    made("LowerReceiver", _lower, steel, 0.35, segments=1, cut=_lower_cuts)
    crease(made("Pins", _pins, shading.STEEL, 0.1, angle=179, segments=1), 35)
    crease(made("LeftFittings", _left_fittings, shading.STEEL, 0.1, angle=179, segments=1), 34)
    crease(made("Selector", _selector, shading.STEEL, 0.1, (0.0, *SELECTOR), angle=179, segments=1), 34)
    made("Trigger", _trigger, shading.STEEL, 0.2, (0.0, *TRIGGER_PIN), segments=1)
    crease(made("TriggerGuard", _guard, shading.STEEL, 0.1, angle=179, segments=1), 50)
    crease(made("MagRelease", _catch, shading.STEEL, 0.1, (0.0, *CATCH_PIN), angle=179, segments=1), 34)
    made("Grip", _grip, shading.POLYMER, 0.2, angle=179, sharp=46, segments=1)
