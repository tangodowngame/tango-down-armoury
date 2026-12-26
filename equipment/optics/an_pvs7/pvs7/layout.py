"""Lays the pieces out on one sheet, stands them apart for the bake and splits the result into objects."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

SPACING = 0.6


def gather(plan, mats, name, size=None):
    """Every piece in one mesh, each at a spot of its own, with its number kept on its faces. No size, no unwrapping."""
    bm = bmesh.new()
    number = bm.faces.layers.int.new("piece")
    bm.faces.layers.float.new("weight")
    bm.loops.layers.uv.new("UVMap")
    slots = []
    pieces = [(title, piece) for title, (made, _) in plan.items() for piece in made]
    for count, (_, piece) in enumerate(pieces):
        mesh = piece.mesh(mats)
        before = len(bm.faces)
        bm.from_mesh(mesh)
        bm.faces.ensure_lookup_table()
        fresh = bm.faces[before:]
        for v in {v for f in fresh for v in f.verts}:
            v.co = v.co * 0.001 + Vector((SPACING * count, 0, 0))
        for f in fresh:
            f[number] = count
            mat = mesh.materials[f.material_index]
            if mat not in slots:
                slots.append(mat)
            f.material_index = slots.index(mat)
        bpy.data.meshes.remove(mesh)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    for mat in slots:
        out.materials.append(mat)
    obj = bpy.data.objects.new(name, out)
    bpy.context.scene.collection.objects.link(obj)
    if size:
        _lay_out(obj, size)
    return obj


def _lay_out(obj, size):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0.001)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv, weight = bm.loops.layers.uv["UVMap"], bm.faces.layers.float["weight"]
    seen = set()
    for start in bm.faces:
        if start in seen:
            continue
        seen.add(start)
        group, todo = [], [start]
        while todo:
            f = todo.pop()
            group.append(f)
            for loop in f.loops:
                g = loop.link_loop_radial_next.face
                if g not in seen and not loop.edge.seam:
                    seen.add(g)
                    todo.append(g)
        loops = [loop for f in group for loop in f.loops]
        centre = sum((loop[uv].uv for loop in loops), Vector((0, 0))) / len(loops)
        share = math.sqrt(sum(f[weight] ** 2 * f.calc_area() for f in group) / sum(f.calc_area() for f in group))
        for loop in loops:
            loop[uv].uv = centre + (loop[uv].uv - centre) * share
    bm.to_mesh(obj.data)
    bm.free()
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=4.0 / size, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    mesh, data = obj.data, obj.data.uv_layers["UVMap"].data
    flat = solid = 0.0
    for p in mesh.polygons:
        q = [data[l].uv for l in p.loop_indices]
        flat += abs(sum(a.x * b.y - b.x * a.y for a, b in zip(q, q[1:] + q[:1]))) / 2
        solid += p.area * mesh.attributes["weight"].data[p.index].value ** 2
    print("an_pvs7: %.0f%% of the sheet used, %.1f pixels to a millimetre at weight 1" % (flat * 100, math.sqrt(flat / solid) * size / 1000))


def stand_apart(plan, mats):
    out = []
    for made, _ in plan.values():
        for piece in made:
            mesh = piece.mesh(mats)
            mesh.transform(Matrix.Scale(0.001, 4))
            obj = bpy.data.objects.new("high_" + piece.name, mesh)
            obj.location = (SPACING * len(out), 0, 0)
            bpy.context.scene.collection.objects.link(obj)
            out.append(obj)
    bpy.context.view_layer.update()
    return out


def split(low, plan):
    """One object to a title, its origin on its pivot (in the frame it was drawn in), not yet placed."""
    out, count = {}, 0
    for title, (made, pivot) in plan.items():
        mine = {count + k: Vector((SPACING * (count + k), 0, 0)) + Vector(pivot) * 0.001 for k in range(len(made))}
        count += len(made)
        bm = bmesh.new()
        bm.from_mesh(low.data)
        number = bm.faces.layers.int["piece"]
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[number] not in mine], context="FACES")
        for v, away in {v: mine[v.link_faces[0][number]] for v in bm.verts}.items():
            v.co -= away
        used = sorted({f.material_index for f in bm.faces})
        for f in bm.faces:
            f.material_index = used.index(f.material_index)
        bm.faces.layers.int.remove(number)
        bm.faces.layers.float.remove(bm.faces.layers.float["weight"])
        mesh = bpy.data.meshes.new(title)
        bm.to_mesh(mesh)
        bm.free()
        for index in used:
            mesh.materials.append(low.data.materials[index])
        obj = bpy.data.objects.new(title, mesh)
        bpy.context.scene.collection.objects.link(obj)
        out[title] = obj
    bpy.data.objects.remove(low)
    return out


def glass(title, lenses, pivot, material):
    """Shallow domes, each laid flat on its own quarter of the glass picture."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    for place, out_by, radius, n, (qx, qy) in lenses:
        rows = []
        for share, rise in ((1.0, 0.0), (0.62, 0.62), (0.0, 1.0)):
            ring = [(radius * share * math.cos(2 * math.pi * (k + 0.5) / n), radius * share * math.sin(2 * math.pi * (k + 0.5) / n))
                    for k in range(n)] if share else [(0.0, 0.0)]
            rows.append([(bm.verts.new((place @ Vector((x, y, out_by * rise)) - Vector(pivot)) * 0.001),
                          ((qx + 0.5 + 0.45 * x / radius) / 2, (qy + 0.5 + 0.45 * y / radius) / 2)) for x, y in ring])
        for a, b in zip(rows, rows[1:]):
            for i in range(n):
                j = (i + 1) % n
                corners = [a[i], a[j], b[j], b[i]] if len(b) > 1 else [a[i], a[j], b[0]]
                f = bm.faces.new([c[0] for c in corners])
                f.smooth = True
                for loop, c in zip(f.loops, corners):
                    loop[uv].uv = c[1]
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    mesh = bpy.data.meshes.new(title)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material)
    obj = bpy.data.objects.new(title, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj
