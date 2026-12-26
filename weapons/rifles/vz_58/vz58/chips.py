"""Pressed wood chip set in resin: broad flakes lying flat to the surface, laid over one another in local
swirls, each with its own grain and tint, in a dark red-brown binder."""
import math

from weapon_kit import markings
from weapon_kit.mesh import mm_ as mm

SPEC = dict(base=(0.052, 0.0150, 0.0085), rough=(0.42, 0.56), metal=0.0, wear_col=(0.200, 0.085, 0.038), wear_rough=0.6, wear=0.45, grime=0.5,
            peel=0.10)
DARK, MID, PALE = (0.034, 0.0090, 0.0055), (0.132, 0.0365, 0.0180), (0.275, 0.1100, 0.0480)
# from the bottom up: cell size, flake length and width in mm, share of cells that hold a flake, and
# how far its tints lean towards the pale end
LAYERS = ((3.0, 4.6, 1.3, 0.98, 0.30), (2.3, 3.5, 1.0, 0.98, 0.38), (3.3, 5.0, 1.2, 0.95, 0.44), (2.0, 3.0, 0.7, 0.92, 0.42), (3.8, 5.8, 1.3, 0.80, 0.52),
          (2.7, 4.0, 0.8, 0.80, 0.55), (6.6, 8.0, 1.7, 0.18, 0.74))


def _flat(g, co):
    """The surface laid out flat: from the side where it faces left or right, from the end where it faces
    along the rifle, from above elsewhere. The changes between them are broken up so that they do not show
    as lines."""
    p, n = markings.xyz(g, co), markings.normal(g)
    broken = g.math("MULTIPLY", g.math("SUBTRACT", g.noise(co, 260.0, detail=2.0), 0.5), 0.35)
    side, end = (g.math("GREATER_THAN", g.math("ADD", g.math("ABSOLUTE", n[k]), broken), 0.66) for k in "XY")
    end = g.math("MULTIPLY", end, g.math("SUBTRACT", 1.0, side))
    along = g.mixf(end, p["Y"], g.math("ADD", p["Z"], 0.71))
    across = g.mixf(side, g.math("ADD", p["X"], 0.37), p["Z"])
    return g.node("ShaderNodeCombineXYZ", {"X": along, "Y": across, "Z": 0.0}).outputs[0]


def _flakes(g, flat, k, size, length, width, share):
    """For one layer: 1 on its flakes and soft at their edges, a number of its own for each flake, and the
    grain that runs along it."""
    shifted = g.node("ShaderNodeVectorMath", operation="ADD")
    g.put(shifted.inputs[0], flat)
    shifted.inputs[1].default_value = (0.113 * (k + 1), 0.071 * (k + 1), 0.0)
    cell = g.node("ShaderNodeTexVoronoi", {"Vector": shifted.outputs[0], "Scale": 1.0 / mm(size), "Randomness": 1.0}, voronoi_dimensions="2D")
    away = g.node("ShaderNodeVectorMath", operation="SUBTRACT")
    g.put(away.inputs[0], shifted.outputs[0])
    g.put(away.inputs[1], cell.outputs["Position"])
    d = markings.xyz(g, away.outputs[0])
    rand = g.node("ShaderNodeSeparateColor", {"Color": cell.outputs["Color"]}).outputs
    # neighbours lean much the same way, from the flow of the mix into the mould
    swirl = g.math("MULTIPLY", g.math("SUBTRACT", g.noise(cell.outputs["Position"], 45.0, detail=1.0), 0.5), 7.0)
    turn = g.math("ADD", swirl, g.math("MULTIPLY", g.math("SUBTRACT", rand["Red"], 0.5), 2.2))
    c, s = g.math("COSINE", turn), g.math("SINE", turn)
    along = g.math("ADD", g.math("MULTIPLY", d["X"], c), g.math("MULTIPLY", d["Y"], s))
    over = g.math("SUBTRACT", g.math("MULTIPLY", d["Y"], c), g.math("MULTIPLY", d["X"], s))
    ragged = g.math("MULTIPLY", g.math("SUBTRACT", g.noise(flat, 1500.0, detail=2.0), 0.5), mm(width) * 0.45)
    size_of = g.math("ADD", 0.55, g.math("MULTIPLY", rand["Blue"], 0.45))
    ends = g.math("DIVIDE", g.math("ABSOLUTE", g.math("ADD", along, g.math("MULTIPLY", ragged, 1.6))), g.math("MULTIPLY", size_of, mm(length) / 2))
    sides = g.math("DIVIDE", g.math("ABSOLUTE", g.math("ADD", over, ragged)), g.math("MULTIPLY", size_of, mm(width) / 2))
    on = g.math("MULTIPLY", g.ramp(ends, 1.0, 0.86), g.ramp(sides, 1.0, 0.70))
    strands = g.node("ShaderNodeCombineXYZ", {"X": g.math("MULTIPLY", along, 0.06), "Y": over, "Z": rand["Blue"]}).outputs[0]
    grain = g.noise(strands, 4200.0, detail=2.0)
    own = g.math("FRACT", g.math("MULTIPLY", rand["Blue"], 7.31))
    return g.math("MULTIPLY", on, g.math("LESS_THAN", rand["Green"], share)), own, grain


def _tint(g, value):
    return g.mixc(g.ramp(value, 0.50, 1.0), g.mixc(g.ramp(value, 0.0, 0.50), DARK, MID), PALE)


def paint(g, co, m, col, rough, wear):
    flat = _flat(g, co)
    # the pale ones gather in places
    cloud = g.math("MULTIPLY", g.math("SUBTRACT", g.noise(co, 30.0, detail=3.0), 0.5), 0.9)
    for k, (size, length, width, share, lean) in enumerate(LAYERS):
        on, own, grain = _flakes(g, flat, k, size, length, width, share)
        value = g.math("ADD", g.math("ADD", lean - 0.36, g.math("MULTIPLY", own, 0.52)), cloud)
        value = g.math("ADD", value, g.math("MULTIPLY", g.math("SUBTRACT", grain, 0.5), 1.5))
        col = g.mixc(g.math("MULTIPLY", on, 0.86), col, _tint(g, value))
    stain = g.ramp(g.noise(co, 17.0, detail=4.0), 0.52, 0.76)
    col = g.mixc(g.math("MULTIPLY", stain, 0.55), col, (0.034, 0.0100, 0.0062))
    col = g.mixc(g.math("MULTIPLY", wear, 0.7), col, SPEC["wear_col"])
    return col, rough, 0.0, None


def height(g, co):
    flat = _flat(g, co)
    total = 0.0
    for k in (4, 5):
        on, _, grain = _flakes(g, flat, k, *LAYERS[k][:4])
        total = g.math("ADD", total, g.math("MULTIPLY", on, g.math("ADD", 0.05, g.math("MULTIPLY", grain, 0.07))))
    return total
