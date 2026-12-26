"""Write one line for each mesh in a blend file (name, vertices, faces and a hash of its shape), to compare builds.

  blender -b BEFORE.blend --factory-startup --python-exit-code 1 --python tools/meshhash.py -- before.txt
  blender -b AFTER.blend --factory-startup --python-exit-code 1 --python tools/meshhash.py -- after.txt
  diff before.txt after.txt

The shape is taken after modifiers, in world space, to a hundredth of a millimetre, and does not depend on the order of
the vertices. No difference means the same meshes in the same places; it says nothing about UVs or materials.
Boolean cutters are left out.
"""
import hashlib
import sys

import bpy
import numpy as np


def show_everything():
    def layers(layer):
        layer.exclude = layer.hide_viewport = False
        for child in layer.children:
            layers(child)
    for item in [*bpy.data.collections, *bpy.data.objects]:
        item.hide_viewport = False
    layers(bpy.context.view_layer.layer_collection)
    bpy.context.view_layer.update()


def line(ob, deps):
    shape = ob.evaluated_get(deps)
    mesh = shape.to_mesh()
    points = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", points)
    world = np.array(shape.matrix_world)
    points = points.reshape(-1, 3) @ world[:3, :3].T + world[:3, 3]
    points = np.round(points * 1e6)
    points = points[np.lexsort(points.T)] + 0.0
    digest = hashlib.md5((np.round(points / 10) + 0.0).tobytes()).hexdigest()[:8]
    return "%s %d %d %s" % (ob.name, len(mesh.vertices), len(mesh.polygons), digest)


show_everything()
graph = bpy.context.evaluated_depsgraph_get()
lines = [line(ob, graph) for ob in bpy.data.objects
         if ob.type == "MESH" and not any("Cutters" in c.name for c in ob.users_collection)]
with open(sys.argv[sys.argv.index("--") + 1], "w") as out:
    out.write("\n".join(sorted(lines)) + "\n")
