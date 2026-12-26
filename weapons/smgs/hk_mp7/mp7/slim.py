"""Keeps the bevels to the outer edges that can be seen, which saves triangles."""
import math

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from . import frame
from .frame import mm

RAYS, NEEDED = 96, 3
# what hides an edge, besides the part it is on
SOLID = ("Receiver", "FrontCap", "EndCap", "Rail", "FrontGrip", "Stock", "CockingHandle", "FrontSight", "RearSight")
WEIGHT = "bevel_weight_edge"
SLIVER = mm(0.04)
STEEP = math.radians(55.0)  # more than any step of a bevel turns


def _directions():
    """Even over a sphere."""
    golden = math.pi * (3.0 - math.sqrt(5.0))
    for k in range(RAYS):
        z = 1.0 - 2.0 * (k + 0.5) / RAYS
        r = math.sqrt(1.0 - z * z)
        yield Vector((r * math.cos(golden * k), r * math.sin(golden * k), z))


def _tree(names):
    verts, faces = [], []
    for name in names:
        ob = frame.found(name)
        base = len(verts)
        verts += [ob.matrix_world @ v.co for v in ob.data.vertices]
        faces += [[base + i for i in p.vertices] for p in ob.data.polygons]
    return BVHTree.FromPolygons(verts, faces)


def _seen(tree, at, normal, directions):
    start, count = at + normal * mm(0.12), 0
    for d in directions:
        if d.dot(normal) > 0.05 and tree.ray_cast(start, d)[0] is None:
            count += 1
            if count >= NEEDED:
                return True
    return False


def join_flat(name, degrees):
    """Makes one face of neighbours that turn less than this."""
    ob = frame.found(name)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(degrees), verts=bm.verts, edges=bm.edges, delimit={"MATERIAL", "SHARP"})
    bm.to_mesh(ob.data)
    bm.free()


def split(name, rows, cols):
    """Cuts the faces between two columns along rows, so that a cut's corner shades no more than its own surroundings."""
    ob = frame.found(name)
    turn = ob.matrix_world.inverted()
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    ends = [(turn @ Vector((0.0, frame.Y(c), 0.0))).y for c in cols]
    for row in rows:
        at = turn @ Vector((0.0, 0.0, frame.Z(row)))
        faces = [f for f in bm.faces if any(ends[0] < v.co.y < ends[1] for v in f.verts)]
        near = {e for f in faces for e in f.edges} | {v for f in faces for v in f.verts}
        bmesh.ops.bisect_plane(bm, geom=[*faces, *near], dist=mm(0.05), plane_co=at, plane_no=(0, 0, 1))
    bm.to_mesh(ob.data)
    bm.free()


def _apply(ob):
    """Settles the bevel and clears the slivers it leaves where it had no room."""
    shown = [m for m in ob.modifiers if m.name not in ("Weld", "Bevel")]
    for m in shown:
        m.show_viewport = False
    ob.modifiers["Bevel"].harden_normals = False
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
    for m in shown:
        m.show_viewport = True
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=SLIVER)
    bmesh.ops.dissolve_degenerate(bm, dist=SLIVER, edges=bm.edges)
    bm.normal_update()
    for e in bm.edges:
        if e.is_manifold and e.calc_face_angle(0.0) > STEEP:
            e.smooth = False
    bm.to_mesh(me)
    bm.free()
    old, name = ob.data, ob.data.name
    ob.data = me
    bpy.data.meshes.remove(old)
    me.name = name
    for name in ("Weld", "Bevel"):
        ob.modifiers.remove(ob.modifiers[name])


def slim(names, never=(), plain=()):
    """Turns each part's bevel from all its sharp edges to those that show; none on the parts in `never`, nor inside
    the receiver's `plain` boxes of columns and rows."""
    boxes = [(frame.Y(c0), frame.Y(c1), frame.Z(r1), frame.Z(r0)) for c0, c1, r0, r1 in plain]
    bpy.context.view_layer.update()
    directions = list(_directions())
    for name in names:
        ob = frame.found(name)
        bevel = ob.modifiers["Bevel"]
        tree = _tree([name] + [n for n in SOLID if n != name])
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.normal_update()
        layer = bm.edges.layers.float.get(WEIGHT) or bm.edges.layers.float.new(WEIGHT)
        turn = ob.matrix_world.to_3x3()
        for e in bm.edges:
            sharp = e.is_manifold and e.is_convex and e.calc_face_angle(0.0) > bevel.angle_limit
            if sharp and name == "Receiver":
                _, y, z = (e.verts[0].co + e.verts[1].co) / 2
                sharp = not any(y0 < y < y1 and z0 < z < z1 for y0, y1, z0, z1 in boxes)
            if sharp and name not in never:
                normal = (turn @ (e.link_faces[0].normal + e.link_faces[1].normal)).normalized()
                points = (e.verts[0].co.lerp(e.verts[1].co, t) for t in (0.1, 0.5, 0.9))
                e[layer] = float(any(_seen(tree, ob.matrix_world @ p, normal, directions) for p in points))
            if e.is_manifold and e[layer] == 0.0 and e.calc_face_angle(0.0) > bevel.angle_limit:
                e.smooth = False
        bm.to_mesh(ob.data)
        bm.free()
        bevel.limit_method = "WEIGHT"
        _apply(ob)
