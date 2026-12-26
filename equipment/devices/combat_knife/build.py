"""A 1940s-pattern fighting and utility knife with a stacked leather grip, and its leather sheath.

  build.py -- --bake [--size N]   bakes the texture set, then writes the .blend, two glbs and the master
  build.py -- --out FILE.blend    the same meshes with the textures already in textures/

The knife is drawn in its sheath, so both glbs share one origin, the middle of the grip.
"""
import argparse
import os
import sys

import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "battering_ram"), os.path.join(HERE, "..", "objective_bomb"),
                os.path.normpath(os.path.join(HERE, "..", "..", "..", "lib"))]
import kit_common as kc
import outdir
from bomb import layout
from bomb.shapes import frame
from knife import checks, hilt, shading, sheath, sizes as z

kc.ITEM_DIR = HERE
NAME = "combat_knife"
KNIFE, SHEATH, CAP, STUD = "knife", "sheath", "sheath.strap_cap", "sheath.strap_stud"
HOMES = {"Knife": (KNIFE,), "Sheath": (SHEATH, CAP, STUD)}
MAPS = (("basecolor", "Base Color", "sRGB"), ("roughness", "Roughness", "Non-Color"), ("metallic", "Metallic", "Non-Color"),
        ("normal", "Normal", "Non-Color"))
LOOP_BACK = 26.6
# place, x axis and y axis in the build's u, v, w; then what the glb must say: place, y and z in the game's axes
SOCKETS = {"socket.hand": (KNIFE, frame((0, 0, 0), (0, -1, 0), (0, 0, 1)), ((0, 0, 0), (0, 1, 0), (0, 0, 1))),
           "socket.tip": (KNIFE, frame((z.TIP, 0, z.POINT), (0, 1, 0), (0, 0, 1)), ((0, z.POINT, -z.TIP), (0, 1, 0), (0, 0, -1))),
           "socket.knife": (SHEATH, frame((0, 0, 0), (0, -1, 0), (0, 0, 1)), ((0, 0, 0), (0, 1, 0), (0, 0, 1))),
           "socket.attach": (SHEATH, frame((0, LOOP_BACK, 0), (0, 0, 1), (-1, 0, 0)), ((-LOOP_BACK, 0, 0), (0, 0, 1), (1, 0, 0)))}


def plan(high):
    """Each object's pieces and its origin; the strap's halves turn on the edges of the strip behind the grip."""
    h, t = z.PIVOT
    return {KNIFE: ([hilt.blade(high), hilt.guard(high), hilt.grip(high), hilt.pommel(high)], (0, 0, 0), None),
            SHEATH: ([sheath.body(high), sheath.hanger(high), sheath.studs(high)], (0, 0, 0), None),
            CAP: ([sheath.strap(True, high)], (z.STRAP_S, -t, h), None),
            STUD: ([sheath.strap(False, high)], (z.STRAP_S, -t, -h), None)}


def painted():
    """The finished material on the tracked textures."""
    mat = bpy.data.materials.new(NAME + "_baked")
    mat.use_nodes = True
    mat.use_backface_culling = True
    nt, shader = mat.node_tree, kc._principled(mat)
    for key, name, space in MAPS:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(os.path.join(HERE, "textures", "%s_%s.png" % (NAME, key)))
        tex.image.name, tex.image.colorspace_settings.name, tex.label = "%s_%s" % (NAME, key), space, key
        out = tex.outputs["Color"]
        if key == "normal":
            node = nt.nodes.new("ShaderNodeNormalMap")
            nt.links.new(out, node.inputs["Color"])
            out = node.outputs["Normal"]
        nt.links.new(out, shader.inputs[name])
    return mat


def arrange(objects):
    homes = {}
    for title, names in HOMES.items():
        home = bpy.data.collections.new(title)
        bpy.context.scene.collection.children.link(home)
        homes.update({name: home for name in names})
    for name, (owner, place, _) in SOCKETS.items():
        objects[name] = kc.socket(name, (0, 0, 0), objects[owner])
        objects[name].matrix_world = layout.axes(place)
        homes[name] = homes[owner]
    for name in (CAP, STUD):
        objects[name].parent = objects[SHEATH]
    for name, obj in objects.items():
        bpy.context.scene.collection.objects.unlink(obj)
        homes[name].objects.link(obj)
    bpy.context.view_layer.update()
    return {home.name: [o for o in objects.values() if o.name in home.objects] for home in homes.values()}


def export(path, objects):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for obj in bpy.context.view_layer.objects:
        obj.select_set(obj in objects)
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
    parser.add_argument("--size", type=int, default=1024, help="the textures' size in pixels")
    parser.add_argument("--out", help="save the meshes with the tracked textures here")
    args, _ = parser.parse_known_args(argv)

    kc.reset_scene()
    mats, plans = shading.materials(), plan(False)
    low, spots = layout.gather(plans, mats, NAME + "_low", 2048)
    if args.bake:
        sources = layout.stand_apart(plan(True), mats, spots)
        # baked at four times the size and brought down, so stitches and the sharpened edge come out without steps
        images = kc.bake_high_to_low(low, sources, NAME, size=4 * args.size, extrusion=0.0013, max_ray_distance=0.0030, samples=16,
                                     margin=16)
        for image in images.values():
            for size in (2 * args.size, args.size):
                image.scale(size, size)
            image.pack()
        for obj in sources:
            bpy.data.objects.remove(obj)
    else:
        low.data.materials.clear()
        low.data.materials.append(painted())
        for poly in low.data.polygons:
            poly.material_index = 0
    objects = layout.split(low, plans, spots)
    meshes = list(objects.values())
    homes = arrange(objects)
    for mat in [m for m in bpy.data.materials if not m.users]:
        bpy.data.materials.remove(mat)

    for obj in meshes:
        print("%s: %s %d triangles, %s mm (x/y/z)" % (NAME, obj.name, kc.tris([obj]), kc.dimensions_mm([obj])))
    print("%s: %d triangles in all" % (NAME, kc.tris(meshes)))
    wrong = checks.drawing(objects[KNIFE], objects[SHEATH], {objects[CAP]: -1, objects[STUD]: 1})
    print("%s: %s" % (NAME, "; ".join(wrong) if wrong else "the strap opens and the knife draws without touching anything"))
    result = kc.qa(meshes)
    for line in result["errors"] + result["warnings"]:
        print("%s: QA %s" % (NAME, line))
    print("%s: QA pass=%s" % (NAME, result["pass"]))

    if args.bake:
        for home, name in (("Knife", NAME), ("Sheath", NAME + "_sheath")):
            path = os.path.join(kc.KIT_DIR, name + ".glb")
            group = homes[home]
            export(path, group)
            checks.read_back(path, kc.tris(group), {o.name: o.parent.name if o.parent else None for o in group},
                             {n: says for n, (_, _, says) in SOCKETS.items() if bpy.data.objects[n] in group})
        kc.save_blend(NAME)
        path = outdir.master(NAME + "_master.blend")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=path, copy=True)
        print("%s: wrote %s" % (NAME, path))
    if args.out:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.out), copy=True)
    if wrong or not result["pass"]:
        raise SystemExit("combat_knife: not right yet")


main()
