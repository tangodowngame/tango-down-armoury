"""A thick board shaped by hand: each edge has its own rounding, deep and wide by different amounts,
and part of its outline may be grooved along its length."""
import math

from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.mesh import mm_ as mm
from weapon_kit.shapes import Contour, _fill

from .frame import P


EASE = mm(8)
SQUARE = mm(0.9)


class Edge:
    """An outline of (column, row, corner radius, depth, width) points, the last three in mm. A
    rounding starts `depth` in from the outline and `width` down from the board's side; a hand's
    work, it changes slowly from one to the next, but for the edges left nearly square."""

    def __init__(self, points, into, segs=5, longest=mm(16)):
        def contour(k):
            return Contour([(*P(p[0], p[1]), mm(p[2]), mm(p[k])) for p in points], mm(0.1) * into, segs, longest)
        self.shape = contour(3)
        self.at, self.dir = self.shape.at, self.shape.dir
        self.deep, self.wide = self._eased(self.shape.edge), self._eased(contour(4).edge)

    def _eased(self, sizes):
        along, s = [], 0.0
        for i, p in enumerate(self.at):
            s += math.dist(self.at[i - 1], p) if i else 0.0
            along.append(s)
        round_ = s + math.dist(self.at[-1], self.at[0])
        out = []
        for i, size in enumerate(sizes):
            total = weight = 0.0
            for j, other in enumerate(sizes):
                gap = abs(along[i] - along[j])
                # each point stands for the length of outline around it
                length = (along[(j + 1) % len(along)] - along[j - 1]) % round_
                w = math.exp(-(min(gap, round_ - gap) / EASE) ** 2) * length * (other > SQUARE)
                total, weight = total + other * w, weight + w
            out.append(total / weight if size > SQUARE else size)
        return out


def carve(bm, outer, holes, half, grid, steps=4, grooves=None):
    """`half(y, z)` is the board's half thickness. `grooves(y, z)` gives the depth of the grooves
    across the outline there, or None where it has none; `GROOVE` is their section."""
    edges = [outer, *holes]
    walls = {}
    for side in (1, -1):
        loops, inner = [], []
        for e in edges:
            rings = []
            for k in range(steps + 1):
                a = math.pi / 2 * k / steps
                line = e.shape.ring([d * (1 - math.cos(a)) for d in e.deep])
                rings.append([bm.verts.new((side * (half(*p) - w * (1 - math.sin(a))), *p))
                              for p, w in zip(line, e.wide)])
            n = len(e.at)
            for r0, r1 in zip(rings, rings[1:]):
                for i in range(n):
                    j = (i + 1) % n
                    mesh._face(bm, (r0[i], r0[j], r1[j], r1[i]))
            walls.setdefault(side, []).append(rings[0])
            loops.append([(v.co.y, v.co.z) for v in rings[-1]])
            inner.append(rings[-1])
        _fill(bm, loops, inner, grid, lambda p: (side * half(*p), *p))
    for e, a, b in zip(edges, walls[1], walls[-1]):
        across = [_grooved(bm, p, d, u, v, grooves) if grooves else [] for p, d, u, v in zip(e.at, e.dir, a, b)]
        for i in range(len(a)):
            j = (i + 1) % len(a)
            r0, r1 = [a[i], *across[i], b[i]], [a[j], *across[j], b[j]]
            if len(r0) == len(r1):
                for k in range(len(r0) - 1):
                    mesh._face(bm, (r0[k], r1[k], r1[k + 1], r0[k + 1]))
            else:
                mesh._face(bm, (*r0, *reversed(r1)))


# across one groove and its ridge: (part of the pitch, part of the depth)
GROOVE = ((0.26, 0.0), (0.50, 1.0), (0.74, 0.0))
COUNT = 9


def _grooved(bm, at, into, a, b, grooves):
    depth = grooves(*at)
    if depth is None:
        return []
    x0, x1 = a.co.x, b.co.x
    out = []
    for k in range(COUNT):
        for u, d in GROOVE:
            p = Vector(at) + into * depth * d
            out.append(bm.verts.new((x0 + (x1 - x0) * (k + u) / COUNT, *p)))
    return out
