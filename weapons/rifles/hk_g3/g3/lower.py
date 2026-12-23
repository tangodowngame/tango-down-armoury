import math

from mathutils import Vector

from weapon_kit import hk, mesh
from weapon_kit.scene import finish, part

from . import frame, shading
from .frame import P, Y, Z, mm, px
from .settle import settle

HALF = frame.HOUSING_HALF
HOUSING = [(1163, 158, 1), (1424, 158, 1), (1424, 194, 2), (1394, 196, 10), (1370, 212, 14),
           (1364, 238, 10), (1350, 249, 8), (1138, 249, 3), (1138, 226, 6), (1161, 208, 6)]
WINDOWS = ((1209, 1225), (1316, 1329))
SELECTOR_AXIS = (1287.0, 199.0)
TRIGGER_PIVOT = (1262.0, 233.0)
PADDLE_PIVOT = (1147.0, 235.0)
CATCH = (1155.0, 202.0)
HOUSING_PIN = (1147.0, 235.0)
ARM_PINS = ((1444.0, 178.0), (1493.0, 178.0))
FRONT_STRAP = [(1294, 250), (1307, 268), (1318, 291), (1331, 322), (1346, 352), (1358, 380),
               (1371, 415)]
BACK_STRAP = [(1393, 249), (1394, 258), (1399, 271), (1412, 285), (1428, 306), (1443, 331),
              (1455, 357), (1461, 371)]
GRIP_HALF = mm(14.0)
GRIP = hk.Grip([P(*p) for p in FRONT_STRAP], [P(*p) for p in BACK_STRAP], GRIP_HALF,
               swell=mm(2.4), flare=mm(1.4),
               foot=((mm(0.6), mm(2.0)), (mm(3.0), mm(4.8)), (mm(7.5), mm(6.4))))
# the tang behind the housing: (front, back, half width)
TANG = (((1404, 190), (1425, 191), 6.5), ((1393, 199), (1426, 204), 9.5),
        ((1378, 206), (1410, 215), 11.0), ((1354, 219), (1399, 226), 11.3),
        ((1325, 239), (1393, 239), 11.8))
SCREW = (1393.0, 309.0)


def _px(points):
    return [(*P(c, r), mm(k)) for c, r, k in points]


def _housing(bm):
    mesh.slab(bm, _px(HOUSING), -HALF, HALF, mm(1.8), steps=2)


def pin_hole(bm, at, r):
    y, z = P(*at)
    mesh.cylinder(bm, (-mm(25), y, z), (mm(25), y, z), r, 12)


def _housing_cuts(bm):
    pin_hole(bm, HOUSING_PIN, mm(3.4))
    slot = mesh.fillet([P(1238, 236), P(1276, 236), P(1276, 262), P(1238, 262)], mm(1))
    mesh.prism(bm, slot, -mm(4.6), mm(4.6))
    for c0, c1 in WINDOWS:
        for side in (1, -1):
            x0, x1 = sorted((side * (HALF - mm(1.0)), side * (HALF + mm(3))))
            mesh.prism(bm, mesh.fillet([P(c0, 229), P(c1, 229), P(c1, 240), P(c0, 240)], mm(1.3), 2),
                       x0, x1)


def _tang_ring(front, back, half):
    front, back = Vector(P(*front)), Vector(P(*back))
    pts = []
    for k in range(GRIP.count):
        a = 2 * math.pi * k / GRIP.count
        c, s = math.cos(a), math.sin(a)
        n = 2 / 3.0
        u = 0.5 * (1 - math.copysign(abs(c) ** n, c))
        y, z = front + (back - front) * u
        pts.append((math.copysign(abs(s) ** n, s) * mm(half), y, z))
    return pts


def _grip(bm):
    GRIP.build(bm, [_tang_ring(*t) for t in TANG])


def _grip_screw(bm):
    y, z = P(*SCREW)
    x = GRIP_HALF - mm(3)
    mesh.lathe(bm, [(0, 0), (0, mm(4.6)), (mm(6.4), mm(4.6)), (mm(7.0), mm(4.0)), (mm(7.0), 0)],
               (-x + mm(0.0), y, z), (-1, 0, 0), 18)


def _grip_screw_cuts(bm):
    y, z = P(*SCREW)
    with mesh.transformed(bm, mesh.about((0, y, z), (1, 0, 0), 24)):
        mesh.box(bm, (-GRIP_HALF - mm(8), y - mm(6), z - mm(0.6)),
                 (-GRIP_HALF - mm(2.4), y + mm(6), z + mm(0.6)))


def _guard(bm):
    line = mesh.fillet([(*P(1180, 243), 0), (*P(1181.5, 262), mm(12)), (*P(1192, 302), mm(9)),
                        (*P(1208, 315.5), mm(7)), (*P(1274, 315.5), mm(14)),
                        (*P(1322, 288), 0)], 0.0, segs=5, closed=False)
    mesh.slab(bm, mesh.strip(line, mm(3.0)), -mm(5.0), mm(5.0), mm(1.2), steps=2)


def _trigger(bm):
    line = mesh.fillet([(*P(1257, 230), 0), (*P(1262, 262), mm(26)), (*P(1262, 285), mm(16)),
                        (*P(1244.5, 307), 0)], 0.0, segs=8, closed=False)
    n = len(line)
    widths = []
    for i in range(n):
        t = i / (n - 1)
        widths.append(px(24.0 - 9.0 * t ** 0.8 - 8.0 * max(0.0, t - 0.55) / 0.45))
    mesh.slab(bm, mesh.strip(line, widths), -mm(3.8), mm(3.8), mm(1.2), steps=2)


def _selector(bm):
    """The SEF lever: a boss, a waisted arm with a raised rib, and a lipped thumb tab bent
    out from the housing."""
    y, z = P(*SELECTOR_AXIS)
    face = HALF + mm(1.6)
    mesh.lathe(bm, [(-mm(3), 0), (-mm(3), mm(5.0)), (mm(5.0), mm(5.0)), (mm(5.8), mm(4.2)),
                    (mm(5.8), mm(2.6)), (mm(4.6), mm(2.2)), (mm(4.6), 0)], (HALF, y, z),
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


def _selector_stub(bm):
    y, z = P(1294, 193)
    mesh.lathe(bm, [(-mm(3), 0), (-mm(3), mm(5.0)), (mm(1.4), mm(5.0)), (mm(1.8), mm(4.6)),
                    (mm(1.8), 0)], (-HALF, y, z), (-1, 0, 0), 16)


def _paddle(bm):
    line = mesh.fillet([P(*PADDLE_PIVOT), P(1141, 252), P(1149, 280)], mm(9), segs=4,
                       closed=False)
    n = len(line)
    widths = [px(7.5 - 3.0 * i / (n - 1)) for i in range(n)]
    mesh.slab(bm, mesh.strip(line, widths), -mm(7.0), mm(7.0), mm(0.7), steps=2)


def _button(bm):
    """The catch's push button on the right, chequered face standing in its collar."""
    y, z = P(*CATCH)
    x = frame.WELL_HALF
    mesh.lathe(bm, [(-mm(6), 0), (-mm(6), mm(4.4)), (mm(3.0), mm(4.4)), (mm(3.6), mm(3.8)),
                    (mm(3.6), 0)], (-x, y, z), (-1, 0, 0), 18)


def _catch(bm):
    """The catch bar's bracket on the left of the well."""
    x = frame.WELL_HALF
    bar = _px([(1102, 192, 1), (1152, 192, 3), (1152, 216, 3), (1102, 216, 1)])
    mesh.slab(bm, bar, x, x + mm(2.6), mm(0.8), steps=1)
    y, z = P(1148, 203)
    mesh.lathe(bm, [(0, 0), (0, mm(3.2)), (mm(2.0), mm(3.2)), (mm(2.6), mm(2.6)), (mm(2.6), 0)],
               (x + mm(1.4), y, z), (1, 0, 0), 14)


def _catch_cuts(bm):
    x = frame.WELL_HALF
    window = [P(1108, 198), P(1131, 198), P(1131, 211), P(1108, 211)]
    mesh.prism(bm, mesh.fillet(window, mm(0.8)), x - mm(4), x + mm(6))


def _hollow_pin(bm, side, surface, col, row, r, hole):
    y, z = P(col, row)
    liner = hole + mm(1.0)
    mesh.lathe(bm, [(-mm(4.5), 0), (-mm(4.5), liner), (-mm(1), liner), (-mm(1), r), (mm(1.1), r),
                    (mm(2.0), r - mm(0.9)), (mm(2.0), hole + mm(0.8)), (mm(1.3), hole),
                    (-mm(3.5), hole), (-mm(3.5), 0)], (side * surface, y, z), (side, 0, 0), 11)


def _pins(bm):
    for side in (1, -1):
        _hollow_pin(bm, side, HALF, *HOUSING_PIN, mm(4.8), mm(2.0))
        for at in ARM_PINS:
            _hollow_pin(bm, side, frame.ARM_HALF, *at, mm(6.6), mm(2.9))


def _made(name, build, material, width, at=None, x=0.0, angle=frame.BEVEL_ANGLE, **kw):
    origin = (x, *P(*at)) if at else (0.0, 0.0, 0.0)
    ob = part("G3A3_" + name, "Base", build, material, origin=origin)
    finish(ob, mm(width), angle=angle, **kw)
    return settle(ob) if "cut" in kw else ob


def build():
    steel = shading.STEEL
    _made("TriggerHousing", _housing, steel, 0.3, segments=1, cut=_housing_cuts)
    _made("Grip", _grip, shading.FURNITURE, 0.2, segments=1)
    _made("GripScrew", _grip_screw, steel, 0.25, segments=1, cut=_grip_screw_cuts)
    _made("Trigger", _trigger, steel, 0.3, TRIGGER_PIVOT, segments=1)
    _made("TriggerGuard", _guard, steel, 0.3, segments=1)
    _made("Selector", _selector, steel, 0.25, SELECTOR_AXIS, HALF, segments=1)
    _made("SelectorAxle", _selector_stub, steel, 0.25, segments=1)
    _made("MagRelease", _paddle, steel, 0.3, PADDLE_PIVOT, segments=1)
    _made("MagButton", _button, steel, 0.25, CATCH, -frame.WELL_HALF, segments=1)
    _made("MagCatch", _catch, steel, 0.3, segments=1, cut=_catch_cuts)
    _made("Pins", _pins, steel, 0.25, angle=frame.TURNED)
