import math

import bmesh
import bpy

from . import scene
from .mesh import mm_ as mm


def settle(ob, merge=mm(0.08), sharp=None, dissolve=True):
    """Apply the Boolean and clear the slivers it leaves where surfaces nearly meet, so that
    the bevel has whole faces to work on. sharp marks creases in place of the bevel.
    dissolve=False keeps every edge, for a mesh that is to be cut again."""
    mods = [(m, m.show_viewport) for m in ob.modifiers]
    for m, _ in mods:
        m.show_viewport = m.name == "Cut"
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(deps), preserve_all_data_layers=True,
                                         depsgraph=deps)
    for m, shown in mods:
        m.show_viewport = shown
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=merge)
    bmesh.ops.dissolve_degenerate(bm, dist=merge, edges=bm.edges)
    if dissolve:
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.4), verts=bm.verts,
                                 edges=bm.edges, delimit={"MATERIAL"})
    if sharp is not None:
        for e in bm.edges:
            e.smooth = e.is_manifold and e.calc_face_angle(math.pi) < math.radians(sharp)
    bm.to_mesh(me)
    bm.free()
    old, name = ob.data, ob.data.name
    ob.data = me
    bpy.data.meshes.remove(old)
    me.name = name
    ob.modifiers.remove(ob.modifiers["Cut"])
    if sharp is not None:
        ob.modifiers.remove(ob.modifiers["Bevel"])
    cutter = bpy.data.objects[scene.CUT_PREFIX + ob.name]
    data = cutter.data
    bpy.data.objects.remove(cutter)
    bpy.data.meshes.remove(data)
    return ob
