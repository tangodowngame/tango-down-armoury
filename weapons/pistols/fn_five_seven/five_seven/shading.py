import bpy

from weapon_kit import engraving
from weapon_kit import markings as marks
from weapon_kit import shading as kit

from . import markings
from .frame import PREFIX, P, mm, px

# matt black polymer on slide and frame alike, which hardly shows wear
BLACK = dict(kit.FINISHES["Polymer"], base=(0.0165, 0.0165, 0.0168), rough=(0.50, 0.60), wear_col=(0.040, 0.040, 0.041), wear_rough=0.44, wear=0.5, grime=0.5,
             peel=0.15, micro="fine")
STEEL_BLACK = dict(kit.FINISHES["Steel"], base=(0.020, 0.0203, 0.021), rough=(0.38, 0.48), wear_col=(0.11, 0.11, 0.112), wear_rough=0.34, wear=0.6, grime=0.5,
                   peel=0.12, micro="fine")
FINISHES = {
    "Slide": BLACK,
    "PadPolymer": dict(BLACK, base=(0.0150, 0.0150, 0.0152), rough=(0.56, 0.66)),
    "Sight": dict(STEEL_BLACK, base=(0.0130, 0.0130, 0.0135)),
    "Barrel": dict(STEEL_BLACK, base=(0.150, 0.149, 0.146), rough=(0.28, 0.40), metal=0.9, wear_col=(0.26, 0.26, 0.255), wear=0.4),
    "Controls": STEEL_BLACK,
    "Frame": BLACK,
    "MagPolymer": dict(BLACK, base=(0.0175, 0.0175, 0.0178), rough=(0.46, 0.58)),
    "Brass": dict(base=(0.55, 0.38, 0.12), rough=(0.26, 0.40), metal=1.0, wear_col=(0.66, 0.48, 0.20), wear_rough=0.2, wear=0.3, grime=0.5, peel=0.1),
    "Copper": dict(base=(0.50, 0.24, 0.12), rough=(0.28, 0.42), metal=1.0, wear_col=(0.60, 0.32, 0.18), wear_rough=0.22, wear=0.3, grime=0.5, peel=0.1),
}
SLIDE, PAD, SIGHT, BARREL, STEEL, FRAME, MAGAZINE, BRASS, COPPER = (PREFIX + "_" + n for n in FINISHES)

STUD_TOP = (0.060, 0.060, 0.059)
EDGE = mm(0.5)  # how far the polish reaches in from an edge
ENGRAVING = engraving.Engraving(markings.decal, mm(12.0), -1.0)


def _worn(g, co, m, reach):
    """A faint, even polish along the edges."""
    geo = g.node("ShaderNodeNewGeometry")
    bevel = g.node("ShaderNodeBevel", {"Radius": reach}, samples=16).outputs["Normal"]
    dot = g.node("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    g.put(dot.inputs[0], bevel)
    g.put(dot.inputs[1], geo.outputs["Normal"])
    edge = g.math("MULTIPLY", g.ramp(g.math("SUBTRACT", 1.0, dot.outputs["Value"]), 0.004, 0.10), g.ramp(m["ao"], 0.86, 0.98))
    return g.math("MULTIPLY", edge, g.math("ADD", 0.55, g.math("MULTIPLY", g.noise(co, 60.0, detail=2.0), 0.7)), clamp=True)


def _even(g, co, m, col, rough, wear, strength=0.3, reach=EDGE):
    worn = m["rub"] = _worn(g, co, m, reach)
    return col, rough, g.math("MULTIPLY", worn, strength), None


def _steel(g, co, m, col, rough, wear):
    return _even(g, co, m, col, rough, wear, 0.5, 2 * EDGE)


def _slide(g, co, m, col, rough, wear):
    return ENGRAVING.paint(g, co, m, *_even(g, co, m, col, rough, wear)[:3])


def _panel(g, co, channel, least=None, decal=markings.panel):
    """A channel of a pair of decals, on faces turned out to the side by at least `least`."""
    w, n = marks.world(g, co), marks.normal(g)
    total = 0.0
    for side, s in engraving.SIGN.items():
        u = w["Y"] if s > 0 else g.math("MULTIPLY", w["Y"], -1.0)
        gate = g.ramp(g.math("MULTIPLY", w["X"], float(s)), 0.0, mm(0.01))
        if least is not None:
            gate = g.math("MULTIPLY", gate, g.ramp(g.math("MULTIPLY", n["X"], float(s)), least, least + 0.15))
        total = g.math("ADD", marks.project(g, decal(side), u, w["Z"], gate, channel), total)
    return total


def _grain(g, co):
    """The moulded grain, coarse enough to see at arm's length."""
    cells = g.node("ShaderNodeTexVoronoi", {"Vector": co, "Scale": 2300.0, "Randomness": 0.9}, feature="SMOOTH_F1").outputs["Distance"]
    return g.math("SUBTRACT", 0.35, cells)


def _studs(g, co, first, step):
    """Small round domes in slanting rows, 1 at each one's top, kept to the places the decal gives them."""
    w = marks.world(g, co)
    row = g.math("DIVIDE", g.math("SUBTRACT", first[1], w["Z"]), px(step[1]))
    col = g.math("DIVIDE", g.math("SUBTRACT", g.math("SUBTRACT", first[0], w["Y"]), g.math("MULTIPLY", row, px(step[0]))), px(markings.STUD_PITCH))

    def off(v):
        return g.math("SUBTRACT", g.math("FRACT", g.math("ADD", v, 500.5)), 0.5)
    down = g.math("MULTIPLY", off(row), px(step[1]))
    along = g.math("ADD", g.math("MULTIPLY", off(col), px(markings.STUD_PITCH)), g.math("MULTIPLY", off(row), px(step[0])))
    far = g.math("DIVIDE", g.math("ADD", g.math("MULTIPLY", along, along), g.math("MULTIPLY", down, down)), markings.STUD_R ** 2)
    dome = g.math("SQRT", g.math("MAXIMUM", g.math("SUBTRACT", 1.0, far), 0.0))
    return g.math("MULTIPLY", dome, _panel(g, co, "Red", 0.4))


def _grip_studs(g, co):
    return g.math("MULTIPLY", _studs(g, co, P(markings.STUDS[0], markings.STUD_ROW), markings.STUD_STEP), g.attr("grip"))


def _pad_studs(g, co):
    return _studs(g, co, P(*markings.PAD_STUDS[0]), markings.PAD_STUD_STEP)


def _tops(g, col, studs):
    return g.mixc(g.math("MULTIPLY", g.ramp(studs, 0.35, 0.95), 0.8), col, STUD_TOP)


def _pad(g, co, m, col, rough, wear):
    col, rough, wear, _ = _even(g, co, m, col, rough, wear)
    return _tops(g, col, _pad_studs(g, co)), rough, wear, None


def _magazine(g, co, m, col, rough, wear):
    col, rough, wear, _ = _even(g, co, m, col, rough, wear)
    mark = g.math("MAXIMUM", _panel(g, co, "Blue", 0.7, markings.magazine), _panel(g, co, "Red", 0.7, markings.magazine))
    return g.mixc(g.math("MULTIPLY", mark, 0.6), col, (0.006, 0.006, 0.006)), rough, wear, None


def _magazine_height(g, co):
    return g.math("MULTIPLY", g.math("ADD", _panel(g, co, "Blue", 0.7, markings.magazine), _panel(g, co, "Red", 0.7, markings.magazine)), -0.8)


def _frame(g, co, m, col, rough, wear):
    seam = g.math("MULTIPLY", _panel(g, co, "Blue"), g.attr("grip"))
    field = g.math("MULTIPLY", _panel(g, co, "Green"), g.attr("grip"))
    col, rough, wear, _ = _even(g, co, m, col, rough, wear)
    rough = g.math("ADD", rough, g.math("MULTIPLY", field, 0.06), clamp=True)
    col = _tops(g, col, _grip_studs(g, co))

    def paint(col, rough, metal):
        return g.mixc(g.math("MULTIPLY", seam, 0.85), col, (0.0035, 0.0035, 0.0035)), g.mixf(seam, rough, 0.75), metal
    return col, rough, g.math("MULTIPLY", wear, g.math("SUBTRACT", 1.0, seam)), paint


def _frame_height(g, co):
    plain = g.math("SUBTRACT", 1.0, _panel(g, co, "Red", 0.4))
    grain = g.math("MULTIPLY", g.math("MULTIPLY", _grain(g, co), plain), g.math("MULTIPLY", _panel(g, co, "Green"), 0.85))
    studs = g.math("MULTIPLY", _grip_studs(g, co), 2.0)
    seams = g.math("MULTIPLY", _panel(g, co, "Blue"), 1.1)
    return g.math("MULTIPLY", g.math("SUBTRACT", g.math("ADD", grain, studs), seams), g.attr("grip"))


def _pad_height(g, co):
    plain = g.math("SUBTRACT", 1.0, _panel(g, co, "Red", 0.4))
    return g.math("ADD", g.math("MULTIPLY", g.math("MULTIPLY", _grain(g, co), plain), 0.95), g.math("MULTIPLY", _pad_studs(g, co), 1.9))


EXTRAS = {"Slide": _slide, "PadPolymer": _pad, "MagPolymer": _magazine, "Sight": _steel, "Frame": _frame, "Barrel": _steel, "Controls": _steel}
HEIGHTS = {"Slide": ENGRAVING.height, "Frame": _frame_height, "PadPolymer": _pad_height, "MagPolymer": _magazine_height}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, prop in (("Slide", "markings"), ("Frame", "grip")):
        bpy.data.objects[PREFIX + "_" + name][prop] = 1.0
