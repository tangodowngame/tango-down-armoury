import math

import bmesh
import bpy

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, mm
from .shading import material

STEEL = material("Steel")
WIRE_R = mm(2.4)
ARM_X = mm(9.5)

ARM = [(1222, 104), (1226, 74), (1214, 44), (1186, 32), (1000, 36), (720, 47), (400, 55),
       (240, 57), (166, 58, mm(6.5)), (166, 358, mm(5.5)), (37, 358, mm(5.5)), (37, 142)]
OVER_ROW = 100
OVER_R = mm(4.2)
HUB = [(1204, 76), (1246, 76), (1262, 150), (1240, 182), (1214, 168), (1204, 110)]
HUB_HALF = mm(7.6)

FOLDED = 0.0
OPEN_DROOP = 8.5

BEND_R = mm(4.5)


def _side(side):
    pts = mesh.fillet([(*P(c, r), *rest) for c, r, *rest in ARM], BEND_R, segs=3,
                      closed=False)
    path = [(side * ARM_X, y, z) for y, z in pts]
    path[0] = (side * ARM_X * 0.6, *path[0][1:])
    return path


def _over():
    y, z_leg = P(*ARM[-1][:2])
    z_top = P(ARM[-1][0], OVER_ROW)[1]
    arc = mesh.fillet([(ARM_X, z_leg), (ARM_X, z_top), (-ARM_X, z_top), (-ARM_X, z_leg)],
                      OVER_R, segs=4, closed=False)
    return [(x, y, z) for x, z in arc]


def wire_path():
    near = _side(1)
    far = _side(-1)[::-1]
    return near[:-1] + _over() + far[1:]


def _stock(bm):
    mesh.sweep(bm, wire_path(), WIRE_R, 8)
    hub = mesh.fillet([P(c, r) for c, r in HUB], mm(3))
    mesh.slab(bm, hub, -HUB_HALF, HUB_HALF, mm(1.0), steps=2)


def build():
    s = part("VZ61_Stock", "Stock", _stock, STEEL, origin=(0.0, *frame.HINGE))
    finish(s, mm(0.4), angle=50)
    return s


def _run_angle():
    (y0, z0), (y1, z1) = P(1000, 36), P(400, 55)
    return math.atan2(z1 - z0, y1 - y0)


def open_angle():
    want = math.atan2(-math.sin(math.radians(OPEN_DROOP)), math.cos(math.radians(OPEN_DROOP)))
    return round(math.degrees(want - _run_angle()) % 360.0 - 360.0, 2)


def set_position(name, degrees=None):
    ob = bpy.data.objects["VZ61_Stock"]
    ob.rotation_mode = "XYZ"
    if degrees is None:
        degrees = FOLDED if name == "folded" else open_angle()
    ob.rotation_euler.x = math.radians(degrees)
    bpy.context.view_layer.update()


def clearance(others, steps=36):
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()

    def tree(ob):
        bm = bmesh.new()
        bm.from_object(ob, dg)
        bm.transform(ob.matrix_world)
        t = BVHTree.FromBMesh(bm)
        verts = [v.co.copy() for v in bm.verts]
        bm.free()
        return t, verts

    fixed = [tree(ob)[0] for ob in others]
    out = []
    end = open_angle()
    for k in range(steps + 1):
        deg = end * k / steps
        set_position("folded", deg)
        dg = bpy.context.evaluated_depsgraph_get()
        st, verts = tree(bpy.data.objects["VZ61_Stock"])
        hits = [ob.name for ob, t in zip(others, fixed) if st.overlap(t)]
        near = min((t.find_nearest(v)[3] for t in fixed for v in verts
                    if t.find_nearest(v)[0] is not None), default=1.0)
        out.append((round(deg, 1), hits, near))
    set_position("folded")
    return out
