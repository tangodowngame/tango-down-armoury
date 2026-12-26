"""Writes the glb and reads it back: names, parents, sockets, triangles and the see-through glass."""
import json
import os
import struct

import bpy
import kit_common as kc
from mathutils import Matrix, Quaternion, Vector


def write(path, objects):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for o in bpy.context.view_layer.objects:
        o.select_set(o in objects)
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
        export_image_format=kc.GLB_IMAGE_FORMAT, export_image_quality=kc.GLB_IMAGE_QUALITY,
        export_jpeg_quality=kc.GLB_IMAGE_QUALITY, export_materials="EXPORT", export_extras=True,
        export_cameras=False, export_lights=False, export_animations=False)
    print("shield: wrote %s (%.1f MB)" % (path, os.path.getsize(path) / 1e6))


def _to_game(v):
    return Vector((v.x, v.z, -v.y))


def verify(path, objects, tris):
    with open(path, "rb") as handle:
        data = handle.read()
    doc = json.loads(data[20:20 + struct.unpack("<I", data[12:16])[0]])
    nodes = doc["nodes"]
    parent = {c: i for i, n in enumerate(nodes) for c in n.get("children", [])}
    by_name = {n["name"]: i for i, n in enumerate(nodes)}

    def world(i):
        n = nodes[i]
        x, y, z, w = n.get("rotation", (0, 0, 0, 1))
        m = Matrix.Translation(n.get("translation", (0, 0, 0))) @ Quaternion((w, x, y, z)).to_matrix().to_4x4()
        return world(parent[i]) @ m if i in parent else m

    wrong = []
    for o in objects:
        if o.name not in by_name:
            wrong.append("%s is missing" % o.name)
            continue
        i = by_name[o.name]
        if (nodes[parent[i]]["name"] if i in parent else None) != (o.parent.name if o.parent else None):
            wrong.append("%s has the wrong parent" % o.name)
        got, here = world(i), o.matrix_world
        if (got.translation - _to_game(here.translation)).length > 2e-5:
            wrong.append("%s is out of place" % o.name)
        turned = here.to_3x3()
        for column, want in enumerate((turned.col[0], turned.col[2], -turned.col[1])):
            if (got.to_3x3().col[column] - _to_game(want)).length > 1e-3:
                wrong.append("%s is turned" % o.name)
                break
    count = sum(doc["accessors"][p["indices"]]["count"] // 3 for n in nodes if "mesh" in n for p in doc["meshes"][n["mesh"]]["primitives"])
    if count != tris:
        wrong.append("%d triangles, not %d" % (count, tris))
    modes = {m["name"]: (m.get("alphaMode", "OPAQUE"), round(m["pbrMetallicRoughness"].get("baseColorFactor", [1] * 4)[3], 2),
                         m.get("doubleSided", False)) for m in doc["materials"]}
    if sum(mode == "BLEND" for mode, _, _ in modes.values()) != 1:
        wrong.append("the glass is not see-through")
    if wrong:
        raise SystemExit("shield: %s: %s" % (os.path.basename(path), "; ".join(wrong)))
    print("shield: %s reads back: %d triangles, %s, materials %s" % (os.path.basename(path), count, sorted(by_name), modes))
