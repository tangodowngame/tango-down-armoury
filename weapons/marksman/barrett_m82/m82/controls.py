"""Trigger, guard, safety, magazine catch, the folding carrying handle, and the pins."""
import math

from mathutils import Vector

from weapon_kit import mesh, shapes

from . import frame, receiver, shading
from .frame import P, Y, Z, made, mm, pts
from .lower import GROUP_HALF

GUARD = [(503.4, 233, 0), (503.4, 273.5, 5), (514, 278.4, 12), (540, 285.0, 16), (561, 278.5, 14), (578, 269.5, 0)]
TRIGGER = [(533.8, 226, 0), (533.4, 246, 14), (536.8, 260, 14), (542.6, 272.0, 0)]
TRIGGER_PIN, SAFETY = (525.0, 219.0), (487.0, 212.0)
CATCH_PIN = (583.6, 270.4)
HANDLE_X = 38.0
# the handle's grip hanging beside the magazine: its upper edge has four hollows for the fingers
GRIP_TOP = [(790, 239.0), (800, 235.4), (807, 235.8), (818, 241.0), (828, 236.4), (835, 234.4), (842, 236.4), (853, 241.6), (863, 237.0), (869, 235.6), (875, 237.0),
            (887, 242.2), (898, 239.0), (904, 237.6), (910, 239.0), (921, 243.6), (931, 239.4), (943, 238.0)]
GRIP_FOOT = 274.4
REAR_RING, LUG_RING = ((52.0, 155.0), 173.0, 13.0), ((918.0, 203.0), 220.0, 12.3)


def _guard(bm):
    line = mesh.fillet(pts(GUARD), 0.0, segs=5, closed=False)
    mesh.slab(bm, mesh.strip(line, mm(2.6)), -mm(6.2), mm(6.2), mm(0.9), steps=1)


def _trigger(bm):
    line = mesh.fillet(pts(TRIGGER), 0.0, segs=4, closed=False)
    n = len(line)
    mesh.slab(bm, mesh.strip(line, [mm(6.6 - 3.0 * k / (n - 1)) for k in range(n)]), -mm(3.4), mm(3.4), mm(1.2), steps=2)


def _safety(bm):
    """A lever on the left, upright to fire, on an axle whose end shows on the right."""
    x = GROUP_HALF
    shapes.across(bm, P(*SAFETY), mm(4.7), -mm(x + 1.4), mm(x - 1), 18, mm(0.3))
    shapes.across(bm, P(*SAFETY), mm(6.4), mm(x - 1), mm(x + 5.4), 20, mm(0.8))
    c, r = SAFETY
    lever = [(c - 6.4, r + 2, 0), (c - 4.4, r + 30, 2.6), (c + 3.6, r + 32, 2.2), (c + 6.4, r + 2, 0)]
    shapes.side_slab(bm, 1, pts(lever), mm(x + 1.2), mm(x + 4.2), mm(1.0), steps=1)


def _catch(bm):
    line = mesh.fillet(pts([(584.4, 266, 0), (585.4, 280, 10), (580.6, 298.5, 0)]), 0.0, segs=3, closed=False)
    n = len(line)
    mesh.slab(bm, mesh.strip(line, [mm(6.2 - 2.6 * k / (n - 1)) for k in range(n)]), -mm(3.2), mm(3.2), mm(1.0), steps=1)


def _handle_wire(bm):
    x, row = HANDLE_X, receiver.HANDLE_ROW
    line = [(0.0, 884.5, row, 0), (0.0, 957.0, row, 8), (20.5, 958.0, row - 0.6, 8), (x, 958.0, 160.0, 14), (x, 957.0, 254.5, 9), (x, 938.0, 256.0, 0)]
    path = _rounded([(mm(u), *P(c, r), mm(k)) for u, c, r, k in line])
    mesh.sweep(bm, path, mm(3.5), 12)


def _rounded(line, segs=4):
    """Fillets the corners of a path in space, each with its own radius."""
    out = [Vector(line[0][:3])]
    for a, b, c in zip(line, line[1:], line[2:]):
        p, u, v = Vector(b[:3]), (Vector(a[:3]) - Vector(b[:3])), (Vector(c[:3]) - Vector(b[:3]))
        turn = math.pi - u.angle(v)
        t = min(b[3] * math.tan(turn / 2), u.length * 0.48, v.length * 0.48)
        p0, p1 = p + u.normalized() * t, p + v.normalized() * t
        n = max(2, round(segs * turn / (math.pi / 2)))
        out += [(p0 * (1 - k / n) + p * (k / n)) * (1 - k / n) + (p * (1 - k / n) + p1 * (k / n)) * (k / n) for k in range(n + 1)]
    return out + [Vector(line[-1][:3])]


def _handle_grip(bm):
    """Oval in section, with end caps a little larger."""
    top = shapes.lerp_line
    cols = [790.0, 791.2, 795.2, 796.0] + [800.0 + 138.0 * k / 28 for k in range(29)] + [939.0, 942.0, 943.2]
    line = mesh.fillet([(c, r, 9.0 if 0 < i < len(GRIP_TOP) - 1 else 0) for i, (c, r) in enumerate(GRIP_TOP)], 0.0, segs=3, closed=False)
    rings = []
    for c in cols:
        cap = c < 795.5 or c > 938.5
        end = c in (790.0, 943.2)
        up, down = top(line, c) - (0.6 if cap else 0.0), GRIP_FOOT + (0.8 if cap else 0.0)
        wide = 13.0 + (0.7 if cap else 0.0) - (1.0 if end else 0.0)
        if end:
            up, down = up + 1.3, down - 1.3
        rings.append([(mm(HANDLE_X) + x, y, z) for x, y, z in shapes.oval(Y(c), mm(wide), Z(down), Z(up), 3.0, 16)])
    mesh.loft(bm, rings)


def _ring(bm, spec, x, wire=mm(1.15)):
    (col, _), row, r = spec
    circle = [(wire * math.sin(2 * math.pi * k / 5), mm(r) + wire * math.cos(2 * math.pi * k / 5)) for k in range(5)]
    mesh.lathe(bm, circle, (x, *P(col, row)), (1, 0, 0), 26, closed=True)


def _pins(bm):
    for spec, half in ((REAR_RING, 31.4), (LUG_RING, 7.8)):
        at = P(*spec[0])
        shapes.across(bm, at, mm(2.4), -mm(half + 2), mm(half + 1.0), 14, mm(0.5))
        shapes.across(bm, at, mm(4.0), -mm(half + 0.4), -mm(half + 5.0), 16, mm(1.0))
        _ring(bm, spec, -mm(half + 2.8))
    for at, r in ((TRIGGER_PIN, 2.6), ((462.0, 201.0), 2.6)):
        for side in (1, -1):
            shapes.stud(bm, side, mm(GROUP_HALF), P(*at), mm(r), mm(1.3), 14)
    for side in (1, -1):
        shapes.stud(bm, side, mm(frame.WELL_HALF), P(*CATCH_PIN), mm(1.8), mm(1.2), 12)


def _loop(bm):
    """The wire bail that lies over the butt's right shoulder."""
    line = [(6.0, 71.0, 111.4, 0), (16.2, 71.5, 111.4, 4), (29.6, 104.0, 143.6, 4), (25.4, 106.0, 145.6, 0)]
    mesh.sweep(bm, _rounded([(-mm(u), *P(c, r), mm(k)) for u, c, r, k in line], 3), mm(1.7), 8)


def build():
    made("TriggerGuard", _guard, shading.STEEL, 0.2, segments=1)
    made("Trigger", _trigger, shading.STEEL, 0.25, (0.0, *P(*TRIGGER_PIN)), segments=1)
    made("Safety", _safety, shading.STEEL, 0.25, (0.0, *P(*SAFETY)), segments=1)
    made("MagCatch", _catch, shading.STEEL, 0.25, (0.0, *P(*CATCH_PIN)), segments=1)
    pivot = (0.0, *P(910.0, receiver.HANDLE_ROW))
    wire = shapes.crease(made("CarryHandle", _handle_wire, shading.STEEL, 0.2, pivot, 179, segments=1), 50)
    shapes.crease(made("CarryHandleGrip", _handle_grip, shading.GRIP, 0.2, pivot, 179, segments=1, parent=wire), 50)
    shapes.crease(made("Pins", _pins, shading.PIN, 0.2, angle=179, segments=1), 40)
    shapes.crease(made("ButtLoop", _loop, shading.STEEL, 0.2, angle=179, segments=1), 50)
