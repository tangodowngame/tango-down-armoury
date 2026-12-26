"""Finishes for the fine source: glossy black nylon, a duller charcoal block and a tan rubber band."""
import kit_common as kc
from bomb.shading import grime, scratches, soften
from ram.shading import Sums

from . import paths, sizes as z

hexc = kc.hex_colour
NYLON, WORN, STRESS = "#1a1b1d", "#4c4e50", "#7c7d7b"
BLOCK, RUBBER = "#3b3c3b", "#a68a66"


def _where(s):
    node = s.nt.nodes.new("ShaderNodeSeparateXYZ")
    s.nt.links.new(s.coord, node.inputs["Vector"])
    return [s.times(o, 1000.0) for o in node.outputs]


def strap(name, at_v, marks):
    """x is the distance from the root, y the thickness (the ridges look to +y) and z the width."""
    mat = kc.pbr("fc_strap_" + name, hexc(NYLON), 0.0, 0.33)
    s = Sums(mat)
    along, deep, across = _where(s)
    deep = s.do("SUBTRACT", deep, float(at_v))
    kc.variation(mat, scale=0.03, colour=0.18, roughness=0.09, seed=1.0)
    # dust in the ridges, and their crests rubbed pale
    inner = s.ramp(deep, 0.0, 0.2)
    trough = s.times(s.times(inner, s.ramp(deep, z.THICK / 2 - 0.08, z.THICK / 2 - 0.35)), s.ramp(along, 33.0, 35.0))
    s.lay(s.times(trough, 0.55), hexc("#0f1011"), 0.55)
    crest = s.times(s.times(inner, s.ramp(deep, z.THICK / 2 - 0.12, z.THICK / 2 - 0.02)), s.ramp(s.noise(9, 4.0, 3.0), 0.42, 0.62))
    s.lay(s.times(crest, 0.32), hexc(WORN), 0.42)
    # fine scuffs, mostly along the strap
    for seed, stretch, turn, strength in ((21.0, (0.05, 1, 1), 0.05, 0.60), (24.0, (0.07, 1, 1), -0.12, 0.50), (27.0, (0.12, 1, 1), 0.5, 0.40)):
        line = s.ramp(s.noise(1.3, seed, 1.0, stretch, turn), 0.68, 0.74)
        patch = s.ramp(s.noise(16, seed + 1, 2.0), 0.47, 0.60)
        s.lay(s.times(s.times(line, patch), strength), hexc("#77797a"), 0.55)
    s.lay(s.times(s.edge(0.45, 0.86), s.times(s.ramp(s.noise(12, 6.0, 4.0), 0.38, 0.62), 0.5)), hexc(WORN), 0.45)
    # nylon goes pale where it has been bent hard: cloudy, streaked across the strap, strongest on the outside of the bend
    cloud = s.add(s.times(s.noise(3.2, 31.0, 4.0, (1.0, 1, 0.45)), 0.65), s.times(s.noise(0.9, 32.0, 2.0, (1.0, 1, 0.25)), 0.35))
    for middle, reach, tight in marks:
        reach = max(2.0, reach * 0.5)
        away = s.do("ABSOLUTE", s.do("SUBTRACT", along, middle))
        near = s.ramp(away, reach + 1.6, reach * 0.25)
        chance = s.ramp(s.add(cloud, s.times(near, 0.34)), 0.56, 0.84)
        side = s.add(0.62, s.times(s.do("SUBTRACT", 1.0, inner), 0.38))
        s.lay(s.times(s.times(s.times(near, chance), side), 0.05 + 0.62 * tight), hexc(STRESS), 0.58)
    kc.bump(mat, "noise", pitch=0.0024, depth=0.00004)
    return mat


def block(at_v):
    mat = soften(kc.pbr("fc_block", hexc(BLOCK), 0.0, 0.52), 0.00045)
    s = Sums(mat)
    x, v, w = _where(s)
    kc.variation(mat, scale=0.012, colour=0.14, roughness=0.07, seed=3.0)
    kc.bump(mat, "noise", pitch=0.0006, depth=0.00006)                      # spark-eroded mould texture
    s.raise_by(s.ramp(s.do("ABSOLUTE", w), 0.22, 0.10), 0.12)               # the mould's parting line
    grime(mat, 0.0018, 0.55)
    s.lay(s.times(s.edge(0.6, 0.88), s.times(s.ramp(s.noise(7, 8.0, 4.0), 0.38, 0.62), 0.7)), hexc("#666765"), 0.45)
    scratches(mat, hexc("#7d7e7c"), 0.7, 0.6)
    return mat


def rubber():
    mat = kc.pbr("fc_rubber", hexc(RUBBER), 0.0, 0.72)
    s = Sums(mat)
    kc.variation(mat, scale=0.008, colour=0.22, roughness=0.05, seed=5.0)
    streak = s.ramp(s.noise(0.8, 41.0, 2.0, (0.06, 1, 1)), 0.40, 0.68)
    s.lay(s.times(streak, 0.45), hexc("#7f6546"), 0.80)
    s.raise_by(streak, 0.05)
    return mat


def marks(which):
    """The strap keeps a mark from each hard bend it has had: folded for carrying, and at the block once drawn tight."""
    k = "RL".index(which)
    return paths.bends(paths.folded_pair()[k]) + [m for m in paths.bends(paths.closed_pair()[k]) if m[0] > 60]
