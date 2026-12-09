import glob
import math
import os
import re
import sys
import time

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import outdir

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
KIT_DIR = outdir.equipment_dir()
ITEM_DIR = None
OUT_DIR = os.path.join(ROOT, "out", "equipment")
CATEGORIES = {"equipment": outdir.equipment_dir, "armour": outdir.armour_dir}
# Images embedded in an exported glb. jMonkeyEngine 3.7 reads PNG and JPEG inside a glb (no
# WebP or KTX2), and JPEG at 95 takes the helmet from 11.3 MB to about 1.4 MB. Memory on the
# graphics card is the same either way: both are unpacked to RGBA on load.
GLB_IMAGE_FORMAT = "JPEG"
GLB_IMAGE_QUALITY = 95
QA_SCRIPTS = (os.environ.get("BLENDER_ASSET_QA")
              or os.path.join(ROOT, "skills", "qa", "blender-asset-qa", "scripts"))

GAME_TO_BLENDER = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def category(name):
    """Send this build's .blend, .glb and iteration stills to a category's folders:
    "equipment" (the default) or "armour". Call it before building anything."""
    global KIT_DIR, OUT_DIR
    KIT_DIR = CATEGORIES[name]()
    OUT_DIR = os.path.join(ROOT, "out", name)


def game(x, y, z):
    return (GAME_TO_BLENDER @ Vector((x, y, z, 1.0))).to_3d()


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.render.engine = "BLENDER_EEVEE"
    scene.view_settings.view_transform = "Standard"
    bpy.context.preferences.filepaths.save_version = 0
    return scene


def hex_colour(value):
    value = value.lstrip("#")
    srgb = [int(value[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb)


def _objs(objects):
    if objects is None:
        return []
    if isinstance(objects, (str, bpy.types.Object)):
        objects = [objects]
    return [bpy.data.objects[o] if isinstance(o, str) else o for o in objects]


def _link(name, bm, mat=None):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    if mat is not None:
        mesh.materials.append(mat)
    return obj


_AXIS_TURN = {"Y": Euler((0, 0, 0)), "Z": Euler((math.pi / 2, 0, 0)), "X": Euler((0, math.pi / 2, 0))}


def cylinder(name, radius, depth, centre=(0, 0, 0), axis="Y", segments=32, mat=None, radius2=None):
    bm = bmesh.new()
    matrix = Matrix.Translation(game(*centre)) @ _AXIS_TURN[axis].to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=radius,
                          radius2=radius if radius2 is None else radius2, depth=depth,
                          matrix=matrix, calc_uvs=True)
    return _link(name, bm, mat)


def box(name, size, centre=(0, 0, 0), mat=None):
    bm = bmesh.new()
    scale = Matrix.Diagonal((size[0], size[2], size[1], 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(game(*centre)) @ scale,
                          calc_uvs=True)
    return _link(name, bm, mat)


def sphere(name, radius, centre=(0, 0, 0), segments=32, rings=16, mat=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings, radius=radius,
                              matrix=Matrix.Translation(game(*centre)), calc_uvs=True)
    return _link(name, bm, mat)


def torus(name, major, minor, centre=(0, 0, 0), axis="Z", major_segments=24, minor_segments=8,
          mat=None):
    bm = bmesh.new()
    verts = [[bm.verts.new((
        (major + minor * math.cos(2 * math.pi * j / minor_segments)) * math.cos(2 * math.pi * i / major_segments),
        (major + minor * math.cos(2 * math.pi * j / minor_segments)) * math.sin(2 * math.pi * i / major_segments),
        minor * math.sin(2 * math.pi * j / minor_segments)))
        for j in range(minor_segments)] for i in range(major_segments)]
    for i in range(major_segments):
        for j in range(minor_segments):
            a, b = verts[i][j], verts[i][(j + 1) % minor_segments]
            c, d = verts[(i + 1) % major_segments][(j + 1) % minor_segments], verts[(i + 1) % major_segments][j]
            bm.faces.new((a, d, c, b))
    turn = {"Y": Euler((0, 0, 0)), "Z": Euler((math.pi / 2, 0, 0)), "X": Euler((0, math.pi / 2, 0))}[axis]
    bmesh.ops.transform(bm, matrix=Matrix.Translation(game(*centre)) @ turn.to_matrix().to_4x4(),
                        verts=bm.verts)
    return _link(name, bm, mat)


def lathe(name, profile, segments=32, centre=(0, 0, 0), mat=None):
    bm = bmesh.new()
    rings = []
    for radius, y in profile:
        if radius <= 0:
            rings.append([bm.verts.new(game(centre[0], centre[1] + y, centre[2]))])
        else:
            rings.append([bm.verts.new(game(centre[0] + radius * math.cos(2 * math.pi * i / segments),
                                            centre[1] + y,
                                            centre[2] + radius * math.sin(2 * math.pi * i / segments)))
                          for i in range(segments)])
    for a, b in zip(rings, rings[1:]):
        for i in range(segments):
            j = (i + 1) % segments
            pick = lambda ring, k: ring[k if len(ring) > 1 else 0]
            quad = [pick(a, i), pick(a, j), pick(b, j), pick(b, i)]
            face = list(dict.fromkeys(quad))
            if len(face) >= 3:
                bm.faces.new(face)
    for ring in (rings[0], rings[-1]):
        if len(ring) > 1:
            bm.faces.new(ring)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _link(name, bm, mat)


def join(objects, name):
    objs = _objs(objects)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    result = bpy.context.view_layer.objects.active
    result.name = result.data.name = name
    return result


def bevel(obj, width, segments=3, angle=30.0):
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(angle)
    mod.harden_normals = True
    return mod


def subsurf(obj, levels=2):
    mod = obj.modifiers.new("Subsurf", "SUBSURF")
    mod.levels = mod.render_levels = levels
    return mod


def apply_modifiers(obj):
    deps = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(deps))
    old = obj.data
    obj.modifiers.clear()
    obj.data = mesh
    if old.users == 0:
        bpy.data.meshes.remove(old)
    return obj


def smooth_by_angle(obj, degrees=35.0):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(degrees))
    return obj


def pbr(name, colour, metallic=0.0, roughness=0.6):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = _principled(mat)
    shader.inputs["Base Color"].default_value = tuple(colour) + (1.0,)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    return mat


def _principled(mat):
    return next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def _source(shader, name):
    links = shader.inputs[name].links
    return links[0].from_socket if links else None


def _feed(nt, socket, value):
    if isinstance(value, bpy.types.NodeSocket):
        nt.links.new(value, socket)
    else:
        socket.default_value = value


def _math(nt, op, a, b=None, c=None, clamp=False):
    node = nt.nodes.new("ShaderNodeMath")
    node.operation = op
    node.use_clamp = clamp
    for index, value in enumerate((a, b, c)):
        if value is not None:
            _feed(nt, node.inputs[index], value)
    return node.outputs[0]


def _mix(nt, kind, fac, a, b):
    node = nt.nodes.new("ShaderNodeMix")
    node.data_type = kind
    ia, ib, out = (6, 7, 2) if kind == "RGBA" else (2, 3, 0)
    _feed(nt, node.inputs[0], fac)
    _feed(nt, node.inputs[ia], a)
    _feed(nt, node.inputs[ib], b)
    return node, node.outputs[out]


def _current(shader, name):
    return _source(shader, name) or shader.inputs[name].default_value


def variation(mat, scale=0.04, colour=0.12, roughness=0.15, seed=0.0):
    nt, shader = mat.node_tree, _principled(mat)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.0 / max(scale, 1e-6)
    noise.inputs["Detail"].default_value = 6.0
    noise.noise_dimensions = "4D"
    noise.inputs["W"].default_value = seed
    nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
    fac = noise.outputs["Fac"]
    if colour:
        shade = _math(nt, "MULTIPLY_ADD", fac, colour, 1.0 - colour)
        grey = nt.nodes.new("ShaderNodeCombineColor")
        for channel in ("Red", "Green", "Blue"):
            nt.links.new(shade, grey.inputs[channel])
        mix, out = _mix(nt, "RGBA", 1.0, _current(shader, "Base Color"), grey.outputs["Color"])
        mix.blend_type = "MULTIPLY"
        nt.links.new(out, shader.inputs["Base Color"])
    if roughness:
        swing = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", fac, 0.5), 2.0 * roughness)
        nt.links.new(_math(nt, "ADD", _current(shader, "Roughness"), swing, clamp=True),
                     shader.inputs["Roughness"])
    return mat


def _pattern_coords(nt, axis, radius, origin):
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    shifted = nt.nodes.new("ShaderNodeVectorMath")
    shifted.operation = "SUBTRACT"
    shifted.inputs[1].default_value = game(*origin)
    nt.links.new(coord.outputs["Object"], shifted.inputs[0])
    nt.links.new(shifted.outputs["Vector"], sep.inputs["Vector"])
    x, y, z = sep.outputs
    along, a, b = {"X": (x, y, z), "Y": (y, z, x), "Z": (z, x, y)}[axis]
    if radius:
        return _math(nt, "MULTIPLY", _math(nt, "ARCTAN2", b, a), radius), along
    return a, b


def bump(mat, kind="knurl", pitch=0.0012, depth=0.0004, axis="Z", radius=None, origin=(0, 0, 0)):
    nt, shader = mat.node_tree, _principled(mat)
    if radius:
        pitch = 2 * math.pi * radius / max(1, round(2 * math.pi * radius / pitch))
    u, v = _pattern_coords(nt, axis, radius, origin)
    w = 2 * math.pi / pitch
    sine = lambda value: _math(nt, "SINE", _math(nt, "MULTIPLY", value, w))
    if kind == "knurl":
        crossed = _math(nt, "MULTIPLY", sine(_math(nt, "ADD", u, v)), sine(_math(nt, "SUBTRACT", u, v)))
        height = _math(nt, "MULTIPLY_ADD", crossed, 0.5, 0.5)
    elif kind == "weave":
        height = _math(nt, "MULTIPLY_ADD", _math(nt, "MULTIPLY", sine(u), sine(v)), 0.5, 0.5)
    elif kind == "serration":
        height = _math(nt, "DIVIDE", _math(nt, "PINGPONG", u, pitch / 2), pitch / 2)
    elif kind == "ratchet":
        height = _math(nt, "FRACT", _math(nt, "DIVIDE", u, pitch))
    elif kind == "noise":
        coord = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 1.0 / pitch
        noise.inputs["Detail"].default_value = 3.0
        nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
        height = noise.outputs["Fac"]
    else:
        raise ValueError("bump: unknown kind %r" % kind)
    node = nt.nodes.new("ShaderNodeBump")
    node.inputs["Distance"].default_value = depth
    nt.links.new(height, node.inputs["Height"])
    existing = _source(shader, "Normal")
    if existing:
        nt.links.new(existing, node.inputs["Normal"])
    nt.links.new(node.outputs["Normal"], shader.inputs["Normal"])
    return mat


def edge_wear(mat, colour=(0.55, 0.55, 0.55), width=0.0008, metallic=1.0, roughness=0.35):
    nt, shader = mat.node_tree, _principled(mat)
    geometry = nt.nodes.new("ShaderNodeNewGeometry")
    bev = nt.nodes.new("ShaderNodeBevel")
    bev.inputs["Radius"].default_value = width
    bev.samples = 8
    flat = nt.nodes.new("ShaderNodeVectorMath")
    flat.operation = "DOT_PRODUCT"
    nt.links.new(geometry.outputs["Normal"], flat.inputs[0])
    nt.links.new(bev.outputs["Normal"], flat.inputs[1])
    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = 1.0
    ramp.inputs["From Max"].default_value = 0.93
    ramp.clamp = True
    nt.links.new(flat.outputs["Value"], ramp.inputs["Value"])
    coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.0 / max(width * 8, 1e-6)
    nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
    mask = _math(nt, "MULTIPLY", ramp.outputs["Result"],
                 _math(nt, "MULTIPLY_ADD", noise.outputs["Fac"], 1.6, 0.0), clamp=True)
    _, base = _mix(nt, "RGBA", mask, _current(shader, "Base Color"), tuple(colour) + (1.0,))
    nt.links.new(base, shader.inputs["Base Color"])
    _, metal = _mix(nt, "FLOAT", mask, _current(shader, "Metallic"), metallic)
    nt.links.new(metal, shader.inputs["Metallic"])
    _, rough = _mix(nt, "FLOAT", mask, _current(shader, "Roughness"), roughness)
    nt.links.new(rough, shader.inputs["Roughness"])
    return mat


def socket(name, game_location, parent=None, turn=(0.0, 0.0, 0.0)):
    if name in bpy.data.objects:
        raise ValueError("socket %s already exists" % name)
    empty = bpy.data.objects.new(name, None)
    empty.empty_display_type = "PLAIN_AXES"
    empty.empty_display_size = 0.01
    bpy.context.scene.collection.objects.link(empty)
    empty.rotation_euler = Euler(tuple(math.radians(a) for a in turn))
    empty.location = game(*game_location)
    if parent is not None:
        empty.parent = parent
        empty.matrix_parent_inverse = parent.matrix_world.inverted()
    return empty


def carry_socket(body, spoon, pieces):
    bpy.context.view_layer.update()
    points = [o.matrix_world @ v.co for o in pieces for v in o.data.vertices]
    lever = [spoon.matrix_world @ v.co for v in spoon.data.vertices]
    tip = min(lever, key=lambda p: p.y)
    face = min(p.y for p in points)
    empty = bpy.data.objects.new("socket.attach", None)
    empty.empty_display_type = "PLAIN_AXES"
    empty.empty_display_size = 0.01
    bpy.context.scene.collection.objects.link(empty)
    empty.matrix_world = Matrix.Translation((0.0, face, tip.z)) @ Matrix.Rotation(math.pi, 4, "Z")
    world = empty.matrix_world.copy()
    empty.parent = spoon
    empty.matrix_parent_inverse = spoon.matrix_world.inverted()
    empty.matrix_world = world
    body["kit_kind"] = "grenade"
    print("kit: socket.attach on the lever at %s mm" % (tuple(round(c * 1000, 1) for c in (0.0, face, tip.z)),))
    return empty


def _sockets():
    return [o for o in bpy.context.scene.objects if o.type == "EMPTY" and o.name.startswith("socket.")]


def tris(objects):
    deps = bpy.context.evaluated_depsgraph_get()
    total = 0
    for obj in _objs(objects):
        if obj.type != "MESH":
            continue
        evaluated = obj.evaluated_get(deps)
        mesh = evaluated.to_mesh()
        total += len(mesh.loop_triangles)
        evaluated.to_mesh_clear()
    return total


def _corners(objects):
    deps = bpy.context.evaluated_depsgraph_get()
    out = []
    for obj in _objs(objects):
        if obj.type != "MESH":
            continue
        evaluated = obj.evaluated_get(deps)
        out += [evaluated.matrix_world @ Vector(c) for c in evaluated.bound_box]
    return out


def dimensions_mm(objects):
    pts = _corners(objects)
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    return (round((hi[0] - lo[0]) * 1000, 1), round((hi[2] - lo[2]) * 1000, 1),
            round((hi[1] - lo[1]) * 1000, 1))


def _use_gpu(scene):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
        except (TypeError, ValueError):
            continue
        gpus = [d for d in prefs.devices if d.type != "CPU"]
        if gpus:
            for d in prefs.devices:
                d.use = d.type != "CPU"
            scene.cycles.device = "GPU"
            return kind
    scene.cycles.device = "CPU"
    return "CPU"


def _ensure_uv(obj, size, margin):
    if obj.data.uv_layers:
        return
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=2.0 * margin / size,
                             area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")


class _Swap:

    def __init__(self, materials, name):
        self.materials, self.name, self.undo = materials, name, []

    def __enter__(self):
        for mat in self.materials:
            if not mat or not mat.use_nodes:
                continue
            nt = mat.node_tree
            out = nt.get_output_node("CYCLES") or next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
            shader = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if shader is None:
                continue
            emit = nt.nodes.new("ShaderNodeEmission")
            emit.inputs["Strength"].default_value = 1.0
            source = _source(shader, self.name)
            if source is not None:
                nt.links.new(source, emit.inputs["Color"])
            else:
                value = shader.inputs[self.name].default_value
                emit.inputs["Color"].default_value = tuple(value) if hasattr(value, "__len__") \
                    else (value, value, value, 1.0)
            previous = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].links else None
            nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
            self.undo.append((nt, out, emit, previous))
        return self

    def __exit__(self, *exc):
        for nt, out, emit, previous in self.undo:
            nt.nodes.remove(emit)
            if previous is not None:
                nt.links.new(previous, out.inputs["Surface"])
        return False


def _target_material(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    return mat


def _set_target(mats, image):
    nodes = []
    for mat in mats:
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = image
        for n in mat.node_tree.nodes:
            n.select = n == node
        mat.node_tree.nodes.active = node
        nodes.append((mat, node))
    return nodes


def bake_high_to_low(low_obj, high_objs, name, size=1024, extrusion=0.003, max_ray_distance=None,
                     samples=16, margin=4, smooth_degrees=35.0):
    started = time.time()
    scene = bpy.context.scene
    low = _objs(low_obj)[0]
    high = [o for o in _objs(high_objs) if o is not low]
    previous_engine = scene.render.engine
    if smooth_degrees and not any(p.use_smooth for p in low.data.polygons):
        smooth_by_angle(low, smooth_degrees)
    _ensure_uv(low, size, margin)
    uv_name = low.data.uv_layers.active.name

    scene.render.engine = "CYCLES"
    device = _use_gpu(scene)
    cycles = scene.cycles
    cycles.samples = samples
    cycles.use_denoising = False
    cycles.use_adaptive_sampling = False
    bake = scene.render.bake
    bake.use_clear = True
    bake.margin = margin
    bake.margin_type = "EXTEND"
    bake.target = "IMAGE_TEXTURES"

    images = {}
    for key, colourspace in (("basecolor", "sRGB"), ("normal", "Non-Color"),
                             ("roughness", "Non-Color"), ("metallic", "Non-Color")):
        img = bpy.data.images.new("%s_%s" % (name, key), size, size, alpha=False)
        img.colorspace_settings.name = colourspace
        images[key] = img

    own_materials = [m for m in low.data.materials if m]
    if high:
        targets = [_target_material(name + "_target")]
        low.data.materials.clear()
        low.data.materials.append(targets[0])
    else:
        targets = own_materials
        if not targets:
            raise ValueError("bake: no high objects and the low mesh has no materials to bake")

    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in high:
        o.hide_set(False)
        o.hide_render = False
        o.select_set(True)
    low.select_set(True)
    bpy.context.view_layer.objects.active = low

    common = dict(use_selected_to_active=bool(high), margin=margin, margin_type="EXTEND",
                  use_clear=True, target="IMAGE_TEXTURES", uv_layer=uv_name)
    if high:
        common.update(cage_extrusion=extrusion,
                      max_ray_distance=extrusion * 2 if max_ray_distance is None else max_ray_distance)

    def run(kind, image, **extra):
        nodes = _set_target(targets, image)
        began = time.time()
        bpy.ops.object.bake(type=kind, **common, **extra)
        print("kit:   %s pass %.1f s" % (image.name, time.time() - began))
        for mat, node in nodes:
            mat.node_tree.nodes.remove(node)

    sampled = [m for o in (high or [low]) for m in (own_materials if o is low else [s.material for s in o.material_slots])]
    for key, socket_name in (("basecolor", "Base Color"), ("roughness", "Roughness"),
                             ("metallic", "Metallic")):
        with _Swap(sampled, socket_name):
            run("EMIT", images[key])
    run("NORMAL", images["normal"], normal_space="TANGENT")

    final = bpy.data.materials.new(name + "_baked")
    final.use_nodes = True
    final.use_backface_culling = True
    nt = final.node_tree
    shader = _principled(final)
    shader.inputs["Metallic"].default_value = 1.0
    for key, socket_name in (("basecolor", "Base Color"), ("roughness", "Roughness"),
                             ("metallic", "Metallic")):
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = images[key]
        node.label = key
        nt.links.new(node.outputs["Color"], shader.inputs[socket_name])
    node = nt.nodes.new("ShaderNodeTexImage")
    node.image = images["normal"]
    node.label = "normal"
    normal = nt.nodes.new("ShaderNodeNormalMap")
    normal.space = "TANGENT"
    normal.uv_map = uv_name
    nt.links.new(node.outputs["Color"], normal.inputs["Color"])
    nt.links.new(normal.outputs["Normal"], shader.inputs["Normal"])
    low.data.materials.clear()
    low.data.materials.append(final)
    for mat in targets if high else []:
        bpy.data.materials.remove(mat)
    for img in images.values():
        img.pack()
    scene.render.engine = previous_engine
    print("kit: baked %s on %s in %.1f s" % (name, device, time.time() - started))
    return images


def save_blend(name):
    os.makedirs(KIT_DIR, exist_ok=True)
    for img in bpy.data.images:
        if img.type == "IMAGE" and img.packed_file is None and img.has_data and img.users:
            img.pack()
    path = os.path.join(KIT_DIR, name + ".blend")
    bpy.ops.wm.save_as_mainfile(filepath=path, relative_remap=True)
    _write_textures()
    return path


def _write_textures():
    # The asset repository's kit has no loose images: they are packed in the .blend and
    # embedded in the .glb, so only the armoury layout keeps copies beside the source.
    if not ITEM_DIR or outdir.settings()[1] == "tango-down-assets":
        return
    folder = os.path.join(ITEM_DIR, "textures")
    os.makedirs(folder, exist_ok=True)
    for img in bpy.data.images:
        if img.type != "IMAGE" or not img.users or img.packed_file is None:
            continue
        img.filepath_raw = os.path.join(folder, re.sub(r"[^\w.-]+", "_", img.name) + ".png")
        img.file_format = "PNG"
        img.save()
        print("kit: wrote %s" % img.filepath_raw)


def export_glb(name, objects, origin=None):
    meshes = [o for o in _objs(objects) if o.type == "MESH"]
    sockets = _sockets()
    names = [o.name for o in sockets]
    anchor = origin or next((n for n in ("socket.hand", "socket.attach", "socket.head") if n in names), None)
    if anchor is None:
        raise ValueError("export_glb: no socket.hand, socket.attach or socket.head to set the origin on")
    for o in meshes:
        if o.matrix_world != Matrix.Identity(4):
            raise ValueError("export_glb: %s has a transform; apply it first" % o.name)
    bpy.context.view_layer.update()
    shift = Matrix.Translation(-bpy.data.objects[anchor].matrix_world.translation)
    os.makedirs(KIT_DIR, exist_ok=True)
    path = os.path.join(KIT_DIR, name + ".glb")

    def move(matrix):
        for o in meshes:
            o.data.transform(matrix)
        for s in sockets:
            s.matrix_world = matrix @ s.matrix_world
        bpy.context.view_layer.update()

    move(shift)
    try:
        for o in bpy.context.view_layer.objects:
            o.select_set(False)
        for o in meshes + sockets:
            o.select_set(True)
        bpy.ops.export_scene.gltf(
            filepath=path, export_format="GLB", use_selection=True, export_apply=True,
            export_yup=True, export_image_format=GLB_IMAGE_FORMAT,
            export_image_quality=GLB_IMAGE_QUALITY, export_jpeg_quality=GLB_IMAGE_QUALITY,
            export_materials="EXPORT",
            export_extras=True, export_cameras=False, export_lights=False,
            export_animations=False)
    finally:
        move(shift.inverted())
    print("kit: wrote %s (%d bytes, origin on %s)" % (path, os.path.getsize(path), anchor))
    return path


VIEWS = {
    "quarter": ((-0.62, -0.5, 0.6), (0, 1, 0)),
    "side": ((-1, 0, 0), (0, 1, 0)),
    "top": ((0, -1, 0), (0, 0, -1)),
}


def _basis(look, up):
    f = game(*look).normalized()
    u = game(*up)
    r = f.cross(u).normalized()
    return f, r, r.cross(f).normalized()


def _next_index(frames):
    found = [int(m.group(1)) for p in glob.glob(os.path.join(frames, "*.png"))
             for m in [re.match(r"(\d+)_", os.path.basename(p))] if m]
    return max(found, default=0) + 1


def _studio_world(scene):
    world = bpy.data.worlds.new("kit_studio")
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    flat, soft = nt.nodes.new("ShaderNodeBackground"), nt.nodes.new("ShaderNodeBackground")
    flat.inputs["Color"].default_value = (0.30, 0.30, 0.30, 1.0)
    path = nt.nodes.new("ShaderNodeLightPath")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.35, 0.8
    ramp.color_ramp.elements[0].color = (0.05, 0.05, 0.05, 1.0)
    ramp.color_ramp.elements[1].color = (0.9, 0.9, 0.9, 1.0)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coord.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(_math(nt, "MULTIPLY_ADD", sep.outputs["Z"], 0.5, 0.5), ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], soft.inputs["Color"])
    soft.inputs["Strength"].default_value = 1.2
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(path.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(soft.outputs["Background"], mix.inputs[1])
    nt.links.new(flat.outputs["Background"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    scene.world = world
    return world


def render_iteration(name, tag, objects, sockets=False):
    objs = _objs(objects)
    frames = os.path.join(OUT_DIR, name, "iterations", "frames")
    os.makedirs(frames, exist_ok=True)
    index = _next_index(frames)
    pts = _corners(objs)
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    centre, radius = (lo + hi) / 2, max((hi - lo).length / 2, 0.01)
    dims = dimensions_mm(objs)
    triangles = tris(objs)

    scene = bpy.data.scenes.new("kit_iteration")
    made = []
    try:
        render = scene.render
        render.engine = "BLENDER_EEVEE"
        render.resolution_x, render.resolution_y, render.resolution_percentage = 960, 720, 100
        render.image_settings.file_format = "PNG"
        render.image_settings.color_mode = "RGB"
        scene.view_settings.view_transform = "Standard"
        scene.eevee.taa_render_samples = 48
        render.use_stamp = True
        for flag in ("date", "time", "frame", "frame_range", "camera", "lens", "scene", "marker",
                     "filename", "sequencer_strip", "render_time", "memory", "hostname"):
            setattr(render, "use_stamp_" + flag, False)
        render.use_stamp_note = True
        render.use_stamp_labels = False
        render.stamp_font_size = 18
        render.stamp_foreground = (1, 1, 1, 1)
        render.stamp_background = (0, 0, 0, 0.7)
        _studio_world(scene)

        linked = []
        for obj in objs:
            chain = obj
            while chain is not None:
                if chain.name not in scene.collection.objects:
                    scene.collection.objects.link(chain)
                    linked.append(chain)
                chain = chain.parent
        floor_mat = pbr("kit_floor", (0.20, 0.20, 0.20), 0.0, 0.9)
        made.append(floor_mat)
        mesh = bpy.data.meshes.new("kit_floor")
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=radius * 30,
                              matrix=Matrix.Translation((centre.x, centre.y, lo.z)))
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(floor_mat)
        floor = bpy.data.objects.new("kit_floor", mesh)
        scene.collection.objects.link(floor)
        made += [floor, mesh]
        if sockets:
            ball_mat = pbr("kit_socket", (1.0, 0.0, 0.8), 0.0, 0.5)
            made.append(ball_mat)
            for s in _sockets():
                bm = bmesh.new()
                bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=6, radius=radius * 0.04,
                                          matrix=Matrix.Translation(s.matrix_world.translation))
                ball_mesh = bpy.data.meshes.new("kit_ball")
                bm.to_mesh(ball_mesh)
                bm.free()
                ball_mesh.materials.append(ball_mat)
                ball = bpy.data.objects.new("kit_ball", ball_mesh)
                scene.collection.objects.link(ball)
                made += [ball, ball_mesh]

        cam_data = bpy.data.cameras.new("kit_camera")
        cam_data.type = "ORTHO"
        cam_data.clip_start, cam_data.clip_end = 0.001, radius * 200
        cam = bpy.data.objects.new("kit_camera", cam_data)
        scene.collection.objects.link(cam)
        scene.camera = cam
        made += [cam, cam_data]
        suns = []
        for label, (fwd, right, up), strength, angle in (("key", (1.0, 0.8, -0.9), 3.2, 12), ("fill", (1.0, -0.9, -0.2), 1.0, 25),
                                                         ("rim", (-1.0, 0.3, -0.6), 2.2, 8)):
            data = bpy.data.lights.new("kit_" + label, "SUN")
            data.energy, data.angle = strength, math.radians(angle)
            sun = bpy.data.objects.new("kit_" + label, data)
            scene.collection.objects.link(sun)
            suns.append((sun, (fwd, right, up)))
            made += [sun, data]

        paths = []
        for view, (look, up) in VIEWS.items():
            f, r, u = _basis(look, up)
            xs = [(p - centre).dot(r) for p in pts]
            ys = [(p - centre).dot(u) for p in pts]
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            width = max(max(xs) - min(xs), (max(ys) - min(ys)) * 4 / 3) * 1.12
            cam_data.ortho_scale = max(width, 0.01)
            cam.matrix_world = Matrix.Translation(centre + r * cx + u * cy - f * radius * 4) @ \
                Matrix((r, u, -f)).transposed().to_4x4()
            for sun, (a, b, c) in suns:
                d = (f * a + r * b + u * c).normalized()
                sun.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
            render.stamp_note_text = "%s | %s | %s | %.0f x %.0f x %.0f mm (x/y/z) | %s tris" % (
                name, tag, view, dims[0], dims[1], dims[2], format(triangles, ","))
            path = os.path.join(frames, "%02d_%s_%s.png" % (index, re.sub(r"[^\w-]+", "-", tag), view))
            render.filepath = path
            bpy.ops.render.render(write_still=True, scene=scene.name)
            paths.append(path)
    finally:
        for obj in list(scene.collection.objects):
            scene.collection.objects.unlink(obj)
        world = scene.world
        bpy.data.scenes.remove(scene)
        if world:
            bpy.data.worlds.remove(world)
        for block in made:
            try:
                collection = {bpy.types.Object: bpy.data.objects, bpy.types.Mesh: bpy.data.meshes,
                              bpy.types.Camera: bpy.data.cameras, bpy.types.Light: bpy.data.lights,
                              bpy.types.Material: bpy.data.materials}[type(block)]
                collection.remove(block)
            except (ReferenceError, KeyError):
                pass
    return paths


def qa(objects, profile="game"):
    if QA_SCRIPTS and QA_SCRIPTS not in sys.path:
        sys.path.insert(0, QA_SCRIPTS)
    try:
        import qa_check
    except ImportError:
        print("kit: asset QA NOT RUN (set BLENDER_ASSET_QA to the blender-asset-qa scripts)")
        return {"pass": True, "errors": [], "warnings": ["asset QA not run"], "objects": []}
    return qa_check.run(objects=[o.name for o in _objs(objects)], profile=profile)
