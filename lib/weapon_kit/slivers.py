"""Clears the tiny faces a bevel leaves at sharp corners."""
import bmesh
import bpy

from .mesh import mm_ as mm


def clear(ob, dist=mm(0.03)):
    """Applies the part's modifiers, then merges whatever lies closer than `dist`."""
    ob.modifiers.remove(ob.modifiers["WeightedNormal"])
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(deps), depsgraph=deps)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bmesh.ops.dissolve_degenerate(bm, dist=dist, edges=bm.edges)
    bm.to_mesh(me)
    bm.free()
    old, name = ob.data, ob.data.name
    ob.modifiers.clear()
    ob.data = me
    bpy.data.meshes.remove(old)
    me.name = name
    normals = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
    normals.mode, normals.weight, normals.keep_sharp = "FACE_AREA", 50, True
    return ob
