"""A part drawn as its side view, with a height at every point of its contour lines."""
import math

from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from weapon_kit import mesh
from weapon_kit.shapes import inside

from .frame import P, mm, px, raw


class Edge:
    """A closed outline of (col, row, inner col, inner row, x, drop) points. The side runs from x
    at the inner point round to x - drop at the outline."""

    def __init__(self, points, steps=3):
        self.steps = steps
        self.at = [Vector(P(*p[:2])) for p in points]
        self.to = [Vector(P(*p[2:4])) for p in points]
        self.x = [mm(p[4]) for p in points]
        self.drop = [mm(p[5]) for p in points]

    def rings(self):
        for k in range(self.steps + 1):
            a = math.pi / 2 * k / self.steps
            yield [(x - d * (1 - math.sin(a)), *p.lerp(q, 1 - math.cos(a)))
                   for p, q, x, d in zip(self.at, self.to, self.x, self.drop)]


def inset(points, outwards=1.0):
    """(col, row, x, reach in mm, drop) to an Edge's points, each reaching straight in."""
    n = len(points)
    turn = sum(points[i - 1][0] * points[i][1] - points[i][0] * points[i - 1][1] for i in range(n))
    side = outwards * (1.0 if turn > 0 else -1.0)
    out = []
    for i, (c, r, x, reach, drop) in enumerate(points):
        a, b = points[i - 1], points[(i + 1) % n]
        u = (Vector((c - a[0], r - a[1])).normalized() + Vector((b[0] - c, b[1] - r)).normalized()).normalized()
        k = side * mm(reach) / px(1)
        out.append((c, r, c - u.y * k, r + u.x * k, x, drop))
    return out


def surface(bm, edges, lines, side, back=None):
    """One side of the part: its rounded edges, then the face inside them, bent along `lines` of
    (col, row, x). `back` closes the part with a flat face; without it, returns the outer rings."""
    loops, outer = [], []
    for edge in edges:
        rings = [[bm.verts.new((side * x, y, z)) for x, y, z in ring] for ring in edge.rings()]
        for a, b in zip(rings, rings[1:]):
            _band(bm, a, b)
        loops.append(rings[-1])
        outer.append(rings[0])
    _face(bm, loops, lines, side)
    if back is not None:
        base = [[bm.verts.new((side * back, v.co.y, v.co.z)) for v in ring] for ring in outer]
        for a, b in zip(outer, base):
            _band(bm, a, b)
        _face(bm, base, (), side)
    return outer


def both(bm, edges, lines):
    """The whole part, the same on each side."""
    for a, b in zip(surface(bm, edges, lines, 1), surface(bm, edges, lines, -1)):
        _band(bm, a, b)


def _band(bm, a, b):
    for i in range(len(a)):
        j = (i + 1) % len(a)
        mesh._face(bm, (a[i], a[j], b[j], b[i]))


def _face(bm, loops, lines, side):
    verts, edges = [], []
    for loop in loops:
        n, start = len(loop), len(verts)
        verts += loop
        edges += [(start + i, start + (i + 1) % n) for i in range(n)]
    for line in lines:
        start = len(verts)
        verts += [bm.verts.new((side * mm(x), *P(c, r))) for c, r, x in line]
        edges += [(start + i, start + i + 1) for i in range(len(line) - 1)]
    flat = [Vector((v.co.y, v.co.z)) * 1000 for v in verts]
    co, _, faces, source, _, _ = delaunay_2d_cdt(flat, edges, [], 0, 1e-6)
    if len(co) != len(flat):
        seen = [tuple(round(c) for c in raw(p[0] / 1000, p[1] / 1000)) for p, s in zip(co, source) if len(s) != 1]
        raise ValueError("relief: lines cross or meet at %s" % seen[:6])
    shapes = [[(v.co.y, v.co.z) for v in loop] for loop in loops]
    for f in faces:
        c = sum((co[i] for i in f), Vector((0, 0))) / len(f) / 1000
        if inside(shapes[0], c) and not any(inside(s, c) for s in shapes[1:]):
            mesh._face(bm, [verts[source[i][0]] for i in f])
