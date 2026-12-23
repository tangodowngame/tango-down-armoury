import math

import bmesh
import bpy
from mathutils import Vector

from weapon_kit.scene import _parent, world


def islands(bm):
    seen = set()
    for start in bm.verts:
        if start in seen:
            continue
        stack, isl = [start], []
        seen.add(start)
        while stack:
            v = stack.pop()
            isl.append(v)
            for e in v.link_edges:
                o = e.other_vert(v)
                if o not in seen:
                    seen.add(o)
                    stack.append(o)
        yield isl


def copy(source, name, collection, shift=(0.0, 0.0, 0.0), parent=None, edit=None):
    """A real copy of a finished part; `edit` works on it in the master frame, unshifted."""
    src = bpy.data.objects[source]
    here = Vector(world(src))
    bm = bmesh.new()
    bm.from_mesh(src.data)
    bmesh.ops.translate(bm, verts=bm.verts, vec=here)
    if edit:
        edit(bm)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in src.data.materials:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    origin = here + Vector(shift)
    for v in me.vertices:
        v.co -= here
    bpy.data.collections[collection].objects.link(ob)
    _parent(ob, parent or src.parent, tuple(origin))
    return ob


def smooth(ob, degrees=35.0):
    me = ob.data
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(degrees))
    return ob
