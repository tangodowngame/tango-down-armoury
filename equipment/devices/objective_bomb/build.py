"""The mission objective: a film-prop time bomb in an open carry case. Stage scenery, looks only.

    blender -b --factory-startup --python equipment/devices/objective_bomb/build.py -- --tag v1 [--bake] [--master FILE]

Without --bake the finishes stay procedural; --master also saves the finished objects to FILE either way.
"""
import argparse
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.normpath(os.path.join(HERE, "..", "..", "..", "lib"))]
import kit_common as kc
from bomb import case, inside, layout, shading, sizes, wires
from bomb.shapes import world

kc.ITEM_DIR = HERE
NAME = "objective_bomb"
CUT = "Wires_Cut"


def turned(pivot, degrees):
    """A turn about a line running across the case."""
    at = world(*pivot)
    return Matrix.Translation(at) @ Matrix.Rotation(math.radians(degrees), 4, "Y") @ Matrix.Translation(-at)


def plan(high):
    """Every object of the main set: its pieces, its origin and the turn from shut to open."""
    ends = [points[-1] for points in sizes.WIRES.values()]
    hinge = (0, sizes.HINGE_V, sizes.HINGE_W)
    out = {"Bomb_Case": ([case.base(high)], (0, 0, 0), None),
           "Bomb_Lid": ([case.lid(high)], hinge, turned(hinge, -sizes.LID_OPEN))}
    for name, side in (("Left", -1), ("Right", 1)):
        pivot = (side * sizes.LATCH_U, sizes.LATCH_V, sizes.LATCH_W)
        out["Bomb_Latch_" + name] = ([case.latch(side, high)], pivot, turned(pivot, sizes.LATCH_OPEN))
    out["Bomb_Handle"] = ([case.handle(high)], (0, sizes.HANDLE_V, sizes.HANDLE_W), None)
    out["Bomb_Box"] = ([inside.box(high)], (0, 67, sizes.POCKET), None)
    out["Bomb_Blocks"] = ([inside.blocks(high), inside.bands(high), inside.patches(ends, high)], (0, -75, sizes.POCKET), None)
    for name, across, _ in sizes.LAMPS:
        at = inside.PANEL @ Vector((across, sizes.LAMP_UP, 1.4))
        out["Bomb_Lamp_" + name] = ([inside.lens(name, across, high)], at, None)
    out["Bomb_Key"] = ([inside.key(high)], inside.PANEL @ Vector((*sizes.KEY_AT, 5.0)), None)
    return out


def wire_plan():
    out = {}
    for name in sizes.WIRES:
        path = wires.path(name)
        middle = path[len(path) // 2]
        out["Bomb_Wire_" + name] = ([wires.whole(name)], middle, None)
        out["Bomb_Wire_%s_Cut" % name] = ([wires.cut(name)], middle, None)
    return out


def make(plans, highs, mats, set_name, size, bake):
    """Bake one picture set over all the pieces, each moved well clear of the next, then hand back the objects."""
    low, spots = layout.gather(plans, mats, set_name + "_low", size)
    baked = None
    if bake:
        sources = layout.stand_apart(highs, mats, spots)
        kc.bake_high_to_low(low, sources, set_name, size=size, extrusion=0.0015, max_ray_distance=0.0032,
                            samples=32, margin=6)
        baked = low.data.materials[0]
        for obj in sources:
            bpy.data.objects.remove(obj)
    return layout.split(low, plans, spots), baked


def stand(objects):
    """Hang everything from the case, so the game moves one node."""
    root = objects["Bomb_Case"]
    bpy.context.view_layer.update()
    for name, obj in objects.items():
        if obj is not root:
            obj.parent = root


def export(path, names):
    for obj in bpy.context.view_layer.objects:
        obj.select_set(obj.name in names)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True,
                              export_image_format=kc.GLB_IMAGE_FORMAT, export_image_quality=kc.GLB_IMAGE_QUALITY,
                              export_materials="EXPORT", export_extras=True, export_cameras=False,
                              export_lights=False, export_animations=False)
    print("%s: wrote %s (%.1f MB)" % (NAME, path, os.path.getsize(path) / 1e6))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default="v1")
    parser.add_argument("--bake", action="store_true")
    parser.add_argument("--size", type=int, default=2048, help="main bake size in pixels")
    parser.add_argument("--master", help="also save the finished objects to this .blend")
    args, _ = parser.parse_known_args(argv)

    kc.reset_scene()
    mats = shading.materials()
    main_low, main_high, wire_low = plan(False), plan(True), wire_plan()
    objects, baked = make(main_low, main_high, mats, NAME, args.size, args.bake)
    strands, _ = make(wire_low, wire_plan(), mats, NAME + "_wires", 512, args.bake)
    objects.update(strands)
    for name, _, _ in sizes.LAMPS:
        lens = objects["Bomb_Lamp_" + name].data
        source = baked or lens.materials[0]
        lens.materials.clear()
        lens.materials.append(shading.lamp_material(name, source, name == "Red"))

    face = bpy.data.objects.new("Bomb_TimerFace", inside.timer_face())
    face.data.materials.append(shading.timer_material(shading.timer_picture()))
    bpy.context.scene.collection.objects.link(face)
    layout.set_origin(face, inside.PANEL @ Vector((*sizes.FACE_AT, 1.6)))
    objects[face.name] = face
    stand(objects)
    root = objects["Bomb_Case"]
    kc.socket("socket.floor", (0, 0, 0), root, turn=(90, 0, 0))
    screen = kc.socket("socket.screen", (0, 0, 0), root)
    at = inside.PANEL @ Matrix.Translation((*sizes.FACE_AT, 1.6))
    # the socket's glTF axes: x to the reader's right, y up the face, z out of it
    screen.matrix_world = layout.axes(at)

    whole = [o for o in objects.values() if not o.name.endswith("_Cut")]
    cut = [o for o in objects.values() if o.name.endswith("_Cut")]
    print("%s: %d tris shown, %d in the cut wires, %s mm (x/y/z)" % (
        NAME, kc.tris(whole), kc.tris(cut), kc.dimensions_mm(whole)))
    result = kc.qa([o.name for o in whole])
    for line in result["errors"] + result["warnings"]:
        print("%s: QA %s" % (NAME, line))
    print("%s: QA pass=%s" % (NAME, result["pass"]))

    if args.bake:
        os.makedirs(kc.KIT_DIR, exist_ok=True)
        sockets = ["socket.floor", "socket.screen"]
        export(os.path.join(kc.KIT_DIR, NAME + ".glb"), [o.name for o in whole] + sockets)
        export(os.path.join(kc.KIT_DIR, NAME + "_wires_cut.glb"), [o.name for o in cut])
    hold = bpy.data.collections.new(CUT)
    bpy.context.scene.collection.children.link(hold)
    for obj in cut:
        bpy.context.scene.collection.objects.unlink(obj)
        hold.objects.link(obj)
    hold.hide_render = hold.hide_viewport = True
    for mat in [m for m in bpy.data.materials if not m.users]:
        bpy.data.materials.remove(mat)
    if args.bake:
        kc.save_blend(NAME)
    if args.master:
        path = os.path.abspath(args.master)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=path, copy=True)
        print("%s: saved %s" % (NAME, path))


main()
