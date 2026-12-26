"""A hand-carried ballistic entry shield of the 1990s, for the left arm.

  build.py -- --tag v1            stills of the fine source
  build.py -- --bake              textures, the .blend, two glbs (plain, and with the POLICE panel) and the master
  build.py -- --out FILE.blend    the plain meshes with the textures already in textures/
"""
import argparse
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.normpath(os.path.join(HERE, "..", "..", "..", "lib"))]

import kit_common as kc
import outdir
from shield import body, export, frame as F, handle, layout, lettering, panel, shading, strap, window

kc.ITEM_DIR = HERE
NAME = F.NAME
SIZE = 2048
SMOOTH = 62.0
BUDGET = 4200
GLASS_ALPHA = 0.26
MAPS = (("basecolor", "sRGB"), ("normal", "Non-Color"), ("roughness", "Non-Color"), ("metallic", "Non-Color"))

# part: (object, builder, finish, UV weight, cut into the shell's columns)
PARTS = {
    "face": ("", lambda hi: body.shell(1, hi), "face", 0.86, True),
    "back": ("", lambda hi: body.shell(-1, hi), "back", 1.12, True),
    "trim": ("", body.trim, "trim", 0.80, True),
    "frame_front": ("", lambda hi: body.window_frame(1, hi), "frame", 1.10, True),
    "frame_back": ("", lambda hi: body.window_frame(-1, hi), "frame", 1.35, True),
    "frame_bolts_front": ("", lambda hi: body.frame_bolts(1, hi), "bolt", 1.3, False),
    "frame_bolts_back": ("", lambda hi: body.frame_bolts(-1, hi), "bolt", 1.6, False),
    "covers": ("", body.covers, "cover", 1.1, False),
    "forearm_pad": ("", body.forearm_pad, "foam", 1.20, True),
    "knuckle_pad": ("", body.knuckle_pad, "foam_plain", 1.20, True),
    "anchor_left": ("", lambda hi: body.anchor(-1, hi), "steel", 1.35, False),
    "anchor_right": ("", lambda hi: body.anchor(1, hi), "steel", 1.35, False),
    "anchor_bolts": ("", body.anchor_bolts, "bolt", 1.6, False),
    "label": ("", body.label, "label", 2.9, True),
    "glass": (".glass", window.glass, "glass", 0.80, True),
    "webbing": (".strap", strap.webbing, "webbing", 1.45, False),
    "buckle": (".strap", strap.buckle, "plastic", 1.6, False),
    "handle_bar": (".handle", handle.bar, "handle", 1.45, False),
    "handle_grip": (".handle", handle.grip, "grip", 1.45, False),
    "handle_feet": (".handle", handle.feet, "steel", 1.35, False),
    "handle_bolts": (".handle", handle.bolts, "bolt", 1.6, False),
    "panel": (".police", panel.plate, "panel", 1.00, True),
}
EXTRAS = {"label": (lettering.label, "ink"), "panel": (lettering.police, "letters")}


def flat_to_mesh(name, piece, hi, cut):
    bm = piece.bm
    if cut:
        F.cut_columns(bm, 10.0 if hi else None)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if not hi or len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")
    for v in bm.verts:
        v.co = F.bend(*v.co)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def true_normals(obj):
    """Give faces that lie along the shell the curve's own normals: averaged ones leave streaks down it."""
    mesh = obj.data
    normals = [n.vector.copy() for n in mesh.corner_normals]
    for poly in mesh.polygons:
        out = F.outwards(poly.center)
        lean = poly.normal.dot(out)
        if abs(lean) > math.cos(math.radians(4.0)):
            for l in poly.loop_indices:
                normals[l] = F.outwards(mesh.vertices[mesh.loops[l].vertex_index].co) * math.copysign(1.0, lean)
    mesh.normals_split_custom_set(normals)


def build_low():
    made = {}
    for name, (_, make, _, _, cut) in PARTS.items():
        made[name] = flat_to_mesh("low_" + name, make(False), False, cut)
        kc.smooth_by_angle(made[name], SMOOTH)
        if cut:
            true_normals(made[name])
    layout.pack([(made[name].data, PARTS[name][3]) for name in PARTS], SIZE)
    return made


def build_high():
    web = strap.webbing(False)
    length = max(v[web.loc].x for v in web.bm.verts)
    web.bm.free()
    m = shading.materials(length, strap.SEWN)
    made = {}
    for name, (_, make, finish, _, cut) in PARTS.items():
        obj = flat_to_mesh("high_" + name, make(True), True, cut)
        obj.data.materials.append(m[finish])
        if finish == "glass":
            obj.data.materials.append(m["glass_edge"])
            for poly, kind in zip(obj.data.polygons, obj.data.attributes["kind"].data):
                poly.material_index = 1 if kind.value == window.EDGE else 0
        kc.smooth_by_angle(obj, 40.0)
        if cut:
            true_normals(obj)
        made[name] = [obj]
        if name in EXTRAS:
            letters, ink = EXTRAS[name]
            obj = flat_to_mesh("high_%s_letters" % name, letters(), True, True)
            obj.data.materials.append(m[ink])
            made[name].append(obj)
    return made


def bake(low, high):
    """Bake a joined copy with every part standing well apart from the rest, so that no ray strays to a neighbour."""
    copies = []
    for k, name in enumerate(PARTS):
        away = Vector(((k % 5) * 1.5, (k // 5) * 1.0, 0.0))
        obj = bpy.data.objects.new("bake_" + name, low[name].data.copy())
        bpy.context.scene.collection.objects.link(obj)
        obj.data.transform(Matrix.Translation(away))
        copies.append(obj)
        for o in high[name]:
            o.location = away
    joined = kc.join(copies, NAME + "_bake")
    joined.data.materials.append(bpy.data.materials.new("bake_slot"))
    images = kc.bake_high_to_low(joined, [o for objs in high.values() for o in objs], NAME, size=SIZE, extrusion=0.0022,
                                 max_ray_distance=0.0050, margin=4)
    finished = joined.data.materials[0]
    mesh = joined.data
    bpy.data.objects.remove(joined)
    bpy.data.meshes.remove(mesh)
    bpy.data.materials.remove(finished)
    for obj in [o for objs in high.values() for o in objs]:
        mesh = obj.data
        bpy.data.objects.remove(obj)
        bpy.data.meshes.remove(mesh)
    for mat in [m for m in bpy.data.materials if m.name.startswith("bs_") or m.name == "bake_slot"]:
        bpy.data.materials.remove(mat)
    for img in [i for i in bpy.data.images if i.name.startswith("bs_")]:
        bpy.data.images.remove(img)
    return images


def load_images():
    images = {}
    for key, space in MAPS:
        img = bpy.data.images.load(os.path.join(HERE, "textures", "%s_%s.png" % (NAME, key)))
        img.name, img.colorspace_settings.name = "%s_%s" % (NAME, key), space
        images[key] = img
    return images


def finished_material(name, images):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = True
    nt, shader = mat.node_tree, kc._principled(mat)
    for key, socket in (("basecolor", "Base Color"), ("roughness", "Roughness"), ("metallic", "Metallic"), ("normal", "Normal")):
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image, tex.label = images[key], key
        out = tex.outputs["Color"]
        if key == "normal":
            node = nt.nodes.new("ShaderNodeNormalMap")
            nt.links.new(out, node.inputs["Color"])
            out = node.outputs["Normal"]
        nt.links.new(out, shader.inputs[socket])
    return mat


def assemble(low, images):
    """Join the parts into the shield's objects, each with its origin where it turns or in its middle."""
    solid = finished_material(NAME + "_baked", images)
    clear = finished_material(NAME + "_glass", images)
    kc._principled(clear).inputs["Alpha"].default_value = GLASS_ALPHA
    clear.surface_render_method = "BLENDED"
    edge = finished_material(NAME + "_glass_edge", images)
    edge.use_backface_culling = False

    shield, option = bpy.data.collections.new("Shield"), bpy.data.collections.new("Panel_Police")
    for c in (shield, option):
        bpy.context.scene.collection.children.link(c)
    pivots = {"": F.bend(0.0, 0.0, F.HEIGHT / 2), ".glass": F.bend(0.0, 0.0, F.WINDOW_V), ".handle": Vector(),
              ".strap": F.bend(*_flat(F.at_strap, F.ANCHOR_D)), ".police": F.bend(F.PANEL[0], F.FACE, F.PANEL[1])}
    made = {}
    for suffix, pivot in pivots.items():
        obj = kc.join([low[n] for n in PARTS if PARTS[n][0] == suffix], NAME + suffix)
        mesh = obj.data
        if suffix == ".glass":
            for mat in (clear, edge):
                mesh.materials.append(mat)
            for poly, kind in zip(mesh.polygons, mesh.attributes["kind"].data):
                poly.material_index = 1 if kind.value == window.EDGE else 0
        else:
            mesh.materials.append(solid)
        for layer in ("isl", "kind", "loc"):
            mesh.attributes.remove(mesh.attributes[layer])
        mesh.transform(Matrix.Translation(-pivot))
        obj.location = pivot
        bpy.context.scene.collection.objects.unlink(obj)
        (option if suffix == ".police" else shield).objects.link(obj)
        made[suffix] = obj
    root = made[""]
    for suffix, obj in made.items():
        if obj is not root:
            obj.parent, obj.location = root, pivots[suffix] - pivots[""]
    middle = (F.PAD_TOP + F.STRAP_TOP) / 2
    sockets = [_socket("socket.hand", made[".handle"], pivots[".handle"], F.at_hand, F.BAR_D, shield),
               _socket("socket.forearm", made[".strap"], pivots[".strap"], F.at_strap, middle, shield)]
    bpy.context.view_layer.update()
    return made, sockets


def _flat(place, d):
    u, v = place(0.0, 0.0)
    return u, d, v


def _socket(name, parent, pivot, place, d, collection):
    empty = bpy.data.objects.new(name, None)
    empty.empty_display_type, empty.empty_display_size = "PLAIN_AXES", 0.03
    collection.objects.link(empty)
    empty.parent = parent
    empty.matrix_basis = Matrix.Translation(F.bend(*_flat(place, d)) - pivot) @ F.axes(place).to_4x4()
    return empty


def hide_panel(hidden):
    c = bpy.data.collections["Panel_Police"]
    c.hide_render = c.hide_viewport = hidden
    bpy.context.view_layer.update()


def check(objects):
    result = kc.qa(objects)
    print("shield: QA pass=%s" % result["pass"])
    for kind in ("errors", "warnings"):
        for line in result[kind]:
            print("shield: QA %s: %s" % (kind[:-1], line))
    return result["pass"]


def save(path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path))
    print("shield: wrote %s" % path)


STILLS = {"front": ((0.5, -0.25, 1.0), (0, 1, 0)), "back": ((-0.55, -0.3, -1.0), (0, 1, 0)), "behind": ((0, 0, -1), (0, 1, 0)),
          "above": ((0, -1, 0), (0, 0, -1))}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default="v1")
    parser.add_argument("--bake", action="store_true")
    parser.add_argument("--out", help="save the plain meshes with the tracked textures here")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    args, _ = parser.parse_known_args(argv)

    kc.reset_scene()
    kc.VIEWS = STILLS
    low = build_low()
    if not args.bake and not args.out:
        for obj in low.values():
            obj.hide_render = True
        kc.render_iteration(NAME, args.tag, [o for name, objs in build_high().items() if name != "panel" for o in objs])
        return
    images = bake(low, build_high()) if args.bake else load_images()
    made, sockets = assemble(low, images)
    plain = [o for suffix, o in made.items() if suffix != ".police"]
    counts = {o.name: kc.tris([o]) for o in made.values()}
    total = sum(counts[o.name] for o in plain)
    print("shield: %d triangles without the panel, %s" % (total, counts))
    lo, hi = (Vector([f((o.matrix_world @ v.co)[k] for v in o.data.vertices) for k in range(3)])
              for o in (made[""],) for f in (min, max))
    print("shield: %.1f wide, %.1f tall, %.1f deep over the curve (mm)" % tuple((hi - lo)[k] * 1000 for k in (0, 2, 1)))
    if total > BUDGET:
        raise SystemExit("shield: over the budget of %d triangles" % BUDGET)
    good = check(list(made.values()))
    if args.bake:
        folder = kc.KIT_DIR
        export.write(os.path.join(folder, NAME + "_police.glb"), list(made.values()) + sockets)
        export.verify(os.path.join(folder, NAME + "_police.glb"), list(made.values()) + sockets, sum(counts.values()))
        export.write(os.path.join(folder, NAME + ".glb"), plain + sockets)
        export.verify(os.path.join(folder, NAME + ".glb"), plain + sockets, total)
        hide_panel(True)
        kc.save_blend(NAME)
        save(outdir.master(NAME + "_master.blend"))
        kc.render_iteration(NAME, "baked", plain)
    else:
        hide_panel(True)
        save(args.out)
    if not good:
        raise SystemExit("shield: QA failed")


main()
