import bpy

from weapon_kit import engraving
from weapon_kit import markings as marks
from weapon_kit import shading as kit
from weapon_kit.pistol import surfaces

from . import frame, markings, receiver
from .frame import PREFIX, P, Y, Z, mm, px

# the slide's hard black coat: satin, blue-grey where it catches the light, worn at the edges
COAT = dict(kit.FINISHES["Steel"], base=(0.0125, 0.0130, 0.0142), rough=(0.33, 0.43), wear_col=(0.15, 0.15, 0.155), wear_rough=0.33, wear=0.6,
            grime=0.6, peel=0.12, micro="fine")
FINISHES = {
    "Slide": COAT,
    "Barrel": dict(COAT, base=(0.0145, 0.0148, 0.0156), rough=(0.30, 0.42), wear=0.7),
    "Controls": dict(COAT, base=(0.0140, 0.0144, 0.0152), rough=(0.36, 0.46), wear=0.75),
    "PinSteel": dict(kit.FINISHES["Steel"], base=(0.34, 0.335, 0.325), rough=(0.32, 0.44), wear_col=(0.45, 0.44, 0.43), wear=0.4),
    "Frame": dict(kit.FINISHES["Polymer"], base=(0.0135, 0.0135, 0.0138), rough=(0.50, 0.62), wear_col=(0.035, 0.035, 0.036), wear=0.4, micro="stipple"),
    "MagSteel": dict(kit.FINISHES["MagSteel"], base=(0.020, 0.0205, 0.022), rough=(0.34, 0.46), wear=0.8, peel=0.1),
    "PlatePolymer": dict(kit.FINISHES["Polymer"], base=(0.0125, 0.0125, 0.0128), rough=(0.46, 0.58), wear_col=(0.035, 0.035, 0.036), wear=0.5),
    "Rubber": kit.FINISHES["Rubber"],
    "Brass": dict(base=(0.55, 0.38, 0.12), rough=(0.26, 0.40), metal=1.0, wear_col=(0.66, 0.48, 0.20), wear_rough=0.2, wear=0.3, grime=0.5,
                  peel=0.1),
    "Copper": dict(base=(0.50, 0.24, 0.12), rough=(0.28, 0.42), metal=1.0, wear_col=(0.60, 0.32, 0.18), wear_rough=0.22, wear=0.3, grime=0.5,
                   peel=0.1),
}
SLIDE, BARREL, STEEL, PIN, FRAME, MAGAZINE, PLATE, RUBBER, BRASS, COPPER = (PREFIX + "_" + n for n in FINISHES)

WHITE, RED = (0.70, 0.70, 0.66), (0.60, 0.030, 0.012)
DOT_R = mm(1.2)
FRONT_DOT, REAR_DOTS = ((0.0, Z(17.2)),), ((mm(4.2), Z(17.2)), (-mm(4.2), Z(17.2)))
RED_DOT, RED_DOT_R = P(618, 120.4), mm(1.75)

ENGRAVING = engraving.Engraving(markings.decal, mm(11.6), -1.0)


def _coat(g, co, m, wear):
    """The coat goes first at the muzzle end, where a holster rubs."""
    w = marks.world(g, co)
    nose = g.math("SUBTRACT", 1.0, g.ramp(w["Y"], Y(50), Y(190)))
    return kit.zone_wear(g, co, m, wear, g.math("ADD", 0.25, g.math("MULTIPLY", nose, 0.6)), 0.6)


def _slide(g, co, m, col, rough, wear):
    dots = g.math("MAXIMUM", surfaces.sight_dots(g, co, FRONT_DOT, DOT_R, prop="front_dot"),
                  surfaces.sight_dots(g, co, REAR_DOTS, DOT_R, prop="rear_dots"))
    col, rough, wear, engrave = ENGRAVING.paint(g, co, m, col, rough, _coat(g, co, m, wear))

    def paint(col, rough, metal):
        col, rough, metal = engrave(col, rough, metal)
        return g.mixc(dots, col, WHITE), g.mixf(dots, rough, 0.42), g.mixf(dots, metal, 0.0)
    return col, rough, wear, paint


def _panel(g, co, channel, least):
    """A channel of the grip's decals on faces turned out to the side by at least `least`."""
    w, n = marks.world(g, co), marks.normal(g)
    total = 0.0
    for side, s in engraving.SIGN.items():
        u = w["Y"] if s > 0 else g.math("MULTIPLY", w["Y"], -1.0)
        facing = g.math("MULTIPLY", n["X"], float(s))
        gate = g.ramp(facing, least, least + 0.15) if least is not None else g.ramp(g.math("MULTIPLY", w["X"], float(s)), 0.0, mm(0.01))
        total = g.math("ADD", marks.project(g, markings.panel(side), u, w["Z"], gate, channel), total)
    return g.math("MULTIPLY", total, g.attr("grip"))


def _wave(g, u, pitch):
    """1 on the ridges and 0 in the grooves, which lie at whole numbers of pitches."""
    off = g.math("ABSOLUTE", g.math("SUBTRACT", g.math("FRACT", g.math("ADD", g.math("DIVIDE", u, pitch), 500.5)), 0.5))
    return g.ramp(off, 0.08, 0.34)


def _ribs(g, co):
    """Level ribs down both straps; the front ones are cut across as well, into rows of points."""
    w, n = marks.world(g, co), marks.normal(g)
    fronts, backs = receiver.FRONT_TEETH, receiver.BACK_TEETH
    back = _wave(g, g.math("SUBTRACT", w["Z"], Z(backs[0])), px(backs[1] - backs[0]))
    front = _wave(g, g.math("SUBTRACT", w["Z"], Z(fronts[0])), px(fronts[1] - fronts[0]))
    along = g.math("ADD", g.math("SUBTRACT", w["Y"], Y(485)), g.math("MULTIPLY", g.math("SUBTRACT", w["Z"], Z(258)), 0.315))
    side = g.ramp(g.math("ABSOLUTE", n["X"]), 0.6, 0.7)
    points = g.math("MINIMUM", front, _wave(g, g.mixf(side, w["X"], along), mm(2.6)))
    return g.mixf(g.ramp(w["Y"], Y(575), Y(580)), points, back)


def _frame(g, co, m, col, rough, wear):
    w, n = marks.world(g, co), marks.normal(g)
    red = g.math("MULTIPLY", surfaces.disc(g, w["Y"], w["Z"], RED_DOT, RED_DOT_R, mm(0.06)), g.ramp(g.math("ABSOLUTE", n["X"]), 0.9, 0.97))
    red = g.math("MULTIPLY", red, g.math("MULTIPLY", g.ramp(g.math("ABSOLUTE", w["X"]), mm(14.8), mm(15.0)), g.attr("grip")))
    field = _panel(g, co, "Green", 0.75)
    rough = g.math("ADD", rough, g.math("MULTIPLY", field, 0.08), clamp=True)
    low = g.math("MULTIPLY", _panel(g, co, "Blue", None), g.math("SUBTRACT", 1.0, _ribs(g, co)))
    col = g.mixc(g.math("MULTIPLY", low, 0.6), col, (0.006, 0.006, 0.006))

    def paint(col, rough, metal):
        return g.mixc(red, col, RED), g.mixf(red, rough, 0.45), metal
    return col, rough, g.math("MULTIPLY", wear, g.math("SUBTRACT", 1.0, field)), paint


def _frame_height(g, co):
    cells = g.node("ShaderNodeTexVoronoi", {"Vector": co, "Scale": 1150.0, "Randomness": 0.85}, feature="SMOOTH_F1").outputs["Distance"]
    grain = g.math("MULTIPLY", g.math("SUBTRACT", 0.3, cells), g.math("MULTIPLY", _panel(g, co, "Green", 0.75), 2.2))
    ribs = g.math("MULTIPLY", _panel(g, co, "Blue", None), g.math("MULTIPLY", g.math("SUBTRACT", _ribs(g, co), 1.0), 1.3))
    return g.math("SUBTRACT", g.math("ADD", grain, ribs), g.math("MULTIPLY", _panel(g, co, "Red", 0.75), 0.9))


EXTRAS = {"Slide": _slide, "Frame": _frame}
HEIGHTS = {"Slide": ENGRAVING.height, "Frame": _frame_height}
RUB = {"Slide": 0.6, "RearSight": 0.5, "FrontSight": 0.5, "Barrel": 0.6, "Frame": 0.5, "Trigger": 0.6, "Hammer": 0.9, "SlideStop": 0.8, "Decocker": 0.8,
       "Safety": 0.8, "MagazineCatch": 0.6, "Pins": 0.5, "Magazine": 0.7, "Floorplate": 0.7}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    def put(name, prop, value=1.0):
        bpy.data.objects[PREFIX + "_" + name][prop] = value
    for name, rub in RUB.items():
        put(name, "rub", rub)
    put("Slide", "markings")
    put("Frame", "grip")
    put("FrontSight", "front_dot")
    put("RearSight", "rear_dots")
