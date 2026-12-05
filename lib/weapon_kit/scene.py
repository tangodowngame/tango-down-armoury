import math

import bmesh
import bpy

CUT_PREFIX = "CUT_"
CUTTERS = "Cutters"
_root = None


def reset(root, collections, sources):
    global _root
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    ob = bpy.data.objects.new(root, None)
    ob.empty_display_type = "ARROWS"
    ob.empty_display_size = 0.05
    scene.collection.objects.link(ob)
    for name in collections:
        col = bpy.data.collections.new(name)
        scene.collection.children.link(col)
    cutters = bpy.data.collections[CUTTERS]
    cutters.hide_render = True
    cutters.hide_viewport = True
    sources()
    _root = root
    return ob


def _mesh(name, build, origin):
    bm = bmesh.new()
    build(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.translate(bm, verts=bm.verts, vec=tuple(-c for c in origin))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def part(name, collection, build, material, origin=(0.0, 0.0, 0.0), parent=None):
    me = _mesh(name, build, origin)
    for m in [material] if isinstance(material, str) else material:
        me.materials.append(bpy.data.materials[m])
    ob = bpy.data.objects.new(name, me)
    bpy.data.collections[collection].objects.link(ob)
    _parent(ob, parent or bpy.data.objects[_root], origin)
    return ob


def world(ob):
    x = y = z = 0.0
    while ob is not None:
        x, y, z = x + ob.location.x, y + ob.location.y, z + ob.location.z
        ob = ob.parent
    return (x, y, z)


def _parent(ob, parent, origin):
    ob.parent = parent
    ob.matrix_parent_inverse.identity()
    ob.location = tuple(o - p for o, p in zip(origin, world(parent)))


def finish(ob, width, segments=2, angle=30.0, cut=None):
    if cut is not None:
        origin = world(ob)
        me = _mesh(CUT_PREFIX + ob.name, cut, origin)
        c = bpy.data.objects.new(CUT_PREFIX + ob.name, me)
        bpy.data.collections[CUTTERS].objects.link(c)
        _parent(c, ob, origin)
        c.display_type = "WIRE"
        c.hide_render = True
        b = ob.modifiers.new("Cut", "BOOLEAN")
        b.operation, b.solver, b.object = "DIFFERENCE", "EXACT", c
        b.use_self = True
        b.use_hole_tolerant = True
    weld = ob.modifiers.new("Weld", "WELD")
    weld.merge_threshold = 1e-5
    bev = ob.modifiers.new("Bevel", "BEVEL")
    bev.width = width
    bev.segments = segments
    bev.limit_method = "ANGLE"
    bev.angle_limit = math.radians(angle)
    bev.use_clamp_overlap = True
    bev.harden_normals = True
    bev.miter_outer = "MITER_ARC"
    bev.profile = 0.5
    wn = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
    wn.mode, wn.weight, wn.keep_sharp = "FACE_AREA", 50, True
    return ob
