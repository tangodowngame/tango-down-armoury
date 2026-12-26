"""The finishes: procedural ones for the fine meshes, and the pictures for the glass and its glow."""
import math

import bpy
import numpy as np

import kit_common as kc

hexc = kc.hex_colour
SHEET = 256


def _webbing():
    mat = kc.pbr("pvs_webbing", hexc("#30312d"), 0.0, 0.9)
    nt, shader = mat.node_tree, kc._principled(mat)
    uv = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs["Object"], sep.inputs[0])
    wave = lambda v, pitch: kc._math(nt, "SINE", kc._math(nt, "MULTIPLY", v, 2 * math.pi / pitch))
    along = kc._math(nt, "ARCTAN2", sep.outputs["Z"], sep.outputs["Y"])
    pick = wave(kc._math(nt, "ADD", kc._math(nt, "MULTIPLY", along, 0.115), kc._math(nt, "PINGPONG", sep.outputs["X"], 0.0018)), 0.0019)
    rib = kc._math(nt, "ABSOLUTE", wave(sep.outputs["X"], 0.0072))
    height = kc._math(nt, "MULTIPLY_ADD", pick, 0.3, kc._math(nt, "MULTIPLY", rib, 0.7))
    node = nt.nodes.new("ShaderNodeBump")
    node.inputs["Distance"].default_value = 0.0004
    nt.links.new(height, node.inputs["Height"])
    nt.links.new(node.outputs["Normal"], shader.inputs["Normal"])
    _, out = kc._mix(nt, "RGBA", kc._math(nt, "MULTIPLY", height, 0.6, clamp=True), kc._current(shader, "Base Color"), (*hexc("#55564f"), 1.0))
    nt.links.new(out, shader.inputs["Base Color"])
    return mat


def materials():
    m = {}

    def make(key, colour, metallic, roughness, wear=None, width=0.0005, grain=0.0, seed=0.0, shine=0.45):
        mat = kc.pbr("pvs_" + key, hexc(colour), metallic, roughness)
        kc.variation(mat, scale=0.025, colour=0.12, roughness=0.06, seed=seed)
        if grain:
            kc.bump(mat, kind="noise", pitch=0.0008, depth=grain)
        if wear:
            kc.edge_wear(mat, colour=hexc(wear), width=width, metallic=1.0 if metallic else 0.0, roughness=shine)
        m[key] = mat

    make("body", "#28292a", 0.0, 0.64, "#505254", 0.0005, 0.00006, 1.0, 0.5)
    make("rubber", "#161617", 0.0, 0.93, None, 0, 0.00005, 2.0)
    make("ring", "#1b1c1e", 0.0, 0.42, "#4a4c4e", 0.0004, 0, 3.0, 0.4)
    make("bezel", "#1a1b1c", 0.0, 0.34, "#55585a", 0.0004, 0, 4.0, 0.35)
    make("knob", "#1e1f21", 0.0, 0.48, "#505254", 0.0004, 0, 5.0, 0.45)
    make("metal", "#565656", 1.0, 0.43, "#a3a4a4", 0.0006, 0, 6.0, 0.33)
    make("screw", "#86888a", 1.0, 0.36, None, 0, 0, 7.0)
    make("label", "#46474a", 0.0, 0.55, None, 0, 0, 8.0)
    m["dark"] = kc.pbr("pvs_dark", hexc("#0c0c0d"), 0.0, 0.8)
    m["ink"] = kc.pbr("pvs_ink", hexc("#c2c3bd"), 0.0, 0.6)
    m["white"] = kc.pbr("pvs_white", hexc("#c9cac4"), 0.0, 0.6)
    m["webbing"] = _webbing()
    return m


def _picture(name, rgb):
    img = bpy.data.images.new(name, SHEET, SHEET, alpha=False)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(np.dstack([rgb, np.ones(rgb.shape[:2])]).astype(np.float32).ravel())
    img.update()
    img.pack()
    return img


def glass_pictures(names):
    """Four discs, one to a quarter: the objective and the lamp above, the left and right eyepieces below."""
    half = SHEET // 2
    y, x = np.mgrid[0:half, 0:half]
    x, y = (x + 0.5) / half * 2 - 1, (y + 0.5) / half * 2 - 1
    r = np.clip(np.hypot(x, y) / 0.9, 0, 1)[..., None]
    mix = lambda a, b, t: np.array(a) + (np.array(b) - np.array(a)) * t
    hexs = lambda h: [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    tilt = np.clip(0.5 + 0.5 * (0.55 * x + 0.85 * y), 0, 1)[..., None]
    lens = mix(mix(hexs("07100f"), hexs("12312c"), tilt), mix(hexs("2b1c3c"), hexs("3b2c5a"), tilt), r ** 2.6)
    eye = mix(mix(hexs("0a1210"), hexs("14251f"), tilt), hexs("33301f"), r ** 3.0)
    red = mix(hexs("3a0a0c"), hexs("180405"), r ** 1.5)
    colour = np.vstack([np.hstack([eye, eye]), np.hstack([lens, red])])
    light = mix(hexs("4fae5e"), hexs("164d24"), r ** 1.6) * (1 - np.clip((r - 0.93) / 0.07, 0, 1) * 0.8)
    dark = np.zeros_like(light)
    glow = np.vstack([np.hstack([light, light]), np.hstack([dark, dark])])
    return _picture(names[0], colour), _picture(names[1], glow)


def glass_material(name, colour, glow=None, strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = True
    nt, shader = mat.node_tree, kc._principled(mat)
    shader.inputs["Roughness"].default_value, shader.inputs["Metallic"].default_value = 0.06, 0.0
    for img, socket in ((colour, "Base Color"), (glow, "Emission Color")):
        if img:
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = img
            nt.links.new(tex.outputs["Color"], shader.inputs[socket])
    shader.inputs["Emission Strength"].default_value = strength
    return mat
