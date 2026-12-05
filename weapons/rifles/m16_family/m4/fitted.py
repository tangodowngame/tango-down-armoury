import math

import bmesh
import bpy
from mathutils import Vector

from . import fitted_parts, frame


def _stock_y(y):
    pad0, butt = 281.2, 307.0
    front, to_front, to_butt = 127.5, 53.4, frame.BUTT_Y * 1000
    if y >= pad0:
        return y - butt + to_butt
    pad = to_butt - (butt - pad0)
    return to_front + (y - front) * (pad - to_front) / (pad0 - front)


def _tube_y(y):
    nut = frame.RECEIVER_REAR_Y * 1000
    return nut + (y - nut) * (168.0 / 159.8)


POST = {"M4_StockSlide": _stock_y, "M4_ReceiverExtension": _tube_y}
ORIGINS = {"M4_ForwardAssist": (-0.0245, 0.0250, 0.0645),
           "M4_BoltCatch": (0.0153, -0.0717, 0.0400),
           "M4_PortCover": (-0.0197, -0.1020, 0.0587)}


def _mesh_from(data, origin, name, post=None):
    src_verts, polys = data
    verts = []
    for v in src_verts:
        co = Vector(v)
        if post:
            co.y = post(co.y * 1000) / 1000
        verts.append(tuple(co[i] - origin[i] for i in range(3)))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], [list(p) for p in polys])
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(35.0))
    return me


def swap(names):
    from weapon_kit.scene import world
    for name in names:
        ob = bpy.data.objects[name]
        data = fitted_parts.PARTS.get(name)
        if not data or not data[1]:
            print("FITTED nothing for", name)
            continue
        if name in ORIGINS:
            here = world(ob)
            ob.location = tuple(ob.location[i] + ORIGINS[name][i] - here[i]
                                for i in range(3))
        old = ob.data
        me = _mesh_from(data, world(ob), name, POST.get(name))
        for m in old.materials:
            me.materials.append(m)
        ob.data = me
        bpy.data.meshes.remove(old)
        for mod in list(ob.modifiers):
            if mod.type == "BOOLEAN" and mod.object is not None:
                bpy.data.objects.remove(mod.object)
            ob.modifiers.remove(mod)


TRIM = {"M4_CarryHandle": 1.0}
SETTLE = {"M4_SlingLoop": (0.0, -0.004, 0.020)}


def trim():
    for name, d in SETTLE.items():
        ob = bpy.data.objects[name]
        if not bpy.data.objects["M4_StockSlide"].modifiers.get("Bevel"):
            ob.location = tuple(ob.location[i] + d[i] for i in range(3))
    for name, angle in TRIM.items():
        ob = bpy.data.objects[name]
        if ob.modifiers.get("Bevel"):
            continue
        d = ob.modifiers.new("Planar", "DECIMATE")
        d.decimate_type = "DISSOLVE"
        d.angle_limit = math.radians(angle)
        d.delimit = {"SHARP"}


def report():
    return dict(fitted_parts.FIT_REPORT)
