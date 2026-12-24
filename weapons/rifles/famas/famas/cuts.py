"""Cutters the housings share."""
from mathutils import Vector

from weapon_kit import mesh

from .frame import P, Y, Z, mm


def chamfer(bm, a, b, front, rear):
    """Takes the corner off both sides along the gun outside the line from a to b, each (half
    width in mm, row); front and rear are the picture columns where it ends, at a and at b."""
    pa, pb = Vector((mm(a[0]), Z(a[1]))), Vector((mm(b[0]), Z(b[1])))
    d = (pb - pa).normalized()
    n = Vector((-d.y, d.x))
    n = n if n.x > 0 else -n
    span = (pb - pa).length

    def ring(cols):
        ya, yb = Y(cols[0]), Y(cols[1])
        out = []
        for along, up in ((-mm(8), 0), (span + mm(8), 0), (span + mm(8), mm(14)), (-mm(8), mm(14))):
            p = pa + d * along + n * up
            out.append((p.x, ya + (yb - ya) * along / span, p.y))
        return out
    r0, r1 = ring(front), ring(rear)
    for s in (1, -1):
        rings = [[(s * x, y, z) for x, y, z in r] for r in (r0, r1)]
        mesh.loft(bm, rings)


def ring_groove(bm, side, x, at, r0, r1, depth):
    mesh.lathe(bm, [(-depth, r0), (-depth, r1), (mm(2), r1), (mm(2), r0)],
               (side * x, *P(*at)), (side, 0, 0), 24, closed=True)


def dish(bm, side, x, at, r, depth, segs=24, past=mm(2)):
    mesh.lathe(bm, [(-depth, 0), (-depth, r - mm(0.6)), (0, r), (past, r), (past, 0)],
               (side * x, *P(*at)), (side, 0, 0), segs)
