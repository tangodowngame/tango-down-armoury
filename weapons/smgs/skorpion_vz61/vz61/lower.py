import math

from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, mm, px
from .shading import material

STEEL = material("Blued")
HALF = frame.LOWER_HALF

PROFILE = [(300, 186), (1198, 186), (1189, 208), (1189, 262, mm(5.0)), (1226, 300, mm(4.0)),
           (1234, 323), (1110, 324),
           (1030, 324), (722, 325),
           (720, 304), (566, 304), (530, 298), (500, 287), (470, 266), (440, 251),
           (400, 245), (340, 244), (302, 234)]
WELL = (566, 722, 250, 330)
WELL_HALF = mm(10.2)

GUARD = [(770, 324), (766, 400), (774, 440), (794, 465), (830, 479), (950, 479), (962, 467),
         (965, 440), (966, 324)]
GUARD_THICK = px(9)
GUARD_HALF = mm(3.5)

TRIGGER = [(928, 322), (935, 360), (929, 395), (913, 425), (894, 442), (882, 447)]
TRIGGER_W = [px(15), px(14), px(13), px(12), px(10), px(8)]
TRIGGER_PIVOT = (928, 330)
TRIGGER_HALF = mm(2.5)

CATCH_COVER = [(542, 227), (692, 227), (692, 298), (545, 279)]
COVER_PROUD = mm(1.6)
CLEAR = mm(1.05)
PINS_BOTH = [(513, 250, mm(4.0), CLEAR)]
RIVETS = [(465, 207, mm(1.5), CLEAR), (512, 206, mm(1.5), CLEAR)]
PINS_LEFT = [(927, 239, mm(3.4), mm(1.2))]
PINS_RIGHT = [(980, 288, mm(1.8), CLEAR)]
RING_PIN = (732, 248, mm(4.3))
CATCH_TAB = [(903, 223), (903, 214), (912, 207), (958, 207), (967, 214), (967, 223)]
TAB_PROUD = mm(1.4)
SEAR_PLATE = [(763, 322), (763, 292), (792, 292), (800, 276), (832, 274), (842, 292),
              (939, 292), (939, 322)]
SEAR_PROUD = mm(1.2)

SELECTOR_PIVOT = (1037, 228)
SELECTOR_OUT = (HALF - mm(0.5), HALF + mm(1.6))


def _frame(bm):
    mesh.slab(bm, mesh.fillet([(*P(c, r), *rad) for c, r, *rad in PROFILE], mm(1.5)), -HALF,
              HALF, mm(1.2), steps=2)


def _well_cut(bm):
    c0, c1, r0, r1 = WELL
    mesh.box(bm, (-WELL_HALF, P(c0, r0)[0], P(c0, r1)[1]), (WELL_HALF, P(c1, r0)[0],
                                                            P(c0, r0)[1]))


def _plate(bm, outline, side, proud, r):
    x0, x1 = HALF - mm(0.5), HALF + proud
    if side < 0:
        x0, x1 = -x1, -x0
    mesh.slab(bm, mesh.fillet([P(c, rr) for c, rr in outline], mm(1.2), segs=2), x0, x1, r,
              steps=1, segs=2)


def _pin(bm, col, row, r, proud, side):
    y, z = P(col, row)
    e = min(proud * 0.6, r * 0.3)
    prof = [(-mm(0.5), r), (proud - e, r), (proud, r - e), (proud, 0)]
    segs = 16 if r > mm(2.5) else 10
    mesh.lathe(bm, prof, (side * HALF, y, z), (side, 0, 0), segs)


def _ring_pin(bm):
    col, row, r = RING_PIN
    y, z = P(col, row)
    m = mm(1)
    lo, hi = 1.1 * m, 1.5 * m
    prof = [(-0.5 * m, r), (lo, r), (hi, r - 0.3 * m), (hi, 3.3 * m), (lo, 3.0 * m),
            (lo, 2.6 * m), (hi, 2.3 * m), (hi, 1.6 * m), (lo, 1.35 * m), (lo, 1.0 * m),
            (hi, 0.75 * m), (hi, 0)]
    mesh.lathe(bm, prof, (HALF, y, z), (1, 0, 0), 18)


def _relief(bm):
    for side in (1, -1):
        _plate(bm, CATCH_COVER, side, COVER_PROUD, mm(0.6))
        for col, row, r, proud in PINS_BOTH + RIVETS:
            _pin(bm, col, row, r, proud, side)
    for col, row, r, proud in PINS_LEFT:
        _pin(bm, col, row, r, proud, 1)
    for col, row, r, proud in PINS_RIGHT:
        _pin(bm, col, row, r, proud, -1)
    _ring_pin(bm)
    _plate(bm, CATCH_TAB, 1, TAB_PROUD, mm(0.5))
    _plate(bm, SEAR_PLATE, -1, SEAR_PROUD, mm(0.5))


def band(bm, path, widths, half):
    pts = [Vector(p) for p in path]
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        n = Vector((-d.y, d.x)) * (widths[i] / 2)
        a, b = p + n, p - n
        rings.append([(half, a.x, a.y), (-half, a.x, a.y), (-half, b.x, b.y),
                      (half, b.x, b.y)])
    mesh.loft(bm, rings)


def _guard(bm):
    bent = mesh.resample(mesh.fillet([P(c, r) for c, r in GUARD], mm(6), segs=4,
                                     closed=False), 36)
    band(bm, bent, [GUARD_THICK] * len(bent), GUARD_HALF)


def _trigger(bm):
    blade = mesh.resample([P(c, r) for c, r in TRIGGER], 12)
    widths = mesh.resample([(w, 0) for w in TRIGGER_W], 12)
    band(bm, blade, [w for w, _ in widths], TRIGGER_HALF)


def _selector(bm):
    y, z = P(*SELECTOR_PIVOT)
    x0, x1 = SELECTOR_OUT
    r = px(14)
    arc = [(y + r * math.cos(math.radians(a)), z + r * math.sin(math.radians(a)))
           for a in range(-40, 221, 20)]
    outline = [P(1052, 315)] + arc + [P(1024, 315)]
    mesh.slab(bm, outline, x0, x1, mm(0.4), steps=1)


def build():
    lower = part("VZ61_Lower", "Base", _frame, STEEL)
    finish(lower, mm(0.5), cut=_well_cut)
    f = finish(part("VZ61_Fittings", "Base", _relief, STEEL), mm(0.2), segments=1, angle=40)
    f.modifiers.remove(f.modifiers["Bevel"])
    finish(part("VZ61_TriggerGuard", "Base", _guard, STEEL), mm(0.4))
    ty, tz = P(*TRIGGER_PIVOT)
    finish(part("VZ61_Trigger", "Base", _trigger, STEEL, origin=(0.0, ty, tz)), mm(0.4))
    sy, sz = P(*SELECTOR_PIVOT)
    finish(part("VZ61_Selector", "Base", _selector, STEEL, origin=(HALF, sy, sz)), mm(0.3),
           angle=50)
    return lower
