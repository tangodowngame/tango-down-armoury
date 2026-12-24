"""Shapes the pistols share, with every position and size an argument. Metres in the master
frame: muzzle -Y, up +Z, left +X; a side view point is (y, z)."""
import math

import bmesh
import bpy

from .. import scene
from ..maker import TURNED, Maker, points
from ..mesh import mm_ as mm

__all__ = ["TURNED", "Maker", "attach", "fine_cut", "fuse", "mm", "plan", "points"]


def attach(child, parent):
    """Parent a made part to another, leaving it where it stands."""
    scene._parent(child, parent, scene.world(child))
    return child


def plan(y_front, y_back, half, r_front, r_back, z, corner=4):
    """A level ring with rounded corners, for lofting grips and magazines. `z` is a height, or a
    function of y for a sloping ring."""
    height = z if callable(z) else lambda y: z
    pts = []
    for cx, cy, r, start in ((half - r_back, y_back - r_back, r_back, 0),
                             (-half + r_back, y_back - r_back, r_back, 90),
                             (-half + r_front, y_front + r_front, r_front, 180),
                             (half - r_front, y_front + r_front, r_front, 270)):
        for i in range(corner + 1):
            a = math.radians(start + 90 * i / corner)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return [(x, y, height(y)) for x, y in pts]


def _evaluated(ob):
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    return bpy.data.meshes.new_from_object(ob.evaluated_get(deps), depsgraph=deps)


def fuse(*shapes):
    """One part builder from several closed shapes that overlap, joined one at a time: surer than
    leaving a Boolean to untangle them all in one mesh."""
    def build(bm):
        whole = None
        for shape in shapes:
            me = scene._mesh("_fuse", shape, (0.0, 0.0, 0.0))
            ob = bpy.data.objects.new("_fuse", me)
            bpy.context.scene.collection.objects.link(ob)
            if whole is None:
                whole = ob
                continue
            mod = whole.modifiers.new("Join", "BOOLEAN")
            mod.operation, mod.solver, mod.object = "UNION", "EXACT", ob
            joined = _evaluated(whole)
            whole.modifiers.clear()
            old, whole.data = whole.data, joined
            for data in (me, old):
                bpy.data.meshes.remove(data)
        bm.from_mesh(whole.data)
        bpy.data.meshes.remove(whole.data)
    return build


def fine_cut(ob, build):
    """Cuts too fine to bevel (serrations), taken out of a finished part after its bevel. Their
    walls are flat shaded so that each groove keeps its edges. The part's modifiers are applied."""
    origin = scene.world(ob)
    me = scene._mesh(scene.CUT_PREFIX + ob.name + "_Fine", build, origin)
    for p in me.polygons:
        p.use_smooth = False
    cutter = bpy.data.objects.new(me.name, me)
    bpy.data.collections[scene.CUTTERS].objects.link(cutter)
    scene._parent(cutter, ob, origin)
    ob.modifiers.remove(ob.modifiers["WeightedNormal"])
    cut = ob.modifiers.new("Fine", "BOOLEAN")
    cut.operation, cut.solver, cut.object = "DIFFERENCE", "EXACT", cutter
    whole, old, name = _evaluated(ob), ob.data, ob.data.name
    bm = bmesh.new()
    bm.from_mesh(whole)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=mm(0.02))
    bm.to_mesh(whole)
    bm.free()
    ob.modifiers.clear()
    ob.data = whole
    bpy.data.meshes.remove(old)
    whole.name = name
    bpy.data.objects.remove(cutter)
    bpy.data.meshes.remove(me)
    normals = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
    normals.mode, normals.weight, normals.keep_sharp = "FACE_AREA", 50, True
    return ob
