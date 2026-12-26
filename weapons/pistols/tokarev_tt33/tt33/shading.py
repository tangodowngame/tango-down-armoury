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

ENGRAVING = engraving.Engraving(markings.decal, mm(10.6), -1.0)


def _worn(g, co, m, wear):
    """The blue goes first at the muzzle end, where a holster rubs, and round the trigger guard."""
    w = marks.world(g, co)
    nose = g.math("SUBTRACT", 1.0, g.ramp(w["Y"], Y(60), Y(620)))
    guard = g.math("MULTIPLY", kit.band(g, w["Y"], Y(850), Y(1290), mm(3)), g.math("MULTIPLY", kit.band(g, w["Z"], Z(720), Z(640), mm(3)), 0.6))
    zone = g.math("MAXIMUM", g.math("ADD", 0.28, g.math("MULTIPLY", nose, 0.4)), guard)
    # the nose's walls are thin beside the barrel's passage, whose edges would show as wear outside
    thin = g.math("MULTIPLY", kit.band(g, w["Y"], Y(285), Y(530), mm(5)), kit.band(g, w["Z"], Z(420), Z(206), mm(0.3)))
    thin = g.math("MULTIPLY", thin, kit.band(g, w["X"], -mm(10.0), mm(10.0), mm(0.2)))
    return g.math("MULTIPLY", kit.zone_wear(g, co, m, wear, zone, 0.7), g.math("SUBTRACT", 1.0, thin))


def _steel(g, co, m, col, rough, wear):
    return ENGRAVING.paint(g, co, m, col, rough, _worn(g, co, m, wear))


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


EXTRAS = {"Slide": _steel, "Frame": _steel, "GripPlastic": _grip}
HEIGHTS = {"Slide": ENGRAVING.height, "Frame": ENGRAVING.height, "GripPlastic": _grip_height}
RUB = {"Slide": 0.7, "RearSight": 0.6, "Extractor": 0.7, "SlidePins": 0.7, "Bushing": 0.8, "SpringGuide": 0.7, "Barrel": 0.6, "Frame": 0.6, "Hammer": 0.9,
       "Trigger": 0.9, "SlideStop": 0.9, "StopClip": 0.7, "Pins": 0.8, "MagazineCatch": 0.9, "LanyardLoop": 0.9, "GripLeft": 0.4, "GripRight": 0.4,
       "GripStuds": 0.8, "Magazine": 0.7, "Floorplate": 0.9, "MagazineRing": 0.8}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    bpy.data.objects[PREFIX + "_Frame"]["markings"] = 1.0
