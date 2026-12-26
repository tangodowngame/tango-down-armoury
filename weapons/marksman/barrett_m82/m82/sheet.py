"""Folded sheet steel: a section line across the rifle, given a thickness and drawn out along it."""
from mathutils import Vector

from weapon_kit import mesh

from .frame import Z, mm


def path(half, radius, segs=3):
    """The whole section line as (x, z), left lip to right lip, its bends filleted."""
    line = [(mm(x), Z(r)) for x, r in half]
    line = line[::-1] + [(-x, z) for x, z in line]
    return mesh.fillet([(*p, mm(radius)) for p in line], 0.0, segs=segs, closed=False)


def inward(line, t):
    """The same line moved towards the middle of the section by t."""
    p = [Vector(q) for q in line]
    mid = sum(p, Vector((0, 0))) / len(p)
    out = []
    for i, q in enumerate(p):
        dirs = [(b - a).normalized() for a, b in zip(p[max(i - 1, 0):i + 1], p[max(i - 1, 0) + 1:i + 2])]
        norms = [Vector((-d.y, d.x)) for d in dirs]
        n = sum(norms, Vector((0, 0))).normalized()
        if n.dot(mid - q) < 0:
            n, norms = -n, [-m for m in norms]
        out.append(tuple(q + n * (t / max(0.5, n.dot(norms[0])))))
    return out


def folded(bm, half, radius, t, y0, y1, segs=3):
    line = path(half, radius, segs)
    mesh.extrude_y(bm, line + inward(line, t)[::-1], y0, y1)


def plug(bm, half, radius, inset, y0, y1, segs=3):
    """A solid plate that fills the section, `inset` inside its outer face."""
    mesh.extrude_y(bm, inward(path(half, radius, segs), inset), y0, y1)
