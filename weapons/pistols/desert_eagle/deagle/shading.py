import math

import bpy

from weapon_kit import engraving, wear
from weapon_kit import markings as marks
from weapon_kit import shading as kit
from weapon_kit.pistol import surfaces

from . import action, markings
from .frame import PREFIX, P, Y, Z, mm

# matt black oxide, which goes a little warm where hands and holsters rub it
OXIDE = dict(kit.FINISHES["Blued"], base=(0.0440, 0.0447, 0.0478), rough=(0.44, 0.54), metal=0.35, wear_col=(0.165, 0.146, 0.122), wear_rough=0.36, wear=0.8,
             grime=0.55, peel=0.18, micro="fine")
WARM = dict(OXIDE, base=(0.0350, 0.0337, 0.0322))
FINISHES = {
    "Slide": OXIDE,
    "Frame": WARM,
    "Barrel": dict(OXIDE, base=(0.0400, 0.0395, 0.0393), rough=(0.38, 0.48), metal=0.45),
    "Controls": dict(WARM, base=(0.0530, 0.0510, 0.0470), rough=(0.38, 0.48), metal=0.45),
    "Sight": dict(OXIDE, base=(0.0330, 0.0332, 0.0350), wear=0.6),
    "Studs": dict(OXIDE, base=(0.0330, 0.0350, 0.0400), rough=(0.24, 0.34), metal=0.6, peel=0.05),
    "Bolt": dict(kit.FINISHES["Blued"], base=(0.160, 0.156, 0.150), rough=(0.30, 0.42), metal=0.85, wear_col=(0.34, 0.33, 0.32), wear_rough=0.28, wear=0.6, peel=0.1, micro="fine"),
    "GripRubber": dict(kit.FINISHES["Rubber"], base=(0.0045, 0.0045, 0.0047), rough=(0.56, 0.66), wear_col=(0.020, 0.020, 0.020), wear_rough=0.45, wear=0.4, grime=0.45, peel=0.1, micro="fine"),
    "MagSteel": dict(OXIDE, base=(0.0400, 0.0402, 0.0420), rough=(0.36, 0.46), metal=0.45),
    "Brass": dict(base=(0.60, 0.43, 0.17), rough=(0.24, 0.36), metal=1.0, wear_col=(0.70, 0.52, 0.24), wear_rough=0.2, wear=0.3, grime=0.5, peel=0.1),
    "Copper": dict(base=(0.52, 0.25, 0.13), rough=(0.26, 0.40), metal=1.0, wear_col=(0.62, 0.33, 0.19), wear_rough=0.22, wear=0.3, grime=0.5, peel=0.1),
}
SLIDE, FRAME, BARREL, STEEL, SIGHT, STUDS, BOLT, GRIP, MAGAZINE, BRASS, COPPER = (PREFIX + "_" + n for n in FINISHES)

EDGE = mm(0.6)
ENGRAVING = engraving.Engraving(markings.decal, mm(14.4), -1.0)
DOT_R, RED, WHITE = mm(0.95), (0.42, 0.012, 0.010), (0.55, 0.54, 0.50)
GRAIN = 620.0  # cells to a metre


def _even(g, co, m, col, rough, wear_, reach=EDGE, strength=0.6, zone=None):
    worn = m["rub"] = wear.edges(g, co, m, reach, zone=zone)
    return col, rough, g.math("MULTIPLY", worn, strength), None


def _small(g, co, m, col, rough, wear_):
    """The small parts' edges are rounder, so wear has to look further for them."""
    return _even(g, co, m, col, rough, wear_, 1.8 * EDGE)


def _slide_dots(g, co, at):
    """A dot on the floor of the safety's recess."""
    w, n = marks.world(g, co), marks.normal(g)
    floor = g.math("MULTIPLY", g.ramp(g.math("ABSOLUTE", n["X"]), 0.9, 0.97), kit.band(g, g.math("ABSOLUTE", w["X"]), mm(12.6), mm(13.2), mm(0.1)))
    return g.math("MULTIPLY", g.math("MULTIPLY", surfaces.disc(g, w["Y"], w["Z"], at, DOT_R, mm(0.06)), floor), g.attr("dots"))


def _slide(g, co, m, col, rough, wear_):
    w = marks.world(g, co)
    muzzle = g.math("SUBTRACT", 1.0, g.ramp(w["Y"], Y(90), Y(200)))
    col, rough, wear_, engrave = ENGRAVING.paint(g, co, m, *_even(g, co, m, col, rough, wear_, zone=muzzle)[:3])
    red, white = (_slide_dots(g, co, at) for at in action.DOTS)

    def paint(col, rough, metal):
        col, rough, metal = engrave(col, rough, metal)
        both = g.math("MAXIMUM", red, white)
        return g.mixc(white, g.mixc(red, col, RED), WHITE), g.mixf(both, rough, 0.45), g.mixf(both, metal, 0.0)
    return col, rough, wear_, paint


def _frame(g, co, m, col, rough, wear_):
    """Hands wear the foot of the handle and the trigger guard."""
    w = marks.world(g, co)
    foot = g.math("SUBTRACT", 1.0, g.ramp(w["Z"], Z(412), Z(396)))
    guard = g.math("MULTIPLY", kit.band(g, w["Y"], Y(352), Y(452), mm(3)), kit.band(g, w["Z"], Z(252), Z(228), mm(2)))
    return ENGRAVING.paint(g, co, m, *_even(g, co, m, col, rough, wear_, zone=g.math("MAXIMUM", foot, guard))[:3])


def _panel(g, co, channel):
    w, n = marks.world(g, co), marks.normal(g)
    total = 0.0
    for side, s in engraving.SIGN.items():
        u = w["Y"] if s > 0 else g.math("MULTIPLY", w["Y"], -1.0)
        gate = g.math("MULTIPLY", g.ramp(g.math("MULTIPLY", w["X"], float(s)), mm(14.6), mm(14.8)), g.ramp(g.math("MULTIPLY", n["X"], float(s)), 0.7, 0.9))
        total = g.math("ADD", marks.project(g, markings.panel(side), u, w["Z"], gate, channel), total)
    return total


def _badge(g, co):
    w = marks.world(g, co)
    return surfaces.disc(g, w["Y"], w["Z"], P(*markings.BADGE), mm(markings.BADGE_R), mm(0.08))


def _leather(g, co):
    """Rounded lumps with creases between them, 1 at the top of each lump."""
    bent = g.node("ShaderNodeVectorMath", operation="ADD")
    shift = g.node("ShaderNodeTexNoise", {"Vector": co, "Scale": 900.0, "Detail": 3.0}).outputs["Color"]
    small = g.node("ShaderNodeVectorMath", operation="SCALE")
    g.put(small.inputs[0], shift)
    small.inputs["Scale"].default_value = mm(1.25)
    g.put(bent.inputs[0], co)
    g.put(bent.inputs[1], small.outputs[0])
    edge = g.node("ShaderNodeTexVoronoi", {"Vector": bent.outputs[0], "Scale": GRAIN, "Randomness": 1.0}, feature="DISTANCE_TO_EDGE").outputs["Distance"]
    return g.ramp(edge, 0.0, 0.30)


def _grained(g, co):
    return g.math("MULTIPLY", _panel(g, co, "Green"), g.math("SUBTRACT", 1.0, _badge(g, co)), clamp=True)


def _grip(g, co, m, col, rough, wear_):
    field, lump = _grained(g, co), _leather(g, co)
    crease = g.math("MULTIPLY", field, g.math("SUBTRACT", 1.0, lump))
    sunk = g.math("MAXIMUM", g.math("MULTIPLY", crease, 0.8), g.math("MULTIPLY", g.math("MAXIMUM", _panel(g, co, "Red"), _panel(g, co, "Blue")), 0.7))
    col, rough, wear_, _ = _even(g, co, m, col, rough, wear_, strength=0.3)
    col = g.mixc(g.math("MULTIPLY", g.math("MULTIPLY", field, g.ramp(lump, 0.7, 1.0)), 0.6), col, (0.0110, 0.0110, 0.0113))
    rough = g.mixf(g.math("MULTIPLY", field, lump), rough, 0.42)
    return g.mixc(sunk, col, (0.003, 0.003, 0.003)), g.mixf(sunk, rough, 0.8), wear_, None


def _grip_height(g, co):
    grain = g.math("MULTIPLY", _grained(g, co), g.math("SUBTRACT", g.math("MULTIPLY", _leather(g, co), 0.75), 0.45))
    return g.math("SUBTRACT", grain, g.math("ADD", g.math("MULTIPLY", _panel(g, co, "Red"), 0.8), g.math("MULTIPLY", _panel(g, co, "Blue"), 1.3)))


def _ridges(g, x, pitch):
    return g.ramp(g.math("COSINE", g.math("MULTIPLY", x, 2 * math.pi / pitch)), -0.5, 0.7)


def _controls_height(g, co):
    """Ribs across the safety's thumb pieces, and over the top of the hammer's spur."""
    w, n = marks.world(g, co), marks.normal(g)
    tab = g.math("MULTIPLY", g.ramp(g.math("ABSOLUTE", w["X"]), mm(17.6), mm(18.0)), kit.band(g, w["Z"], Z(85), Z(50), mm(0.4)))
    tab = g.math("MULTIPLY", g.math("MULTIPLY", tab, _ridges(g, w["Z"], mm(1.15))), g.attr("safety_ribs"))
    spur = g.math("MULTIPLY", g.ramp(n["Z"], 0.5, 0.7), kit.band(g, w["Y"], Y(662), Y(692), mm(0.3)))
    spur = g.math("MULTIPLY", g.math("MULTIPLY", spur, _ridges(g, w["Y"], mm(1.2))), g.attr("spur_ribs"))
    return g.math("MULTIPLY", g.math("ADD", tab, spur), 0.8)


EXTRAS = {"Slide": _slide, "Frame": _frame, "GripRubber": _grip, **{n: _small for n in ("Barrel", "Controls", "Sight", "Studs", "Bolt", "MagSteel")}}
HEIGHTS = {"Slide": ENGRAVING.height, "Frame": ENGRAVING.height, "GripRubber": _grip_height, "Controls": _controls_height}
PROPERTIES = (("Slide", "markings"), ("Slide", "dots"), ("Frame", "markings"), ("Safety", "safety_ribs"), ("Hammer", "spur_ribs"))


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, prop in PROPERTIES:
        bpy.data.objects[PREFIX + "_" + name][prop] = 1.0
