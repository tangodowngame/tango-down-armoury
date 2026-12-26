"""Texture layout, standing the pieces apart for the bake, and splitting the result into objects."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

SPACING = 0.6


def axes(place):
    """Blender rotation whose exported node has glTF x, y, z along the frame's x, y, z."""
    from .shapes import TO_WORLD
    m = TO_WORLD @ place
    x, y, z = (m.col[i].to_3d().normalized() for i in range(3))
    out = Matrix((x, -z, y)).transposed().to_4x4()
    out.translation = m.translation
    return out


def _smart(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0, area_weight=0.0, correct_aspect=True,
                             scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")


def _islands(bm, layer):
    seen, out = set(), []
    for start in bm.faces:
        if start in seen:
            continue
        seen.add(start)
        group, todo = [], [start]
        while todo:
            f = todo.pop()
            group.append(f)
            for loop in f.loops:
                for other in loop.edge.link_loops:
                    g = other.face
                    if g in seen:
                        continue
                    a, b = loop[layer].uv, loop.link_loop_next[layer].uv
                    c, d = other.link_loop_next[layer].uv, other[layer].uv
                    if (a - c).length < 1e-5 and (b - d).length < 1e-5:
                        seen.add(g)
                        todo.append(g)
        out.append(group)
    return out


def _area(group, layer):
    flat = 0.0
    for f in group:
        uv = [loop[layer].uv for loop in f.loops]
        flat += abs(sum(a.x * b.y - b.x * a.y for a, b in zip(uv, uv[1:] + uv[:1]))) / 2
    return flat


def lay_out(obj, size):
    """One even scale for every island, times the share its faces ask for, then packed."""
    obj.data.uv_layers.active = obj.data.uv_layers["UVMap"]
    _smart(obj)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv, own = bm.loops.layers.uv["UVMap"], bm.loops.layers.uv["own"]
    weight, laid = bm.faces.layers.float["weight"], bm.faces.layers.int["laid"]
    for f in bm.faces:
        if f[laid]:
            # clear of the smart-projected islands, which lie within the unit square
            for loop in f.loops:
                loop[uv].uv = loop[own].uv + Vector((10.0 + 40.0 * f[bm.faces.layers.int["piece"]], 10.0))
    for group in _islands(bm, uv):
        solid, flat = sum(f.calc_area() for f in group), _area(group, uv)
        share = sum(f[weight] * f.calc_area() for f in group) / max(solid, 1e-12)
        scale = share * math.sqrt(solid / max(flat, 1e-14))
        loops = [loop for f in group for loop in f.loops]
        centre = sum((loop[uv].uv for loop in loops), Vector((0, 0))) / len(loops)
        for loop in loops:
            loop[uv].uv = (loop[uv].uv - centre) * scale
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.uv_layers.remove(obj.data.uv_layers["own"])
    obj.data.uv_layers.active = obj.data.uv_layers["UVMap"]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=7.0 / size,
                            shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")


def gather(plans, mats, name, size):
    """All the pieces in one mesh, each at a spot of its own, with its number kept on its faces."""
    bm = bmesh.new()
    number = bm.faces.layers.int.new("piece")
    bm.loops.layers.uv.new("UVMap")
    bm.loops.layers.uv.new("own")
    bm.faces.layers.float.new("weight")
    bm.faces.layers.int.new("laid")
    slots, spots, count = [], {}, 0
    for title, (pieces, _, _) in plans.items():
        for shape in pieces:
            mesh = shape.mesh(mats, tidy=True)
            before = len(bm.faces)
            bm.from_mesh(mesh)
            bm.faces.ensure_lookup_table()
            fresh = bm.faces[before:]
            away = Vector((SPACING * count, 0, 0))
            for v in {v for f in fresh for v in f.verts}:
                v.co += away
            for f in fresh:
                f[number] = count
                mat = mesh.materials[f.material_index]
                if mat not in slots:
                    slots.append(mat)
                f.material_index = slots.index(mat)
            spots[title, shape.name] = (count, away)
            count += 1
            bpy.data.meshes.remove(mesh)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    for mat in slots:
        out.materials.append(mat)
    obj = bpy.data.objects.new(name, out)
    bpy.context.scene.collection.objects.link(obj)
    lay_out(obj, size)
    return obj, spots


def stand_apart(plans, mats, spots):
    out = []
    for title, (pieces, _, _) in plans.items():
        for shape in pieces:
            obj = bpy.data.objects.new("high_" + shape.name, shape.mesh(mats))
            obj.location = spots[title, shape.name][1]
            bpy.context.scene.collection.objects.link(obj)
            out.append(obj)
    return out


def set_origin(obj, at):
    from .shapes import world
    spot = world(*at)
    obj.data.transform(Matrix.Translation(-spot))
    obj.location = spot


def split(low, plans, spots):
    out = {}
    for title, (pieces, origin, opened) in plans.items():
        bm = bmesh.new()
        bm.from_mesh(low.data)
        number = bm.faces.layers.int["piece"]
        mine = {spots[title, shape.name][0]: spots[title, shape.name][1] for shape in pieces}
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[number] not in mine], context="FACES")
        moved = {v: mine[v.link_faces[0][number]] for v in bm.verts}
        for v, away in moved.items():
            v.co -= away
        if opened:
            bm.transform(opened)
        used = sorted({f.material_index for f in bm.faces})
        for f in bm.faces:
            f.material_index = used.index(f.material_index)
        for layers, names in ((bm.faces.layers.int, ("piece", "laid")), (bm.faces.layers.float, ("weight",))):
            for key in names:
                layers.remove(layers[key])
        mesh = bpy.data.meshes.new(title)
        bm.to_mesh(mesh)
        bm.free()
        for index in used:
            mesh.materials.append(low.data.materials[index])
        obj = bpy.data.objects.new(title, mesh)
        bpy.context.scene.collection.objects.link(obj)
        set_origin(obj, origin)
        out[title] = obj
    bpy.data.objects.remove(low)
    return out
