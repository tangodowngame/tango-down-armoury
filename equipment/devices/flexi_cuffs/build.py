"""Disposable double-loop restraints of the 1990s: two nylon straps through one locking block, open, closed and folded.

  build.py -- --bake              bakes the texture set, then writes the .blend, three glbs and the master
  build.py -- --out FILE.blend    the same meshes with the textures already in textures/
"""
import argparse
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "battering_ram"), os.path.join(HERE, "..", "objective_bomb"),
                os.path.normpath(os.path.join(HERE, "..", "..", "..", "lib"))]
import kit_common as kc
import outdir
from cuffs import band, block, checks, paths, shading, sheet as sheets, sizes as z, strap

kc.ITEM_DIR = HERE
NAME = "flexi_cuffs"
MM = 0.001
TITLES = {"open": "FlexiCuffs_Open", "closed": "FlexiCuffs_Closed", "folded": "FlexiCuffs_Folded"}
FINE = {"open": (0.09, 11.0), "closed": (0.09, 12.0), "folded": (0.24, 36.0)}    # how closely each form keeps to its curves
MAPS = (("basecolor", "sRGB"), ("normal", "Non-Color"), ("roughness", "Non-Color"), ("metallic", "Non-Color"))
AT = {"R": 0.0, "L": 60.0, "block": 140.0, "band": 200.0}                        # where each piece lies for the bake
BLOCK_TURN = Matrix.Translation((0, AT["block"], 0))

# In the game open and closed lie flat, x to the right, the tails back along +Z and the forearms along Y.
# Folded hangs upright with its flat side along the vest behind it. These are Blender's axes for x, v and w.
LYING = Matrix(((MM, 0, 0, 0), (0, MM, 0, 0), (0, 0, MM, 0), (0, 0, 0, 1)))
HANGING = Matrix(((MM, 0, 0, 0), (0, 0, -MM, 0), (0, MM, 0, 0), (0, 0, 0, 1)))


def pieces(form, sheet):
    """The parts of one form in millimetres, and the straps' middle lines."""
    sag, turn = FINE[form]
    drawn = dict(zip("RL", paths.FORMS[form]()))
    out, lines = {}, {}
    for which, path in drawn.items():
        out[which] = strap.low(path, sheet, which, sag, turn, turned=which == "L")
        line = strap.Line(path)
        line.world = path * ((-1, 1, -1) if which == "L" else (1, 1, 1))
        lines[which] = line
    out["block"] = block.low(sheet)
    if form == "folded":
        out["band"] = band.low(band.ring([(drawn["R"], 1), (drawn["L"], -1)]), sheet)
    return out, lines


def middle(form, parts):
    """Where the form's own origin goes, in x, v and w."""
    if form != "folded":
        return Vector()
    xs = [v.co.x for name in "RL" for v in parts[name].verts]
    return Vector(((min(xs) + max(xs)) / 2, z.BAND_V, -z.BLOCK_W / 2))


def sockets(form):
    """Place, x axis and y axis of each socket in the game's axes, in millimetres from the form's origin."""
    c = z.WRIST_CENTRE
    return {"open": {"socket.hand": ((0, 0, 0), (1, 0, 0), (0, 1, 0))},
            "closed": {"socket.wrist_left": ((-c, 0, 0), (0, 0, -1), (0, -1, 0)),
                       "socket.wrist_right": ((c, 0, 0), (0, 0, 1), (0, -1, 0))},
            "folded": {"socket.attach": ((0, 0, 0), (1, 0, 0), (0, 1, 0))}}[form]


def assemble(form, sheet, material):
    parts, lines = pieces(form, sheet)
    wrong = checks.inside_out(parts) + checks.crossings(parts, lines)
    if wrong:
        raise SystemExit("flexi_cuffs: %s: %s" % (form, "; ".join(wrong)))
    pairs = [("R", "L"), *((a, "band") for a in "RL" if "band" in parts)]
    print("flexi_cuffs: %s: triangles %s" % (form, {k: sum(len(f.verts) - 2 for f in bm.faces) for k, bm in parts.items()}))
    print("flexi_cuffs: %s: nothing crosses; least room %s" % (form, ", ".join("%s to %s %.2f mm" % (a, b, checks.gap(parts, a, b)) for a, b in pairs)))
    origin = middle(form, parts)
    whole = bmesh.new()
    for bm in parts.values():
        mesh = bpy.data.meshes.new("part")
        bm.to_mesh(mesh)
        whole.from_mesh(mesh)
        bpy.data.meshes.remove(mesh)
        bm.free()
    bmesh.ops.triangulate(whole, faces=whole.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
    whole.transform((LYING if form != "folded" else HANGING) @ Matrix.Translation(-origin))
    title = TITLES[form]
    mesh = bpy.data.meshes.new(title)
    whole.to_mesh(mesh)
    whole.free()
    mesh.materials.append(material)
    obj = bpy.data.objects.new(title, mesh)
    home = bpy.data.collections.new(form.capitalize())
    bpy.context.scene.collection.children.link(home)
    home.objects.link(obj)
    for name, (spot, across, up) in sockets(form).items():
        empty = bpy.data.objects.new(name, None)
        empty.empty_display_type, empty.empty_display_size = "PLAIN_AXES", 0.02
        home.objects.link(empty)
        empty.parent = obj
        x, y = (kc.game(*a) for a in (across, up))
        out = Matrix((x, x.cross(y) * -1, y)).transposed().to_4x4()
        out.translation = kc.game(*spot) * MM
        empty.matrix_basis = out
    return obj


def show(form):
    for name in TITLES:
        c = bpy.data.collections[name.capitalize()]
        c.hide_render = c.hide_viewport = name != form
    bpy.context.view_layer.update()


def _object(name, bm, mat=None):
    bm.transform(LYING)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if mat:
        mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def bake(sheet):
    """Everything is baked lying straight, so all three forms can bend the one set of straps."""
    long = sheets.BAND_LONG
    low = [strap.low(strap.straight(AT[k]), sheet, k, caps=False) for k in "RL"]
    body = block.low(sheet)
    body.transform(BLOCK_TURN)
    low += [body, band.flat(sheet, AT["band"], long, False)]
    target = kc.join([_object("low_%d" % i, bm) for i, bm in enumerate(low)], NAME + "_bake")
    fine = block.high()
    fine.transform(BLOCK_TURN)
    high = [_object("high_" + k, strap.high(AT[k]), shading.strap(k, AT[k], shading.marks(k))) for k in "RL"]
    high += [_object("high_block", fine, shading.block(AT["block"])),
             _object("high_band", band.flat(sheet, AT["band"], long, True), shading.rubber())]
    for obj, angle in zip(high, (40, 40, 25, 50)):
        kc.smooth_by_angle(obj, angle)
    images = kc.bake_high_to_low(target, high, NAME, size=sheets.SIZE, extrusion=0.0006, max_ray_distance=0.0013, samples=64, margin=4)
    used = target.data.materials[0]
    for obj in [target, *high]:
        mesh = obj.data
        bpy.data.objects.remove(obj)
        bpy.data.meshes.remove(mesh)
    bpy.data.materials.remove(used)
    for mat in [m for m in bpy.data.materials if not m.users]:
        bpy.data.materials.remove(mat)
    return images


def load():
    images = {}
    for key, space in MAPS:
        img = bpy.data.images.load(os.path.join(HERE, "textures", "%s_%s.png" % (NAME, key)))
        img.name, img.colorspace_settings.name = "%s_%s" % (NAME, key), space
        images[key] = img
    return images


def finish(images):
    mat = bpy.data.materials.new(NAME)
    mat.use_nodes = True
    mat.use_backface_culling = True
    nt, shader = mat.node_tree, kc._principled(mat)
    for key, name in (("basecolor", "Base Color"), ("roughness", "Roughness"), ("metallic", "Metallic"), ("normal", "Normal")):
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image, tex.label = images[key], key
        out = tex.outputs["Color"]
        if key == "normal":
            node = nt.nodes.new("ShaderNodeNormalMap")
            nt.links.new(out, node.inputs["Color"])
            out = node.outputs["Normal"]
        nt.links.new(out, shader.inputs[name])
    return mat


def export(path, objects):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for o in bpy.context.view_layer.objects:
        o.select_set(o in objects)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True,
                              export_image_format=kc.GLB_IMAGE_FORMAT, export_image_quality=kc.GLB_IMAGE_QUALITY,
                              export_jpeg_quality=kc.GLB_IMAGE_QUALITY, export_materials="EXPORT", export_extras=True,
                              export_cameras=False, export_lights=False, export_animations=False)
    print("flexi_cuffs: wrote %s (%.2f MB)" % (path, os.path.getsize(path) / 1e6))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default="v1")
    parser.add_argument("--bake", action="store_true")
    parser.add_argument("--out", help="save the meshes with the tracked textures here")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    args, _ = parser.parse_known_args(argv)

    kc.reset_scene()
    sheet = sheets.Sheet()
    material = finish(bake(sheet) if args.bake else load())
    objects = {form: assemble(form, sheet, material) for form in TITLES}
    good = True
    print("flexi_cuffs: each strap %.0f mm long, wrists %.0f mm apart" % (paths.STRAP, 2 * z.WRIST_CENTRE))
    for form, obj in objects.items():
        show(form)
        tris = kc.tris([obj])
        print("flexi_cuffs: %s: %d triangles, %s mm (x/y/z)" % (obj.name, tris, kc.dimensions_mm([obj])))
        result = kc.qa([obj])
        good = good and result["pass"]
        for line in result["errors"] + result["warnings"]:
            print("flexi_cuffs: QA %s" % line)
        if args.bake:
            path = os.path.join(kc.KIT_DIR, "%s_%s.glb" % (NAME, form))
            export(path, [obj, *obj.children])
            checks.read_back(path, obj.name, tris, sockets(form))
    print("flexi_cuffs: QA pass=%s" % good)
    show("open")
    if args.bake:
        kc.save_blend(NAME)
        path = outdir.master(NAME + "_master.blend")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=path, copy=True)
        print("flexi_cuffs: wrote %s" % path)
    if args.out:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.out), copy=True)
    if not good:
        raise SystemExit("flexi_cuffs: QA failed")


main()
