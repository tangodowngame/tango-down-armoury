"""Shapes this gun's parts share."""
from weapon_kit import mesh
from weapon_kit.mesh import mm_ as mm


def block(bm, frame, c0, c1, r0, r1, x0, x1, r=mm(0.8), corner=0.0, steps=1):
    """A block between two columns and two rows of a side picture (r0 the upper)."""
    side = [(*frame.P(c, w), mm(corner)) for c, w in ((c0, r0), (c1, r0), (c1, r1), (c0, r1))]
    mesh.slab(bm, side, *sorted((x0, x1)), r, steps=steps)


def hole(bm, frame, c0, c1, r0, r1, x0, x1):
    y0, y1 = sorted((frame.Y(c0), frame.Y(c1)))
    mesh.box(bm, (min(x0, x1), y0, frame.Z(r1)), (max(x0, x1), y1, frame.Z(r0)))


def along(bm, frame, c0, c1, x, z, r, segs=10):
    """A rod along the gun between two columns."""
    mesh.cylinder(bm, (x, frame.Y(c0), z), (x, frame.Y(c1), z), r, segs)


def rod_barrels(bm, frame, spans, x, z, r, segs=10):
    """A hinge's rolled knuckles."""
    for c0, c1 in spans:
        along(bm, frame, c0, c1, x, z, r, segs)
