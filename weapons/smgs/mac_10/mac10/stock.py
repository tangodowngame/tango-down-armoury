"""The wire stock: two flat rods that slide into the receiver, a folded bracket at their ends, and the
butt, one length of bent wire that turns on the bracket's pin."""
import math

from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.pistol import fuse
from weapon_kit.shapes import across

from . import frame, shading
from .frame import ARM, FLOOR, HALF, P, PIN, STOCK_SHIFT, Z, made, mm

# the bracket's side plates: (column, row, corner radius in mm)
PLATE = ((46, 196.6, 3.0), (77.5, 196.6, 0), (77.5, 299, 0), (11, 299, 9.4), (11, 262, 7.0))
PLATE_IN, WEB = mm(21.9), mm(2.0)
HOLE = (250.0, mm(9.3))

RODS = (mm(16.8), mm(20.6), FLOOR + mm(2.6), FLOOR + mm(12.0))
ROD_LENGTH = mm(181.0)
ROD_NOTCH = (mm(40.5), mm(47.5), mm(1.8))  # ahead of the pin, and its depth

WIRE = mm(3.1)
SIDES = 12
# the near arm lying on the receiver, from the pin outwards: (column, row, half its depth and half its thickness in mm)
BLADE = ((35.5, 287.5, 2.6, 1.0), (35.5, 283.5, 4.6, 1.4), (35.5, 272.5, 5.3, 1.5), (35.0, 235, 5.2, 1.5), (34.6, 200, 5.0, 1.5), (34.0, 184, 4.2, 1.9), (33.4, 168, 3.2, 2.8))
# (column, row, corner radius in mm)
LINE = ((33.2, 156, 0), (33.0, 20.4, 14.2), (100, 32.2, 40), (150, 41.0, 60), (200, 46.6, 60), (250, 51.2, 40), (283.5, 57.4, 0))
CORNER = mm(13.0)


def _at(col, row, out=ARM):
    y, z = P(col, row, out)
    return y + STOCK_SHIFT, z


def _plates(bm):
    """A slab as wide as the receiver, its front edges folded round."""
    line = [(*_at(c, r, HALF), mm(k)) for c, r, k in PLATE]
    front = line[1][0]
    steps = mesh.fillet_steps([p[:2] for p in line], 5)
    bend, rings = mm(3.0), []
    layers = [(HALF - bend * (1 - math.cos(a)), bend * (1 - math.sin(a))) for a in (math.pi / 2 * k / 3 for k in range(4))]
    for x, inset in layers + [(-x, i) for x, i in reversed(layers)]:
        moved = [(y + inset if y == front else y, z, r) for y, z, r in line]
        rings.append([(x, y, z) for y, z in mesh.fillet(moved, 0.0, 5, steps=steps)])
    mesh.loft(bm, rings)


def _room(bm):
    y0, _ = _at(77.5, 0, HALF)
    mesh.box(bm, (-PLATE_IN, y0 + WEB, Z(330)), (PLATE_IN, y0 + mm(50), Z(170)))


def _holes(bm):
    row, r = HOLE
    y0, _ = _at(77.5, 0, HALF)
    mesh.lathe(bm, [(-mm(6), r), (mm(6), r)], (0, y0, Z(row)), (0, 1, 0), 28)
    for s in (1, -1):
        across(bm, PIN[1:], mm(2.7), s * mm(20), s * (HALF + mm(3)), 18)


def _pin(bm):
    across(bm, PIN[1:], mm(2.5), -HALF + mm(0.35), HALF - mm(0.35), 18)


def _rods(bm):
    x0, x1, z0, z1 = RODS
    web = _at(77.5, 0, HALF)[0]
    y0, y1 = web - ROD_LENGTH, web + mm(1.0)
    a, b, deep = ROD_NOTCH
    n0, n1 = PIN[1] - b, PIN[1] - a
    side = [(y0, z0), (y0, z1), (n0, z1), (n0 + mm(0.4), z1 - deep), (n1 - mm(0.4), z1 - deep), (n1, z1), (y1, z1), (y1, z0)]
    for s in (1, -1):
        lo, hi = sorted((s * x0, s * x1))
        mesh.prism(bm, side, lo, hi)


def _path():
    """Points along the near arm and half way over the cross piece, each with its direction."""
    flat = [Vector((ARM, *p)) for p in mesh.fillet([(*_at(c, r), mm(k)) for c, r, k in LINE], 0.0, 8, closed=False)]
    end, before = flat[-1], flat[-2]
    on = (end - before).normalized()
    corner = end  # where the arm's line meets the cross piece's
    start = corner - on * CORNER
    keep = [p for p in flat if (p - corner).dot(on) < -CORNER * 1.05]
    centre = start - Vector((CORNER, 0, 0))
    turn = [centre + Vector((CORNER, 0, 0)) * math.cos(a) + on * CORNER * math.sin(a) for a in (math.pi / 2 * k / 6 for k in range(7))]
    return keep + turn, on


def _ring(p, t, high, deep, thick, square):
    """A section of the wire, round or beaten flat. `high` is square to the wire, in the plane it is bent in."""
    out = []
    side = high.cross(t).normalized()
    for k in range(SIDES):
        a = 2 * math.pi * (k + 0.5) / SIDES
        c, s = math.cos(a), math.sin(a)
        n = 2 + 6 * square
        r = (abs(c) ** n + abs(s) ** n) ** (-1 / n)
        out.append(p + high * deep * r * s + side * thick * r * c)
    return out


def _wire(bm):
    x = Vector((1, 0, 0))
    line, on = _path()
    rings = []
    blade = [(Vector((ARM, *_at(c, r))), mm(d), mm(t)) for c, r, d, t in BLADE]
    for i, (p, deep, thick) in enumerate(blade):
        t = Vector((0, 0, 1))
        high = t.cross(x).normalized()
        rings.append(_ring(p, t, high, deep, thick, max(0.0, (deep - WIRE) / mm(2.2))))
    flat_high = on.cross(x).normalized()
    for i, p in enumerate(line):
        a, b = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        t = (b - a).normalized()
        if i == len(line) - 1:
            t = -x
        high = flat_high if abs(t.x) > 1e-4 else t.cross(x).normalized()
        rings.append(_ring(p, t, high, WIRE, WIRE, 0.0))
    far = [[Vector((-v.x, v.y, v.z)) for v in ring] for ring in reversed(rings)]
    mesh.loft(bm, rings + far)


def build():
    bracket = made("StockSlide", fuse(_plates, _rods), shading.STEEL, 0.3, PIN, angle=50, segments=1, first=(_room,), cut=_holes)
    made("StockPin", _pin, shading.PINS, 0.3, PIN, angle=60, segments=1, parent=bracket)
    butt = made("StockButt", _wire, shading.STEEL, 0.2, PIN, 179, segments=1, parent=bracket)
    butt.data.set_sharp_from_angle(angle=math.radians(50.0))


def reach():
    """How far behind the pin the butt reaches once it is turned out."""
    a = math.radians(frame.BUTT_TURN)
    line, _ = _path()
    return max((p.z - PIN[2]) * math.sin(a) + (p.y - PIN[1]) * math.cos(a) for p in line) + WIRE
