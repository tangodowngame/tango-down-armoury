import math
import os

import bpy
import numpy as np
from mathutils import Vector

from . import frame

SCALE = 2
BG = (206 / 255, 206 / 255, 206 / 255)


def _setup(scene):
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_cavity = True
    scene.display.shading.show_object_outline = False
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"


def _camera(scene, location, rotation, ortho=None, lens=50):
    cam = bpy.data.objects.get("ReviewCamera")
    if cam is None:
        cam = bpy.data.objects.new("ReviewCamera", bpy.data.cameras.new("ReviewCamera"))
        scene.collection.objects.link(cam)
    cam.location = location
    cam.rotation_euler = [math.radians(a) for a in rotation]
    if ortho:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho
    else:
        cam.data.type = "PERSP"
        cam.data.lens = lens
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.clip_end = 20
    scene.camera = cam
    return cam


def _render(scene, path, w, h):
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.resolution_percentage = 100
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def left(scene, path):
    _setup(scene)
    cy, cz = frame.Y(frame.REF_W / 2), frame.Z(frame.REF_H / 2)
    _camera(scene, (1.0, cy, cz), (90, 0, 90), ortho=frame.px(frame.REF_W))
    _render(scene, path, frame.REF_W * SCALE, frame.REF_H * SCALE)


def views(scene, out, tag=""):
    _setup(scene)
    cy, cz = frame.Y(frame.REF_W / 2), frame.Z(frame.REF_H / 2)
    w, h = frame.REF_W * SCALE, frame.REF_H * SCALE
    files = []
    for name, loc, rot in (("right", (-1.0, cy, cz), (90, 0, -90)),
                           ("top", (0.0, cy, 1.0), (0, 0, 90))):
        _camera(scene, loc, rot, ortho=frame.px(frame.REF_W))
        files.append(os.path.join(out, f"{name}{tag}.png"))
        _render(scene, files[-1], w, h)
    target = Vector((0, cy, cz))
    eye = target + Vector((0.75, -0.75, 0.45))
    rot = (target - eye).to_track_quat("-Z", "Y").to_euler()
    _camera(scene, eye, [math.degrees(a) for a in rot], lens=55)
    files.append(os.path.join(out, f"threequarter{tag}.png"))
    _render(scene, files[-1], 1400, 800)
    return files


def _load(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)[::-1]


def _save(path, rgb):
    h, w = rgb.shape[:2]
    img = bpy.data.images.new("sheet", w, h, alpha=True)
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[..., :3] = rgb
    img.pixels.foreach_set(rgba[::-1].ravel())
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def compare(reference, render, path):
    ref = _load(reference)[..., :3]
    ref = np.repeat(np.repeat(ref, SCALE, 0), SCALE, 1)
    ren = _load(render)
    ref_mask = np.abs(ref - np.array(BG)).sum(axis=2) > 0.25
    ren_mask = ren[..., 3] > 0.5
    alpha = ren[..., 3:4]
    shown = ren[..., :3] * alpha + np.array(BG) * (1 - alpha)
    over = np.full(ref.shape, 0.92, dtype=np.float32)
    over[ref_mask & ren_mask] = (0.35, 0.35, 0.35)
    over[ref_mask & ~ren_mask] = (0.15, 0.35, 1.0)
    over[~ref_mask & ren_mask] = (1.0, 0.2, 0.15)
    gap = np.ones((6, ref.shape[1], 3), dtype=np.float32)
    _save(path, np.concatenate([ref, gap, shown, gap, over], axis=0))

    def extent(mask):
        ys, xs = np.nonzero(mask)
        return [float(xs.min()) / SCALE, float(xs.max() + 1) / SCALE,
                float(ys.min()) / SCALE, float(ys.max() + 1) / SCALE]

    inter, union = (ref_mask & ren_mask).sum(), (ref_mask | ren_mask).sum()
    return {"iou": float(inter / union), "reference_px": extent(ref_mask),
            "render_px": extent(ren_mask),
            "picture_only": int((ref_mask & ~ren_mask).sum()),
            "render_only": int((~ref_mask & ren_mask).sum())}


LIT = "ReviewLit"


def _lit(scene):
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    world = bpy.data.worlds.get(LIT) or bpy.data.worlds.new(LIT)
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.32, 0.33, 0.35, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25
    scene.world = world
    for name, loc, energy, size in ((LIT + "Key", (0.6, -0.5, 0.9), 40, 0.6),
                                    (LIT + "Fill", (-0.7, -0.2, 0.3), 12, 0.9),
                                    (LIT + "Rim", (0.1, 0.9, 0.6), 25, 0.4)):
        ob = bpy.data.objects.get(name)
        if ob is None:
            ob = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
            scene.collection.objects.link(ob)
        ob.data.energy, ob.data.size = energy, size
        ob.location = loc
        d = Vector((0, 0, 0.05)) - Vector(loc)
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def _look(scene, path, target, offset, lens=None, ortho=None, w=1600, h=1000):
    target = Vector(target)
    eye = target + Vector(offset)
    rot = (target - eye).to_track_quat("-Z", "Y").to_euler()
    _camera(scene, eye, [math.degrees(a) for a in rot], ortho=ortho, lens=lens or 50)
    _render(scene, path, w, h)
    return path


def closeups(scene, out):
    _lit(scene)
    Y, Z, P = frame.Y, frame.Z, frame.P
    centre = (0, Y(frame.REF_W / 2), Z(frame.REF_H / 2))
    shots = [
        ("lit_left", centre, (1.0, 0, 0), None, frame.px(frame.REF_W) * 1.02, 2000, 830),
        ("lit_right", centre, (-1.0, 0, 0), None, frame.px(frame.REF_W) * 1.02, 2000, 830),
        ("lit_threequarter", centre, (0.62, -0.62, 0.38), 50, None, 1800, 1000),
        ("lit_rear_threequarter", centre, (-0.6, 0.7, 0.35), 50, None, 1800, 1000),
        ("close_receiver_left", (0, Y(305), Z(85)), (0.5, 0, 0), None, 0.30, 1800, 1000),
        ("close_receiver_right", (0, Y(265), Z(80)), (-0.35, -0.12, 0.10), 85, None, 1600, 1000),
        ("close_front_sight", (0, Y(45), Z(50)), (0.16, -0.19, 0.09), 85, None, 1600, 1000),
        ("close_rear_sight", (0, frame.REAR_SIGHT_Y, Z(28)), (0.12, 0.16, 0.10), 85, None,
         1600, 1000),
        ("close_rear_sight_aperture", (0, frame.REAR_SIGHT_Y, Z(23.5)), (0.0, 0.22, 0.004), 100,
         None, 1400, 1000),
        ("close_trigger_group", (0, Y(340), Z(160)), (0.45, -0.10, 0.05), 70, None, 1600, 1000),
        ("close_stock_left", (0, Y(600), Z(115)), (0.55, 0, 0), None, 0.26, 1600, 1000),
        ("close_muzzle", (0, Y(25), Z(70)), (0.10, -0.14, 0.05), 85, None, 1600, 1000),
    ]
    files = []
    for name, target, offset, lens, ortho, w, h in shots:
        files.append(_look(scene, os.path.join(out, name + ".png"), target, offset, lens,
                           ortho, w, h))
    mag = bpy.data.objects.get("MP5_Mag30")
    if mag is not None:
        home = mag.location.copy()
        mag.location.z -= 0.16
        bpy.context.view_layer.update()
        top = mag.matrix_world.translation
        files.append(_look(scene, os.path.join(out, "close_mag_top.png"), top,
                           (0.12, -0.10, 0.12), 85, None, 1600, 1000))
        files.append(_look(scene, os.path.join(out, "lit_mag_out.png"), top + Vector((0, 0, 0.0)),
                           (0.35, -0.05, 0.0), None, 0.30, 1000, 1400))
        mag.location = home
    return files


def wire_sheet(scene, out, name="wire_sheet.png"):
    _setup(scene)
    scene.render.film_transparent = False
    sh = scene.display.shading
    sh.color_type, sh.show_cavity = "OBJECT", False
    deps = bpy.context.evaluated_depsgraph_get()
    shown = [o for o in scene.objects if o.type == "MESH" and o.visible_get()
             and not o.hide_render and not o.name.startswith("CUT_")]
    temp = []
    try:
        for ob in shown:
            me = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
            w = bpy.data.objects.new("ReviewWire_" + ob.name, me)
            w.matrix_world = ob.matrix_world
            w.color = (0.02, 0.02, 0.02, 1)
            mod = w.modifiers.new("Wire", "WIREFRAME")
            mod.thickness, mod.use_even_offset, mod.use_relative_offset = 0.00018, True, False
            scene.collection.objects.link(w)
            temp.append(w)
            ob["_review_color"] = list(ob.color)
            ob.color = (0.78, 0.78, 0.78, 1)
        Y, Z = frame.Y, frame.Z
        views = [("left", (0, Y(frame.REF_W / 2), Z(frame.REF_H / 2)), frame.px(frame.REF_W),
                  2000, 830),
                 ("receiver", (0, Y(300), Z(85)), 0.30, 2000, 1100),
                 ("sights_front", (0, Y(48), Z(55)), 0.10, 1000, 1100),
                 ("sights_rear", (0, frame.REAR_SIGHT_Y, Z(32)), 0.10, 1000, 1100)]
        parts = []
        for tag, target, ortho, w, h in views:
            path = os.path.join(out, f"_wire_{tag}.png")
            _camera(scene, Vector(target) + Vector((1.0, 0, 0)), (90, 0, 90), ortho=ortho)
            _render(scene, path, w, h)
            parts.append(_load(path)[..., :3])
            os.remove(path)
    finally:
        for w in temp:
            me = w.data
            bpy.data.objects.remove(w)
            bpy.data.meshes.remove(me)
        for ob in shown:
            ob.color = ob.pop("_review_color", (1, 1, 1, 1))
    gap = np.ones((8, 2000, 3), dtype=np.float32)
    bottom = np.concatenate([parts[2], parts[3]], axis=1)
    sheet = np.concatenate([parts[0], gap, parts[1], gap, bottom], axis=0)
    path = os.path.join(out, name)
    _save(path, sheet)
    return path


def slide_shots(scene, out):
    _lit(scene)
    Y, Z = frame.Y, frame.Z
    centre = (0, Y(frame.REF_W / 2), Z(frame.REF_H / 2))
    return [_look(scene, os.path.join(out, "lit_left_slide.png"), centre, (1.0, 0, 0), None,
                  frame.px(frame.REF_W) * 1.02, 2000, 830),
            _look(scene, os.path.join(out, "close_slide_stock.png"), (0, Y(560), Z(80)),
                  (0.30, 0.22, 0.14), 60, None, 1600, 1000)]


def option_shots(scene, out, show):
    from . import dot_sight, suppressor
    _lit(scene)
    Y, Z = frame.Y, frame.Z
    centre = (0, Y(frame.REF_W / 2), Z(frame.REF_H / 2))
    wide = frame.px(frame.REF_W) * 1.02
    can = (0, suppressor.MOUNT[1] - suppressor.LENGTH / 2, frame.BORE_Z)
    dot = (0, dot_sight.SIGHT_FRONT + dot_sight.SIGHT_LENGTH / 2, dot_sight.DOT_Z)
    sets = [
        ("suppressor", ("Suppressor",), [
            ("close_suppressor", can, (0.28, -0.22, 0.14), 50, None, 1600, 1000),
            ("close_suppressor_collar", (0, suppressor.MOUNT[1], frame.BORE_Z),
             (0.14, 0.12, 0.06), 85, None, 1600, 1000)]),
        ("cmag", ("Mag_CMag",), [
            ("close_cmag", (0, Y(250), Z(185)), (0.36, -0.30, 0.10), 50, None, 1600, 1000),
            ("close_cmag_rear", (0, Y(250), Z(170)), (-0.30, 0.34, -0.12), 50, None, 1600,
             1000)]),
        ("dot", ("Sight_Dot",), [
            ("close_dot", dot, (0.26, -0.22, 0.14), 60, None, 1600, 1000),
            ("close_dot_right", dot, (-0.24, 0.12, 0.10), 60, None, 1600, 1000),
            ("ads_dot", (0, dot[1] - 0.2, dot[2]), (0, 0.45, 0), 40, None, 1400, 1000)]),
    ]
    files = []
    for tag, names, shots in sets:
        show(*names)
        files.append(_look(scene, os.path.join(out, f"lit_left_{tag}.png"), centre,
                           (1.0, 0, 0), None, wide * (1.25 if tag == "suppressor" else 1.0),
                           2000, 830 if tag != "cmag" else 1000))
        for name, target, offset, lens, ortho, w, h in shots:
            files.append(_look(scene, os.path.join(out, name + ".png"), target, offset, lens,
                               ortho, w, h))
    show("Suppressor", "Sight_Dot", "Mag_CMag")
    files.append(_look(scene, os.path.join(out, "lit_threequarter_options.png"), centre,
                       (0.75, -0.75, 0.42), 50, None, 1800, 1000))
    show()
    return files


def cleanup():
    for ob in [o for o in bpy.data.objects if o.name.startswith(("ReviewCamera", LIT))]:
        data = ob.data
        bpy.data.objects.remove(ob)
        if data is not None and data.users == 0:
            if isinstance(data, bpy.types.Camera):
                bpy.data.cameras.remove(data)
            else:
                bpy.data.lights.remove(data)
    w = bpy.data.worlds.get(LIT)
    if w is not None:
        bpy.data.worlds.remove(w)
