"""A cheap gun after hard use: scuffed blue on the tube, greyer on the turned parts, over plain black plastic."""
import bpy

from weapon_kit import markings as marks
from weapon_kit import shading as kit
from weapon_kit import wear
from weapon_kit.pistol.surfaces import lattice

from . import markings
from .frame import BORE_Z, PREFIX, Y, mm

BLUE = dict(kit.FINISHES["Blued"], base=(0.0392, 0.0394, 0.0396), rough=(0.34, 0.47), metal=0.38, wear_col=(0.27, 0.27, 0.272), wear_rough=0.33,
            wear=0.8, grime=0.6, peel=0.12, micro="mottle")
FINISHES = {
    "Tube": BLUE,
    "Barrel": dict(BLUE, base=(0.0370, 0.0335, 0.0300), rough=(0.36, 0.48)),
    "Bolt": dict(BLUE, base=(0.060, 0.058, 0.056), rough=(0.32, 0.44), metal=0.6),
    "Handle": dict(BLUE, base=(0.060, 0.057, 0.054), rough=(0.32, 0.44), metal=0.6, wear=0.9),
    "Controls": dict(BLUE, base=(0.044, 0.0400, 0.0365), rough=(0.40, 0.52)),
    "Pins": dict(BLUE, base=(0.070, 0.069, 0.067), rough=(0.34, 0.46), metal=0.6),
    "Polymer": dict(kit.FINISHES["Polymer"], base=(0.0138, 0.0138, 0.0139), rough=(0.50, 0.62), wear_col=(0.048, 0.048, 0.049), wear=0.5, peel=0.1, micro="fine"),
}
TUBE, BARREL, BOLT, HANDLE, CONTROLS, PINS, POLYMER = (PREFIX + "_" + n for n in FINISHES)


def _worn(reach, level):
    def extra(g, co, m, col, rough, w):
        m["rub"] = wear.edges(g, co, m, reach, level)
        return col, rough, g.math("MULTIPLY", m["rub"], 0.95), None
    return extra


def _scratches(g, co, turn, scale):
    """Short bright scratches, few and thin, lying mostly along one direction."""
    v = g.node("ShaderNodeMapping", {"Vector": co}, vector_type="TEXTURE")
    v.inputs["Rotation"].default_value = turn
    v.inputs["Scale"].default_value = (1.0, 14.0, 1.0)
    lines = g.ramp(g.noise(v.outputs[0], scale, detail=1.0, rough=0.3), 0.735, 0.765)
    return g.math("MULTIPLY", lines, g.ramp(g.noise(co, 70.0, detail=2.0), 0.50, 0.62))


def _tube(g, co, m, col, rough, w):
    m["rub"] = wear.edges(g, co, m, mm(0.55), 0.95)
    scuffs = g.math("MAXIMUM", _scratches(g, co, (0.0, 0.0, 0.35), 1500.0), _scratches(g, co, (0.5, 0.0, 1.2), 1300.0))
    worn = g.math("MAXIMUM", g.math("MULTIPLY", m["rub"], 0.95), g.math("MULTIPLY", scuffs, 0.65))
    rough = g.math("ADD", rough, g.math("MULTIPLY", g.math("SUBTRACT", g.noise(co, 45.0, detail=4.0), 0.5), 0.14), clamp=True)
    return col, rough, worn, None


def _thread(g, co):
    """Fine turned lines on the muzzle and the thread behind it."""
    y = marks.world(g, co)["Y"]
    fine = g.math("MULTIPLY", kit.band(g, y, Y(9.5), Y(28.5), mm(0.2)), g.math("SINE", g.math("MULTIPLY", y, 6.2832 / mm(0.55))))
    coarse = g.math("MULTIPLY", kit.band(g, y, Y(42.0), Y(80.0), mm(0.2)), g.math("SINE", g.math("MULTIPLY", y, 6.2832 / mm(1.4))))
    return g.math("ADD", g.math("MULTIPLY", fine, 0.10), g.math("MULTIPLY", coarse, 1.0))


def _marked(g, co):
    """The sunk fields: (panels, their letters, chequering's field, badge)."""
    p, n = marks.world(g, co), marks.normal(g)
    left, flat = g.ramp(n["X"], 0.90, 0.97), g.ramp(g.math("ABSOLUTE", n["X"]), 0.86, 0.94)
    panel, letters = (marks.project(g, markings.decal("left"), p["Y"], p["Z"], left, c) for c in ("Red", "Green"))
    field, chequer = (marks.project(g, markings.decal("grip"), p["Y"], p["Z"], flat, c) for c in ("Red", "Green"))
    points = lattice(g, p["Y"], p["Z"], (mm(2.15), -mm(0.35)), (mm(0.75), -mm(1.75)))
    return panel, letters, g.math("SUBTRACT", field, chequer, clamp=True), chequer, points


def _pebbles(g, co):
    cells = g.node("ShaderNodeTexVoronoi", {"Vector": co, "Scale": 2300.0, "Randomness": 1.0}, feature="SMOOTH_F1").outputs["Distance"]
    return g.math("SUBTRACT", 1.0, g.ramp(cells, 0.15, 0.62))


def _polymer(g, co, m, col, rough, w):
    m["rub"] = wear.edges(g, co, m, mm(0.9), 0.4)
    panel, letters, badge, chequer, points = _marked(g, co)
    grain = g.math("MULTIPLY", _pebbles(g, co), g.ramp(g.math("ABSOLUTE", marks.normal(g)["X"]), 0.80, 0.96))
    col = g.mixc(grain, col, (0.0180, 0.0180, 0.0181))
    sunk = g.math("MAXIMUM", g.math("SUBTRACT", panel, letters, clamp=True), badge)
    col = g.mixc(g.math("MULTIPLY", sunk, 0.85), col, (0.0065, 0.0065, 0.0068))
    col = g.mixc(g.math("MULTIPLY", letters, 0.85), col, (0.044, 0.044, 0.045))
    low = g.math("MULTIPLY", chequer, g.math("SUBTRACT", 1.0, points))
    col = g.mixc(g.math("MULTIPLY", low, 0.8), col, (0.0060, 0.0060, 0.0063))
    return col, g.mixf(sunk, rough, 0.46), g.math("MULTIPLY", m["rub"], 0.4), None


def _polymer_height(g, co):
    panel, letters, badge, chequer, points = _marked(g, co)
    sunk = g.math("MAXIMUM", g.math("SUBTRACT", panel, letters, clamp=True), badge)
    plain = g.math("SUBTRACT", 1.0, g.math("MAXIMUM", panel, g.math("MAXIMUM", badge, chequer)))
    grain = g.math("MULTIPLY", g.math("MULTIPLY", _pebbles(g, co), plain), 0.17)
    rows = g.math("MULTIPLY", chequer, g.math("SUBTRACT", g.math("MULTIPLY", points, 1.9), 1.0))
    return g.math("ADD", g.math("SUBTRACT", grain, g.math("MULTIPLY", sunk, 1.1)), rows)


EXTRAS = {"Tube": _tube, "Polymer": _polymer, **{n: _worn(mm(0.8), 0.85) for n in ("Barrel", "Bolt", "Handle", "Controls", "Pins")}}
HEIGHTS = {"Polymer": _polymer_height, "Barrel": _thread}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)
