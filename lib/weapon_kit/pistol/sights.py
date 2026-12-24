"""Iron sights that stand on a slide."""
from .. import mesh
from ..mesh import mm_ as mm


def block(bm, outline, half, r=mm(0.4)):
    """A sight's side view, (y, z, radius) points, given its width."""
    mesh.slab(bm, outline, -half, half, r, steps=1)


def notch(bm, y0, y1, z_floor, half, z_top):
    mesh.box(bm, (-half, y0, z_floor), (half, y1, z_top))
