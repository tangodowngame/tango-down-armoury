"""Finishes for the high source, and the still picture on the timer."""
import bpy
import numpy as np
from mathutils import Euler, Vector

import kit_common as kc

hexc = kc.hex_colour
WIRE = {"red": "#b5201b", "blue": "#1f4fa8", "yellow": "#d9a916", "green": "#23793a", "black": "#1b1c1e"}
LENS = {"red": "#c4160f", "amber": "#9a5f0e", "green": "#1a5f2e"}


def soften(mat, radius):
    """Round every hard edge a little in the normal map."""
    nt, shader = mat.node_tree, kc._principled(mat)
    node = nt.nodes.new("ShaderNodeBevel")
    node.inputs["Radius"].default_value = radius
    node.samples = 8
    nt.links.new(node.outputs["Normal"], shader.inputs["Normal"])
    return mat


def _noise(nt, scale, stretch=(1, 1, 1), turn=0.0, detail=2.0, seed=0.0, at=None):
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = stretch
    mapping.inputs["Rotation"].default_value = (turn, turn, turn)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["W"].default_value = seed
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = detail
    nt.links.new(at or nt.nodes.new("ShaderNodeTexCoord").outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    return noise.outputs["Fac"]


def _step(nt, value, low, high):
    node = nt.nodes.new("ShaderNodeMapRange")
    node.inputs["From Min"].default_value, node.inputs["From Max"].default_value = low, high
    nt.links.new(value, node.inputs["Value"])
    return node.outputs["Result"]


def _paint(mat, mask, colour, roughness=None, metallic=None):
    nt, shader = mat.node_tree, kc._principled(mat)
    _, out = kc._mix(nt, "RGBA", mask, kc._current(shader, "Base Color"), tuple(colour) + (1.0,))
    nt.links.new(out, shader.inputs["Base Color"])
    for name, value in (("Roughness", roughness), ("Metallic", metallic)):
        if value is not None:
            _, out = kc._mix(nt, "FLOAT", mask, kc._current(shader, name), value)
            nt.links.new(out, shader.inputs[name])


def scratches(mat, colour, strength=0.6, roughness=None):
    """Sparse thin scuffs lying three ways, each kept off the faces it would run straight into."""
    nt = mat.node_tree
    normal = nt.nodes.new("ShaderNodeNewGeometry").outputs["Normal"]
    total = None
    for k, turn in enumerate(((0.0, 0.25, 1.45), (0.0, 1.2, 1.7), (0.3, 0.2, 0.3))):
        spin = Euler(turn).to_matrix()
        turned = nt.nodes.new("ShaderNodeMapping")
        turned.inputs["Rotation"].default_value = turn
        nt.links.new(nt.nodes.new("ShaderNodeTexCoord").outputs["Object"], turned.inputs["Vector"])
        thin = _step(nt, _noise(nt, 14, (1, 52, 52), 0.0, 1.0, 3.0 + k, turned.outputs["Vector"]), 0.70, 0.75)
        facing = nt.nodes.new("ShaderNodeVectorMath")
        facing.operation = "DOT_PRODUCT"
        facing.inputs[1].default_value = spin.transposed() @ Vector((1, 0, 0))
        nt.links.new(normal, facing.inputs[0])
        flat = _step(nt, kc._math(nt, "ABSOLUTE", facing.outputs["Value"]), 0.5, 0.35)
        where = _step(nt, _noise(nt, 16, seed=11.0 + k), 0.52, 0.64)
        line = kc._math(nt, "MULTIPLY", kc._math(nt, "MULTIPLY", thin, where), flat)
        total = line if total is None else kc._math(nt, "MAXIMUM", total, line)
    _paint(mat, kc._math(nt, "MULTIPLY", total, strength), colour, roughness)


def grime(mat, reach=0.007, depth=0.45):
    """Darken the inside corners of a part."""
    nt, shader = mat.node_tree, kc._principled(mat)
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.only_local, ao.samples = True, 16
    ao.inputs["Distance"].default_value = reach
    shade = kc._math(nt, "MULTIPLY_ADD", ao.outputs["AO"], depth, 1.0 - depth)
    grey = nt.nodes.new("ShaderNodeCombineColor")
    for channel in ("Red", "Green", "Blue"):
        nt.links.new(shade, grey.inputs[channel])
    mix, out = kc._mix(nt, "RGBA", 1.0, kc._current(shader, "Base Color"), grey.outputs["Color"])
    mix.blend_type = "MULTIPLY"
    nt.links.new(out, shader.inputs["Base Color"])


def hazard(mat):
    nt = mat.node_tree
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coord.outputs["Object"], sep.inputs["Vector"])
    slant = kc._math(nt, "MULTIPLY_ADD", sep.outputs["Z"], 1.3, sep.outputs["Y"])
    stripe = kc._math(nt, "FRACT", kc._math(nt, "DIVIDE", slant, 0.0125))
    _paint(mat, _step(nt, stripe, 0.49, 0.51), hexc("#161616"))


def materials():
    m = {}

    def make(key, colour, metallic=0.0, roughness=0.6, soft=0.0008):
        m[key] = kc.pbr("ob_" + key, hexc(colour), metallic, roughness)
        if soft:
            soften(m[key], soft)
        return m[key]

    shell = make("shell", "#2d2e2e", 0.0, 0.58, 0.0014)
    kc.variation(shell, scale=0.09, colour=0.14, roughness=0.08, seed=2.0)
    kc.bump(shell, "noise", pitch=0.0011, depth=0.00014)
    kc.edge_wear(shell, colour=hexc("#6f7270"), width=0.0007, metallic=0.0, roughness=0.7)
    scratches(shell, hexc("#7d807e"), 0.8, 0.75)
    grime(shell)

    foam = make("foam", "#1b1b1c", 0.0, 0.96, 0.0012)
    kc.variation(foam, scale=0.006, colour=0.35, roughness=0.02, seed=4.0)
    kc.bump(foam, "noise", pitch=0.0013, depth=0.0006)
    grime(foam, 0.012, 0.6)

    lid_foam = make("lid_foam", "#1d1d1e", 0.0, 0.96, 0)
    kc.variation(lid_foam, scale=0.006, colour=0.3, roughness=0.02, seed=5.0)
    kc.bump(lid_foam, "weave", pitch=0.030, depth=0.0075, axis="Z")
    kc.bump(lid_foam, "noise", pitch=0.0013, depth=0.0005)

    steel = make("steel", "#7c7d7a", 1.0, 0.42)
    kc.variation(steel, scale=0.012, colour=0.25, roughness=0.12, seed=6.0)
    scratches(steel, hexc("#b9bab5"), 0.4)
    grime(steel, 0.004, 0.5)

    rubber = make("rubber", "#1d1e1f", 0.0, 0.8)
    kc.variation(rubber, scale=0.02, colour=0.2, roughness=0.08, seed=7.0)
    kc.bump(rubber, "noise", pitch=0.0009, depth=0.00012)

    paint = make("paint", "#4d5250", 0.0, 0.5, 0.0012)
    kc.variation(paint, scale=0.05, colour=0.12, roughness=0.08, seed=8.0)
    kc.bump(paint, "noise", pitch=0.0024, depth=0.00016)
    kc.edge_wear(paint, colour=hexc("#a3a49f"), width=0.0006, metallic=1.0, roughness=0.4)
    scratches(paint, hexc("#8e908b"), 0.4)
    grime(paint)

    bezel = make("bezel", "#131415", 0.0, 0.42)
    kc.variation(bezel, scale=0.02, colour=0.15, roughness=0.08, seed=9.0)
    kc.edge_wear(bezel, colour=hexc("#4a4b4b"), width=0.0004, metallic=0.0, roughness=0.6)

    wrap = make("wrap", "#7f684c", 0.0, 0.82, 0.0022)
    kc.variation(wrap, scale=0.045, colour=0.28, roughness=0.06, seed=10.0)
    kc.bump(wrap, "noise", pitch=0.014, depth=0.0016)
    kc.bump(wrap, "noise", pitch=0.0012, depth=0.00010)
    kc.edge_wear(wrap, colour=hexc("#9d876a"), width=0.0009, metallic=0.0, roughness=0.9)
    grime(wrap, 0.008, 0.45)

    tape = make("tape", "#6d7071", 0.0, 0.55, 0.0009)
    kc.variation(tape, scale=0.03, colour=0.2, roughness=0.1, seed=12.0)
    kc.bump(tape, "noise", pitch=0.007, depth=0.0008)
    kc.bump(tape, "noise", pitch=0.0010, depth=0.00012)
    kc.edge_wear(tape, colour=hexc("#8f9190"), width=0.0006, metallic=0.0, roughness=0.7)
    grime(tape, 0.006, 0.4)

    brass = make("brass", "#a8894c", 1.0, 0.38, 0.0005)
    kc.variation(brass, scale=0.006, colour=0.2, roughness=0.12, seed=13.0)
    make("copper", "#b06a3c", 1.0, 0.35, 0)
    make("dark", "#0b0b0c", 0.0, 0.9, 0)
    make("lettering", "#d9d6c6", 0.0, 0.7, 0)
    hazard(make("hazard", "#c79a1c", 0.0, 0.6, 0))
    scratches(m["hazard"], hexc("#4d5250"), 0.8)

    for name, colour in WIRE.items():
        wire = make("wire_" + name, colour, 0.0, 0.42, 0)
        kc.variation(wire, scale=0.02, colour=0.16, roughness=0.08, seed=14.0)
    for name, colour in LENS.items():
        make("lens_" + name, colour, 0.0, 0.18, 0)
    return m


LIT = {"0": "abcdef", "1": "bc", "2": "abdeg", "3": "abcdg", "4": "bcfg", "5": "acdfg", "6": "acdefg", "7": "abc",
       "8": "abcdefg", "9": "abcdfg"}


def timer_picture(words="05:00", width=896, height=256):
    """Red seven-segment figures; the unlit bars show faintly."""
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32) + 0.5
    lean = 0.09
    xx = xx - (yy - height / 2) * lean
    on, off = np.zeros((height, width), np.float32), np.zeros((height, width), np.float32)
    tall, wide, thick, gap = 212.0, 128.0, 27.0, 3.5
    foot, half = (height - tall) / 2, tall / 2

    def bar(cx, cy, length, upright):
        along, across = (yy - cy, xx - cx) if upright else (xx - cx, yy - cy)
        d = np.maximum(np.abs(across) - thick / 2, np.abs(along) + np.abs(across) - length / 2)
        return np.clip(0.5 - d, 0, 1)

    advance, colon = 192.0, 96.0
    x = (width - (4 * wide + 2 * (advance - wide) + colon)) / 2
    for ch in words:
        if ch == ":":
            for cy in (foot + tall * 0.3, foot + tall * 0.7):
                on = np.maximum(on, np.clip(15.0 - np.hypot(xx - (x - (advance - wide) + colon / 2), yy - cy), 0, 1))
            x += colon - (advance - wide)
            continue
        l, r, t = x + thick / 2, x + wide - thick / 2, thick / 2
        across, up, rise = wide - thick - 2 * gap, half - t - 2 * gap, (half - t) / 2
        spots = {"a": ((l + r) / 2, foot + tall - t, across, False), "g": ((l + r) / 2, foot + half, across, False),
                 "d": ((l + r) / 2, foot + t, across, False),
                 "f": (l, foot + half + rise, up, True), "b": (r, foot + half + rise, up, True),
                 "e": (l, foot + t + rise, up, True), "c": (r, foot + t + rise, up, True)}
        for name, spot in spots.items():
            if name in LIT[ch]:
                on = np.maximum(on, bar(*spot))
            else:
                off = np.maximum(off, bar(*spot))
        x += advance
    glow = on.copy()
    for _ in range(3):
        for axis in (0, 1):
            glow = sum(np.roll(glow, k, axis) for k in range(-9, 10)) / 19.0
    picture = np.empty((height, width, 4), np.float32)
    picture[...] = (0.025, 0.010, 0.010, 1.0)
    picture[..., 0] += 0.10 * off + 0.16 * glow
    lit = np.array((0.78, 0.02, 0.01), np.float32)
    picture[..., :3] = picture[..., :3] * (1 - on[..., None]) + lit * on[..., None]
    image = bpy.data.images.new("objective_bomb_timer", width, height, alpha=False)
    image.pixels.foreach_set(np.clip(picture, 0, 1).ravel())
    image.update()
    image.pack()
    return image


def timer_material(image):
    """The picture is the glow alone, so the game swaps one texture to change the figures."""
    mat = kc.pbr("Bomb_TimerFace", (0.004, 0.003, 0.003), 0.0, 0.55)
    nt, shader = mat.node_tree, kc._principled(mat)
    node = nt.nodes.new("ShaderNodeTexImage")
    node.image = image
    nt.links.new(node.outputs["Color"], shader.inputs["Emission Color"])
    shader.inputs["Emission Strength"].default_value = 1.0
    shader.inputs["Specular IOR Level"].default_value = 0.2
    mat.use_backface_culling = True
    return mat


def lamp_material(name, baked, lit):
    """The shared picture set with a glow of its own, so the game can switch each lamp by itself."""
    mat = baked.copy()
    mat.name = "Bomb_Lamp_" + name
    nt, shader = mat.node_tree, kc._principled(mat)
    source = kc._source(shader, "Base Color")
    if source:
        nt.links.new(source, shader.inputs["Emission Color"])
    shader.inputs["Emission Strength"].default_value = 0.5 if lit else 0.0
    return mat
