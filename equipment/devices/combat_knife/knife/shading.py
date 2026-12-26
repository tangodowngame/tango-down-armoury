"""Finishes for the fine source: dark phosphate, a ground edge, brown leather, linen thread and tarnished brass."""
import kit_common as kc
from bomb.shading import grime, soften
from ram.shading import Sums

from . import sheath, sizes as z

hexc = kc.hex_colour
HIDE, WASHERS, THREAD, BRASS = "#3f2515", "#2c190f", "#a88d60", "#78624a"
PHOSPHATE = (0.0300, 0.0296, 0.0286)       # a shade warm, or the light turns it blue
WORN = (0.20, 0.196, 0.188)


def _spots(s, along, up, centres, reach):
    """1 near any of the given points, seen from the side."""
    total = None
    for a, b in centres:
        x, y = s.do("SUBTRACT", along, float(a)), s.do("SUBTRACT", up, float(b))
        near = s.ramp(s.do("SQRT", s.add(s.times(x, x), s.times(y, y))), reach, reach * 0.72)
        total = near if total is None else s.do("MAXIMUM", total, near)
    return total


def steel():
    mat = soften(kc.pbr("ck_steel", PHOSPHATE, 0.3, 0.56), 0.0003)
    s = Sums(mat)
    along, left, up = s.place()
    kc.variation(mat, scale=0.02, colour=0.22, roughness=0.07, seed=1.0)
    kc.bump(mat, "noise", pitch=0.0005, depth=0.00002)
    grime(mat, 0.003, 0.4)
    # the sheath rubs the flats along their length
    on_blade = s.ramp(along, 80.0, 110.0)
    streak = s.ramp(s.noise(1.5, 3.0, 2.0, (1, 0.03, 1)), 0.60, 0.74)
    patch = s.ramp(s.noise(28, 4.0, 2.0), 0.44, 0.62)
    s.lay(s.times(s.times(streak, patch), s.times(on_blade, 0.26)), WORN, 0.44, 0.7)
    # and the line of the grind a little barer
    line = s.ramp(s.do("ABSOLUTE", s.do("SUBTRACT", up, z.GRIND)), 0.30, 0.08)
    where = s.times(s.times(s.ramp(along, 79.0, 82.0), s.ramp(along, 172.0, 168.0)), s.ramp(s.noise(14, 5.0, 3.0), 0.35, 0.60))
    s.lay(s.times(s.times(line, where), 0.35), WORN, 0.42, 0.7)
    bare = s.times(s.edge(0.55, 0.88), s.ramp(s.noise(9, 6.0, 4.0), 0.30, 0.62))
    s.lay(s.times(bare, 0.62), WORN, 0.38, 0.85)
    return mat


def edge():
    """Bare steel, with the marks of the stone running across it."""
    mat = soften(kc.pbr("ck_edge", (0.50, 0.492, 0.476), 1.0, 0.34), 0.00008)
    s = Sums(mat)
    lines = s.noise(0.35, 11.0, 2.0, (1, 1, 0.12))
    s.lay(s.times(s.ramp(lines, 0.42, 0.62), 0.5), (0.32, 0.315, 0.304), 0.42)
    return mat


def _leather(name, colour, rough):
    mat = kc.pbr("ck_" + name, hexc(colour), 0.0, rough)
    s = Sums(mat)
    kc.variation(mat, scale=0.035, colour=0.34, roughness=0.08, seed=2.0)
    kc.variation(mat, scale=0.004, colour=0.16, roughness=0.04, seed=3.0)
    return mat, s


def _scuffs(s, strength):
    """Pale patches where it has been handled, and a few fine scratches along it."""
    s.lay(s.times(s.ramp(s.noise(17, 30.0, 5.0), 0.45, 0.85), 0.5 * strength), hexc("#6b4325"), 0.68)
    line = s.ramp(s.noise(1.0, 21.0, 1.0, (1, 0.045, 1), 0.2), 0.66, 0.74)
    s.lay(s.times(s.times(line, s.ramp(s.noise(24, 22.0, 2.0), 0.50, 0.64)), strength), hexc("#855c37"), 0.75)


def hide(name, colour=HIDE, halo=None):
    mat, s = _leather(name, colour, 0.60)
    along, left, up = s.place()
    kc.bump(mat, "noise", pitch=0.0011, depth=0.00012)
    _scuffs(s, 0.35)
    if halo:                               # dark rings where the rivets have stained the leather
        s.lay(s.times(_spots(s, along, up, halo, 5.2), 0.55), hexc("#1b0f09"), 0.65)
    grime(mat, 0.0022, 0.55)
    s.lay(s.times(s.edge(1.0, 0.80), 0.55), hexc("#20120a"), 0.42)      # edges rubbed smooth and dark
    s.lay(s.times(s.edge(0.5, 0.72), s.times(s.ramp(s.noise(8, 8.0, 3.0), 0.50, 0.66), 0.45)), hexc("#8a6038"), 0.6)
    return mat


def washers():
    mat, s = _leather("washers", WASHERS, 0.46)
    along, left, up = s.place()
    count = round((z.GUARD_BACK + 0.7 - z.GRIP_END + 0.9) / z.WASHER)
    pitch = (z.GUARD_BACK + 0.7 - z.GRIP_END + 0.9) / count
    which = s.nt.nodes.new("ShaderNodeTexWhiteNoise")
    which.noise_dimensions = "1D"
    s.nt.links.new(s.do("FLOOR", s.do("DIVIDE", s.do("SUBTRACT", along, z.GRIP_END - 0.9), pitch)), which.inputs["W"])
    s.lay(s.times(which.outputs["Value"], 0.42), hexc("#4f2f1a"), 0.50)
    s.lay(s.times(s.ramp(s.noise(1.6, 9.0, 3.0, (1, 0.15, 1)), 0.52, 0.72), 0.35), hexc("#180d08"), 0.55)
    kc.bump(mat, "noise", pitch=0.0007, depth=0.00006)
    grime(mat, 0.0016, 0.75)
    return mat


def lining():
    mat = kc.pbr("ck_lining", hexc("#4a3220"), 0.0, 0.95)
    s = Sums(mat)
    along, *_ = s.place()
    kc.variation(mat, scale=0.004, colour=0.3, roughness=0.03, seed=5.0)
    s.lay(s.ramp(along, 62.0, 84.0), hexc("#140c07"), 0.95)             # dark down inside, where no light reaches
    return mat


def cut():
    """The cut end of the leather, with a line either side of the welt."""
    mat = kc.pbr("ck_cut", hexc("#4a2f1b"), 0.0, 0.70)
    s = Sums(mat)
    along, left, up = s.place()
    kc.variation(mat, scale=0.0015, colour=0.35, roughness=0.05, seed=6.0)
    joint = s.ramp(s.do("ABSOLUTE", s.do("SUBTRACT", s.do("ABSOLUTE", left), 2.2)), 0.32, 0.12)
    s.lay(s.times(s.times(joint, s.ramp(up, -15.5, -16.5)), 0.85), hexc("#150c07"), 0.9)
    return mat


def thread():
    mat = kc.pbr("ck_thread", hexc(THREAD), 0.0, 0.85)
    s = Sums(mat)
    kc.variation(mat, scale=0.012, colour=0.35, roughness=0.05, seed=7.0)
    s.lay(s.times(s.ramp(s.noise(0.45, 12.0, 2.0, (1, 0.4, 0.4)), 0.45, 0.6), 0.4), hexc("#5e4a2e"), 0.9)
    return mat


def brass():
    mat = soften(kc.pbr("ck_brass", hexc(BRASS), 1.0, 0.40), 0.0002)
    s = Sums(mat)
    kc.variation(mat, scale=0.006, colour=0.30, roughness=0.10, seed=8.0)
    s.lay(s.times(s.ramp(s.noise(3.5, 13.0, 4.0), 0.48, 0.70), 0.55), hexc("#4a3c26"), 0.6)
    grime(mat, 0.0015, 0.5)
    return mat


def materials():
    seam = [(z.ROOT + x, h) for x, h in sheath.rivets()]
    return {"steel": steel(), "edge": edge(), "washers": washers(), "hide": hide("hide", halo=seam),
            "strip": hide("strip", halo=z.HANGER_RIVETS), "strap": hide("strap", halo=[(z.STRAP_S, z.STUD_H)]),
            "lining": lining(), "cut": cut(), "thread": thread(), "brass": brass()}
