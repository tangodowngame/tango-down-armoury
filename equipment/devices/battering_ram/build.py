"""A one-man steel door ram: a tube with a striking plate, a fixed hoop at the rear and a swinging handle in front.

    blender -b --factory-startup --python equipment/devices/battering_ram/build.py -- --tag v1 [--bake] [--master FILE]

Without --bake the finishes stay procedural; --master also saves the finished objects to FILE either way.
"""
import argparse
import json
import math
import os
import struct
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "objective_bomb"), os.path.normpath(os.path.join(HERE, "..", "..", "..", "lib"))]
import kit_common as kc
from bomb import layout
from bomb.shapes import frame, world
from ram import body, handles, shading, sizes
from ram.shapes import ALONG

kc.ITEM_DIR = HERE
NAME = "battering_ram"
BODY, REAR, FRONT = "Ram_Body", "Ram_Handle_Rear", "Ram_Handle_Front"


def plan(high):
    """Each object's pieces and its origin: the body's on the middle of the tube, the front handle's on its hinge."""
    return {BODY: ([body.tube(high), body.plate(high), body.guard(high), body.mountings(high)],
                   (sizes.LENGTH / 2, 0, 0), None),
            REAR: ([handles.rear(high)], sizes.REAR_GRIP, None),
            FRONT: ([handles.front(high)], (sizes.HINGE_U, 0, 0), None)}


def sockets(objects):
    """The hands' sockets keep the game's axes, -Z forward along the ram; the strike's +Z leaves the plate."""
    a = sizes.REAR_TILT
    level = ((0, -1, 0), (0, 0, 1))
    spots = {"socket.hand": (REAR, frame(sizes.REAR_GRIP, (0, -1, 0), (-math.sin(a), 0, math.cos(a)))),
             "socket.hand_front": (FRONT, frame((sizes.HINGE_U, 0, sizes.FRONT_UP), *level)),
             "socket.strike": (BODY, Matrix.Translation((sizes.LENGTH, 0, 0)) @ ALONG)}
    for name, (owner, place) in spots.items():
        empty = kc.socket(name, (0, 0, 0))
        empty.matrix_world = layout.axes(place)
        objects[name] = empty
    return {name: owner for name, (owner, _) in spots.items()}


def stand(objects, owners):
    """Put the strong hand's socket on the origin and hang everything from the body."""
    hand = world(*sizes.REAR_GRIP)
    for obj in objects.values():
        obj.location -= hand
    bpy.context.view_layer.update()
    for name, obj in objects.items():
        if name != BODY:
            place = obj.matrix_world.copy()
            obj.parent = objects[owners.get(name, BODY)]
            obj.matrix_parent_inverse = Matrix()
            bpy.context.view_layer.update()
            obj.matrix_world = place
            bpy.context.view_layer.update()


def export(path, objects):
    for obj in bpy.context.view_layer.objects:
        obj.select_set(obj.name in objects)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True,
                              export_image_format=kc.GLB_IMAGE_FORMAT, export_image_quality=kc.GLB_IMAGE_QUALITY,
                              export_materials="EXPORT", export_extras=True, export_cameras=False,
                              export_lights=False, export_animations=False)
    print("%s: wrote %s (%.1f MB)" % (NAME, path, os.path.getsize(path) / 1e6))


def verify(path, owners):
    """Read the glb back: names, what hangs from what, and where the sockets are and point."""
    with open(path, "rb") as handle:
        data = handle.read()
    nodes = json.loads(data[20:20 + struct.unpack("<I", data[12:16])[0]])["nodes"]
    index = {n["name"]: i for i, n in enumerate(nodes)}
    parent = {c: i for i, n in enumerate(nodes) for c in n.get("children", [])}

    def place(i):
        x, y, z, w = nodes[i].get("rotation", (0, 0, 0, 1))
        m = Matrix.Translation(nodes[i].get("translation", (0, 0, 0))) @ Quaternion((w, x, y, z)).to_matrix().to_4x4()
        return place(parent[i]) @ m if i in parent else m

    for name, owner in {REAR: BODY, FRONT: BODY, **owners}.items():
        assert parent[index[name]] == index[owner], "%s does not hang from %s" % (name, owner)
    a, (u, _, w) = sizes.REAR_TILT, sizes.REAR_GRIP
    wanted = {"socket.hand": ((0, 0, 0), (0, -math.sin(a), math.cos(a))),
              "socket.hand_front": ((0, sizes.FRONT_UP - w, u - sizes.HINGE_U), (0, 0, 1)),
              "socket.strike": ((0, -w, u - sizes.LENGTH), (0, 0, -1)),
              FRONT: ((0, -w, u - sizes.HINGE_U), (0, 0, 1))}
    for name, (spot, out) in wanted.items():
        m = place(index[name])
        assert (m.translation * 1000 - Vector(spot)).length < 0.01, "%s is at %s" % (name, m.translation * 1000)
        assert (m.col[2].to_3d() - Vector(out)).length < 1e-4, "%s points along %s" % (name, m.col[2])
    print("%s: glb read back, %d nodes, sockets and hinge in place" % (NAME, len(nodes)))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default="v1")
    parser.add_argument("--bake", action="store_true")
    parser.add_argument("--size", type=int, default=2048, help="bake size in pixels")
    parser.add_argument("--master", help="also save the finished objects to this .blend")
    args, _ = parser.parse_known_args(argv)

    kc.reset_scene()
    mats, plans = shading.materials(), plan(False)
    low, spots = layout.gather(plans, mats, NAME + "_low", args.size)
    if args.bake:
        sources = layout.stand_apart(plan(True), mats, spots)
        kc.bake_high_to_low(low, sources, NAME, size=args.size, extrusion=0.0022, max_ray_distance=0.0046, samples=32,
                            margin=6)
        for obj in sources:
            bpy.data.objects.remove(obj)
    objects = layout.split(low, plans, spots)
    meshes = list(objects.values())
    owners = sockets(objects)
    stand(objects, owners)

    print("%s: %d tris, %s mm (x/y/z)" % (NAME, kc.tris(meshes), kc.dimensions_mm(meshes)))
    for obj in meshes:
        print("%s: %s %d tris" % (NAME, obj.name, kc.tris([obj])))
    result = kc.qa(meshes)
    for line in result["errors"] + result["warnings"]:
        print("%s: QA %s" % (NAME, line))
    print("%s: QA pass=%s" % (NAME, result["pass"]))

    for mat in [m for m in bpy.data.materials if not m.users]:
        bpy.data.materials.remove(mat)
    if args.bake:
        os.makedirs(kc.KIT_DIR, exist_ok=True)
        path = os.path.join(kc.KIT_DIR, NAME + ".glb")
        export(path, objects)
        verify(path, owners)
        kc.save_blend(NAME)
    if args.master:
        path = os.path.abspath(args.master)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=path, copy=True)
        print("%s: saved %s" % (NAME, path))


main()
