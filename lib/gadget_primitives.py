import math
import os
import sys

import bpy
from mathutils import Euler, Matrix, Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
BLENDS = GLBS = os.path.join(ROOT, "out", "equipment")

THROWABLE = ("socket.hand", "socket.pin", "socket.spoon")
PLACED = ("socket.hand", "socket.face")

GAME_TO_BLENDER = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def game(x, y, z):
    return (GAME_TO_BLENDER @ Vector((x, y, z, 1.0))).to_3d()


def material(name, colour, metallic=0.0, roughness=0.6):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = colour + (1.0,)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    return mat


def cylinder(root, mat, radius, depth, centre, axis="Y", vertices=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth,
                                        location=game(*centre))
    obj = bpy.context.active_object
    if axis == "Z":
        obj.rotation_euler = Euler((math.pi / 2, 0, 0))
    elif axis == "X":
        obj.rotation_euler = Euler((0, math.pi / 2, 0))
    return finish(obj, root, mat)


def cube(root, mat, size, centre):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=game(*centre))
    obj = bpy.context.active_object
    obj.scale = (size[0], size[2], size[1])
    return finish(obj, root, mat)


def sphere(root, mat, radius, centre):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=radius,
                                         location=game(*centre))
    return finish(bpy.context.active_object, root, mat)


def torus(root, mat, major, minor, centre):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor,
                                     major_segments=20, minor_segments=8,
                                     location=game(*centre), rotation=(0, math.pi / 2, 0))
    return finish(bpy.context.active_object, root, mat)


def finish(obj, root, mat):
    obj.data.materials.append(mat)
    obj.parent = root
    return obj


def socket(root, name, at, turn=(0.0, 0.0, 0.0)):
    empty = bpy.data.objects.new(name, None)
    empty.empty_display_type = "PLAIN_AXES"
    empty.empty_display_size = 0.01
    bpy.context.scene.collection.objects.link(empty)
    empty.parent = root
    empty.location = game(*at)
    empty.rotation_euler = Euler(tuple(math.radians(a) for a in turn))
    return empty


def flashbang(root):
    body = material("flashbang_body", (0.18, 0.2, 0.12))
    steel = material("steel", (0.55, 0.55, 0.55), metallic=0.8, roughness=0.4)
    cylinder(root, body, 0.022, 0.110, (0.0, 0.0, 0.0))
    cylinder(root, steel, 0.016, 0.022, (0.0, 0.066, 0.0))
    cube(root, steel, (0.008, 0.100, 0.004), (0.0, 0.020, 0.024))
    torus(root, steel, 0.011, 0.0018, (0.016, 0.070, 0.0))
    socket(root, "socket.hand", (0.0, 0.0, 0.0))
    socket(root, "socket.pin", (0.027, 0.070, 0.0))
    socket(root, "socket.spoon", (0.0, -0.030, 0.026))


def frag(root):
    body = material("frag_body", (0.22, 0.25, 0.14))
    steel = material("steel", (0.55, 0.55, 0.55), metallic=0.8, roughness=0.4)
    sphere(root, body, 0.032, (0.0, 0.0, 0.0))
    cylinder(root, steel, 0.012, 0.026, (0.0, 0.040, 0.0))
    cube(root, steel, (0.008, 0.060, 0.004), (0.0, 0.020, 0.030))
    torus(root, steel, 0.011, 0.0018, (0.014, 0.046, 0.0))
    socket(root, "socket.hand", (0.0, 0.0, 0.0))
    socket(root, "socket.pin", (0.025, 0.046, 0.0))
    socket(root, "socket.spoon", (0.0, -0.010, 0.032))


def breaching_charge(root):
    board = material("charge_board", (0.45, 0.38, 0.25))
    charge = material("charge_strip", (0.3, 0.3, 0.28))
    tape = material("charge_tape", (0.12, 0.12, 0.12))
    cube(root, board, (0.080, 0.300, 0.012), (0.0, 0.0, 0.0))
    cube(root, charge, (0.040, 0.280, 0.016), (0.0, 0.0, 0.014))
    cube(root, tape, (0.084, 0.020, 0.030), (0.0, 0.0, 0.010))
    cube(root, tape, (0.012, 0.090, 0.012), (0.0, 0.0, 0.040))
    socket(root, "socket.hand", (0.0, 0.0, 0.040))
    socket(root, "socket.face", (0.0, 0.0, -0.006))


def camera(root):
    shell = material("camera_shell", (0.08, 0.08, 0.09))
    glass = material("camera_lens", (0.05, 0.1, 0.2), metallic=0.5, roughness=0.1)
    cube(root, shell, (0.070, 0.045, 0.030), (0.0, 0.0, 0.0))
    cylinder(root, glass, 0.010, 0.010, (0.0, 0.005, 0.019), axis="Z")
    socket(root, "socket.hand", (0.0, 0.0, 0.0))
    socket(root, "socket.face", (0.0, 0.0, -0.015))


GADGETS = {
    "flashbang": (flashbang, THROWABLE),
    "frag": (frag, THROWABLE),
    "breaching_charge": (breaching_charge, PLACED),
    "camera": (camera, PLACED),
}


def check(name, required):
    found = sorted(o.name for o in bpy.data.objects if o.name.startswith("socket."))
    if found != sorted(required):
        raise SystemExit("gadget: %s carries %s, its kind needs %s" % (name, found, sorted(required)))
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    corners = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    low = Vector([min(c[i] for c in corners) for i in range(3)]) - Vector((0.01,) * 3)
    high = Vector([max(c[i] for c in corners) for i in range(3)]) + Vector((0.01,) * 3)
    for empty in (o for o in bpy.data.objects if o.name.startswith("socket.")):
        point = empty.matrix_world.translation
        if not all(low[i] <= point[i] <= high[i] for i in range(3)):
            raise SystemExit("gadget: %s's %s lies outside it" % (name, empty.name))


def build(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    maker, required = GADGETS[name]
    maker(root)
    check(name, required)
    hand = bpy.data.objects["socket.hand"].location.copy()
    for obj in root.children:
        obj.location -= hand
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    for obj in root.children:
        if obj.type == "MESH":
            obj.select_set(True)
    bpy.context.view_layer.objects.active = next(o for o in root.children if o.type == "MESH")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    os.makedirs(BLENDS, exist_ok=True)
    os.makedirs(GLBS, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLENDS, name + ".blend"))
    out = os.path.join(GLBS, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True,
                              export_yup=True, use_selection=False, export_extras=True,
                              export_cameras=False, export_lights=False)
    sockets = sorted(o.name for o in bpy.data.objects if o.name.startswith("socket."))
    print("gadget: wrote %s (%d meshes, %s)" % (out, len([o for o in root.children
                                                          if o.type == "MESH"]),
                                                ", ".join(sockets)))


def main():
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(GADGETS)
    for name in names:
        build(name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
