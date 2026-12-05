import math

from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from .frame import P, Y, Z, mm, px
from .receiver import HALF as RECEIVER_HALF, WELL_HALF

HALF = mm(15)
GRIP_HALF = mm(15.3)
TRIGGER_PIN = (336, 128)
SELECTOR_AXIS = (353, 114)
PADDLE_PIVOT = (278, 137)
BUTTON = (279, 116)

FRONT_STRAP = [(353, 141), (355, 148), (360, 160), (365, 174), (375, 191), (385, 213), (391, 232.5)]
BACK_STRAP = [(410, 116), (405.2, 117.9), (401.9, 120.0), (399.8, 123.2), (398.8, 127),
              (398.3, 133), (398.5, 140), (400, 146), (405, 152),
              (410, 161), (420, 177), (430, 193), (436, 203), (437.5, 208)]
REAR_COL, REAR_INTO = 418, 1.5
BOTTOM_ROW = 117
GROOVES = (0.24, 0.92)
GROOVE_DEPTH = mm(2.2)
SWELL = mm(2.5)
FLARE = mm(2.5)
RING = 20


def _strap(line, s):
    pts = [Vector(p) for p in mesh.fillet([P(*p) for p in line], mm(6), closed=False)]
    seg = [(b - a).length for a, b in zip(pts, pts[1:])]
    d = s * sum(seg)
    for a, b, l in zip(pts, pts[1:], seg):
        if d <= l or b is pts[-1]:
            return a.lerp(b, min(1.0, d / l))
        d -= l
    return pts[-1]


def _bump(s, centre, half):
    return max(0.0, math.cos(math.pi / 2 * min(1.0, abs(s - centre) / half))) ** 2


def _station(s, inset=0.0):
    front, back = _strap(FRONT_STRAP, s), _strap(BACK_STRAP, s)
    d = (back - front).normalized()
    g0, g1 = GROOVES
    if g0 < s < g1:
        front = front + d * GROOVE_DEPTH * math.sin(3 * math.pi * (s - g0) / (g1 - g0)) ** 2
    flare = FLARE * max(0.0, (s - 0.86) / 0.14) ** 1.5
    swell = SWELL * 0.6 * _bump(s, 0.45, 0.4)
    front, back = front - d * (flare - inset), back + d * (flare + swell - inset)
    return front, back, flare - inset


def _ring(s, inset=0.0):
    front, back, grow = _station(s, inset)
    d = back - front
    t = min(1.0, max(0.0, s) / 0.25)
    n = 2.6 + 2.4 * (1 - t)
    egg = t * 0.16
    pts = []
    for k in range(RING):
        a = 2 * math.pi * k / RING
        c, sn = math.cos(a), math.sin(a)
        u = 0.5 * (1 - math.copysign(abs(c) ** (2 / n), c))
        w = GRIP_HALF + mm(0.6) * min(1.0, max(0.0, s) / 0.5) + grow
        w *= 1 - egg + 2 * egg * u
        w += SWELL * _bump(s, 0.45, 0.4) * u ** 2
        x = math.copysign(abs(sn) ** (2 / n), sn) * w
        y, z = front + d * u
        pts.append((x, y, z))
    return pts


def _grip(bm):
    g0, g1 = GROOVES
    stations = [0.0, 0.025, 0.05, 0.08, 0.11, 0.15] + \
        [g0 + (g1 - g0) * k / 12 for k in range(13)] + [0.95, 1.0]
    hidden = [(x, y, z + mm(2.5)) for x, y, z in _ring(0.0, inset=mm(1.5))]
    rings = [hidden] + [_ring(s) for s in stations]
    front, back, _ = _station(1.0)
    d = (back - front).normalized()
    drop = Vector((d.y, -d.x)) if -d.x < 0 else Vector((-d.y, d.x))
    rings.append([(x, y + drop.x * mm(1.4), z + drop.y * mm(1.4))
                  for x, y, z in _ring(1.0, inset=mm(1.6))])
    mesh.loft(bm, rings)


def _housing(bm, rear=None):
    rear_col = REAR_COL + REAR_INTO
    rear = rear or [P(290, 97), P(rear_col, 96.5), P(rear_col, BOTTOM_ROW),
                    P(BACK_STRAP[0][0], BOTTOM_ROW)]
    front = [P(*FRONT_STRAP[0]), P(296, 140), P(290, 140)]
    outline = rear + front
    radii = {0: mm(1), 1: mm(0.6), 2: mm(0.6), 3: mm(0.5), 4: mm(1), 5: mm(1)}
    pts = [(y, z, radii.get(i, mm(3))) for i, (y, z) in enumerate(outline)]
    pts[-1] = (*outline[-1], mm(1))
    pts[-2] = (*outline[-2], mm(2))
    mesh.slab(bm, pts, -HALF, HALF, mm(2), steps=2)
    _grip(bm)


def _housing_cuts(bm):
    slot = mesh.fillet([P(332, 131), P(343, 131), P(343, 146), P(332, 146)], mm(1), segs=1)
    mesh.prism(bm, slot, -mm(4.4), mm(4.4))


def _guard(bm):
    line = mesh.fillet([P(297, 138), P(301, 148), P(309, 171), P(316, 176.5), P(350, 176.5),
                        P(358, 172.5), P(365, 165)], mm(4), segs=3, closed=False)
    mesh.slab(bm, mesh.strip(line, mm(5.5)), -mm(2), mm(2), mm(1.2), steps=2)


def _trigger(bm):
    line = mesh.fillet([P(336.5, 126), P(338, 145), P(340, 155), P(338.5, 164), P(333, 170.5)],
                       mm(5), segs=4, closed=False)
    n = len(line)
    widths = [px(4.6 - 1.8 * i / (n - 1)) for i in range(n)]
    mesh.slab(bm, mesh.strip(line, widths), -mm(3.75), mm(3.75), mm(1.5), steps=2)


def _selector(bm):
    y, z = P(*SELECTOR_AXIS)
    face = HALF + mm(1.5)
    mesh.lathe(bm, [(0, 0), (0, mm(4.2)), (face - HALF + mm(2.9), mm(4.2)),
                    (face - HALF + mm(2.9), 0)], (HALF - mm(0.4), y, z), (1, 0, 0), 16)
    hub = Vector((y, z))
    tab, tip = Vector(P(364, 105.5)), Vector(P(347, 128.5))
    d = (tab - hub).normalized()
    outline = mesh.strip([tuple(tip), tuple(hub), tuple(tab + d * mm(2))],
                         [mm(1.2), mm(5.6), mm(5.0)])
    radii = [mm(0.5), mm(2), mm(2.5), mm(2.5), mm(2), mm(0.5)]
    lever = [(y_, z_, r) for (y_, z_), r in zip(outline, radii)]
    mesh.slab(bm, lever, face, face + mm(1.3), mm(0.4), steps=1, segs=2)


def _paddle(bm):
    line = mesh.fillet([P(*PADDLE_PIVOT), P(281, 147), P(285.5, 157.5)], mm(5), segs=3,
                       closed=False)
    n = len(line)
    widths = [px(4.5 + 1.5 * i / (n - 1)) for i in range(n)]
    mesh.slab(bm, mesh.strip(line, widths), -mm(7), mm(7), mm(1.2), steps=2)


def _button(bm):
    y, z = P(*BUTTON)
    mesh.lathe(bm, [(0, 0), (0, mm(3.6)), (mm(2.2), mm(3.6)), (mm(2.2), mm(2.6)),
                    (mm(3.2), mm(2.6)), (mm(3.2), 0)], (-WELL_HALF + mm(0.4), y, z),
               (-1, 0, 0), 12)


PINS = [(235, 76, RECEIVER_HALF), (279, 131, WELL_HALF), (431, 104, mm(19))]


def _pin(bm, col, row, surface, head=mm(3.8), proud=mm(1.5)):
    y, z = P(col, row)
    for side in (1, -1):
        mesh.lathe(bm, [(0, 0), (0, head), (proud + mm(0.3), head), (proud + mm(0.3), 0)],
                   (side * (surface - mm(0.3)), y, z), (side, 0, 0), 8)


def _pins(bm):
    for col, row, surface in PINS:
        _pin(bm, col, row, surface)
    y, z = P(*BUTTON)
    mesh.lathe(bm, [(0, 0), (0, mm(3.4)), (mm(1.6), mm(3.4)), (mm(1.6), 0)],
               (WELL_HALF - mm(0.3), y, z), (1, 0, 0), 8)


def build():
    housing = part("MP5_TriggerHousing", "Base", _housing, "MP5_Furniture")
    housing["stipple"], housing["markings"] = 2.0, 1.0
    housing["burst"] = 1.0
    finish(housing, mm(0.6), segments=1, angle=50, cut=_housing_cuts)
    finish(part("MP5_TriggerGuard", "Base", _guard, "MP5_Furniture"), mm(0.4), angle=50)
    y, z = P(*TRIGGER_PIN)
    finish(part("MP5_Trigger", "Base", _trigger, "MP5_Steel", origin=(0.0, y, z)), mm(0.3),
           angle=50)
    y, z = P(*SELECTOR_AXIS)
    selector = part("MP5_Selector", "Base", _selector, "MP5_Steel", origin=(0.0, y, z))
    selector["rub"] = 1.0
    finish(selector, mm(0.3), segments=1, angle=50)
    y, z = P(*PADDLE_PIVOT)
    finish(part("MP5_MagRelease", "Base", _paddle, "MP5_Steel", origin=(0.0, y, z)), mm(0.3),
           angle=50)
    y, z = P(*BUTTON)
    finish(part("MP5_MagButton", "Base", _button, "MP5_Steel",
                origin=(-WELL_HALF, y, z)), mm(0.3), segments=1, angle=50)
    finish(part("MP5_Pins", "Base", _pins, "MP5_Steel"), mm(0.3), segments=1, angle=50)
