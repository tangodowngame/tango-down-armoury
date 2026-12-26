"""AN/PVS-7B pattern night vision goggles and their helmet mount, fitted to the armoury's PASGT helmet.

  build.py -- --tag v1                     stills of the fine source
  build.py -- --bake [--helmet HELMET.glb] textures, the .blend, two glbs (off, and the lit eyepieces) and the master
  build.py -- --out FILE.blend             the plain meshes with the textures already in textures/

--helmet puts the helmet in the master or in FILE.blend for pictures, in a hidden collection. It never goes in the glbs or
in the .blend beside them.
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
import outdir
from pvs7 import export, goggles as G, layout, mount as M, shading, sizes as S
from pvs7.shapes import facing

kc.ITEM_DIR = HERE
NAME = "an_pvs7"
MASTER = "night_vision_master.blend"
SIZE = 2048
BUDGET = 6600
GLOW = 0.2
MAPS = (("basecolor", "sRGB"), ("normal", "Non-Color"), ("roughness", "Non-Color"), ("metallic", "Non-Color"))
GLASS = (NAME + "_glass", NAME + "_glow")
BODY_AT = (0.0, 90.0, 0.0)
BRACKET_AT = (0.0, 128.0, 50.0)


def plan(hi):
    """Every baked object: its pieces and its origin. The mount's are in the helmet's frame, the rest in the goggles'."""
    knob = (S.SWITCH[0], 112.0, S.SWITCH[1])
    return {
        NAME + ".bracket": ([M.plate(hi), M.hooks(hi), M.lugs(hi), M.strap(hi), M.buckle(hi)], BRACKET_AT),
        NAME + ".arm": ([M.arm(hi)], tuple(S.HINGE)),
        NAME: ([G.housing(hi), G.rail(hi), G.eyepiece(hi), G.barrel(hi), G.lamp(hi), G.switch_boss(hi), G.battery(hi), G.latch(hi),
                G.label(hi)], BODY_AT),
        NAME + ".focus_ring": ([G.focus_ring(hi)], (0, 136.5, S.LENS_Z)),
        NAME + ".switch": ([G.switch(hi)], knob),
        NAME + ".battery_cap": ([G.battery_cap(hi)], (78.0, *S.BATTERY)),
        NAME + ".eyecup_left": ([G.eyecup(-1, hi)], (-S.EYE_HALF, 21.5, 0)),
        NAME + ".eyecup_right": ([G.eyecup(1, hi)], (S.EYE_HALF, 21.5, 0)),
    }


def lens_objects(off, on):
    out = {}
    for suffix, kind, pivot, mat in ((".glass_front", "front", (0, 159.5, S.LENS_Z), off), (".glass_rear", "rear", (0, 23.0, 0), off),
                                     (".glass_rear_on", "rear", (0, 23.0, 0), on)):
        lenses = [(facing(at, out_way), by, r, n, corner) for at, out_way, r, by, n, corner in G.lenses(kind)]
        out[NAME + suffix] = (layout.glass(NAME + suffix, lenses, pivot, mat), pivot)
    return out


def place(objects, pivots):
    """The bracket carries the arm, the arm the goggles, the goggles the rest. Down is the arm at rest."""
    mm = lambda p: Vector(p) * S.MM
    sight = S.SIGHT.copy()
    sight.translation *= S.MM
    world = {}
    for name in objects:
        if name in (NAME + ".bracket", NAME + ".arm"):
            world[name] = Matrix.Translation(mm(pivots[name]))
        else:
            world[name] = sight @ Matrix.Translation(mm(pivots[name]))
    for name, obj in objects.items():
        above = {NAME + ".bracket": None, NAME + ".arm": NAME + ".bracket", NAME: NAME + ".arm"}.get(name, NAME)
        if above:
            obj.parent = objects[above]
            obj.matrix_basis = world[above].inverted() @ world[name]
        else:
            obj.matrix_basis = world[name]
    bpy.context.view_layer.update()


def sockets(bracket, body):
    """socket.mount meets the helmet's socket.goggles; socket.head is the wearer's own, on the goggles."""
    out = []
    pitch = Matrix.Rotation(math.radians(S.SOCKET_PITCH), 4, "X")
    head = S.WEARER.copy()
    head.translation *= S.MM
    for name, parent, matrix in (("socket.mount", bracket, Matrix.Translation(Vector(S.SOCKET_GOGGLES) * S.MM) @ pitch),
                                 ("socket.head", body, head)):
        empty = kc.socket(name, (0, 0, 0), parent)
        empty.matrix_parent_inverse = Matrix()
        empty.matrix_basis = parent.matrix_world.inverted() @ matrix
        out.append(empty)
    bpy.context.view_layer.update()
    return out


def finished(images):
    mat = bpy.data.materials.new(NAME + "_baked")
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


def load(name, space):
    img = bpy.data.images.load(os.path.join(HERE, "textures", name + ".png"))
    img.name, img.colorspace_settings.name = name, space
    return img


def in_collection(name, objects, hidden=False):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    for o in objects:
        for old in list(o.users_collection):
            old.objects.unlink(o)
        c.objects.link(o)
    c.hide_render = c.hide_viewport = hidden
    return c


def add_helmet(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    new = [o for o in bpy.data.objects if o not in before]
    in_collection("Helmet_For_Fitting", new, hidden=True)
    for o in new:
        if o.name.startswith("socket."):
            o.name = "helmet." + o.name.split(".")[1]


def save(path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path))
    print("%s: wrote %s" % (NAME, path))


def tidy():
    for blocks in (bpy.data.materials, bpy.data.images, bpy.data.meshes):
        for block in [b for b in blocks if not b.users]:
            blocks.remove(block)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default="v1")
    parser.add_argument("--bake", action="store_true")
    parser.add_argument("--helmet", help="a helmet glb to show it on, in the master or --out only")
    parser.add_argument("--out", help="save the plain meshes with the tracked textures here")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    args, _ = parser.parse_known_args(argv)

    kc.reset_scene()
    kc.VIEWS = {"front": ((-0.55, -0.35, 1.0), (0, 1, 0)), "back": ((0.5, -0.35, -1.0), (0, 1, 0)), "side": ((-1, 0, 0), (0, 1, 0))}
    mats = shading.materials()
    fine = not args.bake and not args.out
    parts = plan(fine)
    pivots = {name: pivot for name, (_, pivot) in parts.items()}
    low = layout.gather(parts, mats, NAME + "_low", None if fine else SIZE)
    if args.bake:
        stood = layout.stand_apart(plan(True), mats)
        images = kc.bake_high_to_low(low, stood, NAME, size=SIZE, extrusion=0.0017, max_ray_distance=0.0036, samples=32, margin=5)
        for obj in stood:
            bpy.data.objects.remove(obj)
        used = low.data.materials[0]
        low.data.materials.clear()
        bpy.data.materials.remove(used)
        low.data.materials.append(finished(images))
        colour, glow = shading.glass_pictures(GLASS)
    elif args.out:
        low.data.materials.clear()
        low.data.materials.append(finished({key: load("%s_%s" % (NAME, key), space) for key, space in MAPS}))
        colour, glow = (load(name, "sRGB") for name in GLASS)
    else:
        colour, glow = shading.glass_pictures(GLASS)
    if not fine:
        for p in low.data.polygons:
            p.material_index = 0
    objects = layout.split(low, parts)
    for name, (obj, pivot) in lens_objects(shading.glass_material(NAME + "_glass", colour),
                                           shading.glass_material(NAME + "_glass_on", colour, glow, GLOW)).items():
        objects[name], pivots[name] = obj, pivot
    place(objects, pivots)
    lit = objects.pop(NAME + ".glass_rear_on")
    shown = list(objects.values())
    if fine:
        lit.hide_render = True
        kc.render_iteration(NAME, args.tag, shown)
        return

    ends = sockets(objects[NAME + ".bracket"], objects[NAME])
    counts = {o.name: kc.tris([o]) for o in shown}
    print("%s: %d triangles, %s" % (NAME, sum(counts.values()), counts))
    result = kc.qa(shown)
    for kind in ("errors", "warnings"):
        for line in result[kind]:
            print("%s: QA %s: %s" % (NAME, kind[:-1], line))
    print("%s: QA pass=%s" % (NAME, result["pass"]))
    if sum(counts.values()) > BUDGET:
        raise SystemExit("%s: over the budget of %d triangles" % (NAME, BUDGET))
    if args.bake:
        export.write(os.path.join(kc.KIT_DIR, NAME + ".glb"), shown + ends)
        # at its own origin, so that it hangs from the glass it replaces with no offset
        stands, lit.parent, lit.matrix_basis = lit.matrix_basis.copy(), None, Matrix()
        bpy.context.view_layer.update()
        export.write(os.path.join(kc.KIT_DIR, NAME + "_glow.glb"), [lit])
        lit.parent, lit.matrix_basis = objects[NAME], stands
    in_collection("Goggles", [o for o in shown if o.name not in (NAME + ".bracket", NAME + ".arm")] + ends[1:])
    in_collection("Mount", [objects[NAME + ".bracket"], objects[NAME + ".arm"], ends[0]])
    in_collection("Glow_On", [lit], hidden=True)
    tidy()
    if args.bake:
        kc.save_blend(NAME)
    if args.helmet:
        add_helmet(args.helmet)
    save(outdir.master(MASTER) if args.bake else args.out)
    if args.bake:
        kc.render_iteration(NAME, "baked", shown)
    if not result["pass"]:
        raise SystemExit("%s: QA failed" % NAME)


main()
