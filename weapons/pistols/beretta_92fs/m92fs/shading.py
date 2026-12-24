import bpy

from weapon_kit import engraving
from weapon_kit import markings as marks
from weapon_kit import shading as kit
from weapon_kit.pistol import surfaces

from . import markings
from .frame import PREFIX, P, Y, Z, mm

BLACK = kit.FINISHES["Steel"]
FINISHES = {
    # the baked-on black of the slide and barrel, and the frame's anodising, a shade bluer
    "SlideBlack": dict(BLACK, base=(0.021, 0.0212, 0.0222), rough=(0.48, 0.60), wear=0.6, peel=0.35,
                       micro="mottle"),
    "Barrel": dict(BLACK, base=(0.024, 0.0242, 0.025), rough=(0.42, 0.54), wear=0.6, peel=0.2,
                   micro="fine"),
    "FrameBlack": dict(BLACK, base=(0.0175, 0.0182, 0.0205), rough=(0.52, 0.64), wear=0.5, peel=0.3,
                       micro="mottle"),
    "ControlBlack": dict(BLACK, base=(0.023, 0.0235, 0.0255), rough=(0.42, 0.54), wear=0.8, peel=0.2,
                         micro="fine"),
    "GripPlastic": dict(kit.FINISHES["Polymer"], base=(0.0165, 0.0162, 0.0165), rough=(0.50, 0.62)),
    "Magazine": dict(kit.FINISHES["MagSteel"], rough=(0.36, 0.48)),
    "Plate": dict(kit.FINISHES["Polymer"], rough=(0.52, 0.64)),
    "Brass": dict(base=(0.55, 0.38, 0.12), rough=(0.26, 0.40), metal=1.0, wear_col=(0.66, 0.48, 0.20),
                  wear_rough=0.2, wear=0.3, grime=0.5, peel=0.1),
    "Copper": dict(base=(0.50, 0.24, 0.12), rough=(0.28, 0.42), metal=1.0, wear_col=(0.60, 0.32, 0.18),
                   wear_rough=0.22, wear=0.3, grime=0.5, peel=0.1),
}
SLIDE, BARREL, FRAME, STEEL, GRIP, MAGAZINE, PLATE, BRASS, COPPER = (PREFIX + "_" + n for n in FINISHES)

WHITE, RED = (0.72, 0.72, 0.69), (0.60, 0.018, 0.012)
FRONT_DOT, REAR_DOTS = ((0.0, Z(25)),), ((mm(4.2), Z(33)), (-mm(4.2), Z(33)))
DOT_R = mm(1.05)
RED_DOT, RED_DOT_R = P(368, 257), mm(1.35)
CHEQUER = (mm(1.55), mm(2.5))
STRAPS = (Z(1190), Z(560))
STRAP_FRONT = Y(652)
STRAP_PITCH = mm(1.35)

ENGRAVING = engraving.Engraving(markings.decal, mm(12.2), -1.0)


def _slide(g, co, m, col, rough, wear):
    col, rough, wear, engrave = ENGRAVING.paint(g, co, m, col, rough, wear)
    dots = g.math("MAXIMUM", surfaces.sight_dots(g, co, REAR_DOTS, DOT_R),
                  surfaces.sight_dots(g, co, FRONT_DOT, DOT_R, prop="front_dot"))
    red = surfaces.side_dot(g, co, RED_DOT, RED_DOT_R)

    def paint(col, rough, metal):
        col, rough, metal = engrave(col, rough, metal)
        col = g.mixc(red, g.mixc(dots, col, WHITE), RED)
        painted = g.math("MAXIMUM", dots, red)
        return col, g.mixf(painted, rough, 0.5), g.mixf(painted, metal, 0.0)
    return col, rough, wear, paint


def _frame_height(g, co):
    lines = surfaces.strap_lines(g, co, *STRAPS, STRAP_FRONT, STRAP_PITCH)
    return g.math("ADD", ENGRAVING.height(g, co), g.math("MULTIPLY", lines, -0.8))


def _panel(g, co, channel):
    w, n = marks.world(g, co), marks.normal(g)
    total = 0.0
    for side, s in engraving.SIGN.items():
        u = w["Y"] if s > 0 else g.math("MULTIPLY", w["Y"], -1.0)
        gate = g.ramp(g.math("MULTIPLY", n["X"], float(s)), 0.5, 0.7)
        total = g.math("ADD", marks.project(g, markings.panel(side), u, w["Z"], gate, channel), total)
    return total


def _field(g, co):
    return g.math("MULTIPLY", _panel(g, co, "Green"), g.math("SUBTRACT", 1.0, _panel(g, co, "Blue")),
                  clamp=True)


def _points(g, co):
    w = marks.world(g, co)
    return surfaces.diamonds(g, w["Y"], w["Z"], *CHEQUER)


def _grip(g, co, m, col, rough, wear):
    points = _points(g, co)
    low = g.math("MULTIPLY", _field(g, co), g.math("SUBTRACT", 1.0, g.ramp(points, 0.05, 0.4)))
    sunk = g.math("MAXIMUM", g.math("MULTIPLY", low, 0.7), g.math("MULTIPLY", _panel(g, co, "Red"), 0.8))
    tips = g.math("MULTIPLY", _field(g, co), g.ramp(points, 0.6, 0.9))
    col = g.mixc(g.math("MULTIPLY", tips, 0.5), g.mixc(sunk, col, (0.007, 0.007, 0.007)),
                 (0.034, 0.033, 0.032))
    return col, g.mixf(sunk, rough, 0.8), wear, None


def _grip_height(g, co):
    field = _field(g, co)
    raised = g.math("MULTIPLY", field, g.math("SUBTRACT", g.math("MULTIPLY", _points(g, co), 1.6), 1.2))
    return g.math("SUBTRACT", raised, g.math("MULTIPLY", _panel(g, co, "Red"), 0.9))


EXTRAS = {"SlideBlack": _slide, "FrameBlack": ENGRAVING.paint, "GripPlastic": _grip}
HEIGHTS = {"SlideBlack": ENGRAVING.height, "FrameBlack": _frame_height, "GripPlastic": _grip_height}
RUB = {"Slide": 0.7, "Barrel": 0.6, "Frame": 0.6, "Hammer": 0.9, "Trigger": 0.9, "Safety": 0.9,
       "SlideRelease": 0.9, "TakedownLever": 0.7, "MagazineCatch": 0.8, "TriggerBar": 0.6,
       "PanelLeft": 0.5, "PanelRight": 0.5, "GripScrews": 0.8, "Magazine": 0.7, "Floorplate": 0.8,
       "RearSight": 0.7, "Pins": 0.6, "LanyardLoop": 0.8}
MARKED = ("Slide", "Frame")


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    def put(name, prop, value=1.0):
        bpy.data.objects[PREFIX + "_" + name][prop] = value
    for name, rub in RUB.items():
        put(name, "rub", rub)
    for name in MARKED:
        put(name, "markings")
    put("Slide", "side_dot")
    put("Slide", "front_dot")
    put("RearSight", "dots")
    put("Frame", "strap_lines")
