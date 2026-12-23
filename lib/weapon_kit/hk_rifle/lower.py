"""The trigger group: the same on every rifle but for its housing."""
import math

from mathutils import Vector

from .. import mesh
from ..mesh import mm_ as mm
from . import TURNED, points

SELECTOR_AXIS = (1287.0, 199.0)
STUB = (1294.0, 193.0)
TRIGGER_PIVOT = (1262.0, 233.0)
HOUSING_PIN = (1147.0, 235.0)
PADDLE_PIVOT = HOUSING_PIN
CATCH = (1155.0, 202.0)
FRONT_STRAP = [(1294, 250), (1307, 268), (1318, 291), (1331, 322), (1346, 352), (1358, 380),
               (1371, 415)]
BACK_STRAP = [(1393, 249), (1394, 258), (1399, 271), (1412, 285), (1428, 306), (1443, 331),
              (1455, 357), (1461, 371)]
GRIP_HALF = mm(14.0)
GRIP_SHAPE = dict(swell=mm(2.4), flare=mm(1.4),
                  foot=((mm(0.6), mm(2.0)), (mm(3.0), mm(4.8)), (mm(7.5), mm(6.4))))
PIN_R, PIN_HOLE = mm(4.8), mm(2.0)
ARM_PIN_R, ARM_PIN_HOLE = mm(6.6), mm(2.9)


def pin_hole(bm, at, r):
    y, z = at
    mesh.cylinder(bm, (-mm(25), y, z), (mm(25), y, z), r, 12)


def trigger_slot(bm, f):
    slot = mesh.fillet([f.P(1238, 236), f.P(1276, 236), f.P(1276, 262), f.P(1238, 262)], mm(1))
    mesh.prism(bm, slot, -mm(4.6), mm(4.6))


def trigger(bm, f):
    line = mesh.fillet([(*f.P(1257, 230), 0), (*f.P(1262, 262), mm(26)),
                        (*f.P(1262, 285), mm(16)), (*f.P(1244.5, 307), 0)], 0.0, segs=8,
                       closed=False)
    n = len(line)
    widths = []
    for i in range(n):
        t = i / (n - 1)
        widths.append(f.px(24.0 - 9.0 * t ** 0.8 - 8.0 * max(0.0, t - 0.55) / 0.45))
    mesh.slab(bm, mesh.strip(line, widths), -mm(3.8), mm(3.8), mm(1.2), steps=2)


def selector(bm, f, half):
    """The lever: a boss, a waisted arm with a raised rib, and a lipped thumb tab bent out from
    the housing."""
    y, z = f.P(*SELECTOR_AXIS)
    face = half + mm(1.6)
    mesh.lathe(bm, [(-mm(3), 0), (-mm(3), mm(5.0)), (mm(5.0), mm(5.0)), (mm(5.8), mm(4.2)),
                    (mm(5.8), mm(2.6)), (mm(4.6), mm(2.2)), (mm(4.6), 0)], (half, y, z),
               (1, 0, 0), 16)
    path = [(-5.6, -5.0, 2.4, 0.0), (-5.0, -4.4, 4.4, 0.0), (-3.2, -2.8, 6.2, 0.0),
            (0.0, 0.0, 7.2, 0.0), (4.4, 3.9, 6.0, 0.1), (9.0, 8.4, 4.4, 0.5),
            (13.0, 12.8, 4.0, 1.3), (16.6, 16.2, 4.4, 2.4), (20.5, 17.8, 4.3, 3.1),
            (24.4, 17.4, 3.6, 3.4), (26.2, 16.9, 2.2, 3.5)]
    rings = []
    for i, (dy, dz, w, out) in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        n = Vector((-d.y, d.x)) * mm(w)
        c = Vector((y + mm(dy), z + mm(dz)))
        x = face + mm(out)
        ridge = 2.6 if 4 < i < 8 else 1.8
        rings.append([(x + mm(h), *(c + n * s)) for s, h in
                      ((-1.0, 0.0), (-1.0, 1.1), (-0.72, 1.7), (-0.40, 1.8), (-0.24, ridge),
                       (0.24, ridge), (0.40, 1.8), (0.72, 1.7), (1.0, 1.1), (1.0, 0.0))])
    mesh.loft(bm, rings)
    for k in range(4):
        t = Vector((y + mm(18.6 + 1.7 * k), z + mm(17.4)))
        rib = [(t.x - mm(0.45), t.y - mm(3.2)), (t.x + mm(0.45), t.y - mm(3.2)),
               (t.x + mm(0.45), t.y + mm(3.2)), (t.x - mm(0.45), t.y + mm(3.2))]
        x = face + mm(2.8 + 0.2 * k)
        mesh.prism(bm, rib, x, x + mm(3.3))


def selector_stub(bm, f, half, at):
    """The selector's axle end on the right."""
    y, z = f.P(*at)
    mesh.lathe(bm, [(-mm(3), 0), (-mm(3), mm(5.0)), (mm(1.4), mm(5.0)), (mm(1.8), mm(4.6)),
                    (mm(1.8), 0)], (-half, y, z), (-1, 0, 0), 16)


def paddle(bm, f):
    line = mesh.fillet([f.P(*PADDLE_PIVOT), f.P(1141, 252), f.P(1149, 280)], mm(9), segs=4,
                       closed=False)
    n = len(line)
    widths = [f.px(7.5 - 3.0 * i / (n - 1)) for i in range(n)]
    mesh.slab(bm, mesh.strip(line, widths), -mm(7.0), mm(7.0), mm(0.7), steps=2)


def button(bm, f, x):
    """The catch's push button on the right, standing in its collar; x is the well's half width."""
    y, z = f.P(*CATCH)
    mesh.lathe(bm, [(-mm(6), 0), (-mm(6), mm(4.4)), (mm(3.0), mm(4.4)), (mm(3.6), mm(3.8)),
                    (mm(3.6), 0)], (-x, y, z), (-1, 0, 0), 18)


def catch(bm, f, x):
    """The catch bar's bracket on the left of the well."""
    bar = points(f, [(1102, 192, 1), (1152, 192, 3), (1152, 216, 3), (1102, 216, 1)])
    mesh.slab(bm, bar, x, x + mm(2.6), mm(0.8), steps=1)
    y, z = f.P(1148, 203)
    mesh.lathe(bm, [(0, 0), (0, mm(3.2)), (mm(2.0), mm(3.2)), (mm(2.6), mm(2.6)), (mm(2.6), 0)],
               (x + mm(1.4), y, z), (1, 0, 0), 14)


def catch_cuts(bm, f, x):
    window = [f.P(1108, 198), f.P(1131, 198), f.P(1131, 211), f.P(1108, 211)]
    mesh.prism(bm, mesh.fillet(window, mm(0.8)), x - mm(4), x + mm(6))


def hollow_pin(bm, side, surface, at, r, hole):
    y, z = at
    liner = hole + mm(1.0)
    mesh.lathe(bm, [(-mm(4.5), 0), (-mm(4.5), liner), (-mm(1), liner), (-mm(1), r), (mm(1.1), r),
                    (mm(2.0), r - mm(0.9)), (mm(2.0), hole + mm(0.8)), (mm(1.3), hole),
                    (-mm(3.5), hole), (-mm(3.5), 0)], (side * surface, y, z), (side, 0, 0), 11)


def pins(bm, f, half, arm_pins, arm_half):
    for side in (1, -1):
        hollow_pin(bm, side, half, f.P(*HOUSING_PIN), PIN_R, PIN_HOLE)
        for at in arm_pins:
            hollow_pin(bm, side, arm_half, at, ARM_PIN_R, ARM_PIN_HOLE)


def build(make, steel, f, half, well_half, arm_pins, arm_half, stub=STUB):
    """Everything on the housing but its grip and guard: `half` is the housing's half width."""
    make("Trigger", lambda bm: trigger(bm, f), steel, 0.3, (0.0, *f.P(*TRIGGER_PIVOT)),
         segments=1)
    make("Selector", lambda bm: selector(bm, f, half), steel, 0.25,
         (half, *f.P(*SELECTOR_AXIS)), segments=1)
    make("SelectorAxle", lambda bm: selector_stub(bm, f, half, stub), steel, 0.25, segments=1)
    make("MagRelease", lambda bm: paddle(bm, f), steel, 0.3, (0.0, *f.P(*PADDLE_PIVOT)),
         segments=1)
    make("MagButton", lambda bm: button(bm, f, well_half), steel, 0.25,
         (-well_half, *f.P(*CATCH)), segments=1)
    make("MagCatch", lambda bm: catch(bm, f, well_half), steel, 0.3, segments=1,
         cut=lambda bm: catch_cuts(bm, f, well_half))
    make("Pins", lambda bm: pins(bm, f, half, arm_pins, arm_half), steel, 0.25, angle=TURNED)
