import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

from weapon_kit import mesh
from weapon_kit.scene import part

from . import round556

mm = mesh.mm_

MESH = None
COLLECTION = "Mag_STANAG"

COLUMN_X = mm(4.0)
PITCH = mm(10.6)
TOP_Z = mm(26.6)
TOP_SIDE = -1
ROUND_BASE_Y = mm(13.8)
CAP_Z = 24.0
LEVEL = (6.9, -41.0, 14.6)
TOP_ARCS = (((-125.0, 125.0), 6), ((-60.0, 60.0), 4))
FOLLOWER_EMPTY = (0.0, 0.0, 0.0)
FOLLOWER_LOADED = (0.0, mm(-12.0), mm(-142.0))


def stack(k):
    return TOP_SIDE * COLUMN_X * (-1) ** k, TOP_Z - k * PITCH / 2


def top_rounds(brass, copper):
    def build(bm):
        for k, (arc, sides) in enumerate(TOP_ARCS):
            x, z = stack(k)
            round556.build(bm, (x, ROUND_BASE_Y, z), (0, -1, 0), (0, 0, 1), brass, copper,
                           sides=sides, arc=arc)
    return build


def turn(matrix):
    return matrix.to_3x3().to_4x4()


def built(build, matrix):
    def b(bm):
        with mesh.transformed(bm, turn(matrix)):
            build(bm)
    return b


def move(body, matrix):
    body.location = body.location + matrix.to_translation()


def follower(ob, matrix):
    r = matrix.to_3x3()
    ob["follower_empty"] = tuple(r @ Vector(FOLLOWER_EMPTY))
    ob["follower_loaded"] = tuple(r @ Vector(FOLLOWER_LOADED))
    ob.location = r @ Vector(FOLLOWER_LOADED)


def _level(verts):
    across, front, rear = LEVEL
    return [(x, y, CAP_Z) if z > CAP_Z and abs(x) < across and front < y < rear else (x, y, z)
            for x, y, z in verts]


def load(path=MESH):
    from . import stanag30_mesh
    groups = {name: ([tuple(v) for v in verts], [list(f) for f in polys])
              for name, (verts, polys) in stanag30_mesh.GROUPS.items()}
    if "Body" in groups:
        groups["Body"] = (_level(groups["Body"][0]), groups["Body"][1])
    return {name: ([tuple(c / 1000.0 for c in v) for v in verts], polys)
            for name, (verts, polys) in groups.items()}


def _mesh(name, verts, polys, matrix):
    me = bpy.data.meshes.new(name)
    r = turn(matrix)
    me.from_pydata([tuple(r @ Vector(v)) for v in verts], [], polys)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-7, edges=bm.edges)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(35.0))
    return me


def _swap(ob, me):
    old = ob.data
    for m in old.materials:
        me.materials.append(m)
    ob.data = me
    bpy.data.meshes.remove(old)


def place(matrix, body_mat, follower_mat, brass_mat, copper_mat, collection=COLLECTION,
          prefix="STANAG", path=MESH):
    groups = load(path)
    body = part(prefix + "_Mag30", collection, lambda bm: None, body_mat)
    _swap(body, _mesh(prefix + "_Mag30", *groups["Body"], matrix))
    f = part(prefix + "_Follower", collection, lambda bm: None, follower_mat, parent=body)
    _swap(f, _mesh(prefix + "_Follower", *groups["Follower"], matrix))
    follower(f, matrix)
    part(prefix + "_Rounds", collection, built(top_rounds(0, 1), matrix),
         [brass_mat, copper_mat], parent=body)
    move(body, matrix)
    return body


def well_matrix(catch, tilt_deg=0.0):
    return Matrix.Translation(Vector(catch)) @ Matrix.Rotation(-math.radians(tilt_deg), 4, "X")
