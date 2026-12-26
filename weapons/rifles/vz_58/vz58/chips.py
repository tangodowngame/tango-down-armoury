"""Pressed wood chip set in resin: short flat flakes laid over one another in a dark brown binder. The tan
ones lie bunched together with the same lean; between the bunches the resin shows darker and clearer."""
import math

from weapon_kit import markings
from weapon_kit.mesh import mm_ as mm

SPEC = dict(base=(0.030, 0.0070, 0.0038), rough=(0.24, 0.35), metal=0.0, wear_col=(0.120, 0.055, 0.030), wear_rough=0.5, wear=0.35, grime=0.5,
            peel=0.10)
DARK, MID, TAN = (0.0175, 0.0040, 0.0022), (0.098, 0.0215, 0.0095), (0.290, 0.1180, 0.0500)
# from the bottom up: cell size, flake length and width in mm, share of cells that hold a flake, tint from
# dark to tan, how freely it turns, and how far it keeps to the bunches
LAYERS = ((2.4, 3.4, 1.4, 0.98, 0.20, 2.6, 0.0), (1.8, 2.7, 1.0, 0.98, 0.28, 2.4, 0.0), (2.9, 4.2, 1.3, 0.90, 0.33, 2.0, 0.0), (1.6, 2.6, 0.7, 0.85, 0.38, 2.0, 0.3),
          (2.6, 5.0, 1.3, 0.90, 0.56, 1.0, 0.9), (2.4, 5.0, 1.1, 0.80, 0.70, 0.9, 1.0), (4.4, 8.6, 2.1, 0.60, 0.80, 0.9, 1.0))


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


def _flakes(g, flat, k, size, length, width, share, free):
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
    own, slim = (g.math("FRACT", g.math("MULTIPLY", rand["Blue"], n)) for n in (7.31, 23.7))
    # neighbours lean much the same way, from the flow of the mix into the mould
    swirl = g.math("MULTIPLY", g.math("SUBTRACT", g.noise(cell.outputs["Position"], 55.0, detail=1.0), 0.5), 8.0)
    turn = g.math("ADD", swirl, g.math("MULTIPLY", g.math("SUBTRACT", rand["Red"], 0.5), free))
    c, s = g.math("COSINE", turn), g.math("SINE", turn)
    along = g.math("ADD", g.math("MULTIPLY", d["X"], c), g.math("MULTIPLY", d["Y"], s))
    over = g.math("SUBTRACT", g.math("MULTIPLY", d["Y"], c), g.math("MULTIPLY", d["X"], s))
    ragged = g.math("MULTIPLY", g.math("SUBTRACT", g.noise(flat, 1300.0, detail=2.0), 0.5), mm(width) * 0.9)
    long = g.math("MULTIPLY", g.math("ADD", 0.50, g.math("MULTIPLY", rand["Blue"], 0.50)), mm(length) / 2)
    wide = g.math("MULTIPLY", g.math("ADD", 0.45, g.math("MULTIPLY", slim, 0.75)), mm(width) / 2)
    ends = g.math("DIVIDE", g.math("ABSOLUTE", g.math("ADD", along, g.math("MULTIPLY", ragged, 1.8))), long)
    sides = g.math("DIVIDE", g.math("ABSOLUTE", g.math("ADD", over, ragged)), wide)
    on = g.math("MULTIPLY", g.ramp(ends, 1.05, 0.65), g.ramp(sides, 1.05, 0.55))
    strands = g.node("ShaderNodeCombineXYZ", {"X": g.math("MULTIPLY", along, 0.10), "Y": over, "Z": rand["Blue"]}).outputs[0]
    return g.math("MULTIPLY", on, g.math("LESS_THAN", rand["Green"], share)), own, g.noise(strands, 3000.0, detail=2.0)


def _tint(g, value):
    return g.mixc(g.ramp(value, 0.45, 0.95), g.mixc(g.ramp(value, 0.0, 0.45), DARK, MID), TAN)


def paint(g, co, m, col, rough, wear, tan=1.0):
    """tan is how much of the bunches shows."""
    flat = _flat(g, co)
    bunch = g.math("MULTIPLY", g.ramp(g.noise(co, 85.0, detail=3.0, distortion=0.6), 0.47, 0.64), tan)
    clear = g.ramp(g.noise(co, 36.0, detail=4.0, distortion=0.8), 0.50, 0.68)
    cloud = g.math("MULTIPLY", g.math("SUBTRACT", g.noise(co, 24.0, detail=3.0), 0.5), 0.35)
    for k, (size, length, width, share, tint, free, bunched) in enumerate(LAYERS):
        on, own, grain = _flakes(g, flat, k, size, length, width, share, free)
        value = g.math("ADD", g.math("ADD", tint - 0.16, g.math("MULTIPLY", own, 0.32)), cloud)
        value = g.math("ADD", value, g.math("MULTIPLY", g.math("SUBTRACT", grain, 0.5), 1.2))
        amount = g.mixf(bunched, 1.0, g.math("ADD", 0.04, g.math("MULTIPLY", bunch, 0.96))) if bunched else 1.0
        col = g.mixc(g.math("MULTIPLY", g.math("MULTIPLY", on, amount), 0.88), col, _tint(g, value))
    # resin with few chips in it, and thin dark seams where the mix did not quite close
    col = g.mixc(g.math("MULTIPLY", clear, 0.60), col, DARK)
    seam = g.math("ABSOLUTE", g.math("SUBTRACT", g.noise(co, 70.0, detail=5.0, distortion=1.2), 0.5))
    col = g.mixc(g.math("MULTIPLY", g.ramp(seam, 0.024, 0.0), 0.80), col, DARK)
    col = g.mixc(g.math("MULTIPLY", wear, 0.5), col, SPEC["wear_col"])
    return col, rough, 0.0, None


def fine(g, co, m, col, rough, wear):
    """The grip's and handguards' mix, with few tan flakes in it."""
    return paint(g, co, m, col, rough, wear, tan=0.15)


def height(g, co):
    flat = _flat(g, co)
    total = 0.0
    for k in (3, 5):
        on, _, grain = _flakes(g, flat, k, *LAYERS[k][:4], LAYERS[k][5])
        total = g.math("ADD", total, g.math("MULTIPLY", on, g.math("ADD", 0.015, g.math("MULTIPLY", grain, 0.045))))
    return total
