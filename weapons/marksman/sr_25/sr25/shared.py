"""Shapes taken from the M16 family, whose stock, selector and charging handle this rifle shares."""
import math

import bmesh
import bpy

from m4 import fitted_parts
from m4 import frame as m4_frame

M4_BORE = m4_frame.BORE_Z


def fitted(name, shift, turn=None):
    """A builder that copies one of the M4's fitted parts, moved by `shift`."""
    verts, faces = fitted_parts.PARTS[name]

    def build(bm):
        new = [bm.verts.new(tuple(a + b for a, b in zip(v, shift))) for v in verts]
        bm.verts.ensure_lookup_table()
        seen = set()
        for f in faces:
            key = frozenset(f)
            if key not in seen and len(key) == len(f):
                seen.add(key)
                bm.faces.new([new[i] for i in f]).smooth = True
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    return build


def tidy(ob, angle=35.0, dist=2e-5):
    """Clears the fitted mesh's slivers and marks its creases."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bmesh.ops.dissolve_degenerate(bm, dist=dist, edges=bm.edges)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    ob.data.set_sharp_from_angle(angle=math.radians(angle))
    ob.modifiers.clear()
    bpy.context.view_layer.update()
    return ob
