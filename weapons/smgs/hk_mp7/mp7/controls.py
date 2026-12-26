"""Trigger, fire selector, magazine catch and bolt catch."""
import math

from weapon_kit import mesh
from weapon_kit.shapes import across, side_slab

from . import frame, shading
from .frame import P, Y, Z, made, mm, pts, px, through
from .receiver import CATCH_FLOOR, CATCH_WEB

FACE = [(717, 288), (719.6, 299), (721.4, 311), (721.6, 324), (719, 336), (713.4, 347), (705.4, 356), (696.6, 363), (689.6, 367.2)]
BACK = [(692, 372), (700, 370.8), (710, 366), (720, 358), (728.4, 348), (734, 339), (737.4, 331), (742, 325.4), (749, 322.6), (757, 321), (766, 319.4)]
SELECTOR_TURN = 17.0  # the right lever's picture is taken on safe, this much higher than on single fire


def _trigger(bm):
    """A hooked blade, rounded across its face, between a front and a back line."""
    n = 12
    face, back = mesh.resample(through(FACE, 0.03), n), mesh.resample(through(BACK, 0.03)[::-1], n)
    rings = []
    for a, b in zip(face, back):
        d = (b[0] - a[0], b[1] - a[1])
        ring = [(x, a[0] + d[0] * t, a[1] + d[1] * t) for x, t in ((mm(1.6), 0.0), (mm(3.1), 0.12), (mm(3.7), 0.38), (mm(3.7), 0.9), (mm(3.3), 1.0))]
        rings.append(ring + [(-x, y, z) for x, y, z in reversed(ring)])
    mesh.loft(bm, rings)


LEVER = [(761, 299.4), (755.6, 294), (753, 287.4), (754, 280.6), (759, 274.6), (767, 270.4), (780, 266), (800, 260.6), (815, 259), (830, 258.8), (845, 260), (858, 262.8),
         (870, 266.8), (876, 270.6), (875.4, 273.6), (868, 275.2), (855, 277), (838, 280), (820, 284.4), (802, 290), (786, 296), (775, 300.4), (767, 301.2)]


def _left_lever(bm):
    x = frame.LOWER_HALF + mm(0.25)
    line = through([*LEVER, LEVER[0]], 0.12)[:-1]
    mesh.slab(bm, line, x, x + mm(3.6), mm(0.7), steps=1)


def _left_cuts(bm):
    """The thumb's dip, across the lever."""
    x = frame.LOWER_HALF + mm(0.25)
    dip = [(798, 3.9), (802.6, 3.5), (806.4, 2.0), (836, 1.7), (842.4, 3.4), (842.4, 9), (798, 9)]
    section = [(x + mm(out), Y(c)) for c, out in dip]
    lean = 0.18  # the dip's ends slope with the lever
    a = [bm.verts.new((u, y + (Z(240) - Z(280)) * lean, Z(240))) for u, y in section]
    b = [bm.verts.new((u, y - (Z(240) - Z(280)) * lean, Z(320))) for u, y in section]
    mesh._face(bm, a[::-1])
    mesh._face(bm, b)
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        mesh._face(bm, (a[i], a[j], b[j], b[i]))


def _right_lever(bm):
    """A disc and a thin tapering pointer, on the same shaft."""
    x = frame.LOWER_HALF
    y0, z0 = frame.SELECTOR
    mesh.lathe(bm, [(-mm(1.5), mm(4.9)), (mm(2.2), mm(4.9)), (mm(2.7), mm(4.4)), (mm(2.7), 0)], (-x, y0, z0), (-1, 0, 0), 26)
    a = math.radians(-SELECTOR_TURN)

    def at(u, v):
        """u back along the lever, v up, turned down from safe."""
        base = math.radians(21.0)
        c, s = math.cos(base + a), math.sin(base + a)
        return y0 + mm(u) * c - mm(v) * s, z0 + mm(u) * s + mm(v) * c
    arm = [at(0, -4.6), at(4, -4.5), at(12.0, -3.0), at(12.0, 3.4), at(4, 4.6), at(0, 4.6)]
    mesh.slab(bm, arm, -x - mm(1.5), -x - mm(0.2), mm(0.3), steps=1)
    blade = [at(11.4, -2.7), at(16, -2.5), at(30.2, -0.7), at(31.0, 0.1), at(30.2, 0.8), at(16, 2.6), at(11.4, 2.8)]
    mesh.slab(bm, [(y, z, mm(0.5)) for y, z in blade], -x - mm(3.6), -x - mm(0.3), mm(0.6), steps=1)


def _catch(bm):
    """The magazine catch: a ribbed pad each side of the guard's rear end, and a hook under it."""
    body = [(734.6, 383.4, 0), (742, 381.0, 0), (752, 377.7, 0), (769.4, 377.7, 0), (769.4, 392.6, 0), (734.6, 391.6, 0)]
    for s in (1, -1):
        side_slab(bm, s, pts(body), CATCH_WEB + mm(0.15), mm(8.0), mm(0.5))
    hook = [(752, 390, 0), (769, 390, 0), (770.4, 401.6, 1), (766, 402.4, 1), (757, 394.6, 3)]
    mesh.slab(bm, pts(hook), -mm(6.6), mm(6.6), mm(0.5), steps=1)
    arm = [(766, 378.6, 0), (774, 376.8, 0), (774, 386, 0), (766, 388, 0)]
    mesh.slab(bm, pts(arm), -mm(3.4), mm(3.4), 0.0)


def _catch_cuts(bm):
    for s in (1, -1):
        for k in range(3):
            r = 380.9 + 3.4 * k
            mesh.box(bm, (min(s * mm(7.4), s * mm(20)), Y(738), Z(r + 1.6)), (max(s * mm(7.4), s * mm(20)), Y(766.6), Z(r)))


def _bolt_catch(bm):
    x = CATCH_FLOOR
    y, z = frame.BOLT_CATCH
    for s in (1, -1):
        mesh.lathe(bm, [(-mm(0.4), px(14.4)), (mm(1.6), px(14.4)), (mm(2.0), px(13.2)), (mm(2.0), px(9.6)), (mm(1.6), px(9.0)), (mm(1.6), 0)],
                   (s * x, y, z), (s, 0, 0), 20)
        arm = [(690, 268.4, 0), (690, 295, 0), (650, 293.4, 0), (629, 292.4, 1), (627, 288, 1), (632, 283, 1), (650, 277.4, 0)]
        side_slab(bm, s, pts(arm), x - mm(1.2), x + mm(1.5), mm(0.3), steps=1, segs=2)
        pad = [(628.4, 291, 1), (627.4, 287.4, 1), (632, 282.6, 1), (648.4, 280.8, 1), (650.6, 283, 1), (650.4, 290.4, 1)]
        side_slab(bm, s, pts(pad), x - mm(1.0), x + mm(3.5), mm(0.6), steps=1, segs=1)


def _bolt_catch_cuts(bm):
    for s in (1, -1):
        across(bm, P(669, 284), px(3.2), s * (CATCH_FLOOR - mm(2.2)), s * mm(30), 10)


def build():
    made("Trigger", _trigger, shading.POLYMER, 0.3, (0.0, *frame.TRIGGER), segments=1, angle=60)
    made("SelectorLeft", _left_lever, shading.CONTROL, 0.2, (frame.LOWER_HALF, *frame.SELECTOR), segments=1, angle=60, cut=_left_cuts)
    made("SelectorRight", _right_lever, shading.CONTROL, 0.2, (-frame.LOWER_HALF, *frame.SELECTOR), segments=1, angle=60)
    made("MagCatch", _catch, shading.POLYMER, 0.15, (0.0, *frame.CATCH), segments=1, cut=_catch_cuts)
    made("BoltCatch", _bolt_catch, shading.CONTROL, 0.2, (0.0, *frame.BOLT_CATCH), segments=1, angle=179, sharp=35, cut=_bolt_catch_cuts)
