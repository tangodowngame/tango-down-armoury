import math

import bpy
from mathutils import Vector

from . import bake, review, shading

WORLD = "ReviewStudio"
SAMPLES = 128
SOFTBOXES = (((0.1, 0.0, 1.0), 2.0, 35), ((1.0, 0.0, 0.1), 0.7, 50),
             ((-1.0, 0.0, 0.1), 0.7, 50), ((0.6, -0.6, 0.6), 2.5, 15),
             ((-0.8, 0.2, 0.55), 6.0, 10), ((0.8, 0.3, 0.5), 4.0, 10),
             ((0.18, -1.0, 0.12), 5.0, 8), ((-0.18, 1.0, 0.12), 3.0, 8),
             ((0.2, 0.8, -0.1), 0.6, 30))


def world(scene):
    w = bpy.data.worlds.get(WORLD) or bpy.data.worlds.new(WORLD)
    if w.node_tree is None:
        w.use_nodes = True
    g = shading.Graph(w)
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
    scene.world = w


def setup(scene, samples=SAMPLES):
    bake.device(scene)
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Khronos PBR Neutral"
    scene.view_settings.look = "None"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    world(scene)


def look(scene, path, target, offset, lens=50, ortho=None, w=1600, h=1000):
    target = Vector(target)
    review.camera(scene, target + Vector(offset), target, ortho=ortho, lens=lens or 50)
    return review.render(scene, path, w, h)


def cleanup(scene):
    w = bpy.data.worlds.get(WORLD)
    if w is not None:
        scene.world = None
        bpy.data.worlds.remove(w)
    review.cleanup()
