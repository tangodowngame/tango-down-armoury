"""Black plastic with a fine grain, a little brown in the light, over darker steel. The bare strip along each side
is dark polished steel."""
import bpy
from weapon_kit import markings as marks
from weapon_kit import shading as kit
from weapon_kit import wear
from weapon_kit.ak.black_grip import within
from weapon_kit.engraving import Engraving
from weapon_kit.pistol.surfaces import disc

from . import markings
from .frame import PREFIX, P, Y, Z, mm, px

_PLASTIC = dict(kit.FINISHES["Polymer"], base=(0.0300, 0.0290, 0.0275), rough=(0.50, 0.62), wear_col=(0.070, 0.068, 0.065), wear=0.5, peel=0.15, micro="fine")
_STEEL = dict(kit.FINISHES["Blued"], base=(0.030, 0.030, 0.031), rough=(0.42, 0.54), metal=0.3, wear=0.5, peel=0.1, micro="fine")
FINISHES = {
    "Polymer": _PLASTIC,
    "Butt": dict(_PLASTIC, base=(0.0370, 0.0365, 0.0345), rough=(0.46, 0.58)),
    "Strip": dict(_STEEL, base=(0.125, 0.122, 0.116), rough=(0.26, 0.36), metal=0.9, wear_col=(0.26, 0.25, 0.235), wear=0.4, peel=0.0),
    "Hider": dict(_STEEL, base=(0.075, 0.075, 0.076), rough=(0.40, 0.52), metal=0.5),
    "Steel": _STEEL,
    "Sight": dict(_STEEL, base=(0.0105, 0.0105, 0.0110), rough=(0.38, 0.50), metal=0.2, wear_col=(0.14, 0.14, 0.142)),
    "Rail": dict(kit.FINISHES["Anodised"], base=(0.0200, 0.0200, 0.0205), rough=(0.44, 0.56), wear_col=(0.16, 0.16, 0.165), wear=0.45, peel=0.1),
    "Bolt": dict(_STEEL, base=(0.115, 0.100, 0.076), rough=(0.38, 0.50), metal=0.6),
    "Bar": dict(_STEEL, base=(0.0230, 0.0230, 0.0235), rough=(0.38, 0.50), metal=0.2, wear_col=(0.12, 0.12, 0.122)),
    "Control": dict(_STEEL, base=(0.0230, 0.0230, 0.0235), rough=(0.40, 0.52), metal=0.2),
    "Pin": dict(_STEEL, base=(0.150, 0.148, 0.143), rough=(0.32, 0.44), metal=0.8, wear_col=(0.34, 0.335, 0.32)),
    "PinBlack": dict(_STEEL, base=(0.040, 0.040, 0.041), rough=(0.36, 0.48), metal=0.4),
}
POLYMER, BUTT, STRIP, HIDER, STEEL, SIGHT, RAIL, BOLT, BAR, CONTROL, PIN, PIN_BLACK = (PREFIX + "_" + n for n in FINISHES)

USUAL_RUB = 0.65
RUB = {"SelectorLeft": 1.0, "SelectorRight": 1.0, "BoltCatch": 1.0, "Trigger": 0.8, "CockingHandle": 0.8, "Stock": 0.7, "StockRelease": 0.9, "Receiver": 0.6}
WHITE, RED = (0.58, 0.57, 0.54), (0.46, 0.030, 0.030)
MARKS = Engraving(markings.decal, mm(18.0), 0.0, white=WHITE, red=RED)
LINES = Engraving(markings.grip_lines, mm(13.0), Z(700))

# the leather-like panel on the grip's sides, and the smooth thumb rest cut out of its foot
PANEL = [P(c, r) for c, r in ((803, 354), (803, 580), (809, 587), (917, 587), (923.6, 580), (925.4, 520), (924, 480), (920.4, 445), (915, 419), (908.6, 400),
                              (899, 383.4), (886, 368.4), (870, 356.6), (850, 350.2), (830, 348.4), (808, 348.4))]
THUMB, THUMB_R = P(854, 604), px(37.0)


def _leather(g, co):
    """(inside the panel, how high the point stands in its grain)."""
    p = marks.xyz(g, co)
    inside = within(g, co, PANEL, mm(0.35))
    inside = g.math("MULTIPLY", inside, g.math("SUBTRACT", 1.0, disc(g, p["Y"], p["Z"], THUMB, THUMB_R, mm(0.4))))
    inside = g.math("MULTIPLY", inside, g.ramp(g.attr("markings"), 0.4, 0.6))
    bend = g.node("ShaderNodeVectorMath", operation="ADD")
    wobble = g.node("ShaderNodeVectorMath", operation="SCALE")
    g.put(wobble.inputs[0], g.node("ShaderNodeTexNoise", {"Vector": co, "Scale": 420.0, "Detail": 2.0}).outputs["Color"])
    wobble.inputs["Scale"].default_value = mm(2.2)
    g.put(bend.inputs[0], co)
    g.put(bend.inputs[1], wobble.outputs[0])
    cells = g.node("ShaderNodeTexVoronoi", {"Vector": bend.outputs[0], "Scale": 780.0, "Randomness": 1.0}, feature="DISTANCE_TO_EDGE").outputs["Distance"]
    fine = g.noise(co, 2600.0, detail=2.0)
    return inside, g.math("ADD", g.math("MULTIPLY", g.ramp(cells, 0.02, 0.30), 0.75), g.math("MULTIPLY", fine, 0.25))


def _teeth(g, co):
    """The fine teeth across the butt's rear face."""
    p, n = marks.world(g, co), marks.normal(g)
    wave = g.math("ADD", 0.5, g.math("MULTIPLY", g.math("COSINE", g.math("MULTIPLY", p["Z"], 2 * 3.14159265 / px(7.7))), 0.5))
    where = g.math("MULTIPLY", g.ramp(n["Y"], 0.35, 0.6), kit.band(g, p["Z"], Z(497), Z(160), mm(0.6)))
    return g.math("MULTIPLY", where, g.attr("teeth")), wave


def _edged(reach, level, bare=0.85):
    def extra(g, co, m, col, rough, w):
        m["rub"] = g.math("MULTIPLY", wear.edges(g, co, m, reach, level), g.attr("rub"))
        return col, rough, g.math("MULTIPLY", m["rub"], bare), None
    return extra


_plastic = _edged(mm(0.6), 0.55, 0.6)
_metal = _edged(mm(0.45), 0.75)


def _signs(g, co):
    """The engraving, its red starting at each side's own height."""
    left = g.ramp(marks.world(g, co)["X"], -mm(1), mm(1))
    MARKS.red_below = g.mixf(left, markings.RED_FROM["right"], markings.RED_FROM["left"])
    return MARKS


def _polymer(g, co, m, col, rough, w):
    col, rough, w, _ = _plastic(g, co, m, col, rough, w)
    inside, high = _leather(g, co)
    low = g.math("MULTIPLY", inside, g.math("SUBTRACT", 1.0, high))
    col = g.mixc(g.math("MULTIPLY", inside, 0.75), col, (0.0135, 0.0131, 0.0125))
    col = g.mixc(g.math("MULTIPLY", low, 0.6), col, (0.0070, 0.0068, 0.0065))
    rough = g.mixf(inside, rough, 0.56)
    line = _lines(g, co)
    col = g.mixc(g.math("MULTIPLY", line, 0.6), col, (0.010, 0.0098, 0.0094))
    return _signs(g, co).paint(g, co, m, col, rough, w)


def _lines(g, co):
    """The front grip's lines, on the object that has the property."""
    real = g.attr
    g.attr = lambda name: real("lines" if name == "markings" else name)
    try:
        return LINES._marks(g, co)
    finally:
        del g.attr


def _polymer_height(g, co):
    inside, high = _leather(g, co)
    sunk = g.math("MULTIPLY", inside, g.math("SUBTRACT", g.math("MULTIPLY", high, 0.9), 0.75))
    cut = g.math("ADD", g.math("MULTIPLY", MARKS._marks(g, co), -0.8), g.math("MULTIPLY", _lines(g, co), -0.8))
    return g.math("ADD", sunk, cut)


def _butt(g, co, m, col, rough, w):
    col, rough, w, _ = _plastic(g, co, m, col, rough, w)
    on, wave = _teeth(g, co)
    low = g.math("MULTIPLY", on, g.math("SUBTRACT", 1.0, wave))
    return g.mixc(g.math("MULTIPLY", low, 0.7), col, (0.008, 0.008, 0.0078)), g.mixf(on, rough, 0.66), w, None


def _butt_height(g, co):
    on, wave = _teeth(g, co)
    return g.math("MULTIPLY", on, g.math("MULTIPLY", g.math("SUBTRACT", wave, 1.0), 1.1))


def _strip(g, co, m, col, rough, w):
    """Drawn steel: faint streaks along the gun, and darker along the middle of the strip."""
    middle = kit.band(g, marks.world(g, co)["Z"], Z(199), Z(190), px(9))
    col = g.mixc(g.math("MULTIPLY", middle, 0.85), col, (0.036, 0.035, 0.032))
    streaks = g.noise(kit._stretched(g, co, (1.0, 0.03, 1.0)), 1300.0, detail=3.0)
    col = g.mixc(g.math("MULTIPLY", g.ramp(streaks, 0.30, 0.70), 0.30), col, (0.042, 0.041, 0.038))
    rough = g.math("ADD", rough, g.math("MULTIPLY", g.math("SUBTRACT", streaks, 0.5), 0.08))
    m["rub"] = g.math("MULTIPLY", wear.edges(g, co, m, mm(0.35), 0.5), g.attr("rub"))
    return col, rough, g.math("MULTIPLY", m["rub"], 0.6), None


EXTRAS = {n: _metal for n in FINISHES}
EXTRAS.update({"Polymer": _polymer, "Butt": _butt, "Strip": _strip})
HEIGHTS = {"Polymer": _polymer_height, "Butt": _butt_height}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.name.startswith(PREFIX + "_"):
            ob["rub"] = RUB.get(ob.name[len(PREFIX) + 1:], USUAL_RUB)
    for name, prop in (("Receiver", "markings"), ("FrontGrip", "lines"), ("Stock", "teeth")):
        bpy.data.objects[PREFIX + "_" + name][prop] = 1.0
