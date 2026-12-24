"""A pistol's handle and its bolt-on panels."""
import bmesh

from .. import mesh
from . import plan


def handle(bm, stations, corner=5):
    """stations, from the top: (z, y of the front strap, y of the back strap, half width, front
    corner radius, back corner radius)."""
    mesh.loft(bm, [plan(front, back, half, rf, rb, z, corner)
                   for z, front, back, half, rf, rb in stations])


def panel(bm, outline, side, x_in, x_out, r, steps=2, segs=2):
    """One side's panel of (y, z, radius) points, its outer edge rounded by r. The long concave
    face is triangulated so that a baked relief shows no crease."""
    lo, hi = sorted((side * x_in, side * x_out))
    mesh.slab(bm, outline, lo, hi, r, steps=steps, segs=segs)
    bm.normal_update()
    faces = [f for f in bm.faces if len(f.verts) > 8 and abs(f.normal.x) > 0.999]
    bmesh.ops.triangulate(bm, faces=faces, quad_method="BEAUTY", ngon_method="BEAUTY")
