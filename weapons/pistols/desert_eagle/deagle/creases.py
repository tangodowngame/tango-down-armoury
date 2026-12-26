"""Hard edges for parts whose shapes have no bevel."""
import math

import bmesh

from .frame import mm


def crease(ob, angle):
    """Faces that meet at `angle` degrees or more keep a hard edge between them. `angle` may be a function of the
    edge's middle."""
    me = ob.data
    at = ob.matrix_world.translation
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.dissolve_degenerate(bm, dist=mm(0.04), edges=bm.edges)
    for e in bm.edges:
        limit = angle((e.verts[0].co + e.verts[1].co) / 2 + at) if callable(angle) else angle
        e.smooth = e.is_manifold and e.calc_face_angle(math.pi) < math.radians(limit)
    bm.to_mesh(me)
    bm.free()
