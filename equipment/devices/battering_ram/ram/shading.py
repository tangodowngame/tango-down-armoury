"""Finishes for the high source: chipped red enamel over bare steel, and matt black rubber."""
import kit_common as kc
from bomb.shading import grime, scratches, soften

from . import sizes as z

hexc = kc.hex_colour
RED, BAND, PRIMER = "#8c1a14", "#bdb9ab", "#33241f"
DOOR_PAINT = (("#c9c5b6", 21.0, 0.655), ("#3f5d49", 34.0, 0.675), ("#4a6076", 47.0, 0.685))
# places rubbed by the handle, hands and the ground: u, v, w, reach, strength
RUBS = ((z.HINGE_U - 30, 60, 14, 20, 0.22), (z.HINGE_U - 30, -60, 14, 20, 0.22), (z.HINGE_U + 22, 60, 28, 18, 0.2),
        (z.HINGE_U + 22, -60, 28, 18, 0.2), (z.HINGE_U - 82, 0, 56, 30, 0.12), (z.REAR_FEET[0], 0, 104, 26, 0.10),
        (z.REAR_FEET[1], 0, 112, 26, 0.10), (z.HINGE_U, 66, 108, 24, 0.12), (z.HINGE_U, -66, 108, 24, 0.12))


class Sums:
    """Short names for the arithmetic of one material's node tree."""

    def __init__(self, mat):
        self.nt, self.shader = mat.node_tree, kc._principled(mat)
        self.coord = self.nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]

    def do(self, op, a, b=None, c=None):
        return kc._math(self.nt, op, a, b, c)

    def add(self, *values):
        total = values[0]
        for value in values[1:]:
            total = self.do("ADD", total, value)
        return total

    def times(self, a, b):
        return self.do("MULTIPLY", a, b)

    def ramp(self, value, low, high):
        node = self.nt.nodes.new("ShaderNodeMapRange")
        node.inputs["From Min"].default_value, node.inputs["From Max"].default_value = low, high
        self.nt.links.new(value, node.inputs["Value"])
        return node.outputs["Result"]

    def noise(self, size_mm, seed, detail=3.0, stretch=(1, 1, 1), turn=0.0):
        """turn is in radians about the tube's axis, before the stretch."""
        spun = self.nt.nodes.new("ShaderNodeMapping")
        spun.inputs["Rotation"].default_value = (0, turn, 0)
        self.nt.links.new(self.coord, spun.inputs["Vector"])
        mapping = self.nt.nodes.new("ShaderNodeMapping")
        mapping.inputs["Scale"].default_value = stretch
        node = self.nt.nodes.new("ShaderNodeTexNoise")
        node.noise_dimensions = "4D"
        node.inputs["W"].default_value = seed
        node.inputs["Scale"].default_value = 1000.0 / size_mm
        node.inputs["Detail"].default_value = detail
        self.nt.links.new(spun.outputs["Vector"], mapping.inputs["Vector"])
        self.nt.links.new(mapping.outputs["Vector"], node.inputs["Vector"])
        return node.outputs["Fac"]

    def place(self):
        """u, v and w in millimetres."""
        node = self.nt.nodes.new("ShaderNodeSeparateXYZ")
        self.nt.links.new(self.coord, node.inputs["Vector"])
        x, y, up = node.outputs
        return self.times(y, 1000.0), self.times(x, -1000.0), self.times(up, 1000.0)

    def edge(self, reach_mm, full):
        """1 on an outside edge, falling to 0 within the reach; inside corners stay 0."""
        nt = self.nt
        normal = nt.nodes.new("ShaderNodeNewGeometry").outputs["Normal"]
        bevel = nt.nodes.new("ShaderNodeBevel")
        bevel.inputs["Radius"].default_value, bevel.samples = reach_mm / 1000, 16
        dot = nt.nodes.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        nt.links.new(normal, dot.inputs[0])
        nt.links.new(bevel.outputs["Normal"], dot.inputs[1])
        open_air = nt.nodes.new("ShaderNodeAmbientOcclusion")
        open_air.only_local, open_air.samples = True, 16
        open_air.inputs["Distance"].default_value = reach_mm / 1000
        return self.times(self.ramp(dot.outputs["Value"], 1.0, full), self.ramp(open_air.outputs["AO"], 0.8, 0.95))

    def lay(self, mask, colour, roughness=None, metallic=None):
        """Cover the masked part with another finish."""
        for name, value in (("Base Color", colour), ("Roughness", roughness), ("Metallic", metallic)):
            if value is None:
                continue
            kind = "RGBA" if name == "Base Color" else "FLOAT"
            if isinstance(value, tuple):
                value = value + (1.0,)
            _, out = kc._mix(self.nt, kind, mask, kc._current(self.shader, name), value)
            self.nt.links.new(out, self.shader.inputs[name])

    def raise_by(self, height, depth_mm):
        node = self.nt.nodes.new("ShaderNodeBump")
        node.inputs["Distance"].default_value = depth_mm / 1000
        self.nt.links.new(height, node.inputs["Height"])
        before = kc._source(self.shader, "Normal")
        if before:
            self.nt.links.new(before, node.inputs["Normal"])
        self.nt.links.new(node.outputs["Normal"], self.shader.inputs["Normal"])


def bareness(s, u, v, w):
    """How much more likely the paint is to be gone here: the front, the edges and what touches the ground."""
    r = s.do("SQRT", s.add(s.times(v, v), s.times(w, w)))
    face = s.ramp(u, 573.0, 576.0)
    parts = [s.times(s.ramp(u, 552.0, 576.0), 0.10), s.times(face, 0.42),
             s.times(s.times(face, s.ramp(r, 60.0, 84.0)), -0.30),
             s.times(s.times(s.ramp(w, -26.0, -54.0), s.ramp(u, 210.0, 10.0)), 0.25),
             s.times(s.ramp(u, 16.0, 3.0), 0.09), s.times(s.ramp(s.noise(75, 15.0, 2.0), 0.48, 0.68), 0.13),
             s.times(s.times(s.ramp(w, -54.0, -64.0), s.ramp(u, 550.0, 556.0)), 0.14),
             s.times(s.ramp(w, -46.0, -54.0), 0.08),
             s.times(s.edge(6.0, 0.80), 0.23), s.times(s.edge(1.5, 0.90), 0.18)]
    for a, b, c, reach, strength in RUBS:
        d = [s.do("SUBTRACT", x, y) for x, y in ((u, a), (v, b), (w, c))]
        away = s.do("SQRT", s.add(*(s.times(x, x) for x in d)))
        parts.append(s.times(s.ramp(away, float(reach), reach * 0.3), strength))
    return s.add(*parts), face


def paint():
    mat = soften(kc.pbr("br_paint", hexc(RED), 0.0, 0.42), 0.0009)
    s = Sums(mat)
    u, v, w = s.place()
    wobble = s.times(s.do("SUBTRACT", s.noise(9, 3.0), 0.5), 1.2)
    along = s.add(u, wobble)
    s.lay(s.times(s.ramp(along, z.BAND[0], z.BAND[0] + 0.4), s.ramp(along, z.BAND[1] + 0.4, z.BAND[1])), hexc(BAND), 0.5)
    kc.variation(mat, scale=0.05, colour=0.20, roughness=0.10, seed=2.0)
    kc.bump(mat, "noise", pitch=0.0035, depth=0.00010)
    scratches(mat, hexc("#b0605a"), 0.55, 0.6)
    grime(mat, 0.007, 0.5)

    bias, face = bareness(s, u, v, w)
    chance = s.add(s.times(s.noise(13, 5.0, 4.0), 0.40), s.times(s.noise(3.6, 6.0, 3.0), 0.38),
                   s.times(s.noise(9, 16.0, 3.0, (1, 0.16, 1)), 0.22), bias)
    gone, primer = s.ramp(chance, 0.672, 0.680), s.ramp(chance, 0.654, 0.662)
    s.lay(primer, hexc(PRIMER), 0.75)

    dull = s.ramp(s.noise(22, 8.0, 8.0), 0.35, 0.70)
    _, steel = kc._mix(s.nt, "RGBA", dull, hexc("#b4b2ab") + (1.0,), hexc("#96928b") + (1.0,))
    rust = s.times(s.ramp(s.noise(10, 9.0, 6.0), 0.60, 0.72), s.do("SUBTRACT", 1.0, face))
    _, steel = kc._mix(s.nt, "RGBA", s.times(rust, 0.6), steel, hexc("#6b4a35") + (1.0,))
    s.lay(gone, steel, s.add(s.times(dull, 0.14), s.times(face, 0.10), 0.40), 1.0)
    for k, turn in enumerate((0.25, 1.0, 1.7, 2.6)):
        line = s.ramp(s.noise(38, 12.0 + k, 1.5, (1, 1, 34), turn), 0.66, 0.70)
        here = s.ramp(s.noise(30, 17.0 + k), 0.46, 0.56)
        s.lay(s.times(s.times(s.times(line, here), face), 0.8), *((hexc("#d8d6cf"), 0.22) if k % 2 else (hexc("#5e5a54"), 0.55)))
    hollow = s.nt.nodes.new("ShaderNodeAmbientOcclusion")
    hollow.only_local, hollow.samples = True, 16
    hollow.inputs["Distance"].default_value = 0.004
    s.lay(s.times(s.ramp(hollow.outputs["AO"], 0.97, 0.80), s.times(face, 0.75)), hexc("#4a4541"), 0.6)
    for colour, seed, start in DOOR_PAINT:
        fleck = s.add(s.times(s.noise(11, seed, 3.0, (1.6, 1, 0.7)), 0.6), s.times(s.noise(2.4, seed + 1, 2.0), 0.4))
        s.lay(s.times(s.ramp(fleck, start - 0.055, start - 0.047), face), hexc(colour), 0.62, 0.0)
    s.raise_by(s.do("SUBTRACT", 1.0, gone), 0.16)
    s.raise_by(s.times(s.noise(7, 23.0, 2.0), face), 0.45)
    return mat


def materials():
    steel = soften(kc.pbr("br_steel", hexc("#8f8d87"), 1.0, 0.40), 0.0006)
    kc.variation(steel, scale=0.008, colour=0.3, roughness=0.12, seed=6.0)
    grime(steel, 0.004, 0.5)
    rubber = soften(kc.pbr("br_rubber", hexc("#1b1b1c"), 0.0, 0.88), 0.0008)
    kc.variation(rubber, scale=0.02, colour=0.25, roughness=0.05, seed=7.0)
    kc.bump(rubber, "noise", pitch=0.0010, depth=0.00012)
    kc.edge_wear(rubber, colour=hexc("#3a3937"), width=0.0006, metallic=0.0, roughness=0.95)
    return {"paint": paint(), "steel": steel, "rubber": rubber}
