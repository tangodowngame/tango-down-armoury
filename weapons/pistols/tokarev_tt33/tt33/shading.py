import bpy

from weapon_kit import engraving
from weapon_kit import markings as marks
from weapon_kit import shading as kit

from . import markings
from .frame import PREFIX, Y, Z, mm

# dark blue-black steel with a soft shine, rubbed to grey along the edges
BLUE = dict(kit.FINISHES["Blued"], base=(0.030, 0.0305, 0.033), rough=(0.33, 0.43), metal=0.55, wear_col=(0.26, 0.26, 0.265), wear_rough=0.30, wear=0.75,
            grime=0.6, peel=0.08, micro="fine")
FINISHES = {
    "Slide": BLUE,
    "Frame": dict(BLUE, base=(0.029, 0.029, 0.031), rough=(0.34, 0.45)),
    "Barrel": dict(BLUE, base=(0.062, 0.062, 0.063), rough=(0.29, 0.40), metal=0.7, wear_col=(0.42, 0.42, 0.42), wear=0.6),
    "Controls": dict(BLUE, base=(0.031, 0.031, 0.034), rough=(0.30, 0.40), wear=0.95),
    # the hammer and trigger are a barer grey
    "Action": dict(BLUE, base=(0.050, 0.051, 0.054), rough=(0.32, 0.43), metal=0.6, wear=0.9),
    "Pins": dict(BLUE, base=(0.085, 0.085, 0.087), rough=(0.27, 0.38), metal=0.75, wear_col=(0.38, 0.38, 0.38), wear=0.95),
    "Studs": dict(BLUE, base=(0.23, 0.225, 0.215), rough=(0.22, 0.34), metal=0.9, wear_col=(0.46, 0.46, 0.45), wear=0.9),
    "GripPlastic": dict(kit.FINISHES["Polymer"], base=(0.0078, 0.0078, 0.0080), rough=(0.15, 0.24), wear_col=(0.028, 0.028, 0.028), wear_rough=0.32, wear=0.5,
                        peel=0.03, grime=0.45, micro="fine"),
    "MagSteel": dict(BLUE, base=(0.034, 0.0345, 0.037), rough=(0.32, 0.44), wear=0.85),
    "Brass": dict(base=(0.55, 0.38, 0.12), rough=(0.26, 0.40), metal=1.0, wear_col=(0.66, 0.48, 0.20), wear_rough=0.2, wear=0.3, grime=0.5, peel=0.1),
    "Copper": dict(base=(0.50, 0.24, 0.12), rough=(0.28, 0.42), metal=1.0, wear_col=(0.60, 0.32, 0.18), wear_rough=0.22, wear=0.3, grime=0.5, peel=0.1),
}
SLIDE, FRAME, BARREL, STEEL, HAMMER, PINS, STUDS, GRIP, MAGAZINE, BRASS, COPPER = (PREFIX + "_" + n for n in FINISHES)

EDGE, WEAR = mm(0.55), 0.7  # how far wear reaches in from an edge, and how strong it is
ENGRAVING = engraving.Engraving(markings.decal, mm(10.6), -1.0)


def _worn(g, co, m, reach=EDGE):
    """Thin, even wear along the edges, a little heavier at the muzzle end, where a holster rubs, and
    round the trigger guard. The kit's own mask is four times as wide and comes and goes in stretches
    of 20 to 30 mm, which left pale smudges on sides as flat and close to one another as these."""
    w = marks.world(g, co)
    geo = g.node("ShaderNodeNewGeometry")
    bevel = g.node("ShaderNodeBevel", {"Radius": reach}, samples=16).outputs["Normal"]
    dot = g.node("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    g.put(dot.inputs[0], bevel)
    g.put(dot.inputs[1], geo.outputs["Normal"])
    edge = g.math("MULTIPLY", g.ramp(g.math("SUBTRACT", 1.0, dot.outputs["Value"]), 0.004, 0.09), g.ramp(m["ao"], 0.86, 0.98))
    nose = g.math("SUBTRACT", 1.0, g.ramp(w["Y"], Y(40), Y(900)))
    guard = g.math("MULTIPLY", kit.band(g, w["Y"], Y(900), Y(1240), mm(12)), kit.band(g, w["Z"], Z(720), Z(640), mm(8)))
    most = g.math("ADD", 0.62, g.math("MULTIPLY", g.math("MAXIMUM", nose, guard), 0.3))
    chips = g.math("MULTIPLY", g.noise(co, 900.0, detail=4.0, rough=0.6), 0.5)
    most = g.math("MULTIPLY", most, g.math("ADD", 0.65, g.math("MULTIPLY", g.noise(co, 60.0, detail=2.0), 0.7)))
    return g.math("MULTIPLY", g.math("MULTIPLY", edge, most), g.math("SUBTRACT", 1.1, chips), clamp=True)


def _even(g, co, m, col, rough, wear, reach=EDGE):
    worn = m["rub"] = _worn(g, co, m, reach)
    return col, rough, g.math("MULTIPLY", worn, WEAR), None


def _small(g, co, m, col, rough, wear):
    """The small parts' edges are rounder, so wear has to look further for them."""
    return _even(g, co, m, col, rough, wear, 2 * EDGE)


def _steel(g, co, m, col, rough, wear):
    return ENGRAVING.paint(g, co, m, *_even(g, co, m, col, rough, wear)[:3])


def _panel(g, co, channel):
    w, n = marks.world(g, co), marks.normal(g)
    total = 0.0
    for side, s in engraving.SIGN.items():
        u = w["Y"] if s > 0 else g.math("MULTIPLY", w["Y"], -1.0)
        gate = g.ramp(g.math("MULTIPLY", n["X"], float(s)), 0.7, 0.9)
        total = g.math("ADD", marks.project(g, markings.panel(side), u, w["Z"], gate, channel), total)
    return total


def _grain(g, co):
    return g.ramp(g.noise(co, 2600.0, detail=2.0), 0.38, 0.62)


def _grip(g, co, m, col, rough, wear):
    field, letter = _panel(g, co, "Green"), _panel(g, co, "Red")
    col = g.mixc(field, col, g.mixc(_grain(g, co), (0.012, 0.012, 0.012), (0.034, 0.033, 0.032)))
    return g.mixc(letter, col, (0.004, 0.004, 0.004)), g.mixf(field, rough, 0.5), wear, None


def _grip_height(g, co):
    grain = g.math("MULTIPLY", g.math("MULTIPLY", _panel(g, co, "Green"), _grain(g, co)), 0.35)
    return g.math("SUBTRACT", grain, g.math("MULTIPLY", _panel(g, co, "Red"), 1.4))


EXTRAS = {"Slide": _steel, "Frame": _steel, "GripPlastic": _grip, **{n: _small for n in ("Barrel", "Controls", "Action", "Pins", "MagSteel")}}
HEIGHTS = {"Slide": ENGRAVING.height, "Frame": ENGRAVING.height, "GripPlastic": _grip_height}
RUB = {"GripLeft": 0.4, "GripRight": 0.4, "GripStuds": 0.8}  # the steel has its own wear


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    bpy.data.objects[PREFIX + "_Frame"]["markings"] = 1.0
