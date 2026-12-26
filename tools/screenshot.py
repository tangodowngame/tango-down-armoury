import math
import sys

import bpy
from mathutils import Matrix, Vector

VIEWS = {"weapon": (0.85, -0.38, 0.32), "row": (1.0, -0.22, 0.18), "kit": (0.62, 0.6, 0.5),
         "kit_row": (1.0, -0.12, 0.42)}
ROW_GAP = 0.02


def arg(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def renders(ob):
    if ob.type != "MESH" or ob.hide_render or not ob.visible_get():
        return False
    return not any(c.hide_render for c in ob.users_collection)


def import_row(paths):
    """Stand several glbs side by side, first on the left in the row views."""
    at = 0.0
    for path in paths:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        if len(paths) == 1:
            return
        bpy.context.view_layer.update()
        new = [o for o in bpy.data.objects if o not in before]
        ys = [(o.matrix_world @ Vector(c)).y for o in new if o.type == "MESH" for c in o.bound_box]
        for o in new:
            if o.parent is None:
                o.location.y += at - min(ys)
        at += max(ys) - min(ys) + ROW_GAP


def world(scene):
    w = bpy.data.worlds.new("shot_studio")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    flat, soft = nt.nodes.new("ShaderNodeBackground"), nt.nodes.new("ShaderNodeBackground")
    flat.inputs["Color"].default_value = (0.32, 0.32, 0.32, 1.0)
    path = nt.nodes.new("ShaderNodeLightPath")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.35, 0.8
    ramp.color_ramp.elements[0].color = (0.05, 0.05, 0.05, 1.0)
    ramp.color_ramp.elements[1].color = (0.9, 0.9, 0.9, 1.0)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coord.outputs["Generated"], sep.inputs["Vector"])
    madd = nt.nodes.new("ShaderNodeMath")
    madd.operation = "MULTIPLY_ADD"
    madd.inputs[1].default_value, madd.inputs[2].default_value = 0.5, 0.5
    nt.links.new(sep.outputs["Z"], madd.inputs[0])
    nt.links.new(madd.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], soft.inputs["Color"])
    soft.inputs["Strength"].default_value = 1.0
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(path.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(soft.outputs["Background"], mix.inputs[1])
    nt.links.new(flat.outputs["Background"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    scene.world = w


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = arg(argv, "--out")
    view = arg(argv, "--view", "weapon")
    glb = arg(argv, "--glb")
    if glb:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        import_row(glb.split(","))
    scene = bpy.context.scene
    for ob in [o for o in scene.objects if o.type in ("CAMERA", "LIGHT")]:
        bpy.data.objects.remove(ob)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    meshes = [o for o in scene.objects if renders(o)]
    pts = []
    for ob in meshes:
        ev = ob.evaluated_get(deps)
        pts += [ev.matrix_world @ Vector(c) for c in ev.bound_box]
    if not pts:
        raise SystemExit("screenshot: nothing renders")
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    centre = (lo + hi) / 2

    r = scene.render
    r.engine = "BLENDER_EEVEE"
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1600, 1000, 100
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.film_transparent = False
    r.use_stamp = False
    # Blender writes each of these fields into the PNG even with the stamp off, the blend file's path among them
    for field in [p.identifier for p in r.bl_rna.properties if p.identifier.startswith("use_stamp_")]:
        setattr(r, field, False)
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.eevee.taa_render_samples = 64
    world(scene)

    back = Vector(VIEWS[view]).normalized()
    f = -back
    u0 = Vector((0, 0, 1))
    rt = f.cross(u0).normalized()
    up = rt.cross(f).normalized()
    cam_data = bpy.data.cameras.new("shot")
    cam_data.lens, cam_data.sensor_width = 50.0, 36.0
    cam = bpy.data.objects.new("shot", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    aspect = r.resolution_x / r.resolution_y
    th = (cam_data.sensor_width / 2) / cam_data.lens * 0.86
    tv = th / aspect
    dist = 0.0
    for p in pts:
        d = p - centre
        x, y, z = d.dot(rt), d.dot(up), d.dot(f)
        dist = max(dist, abs(x) / th - z, abs(y) / tv - z)
    cam_data.clip_start, cam_data.clip_end = dist / 100, dist * 10
    cam.matrix_world = Matrix.Translation(centre - f * dist) @ \
        Matrix((rt, up, -f)).transposed().to_4x4()
    for name, (a, b, c), energy, angle in (("key", (1.0, 0.8, -0.9), 3.2, 12),
                                           ("fill", (1.0, -0.9, -0.2), 1.1, 25),
                                           ("rim", (-1.0, 0.3, -0.6), 2.4, 8)):
        data = bpy.data.lights.new("shot_" + name, "SUN")
        data.energy, data.angle = energy, math.radians(angle)
        sun = bpy.data.objects.new("shot_" + name, data)
        scene.collection.objects.link(sun)
        dvec = (f * a + rt * b + up * c).normalized()
        sun.rotation_euler = dvec.to_track_quat("-Z", "Y").to_euler()
    r.filepath = out
    bpy.ops.render.render(write_still=True)
    print("screenshot: wrote %s (%d meshes, %.0f x %.0f x %.0f mm)" % (
        out, len(meshes), *((hi - lo) * 1000)))


main()
