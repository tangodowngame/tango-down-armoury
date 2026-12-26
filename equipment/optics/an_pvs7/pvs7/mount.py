"""The helmet mount, drawn in the helmet's frame: the bracket on the front rim, its strap, and the arm that swings."""
import math

from mathutils import Vector

from . import sizes as S
from .shapes import Solid, facing, rrect

UP, RIGHT = (0, 0, 1), (1, 0, 0)
PLATE = ((29.5, 26.0), (32.0, 28.5), (36.0, 29.0), (44.0, 29.0), (52.0, 26.0), (61.0, 19.0), (72.0, 16.0))
STRAP_HALF = 10.0


def on_shell(x, z, off):
    return Vector((x, S.shell_front(x, z) + off, z))


def _across(half, hi, step=8.0):
    n = max(1, math.ceil(2 * half / (step / (4 if hi else 1))))
    return [-half + 2 * half * k / n for k in range(n + 1)]


def plate(hi):
    """Bent to the front of the cover."""
    s = Solid("plate", hi)
    rows = PLATE
    rings = []
    for u in _across(1.0, hi, 2.0 / 7):
        front = [on_shell(half * u, z, S.GAP + S.PLATE) for z, half in rows]
        rings.append(front + [on_shell(half * u, z, S.GAP) for z, half in reversed(rows)])
    s.loft(rings, "metal", soft=0.6)
    for x, z in ((-24.6, 44.0), (24.6, 44.0)):
        out = Vector((x * 0.012, 1.0, 0.12))
        s.screw(3.4, 1.7, facing(on_shell(x, z, S.GAP + S.PLATE), out))
    return s


def hooks(hi):
    """Two claws under the rim, up behind it."""
    s = Solid("hooks", hi)
    for side in (-1, 1):
        rings = []
        for x in _across(6.5, hi, 6.5):
            x += side * 17.5
            top, low, back = S.shell_front(x, 30.0), S.rim_low(x), S.rim_inside(x)
            path = [(top + 2.8, 33.0), (top + 2.5, 29.5), (top - 1.5, low + 1.2), (top - 6.5, low - 1.2), (back + 0.4, low - 1.3),
                    (back - 1.3, low + 0.6), (back - 1.4, low + 11.0)]
            outer = []
            for k, p in enumerate(path):
                a, b = Vector(path[max(k - 1, 0)]), Vector(path[min(k + 1, len(path) - 1)])
                d = (b - a).normalized()
                outer.append(Vector(p) + Vector((-d.y, d.x)) * 2.3)
            rings.append([(x, y, z) for y, z in path] + [(x, *p) for p in reversed(outer)])
        s.loft(rings, "metal", soft=0.5, seam=0)
    return s


def lugs(hi):
    """The two ears that hold the hinge, the pin through them and its tension knob."""
    s = Solid("lugs", hi)
    y0, z0, r = S.HINGE.y, S.HINGE.z, 7.4
    n = 24 if hi else 8
    for side in (-1, 1):
        rings = []
        for x in (15.6, 20.4):
            x *= side
            foot = [on_shell(x, z, S.GAP + 1.2) for z in (39.0, 64.0)]
            arc = [(x, y0 + r * math.cos(a), z0 + r * math.sin(a)) for a in (math.radians(-80 + 160 * k / n) for k in range(n + 1))]
            rings.append([tuple(foot[0]), *arc, tuple(foot[1])])
        s.loft(rings, "metal", soft=0.5, seam=0, skip=(n + 2,))
    pin = facing(S.HINGE, RIGHT)
    s.lathe([(4.2, 20.0), (4.2, 22.6), (3.4, 23.2), (0, 23.2)], s.seg(14), "screw", pin, soft=0)
    knob = facing(S.HINGE, (-1, 0, 0))
    wave = (lambda t, r, z: 1.0 - 0.06 * (0.5 + 0.5 * math.tanh(3 * math.cos(2 * math.pi * 16 * t))) if r > 6.2 else 1.0) if hi else None
    s.lathe([(3.0, 19.0), (3.0, 21.6), (6.4, 21.6), (6.4, 27.4), (5.6, 28.2), (0, 28.2)], 160 if hi else 16, "knob", knob, wave=wave, soft=0)
    return s


def _strap_ring(p, along, out, half, thick):
    side = Vector(RIGHT)
    return [tuple(p + side * x + out * z) for x, z in ((-half, 0), (half, 0), (half, thick), (-half, thick))]


def _crown_frame(angle, off):
    along = (S.over_crown(angle + 2, off) - S.over_crown(angle - 2, off)).normalized()
    return S.over_crown(angle, off), along, Vector((0, along.z, -along.y))


def strap(hi):
    """One webbing strap over the crown, from the bracket to the hook at the nape."""
    s = Solid("strap", hi)
    first, last, step = 26.0, 206.0, 2.5 if hi else 9.1
    n = round((last - first) / step)
    rings = []
    for k in range(n + 1):
        angle = first + (last - first) * k / n
        # lifted where it goes through the buckle
        p, along, out = _crown_frame(angle, 1.5 + 0.7 * max(0.0, 1.0 - (angle - first) / 9.0))
        rings.append(_strap_ring(p, along, out, STRAP_HALF, 1.7))
    s.loft(rings, "webbing", caps=(False, False), soft=0.4, weight=0.62)
    # the free end, folded back over the buckle and stitched down
    rings = []
    m = 16 if hi else 4
    for k in range(m + 1):
        p, along, out = _crown_frame(31.0 + 22.0 * k / m, 2.8)
        rings.append(_strap_ring(p, along, out, STRAP_HALF - 1.2, 1.9))
    s.loft(rings, "webbing", skip=() if hi else (0,), soft=0.4, weight=0.62)
    return s


def buckle(hi):
    """The bar the strap is looped through at the bracket, and the hook on the back rim."""
    s = Solid("buckle", hi)
    p, along, out = _crown_frame(26.8, 0.45)
    at = facing(p, out, along)
    ring = lambda hx, hy, z: rrect(hx, hy, 2.0, 5 if hi else 2, z)
    s.loft([ring(14.2, 5.6, 0.0), ring(14.2, 5.6, 6.1)], "metal", place=at, soft=0.6, plain=0.6)
    s.lathe([(1.6, -11.6), (1.6, 11.6)], s.seg(8), "screw", facing(p + out * 6.3, RIGHT), soft=0)

    out_y, in_y, low = S.NAPE_OUT, S.NAPE_IN, S.NAPE_RIM
    path = [(out_y - 6.4, -30.0), (out_y - 6.4, -50.0), (out_y - 2.4, low + 2.2), (out_y + 4.0, low - 1.1), (in_y - 0.6, low - 1.2),
            (in_y + 1.6, low + 1.0), (in_y + 1.9, low + 12.0)]
    t, outer = 2.0, []
    for k, q in enumerate(path):
        a, b = Vector(path[max(k - 1, 0)]), Vector(path[min(k + 1, len(path) - 1)])
        d = (b - a).normalized()
        outer.append(Vector(q) + Vector((d.y, -d.x)) * t)
    rings = [[(x, y, z) for y, z in path] + [(x, *q) for q in reversed(outer)] for x in (-12.0, 12.0)]
    s.loft(rings, "metal", soft=0.5)
    s.lathe([(1.9, -13.0), (1.9, 13.0)], s.seg(8), "screw", facing((0, out_y - 5.2, -33.0), RIGHT), soft=0)
    return s


def arm(hi):
    """Drawn along the sight like the goggles, then turned to the helmet's frame."""
    s = Solid("arm", hi)
    hinge = S.SIGHT.inverted() @ S.HINGE
    y0, z0 = hinge.y, hinge.z
    s.lathe([(0, -14.2), (6.4, -14.2), (6.4, 14.2), (0, 14.2)], s.seg(18), "metal", facing(hinge, RIGHT), soft=0.5)
    shoe = [(-19.6, 41.4), (-12.3, 41.4), (-12.3, 44.2), (-16.4, 44.2), (-16.4, 55.2), (16.4, 55.2), (16.4, 44.2), (12.3, 44.2),
            (12.3, 41.4), (19.6, 41.4), (19.6, 58.4), (-19.6, 58.4)]
    # the front of the roof slopes down, and the corners are broken
    rows = ((69.0, 0.0), (71.5, 1.0), (101.0, 1.0), (106.0, 0.0))
    s.loft([[(x - math.copysign(2.0 * (1 - k), x) * (abs(x) > 19), y, z - 1.6 * (1 - k) * (z > 58 and y > 90)) for x, z in shoe] for y, k in rows],
           "metal", soft=0.6, seam=11)
    neck = [(y0 - 1.0, z0 - 4.4), (y0 + 5.0, z0 - 4.4), (70.5, 53.6), (70.5, 57.0), (y0 + 5.0, z0 + 4.4), (y0 - 1.0, z0 + 4.4)]
    s.loft([[(x, y, z) for y, z in neck] for x in (-13.0, 13.0)], "metal", soft=0.6, plain=0.6)
    s.lathe([(7.0, 57.6), (7.0, 60.4), (5.4, 60.4), (5.4, 59.6), (0, 59.6)], s.seg(16), "metal", facing((0, 92.0, 0), UP, (0, 1, 0)), soft=0)
    if hi:
        for y in (76.0, 79.0, 82.0):
            s.block((-10.0, y - 0.7, 58.0), (10.0, y + 0.7, 59.1), "metal", soft=0.4)
    return s.turned(S.SIGHT)
