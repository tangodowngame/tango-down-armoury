"""Shapes the M249's parts share."""
from weapon_kit import mesh
from weapon_kit.mesh import mm_ as mm

from .frame import K, pts


def side_slab(bm, side, points, x0, x1, r=mm(0.6), steps=1):
    """A plate of K's points standing on one side of the gun, from x0 out to x1."""
    mesh.slab(bm, pts(points), *sorted((side * x0, side * x1)), r, steps=steps)


def stud(bm, side, x, col, row, r, out=mm(1.6), segs=14, seat=mm(2.5), hole=0.0):
    """A pin or rivet head: r in K's pixels."""
    r, e = K.px(r), mm(0.5)
    line = [(-seat, r), (out - e, r), (out, r - e)]
    line += [(out, K.px(hole)), (-mm(1.3), K.px(hole))] if hole else []
    mesh.lathe(bm, line, (side * x, *K.P(col, row)), (side, 0, 0), segs)


def along(bm, row, line, segs=24, bore=None, x=0.0):
    """A part turned about a line along the gun: (col, radius in mm) from the rear."""
    c0 = line[0][0]
    profile = [(K.px(c - c0), mm(r)) for c, r in line]
    if bore is None:
        profile = [(profile[0][0], 0.0)] + profile + ([(profile[-1][0], 0.0)] if line[-1][1] else [])
    else:
        profile = [(profile[0][0], bore)] + profile + [(profile[-1][0], bore)]
    mesh.lathe(bm, profile, (x, K.Y(c0), K.Z(row)), (0, -1, 0), segs, closed=bore is not None)


def across(bm, col, row, r, x0, x1, segs=16, hole=None):
    """A tube or pin across the gun, r and hole in K's pixels."""
    y, z = K.P(col, row)
    mesh.cylinder(bm, (x0, y, z), (x1, y, z), K.px(r), segs, K.px(hole) if hole else None)


def block(bm, c0, c1, r0, r1, x0, x1, r=mm(0.8), steps=1):
    """A block between two columns and two rows (r0 the upper)."""
    mesh.slab(bm, pts([(c0, r0, 0), (c1, r0, 0), (c1, r1, 0), (c0, r1, 0)]), x0, x1, r, steps=steps)


def hole(bm, c0, c1, r0, r1, x0, x1):
    y0, y1 = sorted((K.Y(c0), K.Y(c1)))
    mesh.box(bm, (x0, y0, K.Z(r1)), (x1, y1, K.Z(r0)))
