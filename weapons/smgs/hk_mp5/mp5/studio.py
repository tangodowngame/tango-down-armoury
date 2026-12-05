import math
import os

import bpy
from mathutils import Vector

from weapon_kit import bake, shading

from . import dot_sight, frame, review, suppressor

WORLD = "ReviewStudio"
SAMPLES = 160
SOFTBOXES = (((0.1, 0.0, 1.0), 2.0, 35), ((1.0, 0.0, 0.1), 0.7, 50),
             ((-1.0, 0.0, 0.1), 0.7, 50), ((0.6, -0.6, 0.6), 2.5, 15),
             ((-0.8, 0.2, 0.55), 6.0, 10), ((0.8, 0.3, 0.5), 4.0, 10),
             ((0.18, -1.0, 0.12), 5.0, 8), ((-0.18, 1.0, 0.12), 3.0, 8),
             ((0.2, 0.8, -0.1), 0.6, 30))


def _world(scene):
    world = bpy.data.worlds.get(WORLD) or bpy.data.worlds.new(WORLD)
    if world.node_tree is None:
        world.use_nodes = True
    g = shading.Graph(world)
    d = g.node("ShaderNodeTexCoord").outputs["Generated"]
    z = g.node("ShaderNodeSeparateXYZ", {"Vector": d}).outputs["Z"]
    sky = g.mixf(g.ramp(z, -0.4, 0.5), 0.18, 0.42)
    for direction, strength, half in SOFTBOXES:
        dot = g.node("ShaderNodeVectorMath", operation="DOT_PRODUCT")
        g.put(dot.inputs[0], d)
        dot.inputs[1].default_value = Vector(direction).normalized()
        lit = g.ramp(dot.outputs["Value"], math.cos(math.radians(half)),
                     math.cos(math.radians(half * 0.6)))
        sky = g.math("ADD", sky, g.math("MULTIPLY", lit, strength))
    cam = g.node("ShaderNodeLightPath").outputs["Is Camera Ray"]
    value = g.mixf(cam, sky, 0.20)
    bg = g.node("ShaderNodeBackground", {"Strength": 1.0})
    rgb = g.node("ShaderNodeCombineColor", {"Red": value, "Green": value, "Blue": value})
    g.put(bg.inputs["Color"], rgb.outputs[0])
    out = g.node("ShaderNodeOutputWorld")
    g.put(out.inputs["Surface"], bg.outputs[0])
    scene.world = world


def _setup(scene):
    bake.device(scene)
    scene.cycles.samples = SAMPLES
    scene.cycles.use_denoising = True
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Khronos PBR Neutral"
    scene.view_settings.look = "None"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    _world(scene)


def run(out, show_stock, show_options, furniture):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    _setup(sc)
    Y, Z = frame.Y, frame.Z
    centre = (0, Y(frame.REF_W / 2), Z(frame.REF_H / 2))
    wide = frame.px(frame.REF_W) * 1.04
    from .markings import AXIS, MID, R
    FAN = (AXIS[0] + 0.6 * R * math.cos(MID), AXIS[1] + 0.6 * R * math.sin(MID))
    shots = [
        ("left", centre, (1.0, 0, 0), None, wide, 2000, 840),
        ("right", centre, (-1.0, 0, 0), None, wide, 2000, 840),
        ("threequarter", centre, (0.62, -0.62, 0.38), 50, None, 1800, 1000),
        ("rear_threequarter", centre, (-0.6, 0.7, 0.35), 50, None, 1800, 1000),
        ("close_receiver", (0, Y(290), Z(80)), (0.30, -0.16, 0.10), 70, None, 1800, 1100),
        ("close_receiver_right", (0, Y(265), Z(80)), (-0.35, -0.12, 0.10), 85, None, 1600,
         1000),
        ("close_markings", (0.015, FAN[0], FAN[1]), (0.12, -0.02, 0.03), 100, None, 1600,
         1000),
        ("close_grip", (0, Y(400), Z(175)), (0.20, -0.12, 0.02), 70, None, 1400, 1400),
        ("close_muzzle", (0, Y(30), Z(70)), (0.12, -0.14, 0.06), 85, None, 1600, 1000),
        ("close_stock", (0, Y(590), Z(110)), (0.32, -0.18, 0.12), 60, None, 1600, 1000),
    ]
    files = []
    for name, target, offset, lens, ortho, w, h in shots:
        files.append(review._look(sc, os.path.join(out, name + ".png"), target, offset, lens,
                                  ortho, w, h))
    mag = bpy.data.objects["MP5_Mag30"]
    home = mag.location.copy()
    mag.location.z -= 0.16
    bpy.context.view_layer.update()
    files.append(review._look(sc, os.path.join(out, "close_mag.png"),
                              mag.matrix_world.translation + Vector((0, 0, -0.04)),
                              (0.26, -0.20, 0.12), 60, None, 1400, 1400))
    mag.location = home
    furniture("od")
    files.append(review._look(sc, os.path.join(out, "od_left.png"), centre, (1.0, 0, 0), None,
                              wide, 2000, 840))
    files.append(review._look(sc, os.path.join(out, "od_threequarter.png"), centre,
                              (0.62, -0.62, 0.38), 50, None, 1800, 1000))
    files.append(review._look(sc, os.path.join(out, "od_close_grip.png"), (0, Y(400), Z(175)),
                              (0.20, -0.12, 0.02), 70, None, 1400, 1400))
    furniture("black")
    show_options("Suppressor", "Sight_Dot")
    can = (0, suppressor.MOUNT[1] - suppressor.LENGTH / 2, frame.BORE_Z)
    dot = (0, dot_sight.SIGHT_FRONT + dot_sight.SIGHT_LENGTH / 2, dot_sight.DOT_Z)
    files.append(review._look(sc, os.path.join(out, "options_threequarter.png"), centre,
                              (0.75, -0.75, 0.42), 50, None, 1800, 1000))
    files.append(review._look(sc, os.path.join(out, "close_dot.png"), dot, (0.24, -0.20, 0.13),
                              60, None, 1600, 1000))
    files.append(review._look(sc, os.path.join(out, "close_suppressor.png"), can,
                              (0.26, -0.20, 0.12), 50, None, 1600, 1000))
    show_options("Mag_CMag")
    files.append(review._look(sc, os.path.join(out, "close_cmag.png"), (0, Y(250), Z(185)),
                              (0.36, -0.30, 0.10), 50, None, 1600, 1000))
    show_stock("Stock_Slide")
    show_options()
    files.append(review._look(sc, os.path.join(out, "close_slide_stock.png"),
                              (0, Y(560), Z(80)), (0.30, 0.22, 0.14), 60, None, 1600, 1000))
    show_stock("Stock_Fixed")
    w = bpy.data.worlds.get(WORLD)
    if w is not None:
        bpy.data.worlds.remove(w)
    return files
