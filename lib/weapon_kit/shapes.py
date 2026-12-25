"""Shapes that parts of any gun are made from. Metres; a side view point is (y, z)."""
import math

import bmesh
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from . import mesh
from .mesh import mm_ as mm


def side_slab(bm, side, points, x0, x1, r=0.0, steps=1, segs=3):
    mesh.slab(bm, points, *sorted((side * x0, side * x1)), r, steps=steps, segs=segs)


def across(bm, at, r, x0, x1, segs=16, chamfer=0.0):
    """A pin along X, its x1 end chamfered."""
    s = 1 if x1 > x0 else -1
    n = abs(x1 - x0)
    prof = [(0, r), (n - chamfer, r)] + ([(n, r - chamfer)] if chamfer else [])
    mesh.lathe(bm, prof, (x0, *at), (s, 0, 0), segs)


def stud(bm, side, x, at, r, high, segs=10):
    """A low domed head standing on a side face."""
    mesh.lathe(bm, [(-mm(0.6), r), (high * 0.5, r), (high, r * 0.7)], (side * x, *at), (side, 0, 0), segs)


def turned(bm, line, z, segs=32, closed=False, x=0.0):
    """(y, radius) points turned about an axis along the rifle."""
    y0 = line[0][0]
    mesh.lathe(bm, [(y - y0, r) for y, r in line], (x, y0, z), (0, 1, 0), segs, closed=closed)


def crease(ob, angle=32.0):
    """Marks a turned part's steps sharp, in place of a bevel."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for e in bm.edges:
        e.smooth = e.is_manifold and e.calc_face_angle(math.pi) < math.radians(angle)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def oval(y, half, z0, z1, n=2.6, count=40, sides=None):
    """A superellipse standing across the rifle."""
    mid, reach = (z0 + z1) / 2, (z1 - z0) / 2
    out = []
    for i in range(count):
        a = 2 * math.pi * i / count
        c, s = math.cos(a), math.sin(a)
        out.append((math.copysign(abs(c) ** (2 / n), c) * half, y,
                    mid + math.copysign(abs(s) ** (2 / n), s) * reach))
    return out


def shell(bm, outer, inner):
    """A hollow loft: matching rings outside and inside, joined at both ends."""
    vo = [[bm.verts.new(p) for p in r] for r in outer]
    vi = [[bm.verts.new(p) for p in r] for r in inner]
    n = len(vo[0])
    for rings in (vo, vi, (vo[0], vi[0]), (vo[-1], vi[-1])):
        for a, b in zip(rings, rings[1:]):
            for i in range(n):
                j = (i + 1) % n
                mesh._face(bm, (a[i], a[j], b[j], b[i]))


def lerp_line(line, at):
    if at <= line[0][0]:
        return line[0][1]
    for (a, u), (b, v) in zip(line, line[1:]):
        if at <= b:
            return u + (v - u) * (at - a) / (b - a)
    return line[-1][1]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def inside(poly, p):
    x, y = p
    hit = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            hit = not hit
    return hit


def edge_distance(poly, p):
    p = Vector(p)
    best = 1e9
    for a, b in zip(poly, poly[1:] + poly[:1]):
        a, d = Vector(a), Vector(b) - Vector(a)
        t = max(0.0, min(1.0, (p - a).dot(d) / d.length_squared)) if d.length_squared else 0.0
        best = min(best, (p - a - d * t).length)
    return best


class Contour:
    """An outline of (y, z, corner radius, edge radius) points, its corners filleted and its long
    sides divided, with a direction into the wood at every point."""

    def __init__(self, points, into, segs=4, longest=mm(16)):
        flat = [p[:2] for p in points]
        steps = mesh.fillet_steps(flat, segs)
        line = mesh.fillet([p[:3] for p in points], 0.0, segs)
        edge = []
        for p, k in zip(points, steps):
            edge += [p[3]] * (k + 1 if p[2] > 0 and k else 1)
        assert len(edge) == len(line)
        self.at, self.edge = [], []
        for i, (a, r) in enumerate(zip(line, edge)):
            b, s = line[(i + 1) % len(line)], edge[(i + 1) % len(line)]
            n = max(1, math.ceil((Vector(b) - Vector(a)).length / longest))
            for k in range(n):
                self.at.append(tuple(Vector(a).lerp(Vector(b), k / n)))
                self.edge.append(r + (s - r) * k / n)
        moved = mesh.offset(self.at, into)
        self.dir = [(Vector(m) - Vector(p)) / abs(into) for p, m in zip(self.at, moved)]

    def ring(self, insets):
        return [tuple(Vector(p) + d * i) for p, d, i in zip(self.at, self.dir, insets)]


def board(bm, outer, holes, half, edge, grid, steps=2):
    """A sawn board with rounded edges and any thickness: `half(side, y, z)` is how far each side
    stands from the middle, `edge(side, y, z, r)` may change a rounding, `grid` is a list of
    (y, z) points inside the outline for the sides to bend at."""
    contours = [outer, *holes]
    walls = {}
    for side in (1, -1):
        rows, loops = [], []
        for c in contours:
            radii = [edge(side, *p, r) for p, r in zip(c.at, c.edge)]
            rings = []
            for k in range(steps + 1):
                a = math.pi / 2 * k / steps
                line = c.ring([r * (1 - math.cos(a)) for r in radii])
                rings.append([bm.verts.new((side * (half(side, *p) - r * (1 - math.sin(a))), *p))
                              for p, r in zip(line, radii)])
            n = len(c.at)
            for r0, r1 in zip(rings, rings[1:]):
                for i in range(n):
                    j = (i + 1) % n
                    mesh._face(bm, (r0[i], r0[j], r1[j], r1[i]))
            rows.append(rings)
            loops.append([(v.co.y, v.co.z) for v in rings[-1]])
        walls[side] = [r[0] for r in rows]
        _fill(bm, loops, [r[-1] for r in rows], grid, lambda p: (side * half(side, *p), *p))
    for a, b in zip(walls[1], walls[-1]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            mesh._face(bm, (a[i], a[j], b[j], b[i]))


def _fill(bm, loops, verts, grid, lift):
    flat = [p for loop in loops for p in loop]
    owned = [v for loop in verts for v in loop]
    edges, start = [], 0
    for loop in loops:
        n = len(loop)
        edges += [(start + i, start + (i + 1) % n) for i in range(n)]
        start += n

    def wood(p):
        return inside(loops[0], p) and not any(inside(h, p) for h in loops[1:])
    extra = [p for p in grid if wood(p) and min(edge_distance(q, p) for q in loops) > mm(1.2)]
    owned += [bm.verts.new(lift(p)) for p in extra]
    k = 1000.0
    co, _, faces, source, _, _ = delaunay_2d_cdt([Vector(p) * k for p in flat + extra], edges, [], 0,
                                                 1e-6)
    for f in faces:
        c = sum((co[i] for i in f), Vector((0, 0))) / len(f) / k
        if wood(c):
            mesh._face(bm, [owned[source[i][0]] for i in f])
