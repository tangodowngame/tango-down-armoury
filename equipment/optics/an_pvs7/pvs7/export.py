"""Writes a glb and reads it back: names, parents, places, triangles and materials."""
import json
import os
import struct

import bpy
from mathutils import Matrix, Quaternion

import kit_common as kc

TO_GAME = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))


def write(path, objects):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for o in bpy.context.view_layer.objects:
        o.select_set(o in objects)
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_image_format=kc.GLB_IMAGE_FORMAT,
        export_image_quality=kc.GLB_IMAGE_QUALITY, export_materials="EXPORT", export_extras=True, export_cameras=False,
        export_lights=False, export_animations=False)
    _verify(path, objects)


def _verify(path, objects):
    with open(path, "rb") as handle:
        data = handle.read()
    doc = json.loads(data[20:20 + struct.unpack("<I", data[12:16])[0]])
    nodes = doc["nodes"]
    parent = {c: i for i, n in enumerate(nodes) for c in n.get("children", [])}
    names = {n["name"]: i for i, n in enumerate(nodes)}

    def world(i):
        n = nodes[i]
        x, y, z, w = n.get("rotation", (0, 0, 0, 1))
        m = Matrix.Translation(n.get("translation", (0, 0, 0))) @ Quaternion((w, x, y, z)).to_matrix().to_4x4()
        return world(parent[i]) @ m if i in parent else m

    wrong = ["%s is not one of ours" % n for n in names if n not in {o.name for o in objects}]
    for o in objects:
        if o.name not in names:
            wrong.append("%s is missing" % o.name)
            continue
        i = names[o.name]
        want = TO_GAME @ o.matrix_world @ TO_GAME.inverted()
        off = world(i).inverted() @ want
        if off.translation.length > 2e-5 or off.to_quaternion().angle > 1e-3:
            wrong.append("%s is out of place" % o.name)
        above = nodes[parent[i]]["name"] if i in parent else None
        if o.parent in objects and above != o.parent.name:
            wrong.append("%s hangs from %s" % (o.name, above))
    count = sum(doc["accessors"][p["indices"]]["count"] // 3 for n in nodes if "mesh" in n for p in doc["meshes"][n["mesh"]]["primitives"])
    if count != kc.tris(objects):
        wrong.append("%d triangles, not %d" % (count, kc.tris(objects)))
    if wrong:
        raise SystemExit("an_pvs7: %s: %s" % (os.path.basename(path), "; ".join(wrong)))
    print("an_pvs7: %s reads back: %.1f MB, %d triangles, nodes %s, materials %s" % (
        os.path.basename(path), len(data) / 1e6, count, sorted(names), [m["name"] for m in doc["materials"]]))
