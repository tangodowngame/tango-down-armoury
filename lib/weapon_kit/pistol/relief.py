"""A part drawn as its side view, with a height at every point of its contour lines. Points are
picture columns and rows of a gun's Frame; half widths, reaches and drops are in mm."""
import math

from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from .. import mesh
from ..mesh import mm_ as mm
from ..shapes import inside


def spline(pts, steps=2):
    """A smooth line through points of any number of values, its last point included."""
    out = []
    for i in range(len(pts) - 1):
        a, b, c, d = (pts[max(0, min(len(pts) - 1, k))] for k in (i - 1, i, i + 1, i + 2))
        for s in range(steps):
            t = s / steps
            out.append(tuple(0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - u) * t ** 2
                                    + (3 * q - p - 3 * r + u) * t ** 3) for p, q, r, u in zip(a, b, c, d)))
    return out + [tuple(pts[-1])]


class Relief:
    """`frame` maps the picture into metres."""

    def __init__(self, frame):
        self.frame = frame

    def inset(self, points, outwards=1.0):
        """(col, row, x, reach, drop) to an edge's points, each reaching straight in; a point of
        six values is one already."""
        n = len(points)
        turn = sum(points[i - 1][0] * points[i][1] - points[i][0] * points[i - 1][1] for i in range(n))
        side = outwards * (1.0 if turn > 0 else -1.0)
        out = []
        for i, p in enumerate(points):
            if len(p) == 6:
                out.append(p)
                continue
            c, r, x, reach, drop = p
            a, b = points[i - 1], points[(i + 1) % n]
            u = (Vector((c - a[0], r - a[1])).normalized() + Vector((b[0] - c, b[1] - r)).normalized()).normalized()
            k = side * mm(reach) / self.frame.px(1)
            out.append((c, r, c - u.y * k, r + u.x * k, x, drop))
        return out

    def edge(self, points, steps=3, outwards=1.0):
        """A closed outline of (col, row, inner col, inner row, x, drop) points, as the rings that
        round it over from x - drop at the outline to x at the inner point."""
        points = self.inset(points, outwards)
        rings = []
        for k in range(steps + 1):
            a = math.pi / 2 * k / steps
            ring = []
            for c, r, c1, r1, x, drop in points:
                p, q = Vector(self.frame.P(c, r)), Vector(self.frame.P(c1, r1))
                ring.append((mm(x - drop * (1 - math.sin(a))), *p.lerp(q, 1 - math.cos(a))))
            rings.append(ring)
        return rings

    def both(self, bm, edges, lines=()):
        """The whole part, the same on each side: its rounded edges, and the faces inside them
        bent along `lines` of (col, row, x)."""
        for a, b in zip(self._side(bm, edges, lines, 1), self._side(bm, edges, lines, -1)):
            _band(bm, a, b)

    def one(self, bm, edges, lines, side, back):
        """One side alone, such as a grip, closed behind by a flat face `back` mm from the middle."""
        outer = self._side(bm, edges, lines, side)
        base = [[bm.verts.new((side * mm(back), v.co.y, v.co.z)) for v in ring] for ring in outer]
        for a, b in zip(outer, base):
            _band(bm, a, b)
        self._face(bm, base, (), side)

    def _side(self, bm, edges, lines, side):
        loops, outer = [], []
        for edge in edges:
            rings = [[bm.verts.new((side * x, y, z)) for x, y, z in ring] for ring in edge]
            for a, b in zip(rings, rings[1:]):
                _band(bm, a, b)
            loops.append(rings[-1])
            outer.append(rings[0])
        self._face(bm, loops, lines, side)
        return outer

    def _face(self, bm, loops, lines, side):
        verts, edges = [], []
        for loop in loops:
            n, start = len(loop), len(verts)
            verts += loop
            edges += [(start + i, start + (i + 1) % n) for i in range(n)]
        for line in lines:
            start = len(verts)
            verts += [bm.verts.new((side * mm(x), *self.frame.P(c, r))) for c, r, x in line]
            edges += [(start + i, start + i + 1) for i in range(len(line) - 1)]
        flat = [Vector((v.co.y, v.co.z)) * 1000 for v in verts]
        co, _, faces, source, _, _ = delaunay_2d_cdt(flat, edges, [], 0, 1e-6)
        if len(co) != len(flat):
            f = self.frame
            seen = [(round(f.grip_col + p[0] / 1000 / f.px(1)), round(f.grip_row - p[1] / 1000 / f.px(1)))
                    for p, s in zip(co, source) if len(s) != 1]
            raise ValueError("relief: lines cross or meet at (column, row) %s" % seen[:6])
        shapes = [[(v.co.y, v.co.z) for v in loop] for loop in loops]
        for f in faces:
            c = sum((co[i] for i in f), Vector((0, 0))) / len(f) / 1000
            if inside(shapes[0], c) and not any(inside(s, c) for s in shapes[1:]):
                mesh._face(bm, [verts[source[i][0]] for i in f])


def _band(bm, a, b):
    for i in range(len(a)):
        j = (i + 1) % len(a)
        mesh._face(bm, (a[i], a[j], b[j], b[i]))
