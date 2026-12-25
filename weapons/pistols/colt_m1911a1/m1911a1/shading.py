import math

import bpy

from weapon_kit import engraving
from weapon_kit import markings as marks
from weapon_kit import shading as kit
from weapon_kit.pistol import surfaces

from . import markings
from .frame import COLUMN, PREFIX, P, Y, Z, mm

PARK = dict(kit.FINISHES["Blued"], base=(0.036, 0.0355, 0.034), rough=(0.50, 0.62), metal=0.25,
            wear_col=(0.25, 0.25, 0.25), wear_rough=0.34, wear=0.75, grime=0.6, peel=0.25, micro="mottle")
FINISHES = {
    # worn parkerising: grey-black and a little warm
    "Slide": PARK,
    "Frame": dict(PARK, base=(0.034, 0.0335, 0.032)),
    "Barrel": dict(kit.FINISHES["Blued"], base=(0.050, 0.052, 0.056), rough=(0.34, 0.46), metal=0.6,
                   wear_col=(0.30, 0.30, 0.31), wear_rough=0.28, wear=0.8, peel=0.1, micro="fine"),
    "Controls": dict(PARK, base=(0.031, 0.031, 0.031), rough=(0.44, 0.56), wear=0.9, micro="fine"),
    "Housing": dict(PARK, base=(0.029, 0.0285, 0.028), rough=(0.52, 0.64), wear=0.5),
    "GripPlastic": dict(kit.FINISHES["Polymer"], base=(0.033, 0.0190, 0.0140), rough=(0.48, 0.60),
                        wear_col=(0.066, 0.040, 0.031), micro="fine"),
    "MagSteel": dict(PARK, base=(0.040, 0.041, 0.044), rough=(0.36, 0.48), wear=0.8, micro="fine"),
    "Brass": dict(base=(0.55, 0.38, 0.12), rough=(0.26, 0.40), metal=1.0, wear_col=(0.66, 0.48, 0.20),
                  wear_rough=0.2, wear=0.3, grime=0.5, peel=0.1),
    "Copper": dict(base=(0.50, 0.24, 0.12), rough=(0.28, 0.42), metal=1.0, wear_col=(0.60, 0.32, 0.18),
                   wear_rough=0.22, wear=0.3, grime=0.5, peel=0.1),
}
SLIDE, FRAME, BARREL, STEEL, HOUSING, GRIP, MAGAZINE, BRASS, COPPER = (PREFIX + "_" + n for n in FINISHES)

CHEQUER = (mm(1.7), mm(3.6))
RING = (0.052, 0.040, 0.035)
FINE = mm(1.0)
# the middle of the screw in the magazine catch's right end
SCREW = P(722, 562)
# the magazine's sight holes: (how far back from the front as a share of its depth, row)
HOLES = ((0.62, 480), (0.34, 540), (0.62, 600), (0.34, 720), (0.62, 780), (0.34, 900), (0.62, 960))
HOLE_R = mm(1.65)

ENGRAVING = engraving.Engraving(markings.decal, mm(9.1), -1.0)


def _holster(g, co, m, wear):
    """Steel shows most where a holster rubs: the edges of the muzzle end. The edges of the
    scallops and the trigger guard come next."""
    w = marks.world(g, co)
    nose = g.math("SUBTRACT", 1.0, g.ramp(w["Y"], Y(1900), Y(1500)))
    guard = g.math("MULTIPLY", kit.band(g, w["Y"], Y(1180), Y(600), mm(4)),
                   kit.band(g, w["Z"], Z(700), Z(350), mm(1)))
    zone = g.math("MAXIMUM", g.math("ADD", 0.35, g.math("MULTIPLY", nose, 0.65)), g.math("MULTIPLY", guard, 0.9))
    return kit.zone_wear(g, co, m, wear, zone, 0.85)


def _thin(g, co):
    """The outsides of the walls so thin that the wear would find the edges of the spring's room
    through them."""
    w = marks.world(g, co)
    x = g.math("ABSOLUTE", w["X"])
    frame = g.math("MULTIPLY", g.math("MULTIPLY", g.ramp(x, mm(9.2), mm(9.3)), g.attr("thin_frame")),
                   g.math("MULTIPLY", kit.band(g, w["Y"], Y(1240), Y(1090), mm(1)),
                          kit.band(g, w["Z"], Z(372), Z(266), mm(0.3))))
    slide = g.math("MULTIPLY", g.math("MULTIPLY", g.ramp(x, mm(8.62), mm(8.58)), g.attr("thin_slide")),
                   g.math("MULTIPLY", kit.band(g, w["Y"], Y(1700), Y(1572), mm(1)), g.ramp(w["Z"], Z(212), Z(216))))
    return g.math("ADD", frame, slide, clamp=True)


def _steel(g, co, m, col, rough, wear):
    wear = g.math("MULTIPLY", _holster(g, co, m, wear), g.math("SUBTRACT", 1.0, _thin(g, co)))
    return ENGRAVING.paint(g, co, m, col, rough, wear)


def _barrel(g, co, m, col, rough, wear):
    return col, rough, _holster(g, co, m, wear), None


def _panel(g, co, channel):
    w, n = marks.world(g, co), marks.normal(g)
    total = 0.0
    for side, s in engraving.SIGN.items():
        u = w["Y"] if s > 0 else g.math("MULTIPLY", w["Y"], -1.0)
        gate = g.ramp(g.math("MULTIPLY", n["X"], float(s)), 0.3, 0.5)
        total = g.math("ADD", marks.project(g, markings.panel(side), u, w["Z"], gate, channel), total)
    return total


def _field(g, co):
    return g.math("MULTIPLY", _panel(g, co, "Green"), g.math("SUBTRACT", 1.0, _panel(g, co, "Blue")), clamp=True)


def _points(g, co):
    """The chequering leans with the handle."""
    w = marks.world(g, co)
    y = g.math("ADD", w["Y"], g.math("MULTIPLY", w["Z"], COLUMN.slope))
    return surfaces.diamonds(g, y, w["Z"], *CHEQUER)


def _grip(g, co, m, col, rough, wear):
    points, field = _points(g, co), _field(g, co)
    low = g.math("MULTIPLY", field, g.math("SUBTRACT", 1.0, g.ramp(points, 0.05, 0.4)))
    sunk = g.math("MAXIMUM", g.math("MULTIPLY", low, 0.75), g.math("MULTIPLY", _panel(g, co, "Red"), 0.7))
    tips = g.math("MULTIPLY", field, g.ramp(points, 0.62, 0.92))
    col = g.mixc(g.math("MULTIPLY", tips, 0.5), g.mixc(_panel(g, co, "Blue"), col, RING), (0.052, 0.031, 0.024))
    return g.mixc(sunk, col, (0.010, 0.006, 0.005)), g.mixf(sunk, rough, 0.8), wear, None


def _grip_height(g, co):
    raised = g.math("MULTIPLY", _field(g, co), g.math("SUBTRACT", g.math("MULTIPLY", _points(g, co), 1.7), 1.2))
    return g.math("SUBTRACT", raised, g.math("MULTIPLY", _panel(g, co, "Red"), 0.8))


def _catch_screw(g, co):
    """The groove round the screw in the magazine catch's right end, and its slot."""
    w, n = marks.world(g, co), marks.normal(g)
    (y, z), a = SCREW, math.radians(74)
    head = surfaces.disc(g, w["Y"], w["Z"], SCREW, mm(1.72), mm(0.06))
    ring = g.math("SUBTRACT", surfaces.disc(g, w["Y"], w["Z"], SCREW, mm(1.9), mm(0.06)), head)
    across = g.math("ADD", g.math("MULTIPLY", g.math("SUBTRACT", w["Y"], y), math.sin(a)),
                    g.math("MULTIPLY", g.math("SUBTRACT", w["Z"], z), math.cos(a)))
    slot = g.math("MULTIPLY", head, g.ramp(g.math("ABSOLUTE", across), mm(0.48), mm(0.40)))
    side = g.math("MULTIPLY", g.ramp(g.math("MULTIPLY", n["X"], -1.0), 0.9, 0.97), g.attr("catch_screw"))
    return g.math("MULTIPLY", g.math("MAXIMUM", ring, slot), side)


def _controls(g, co, m, col, rough, wear):
    sunk = _catch_screw(g, co)
    return g.mixc(sunk, col, (0.006, 0.006, 0.006)), g.mixf(sunk, rough, 0.85), wear, None


def _fine_height(g, co):
    """Fine chequering on the backs of the mainspring housing and the hammer's spur, the magazine
    catch and the pads of the slide stop and safety, and ribs across the trigger."""
    w, n = marks.world(g, co), marks.normal(g)
    middle = g.ramp(g.math("ABSOLUTE", w["X"]), mm(6.5), mm(6.2))
    back = g.math("MULTIPLY", g.math("MULTIPLY", g.ramp(n["Y"], 0.45, 0.65), middle), g.attr("back_points"))
    top = g.math("MULTIPLY", g.math("MULTIPLY", g.ramp(n["Z"], 0.5, 0.7), g.ramp(w["Y"], Y(212), Y(206))),
                 g.attr("top_points"))
    out = g.math("ADD", g.attr("side_points"),
                 g.math("MULTIPLY", g.ramp(w["X"], mm(14.6), mm(14.8)), g.attr("pad_points")), clamp=True)
    side = g.math("MULTIPLY", g.ramp(n["X"], 0.9, 0.97), out)
    height = g.math("MULTIPLY", back, surfaces.diamonds(g, w["X"], w["Z"], FINE, mm(1.3)))
    height = g.math("ADD", height, g.math("MULTIPLY", top, surfaces.diamonds(g, w["X"], w["Y"], FINE, FINE)))
    height = g.math("ADD", height, g.math("MULTIPLY", side, surfaces.diamonds(g, w["Y"], w["Z"], FINE, FINE)))
    ribs = surfaces.cross_ribs(g, co, Z(612), Z(424), mm(1.0), -1)
    height = g.math("ADD", g.math("MULTIPLY", height, 1.3), g.math("MULTIPLY", ribs, -0.9))
    return g.math("SUBTRACT", height, _catch_screw(g, co))


def _sight_holes(g, co):
    w, n = marks.world(g, co), marks.normal(g)
    total = 0.0
    for share, row in HOLES:
        z = Z(row)
        at = (COLUMN.front(z) + (COLUMN.back(z) - COLUMN.front(z)) * share, z)
        total = g.math("MAXIMUM", surfaces.disc(g, w["Y"], w["Z"], at, HOLE_R, mm(0.06)), total)
    side = g.ramp(g.math("ABSOLUTE", n["X"]), 0.9, 0.97)
    return g.math("MULTIPLY", g.math("MULTIPLY", total, side), g.attr("sight_holes"))


def _magazine(g, co, m, col, rough, wear):
    holes = _sight_holes(g, co)
    return g.mixc(holes, col, (0.004, 0.004, 0.004)), g.mixf(holes, rough, 0.9), wear, None


def _magazine_height(g, co):
    return g.math("MULTIPLY", _sight_holes(g, co), -1.5)


EXTRAS = {"Slide": _steel, "Frame": _steel, "Barrel": _barrel, "GripPlastic": _grip, "MagSteel": _magazine,
          "Controls": _controls}
HEIGHTS = {"Slide": ENGRAVING.height, "Frame": ENGRAVING.height, "GripPlastic": _grip_height,
           "Controls": _fine_height, "Housing": _fine_height, "MagSteel": _magazine_height}
RUB = {"Slide": 0.8, "Barrel": 0.7, "Bushing": 0.9, "SpringPlug": 0.8, "RearSight": 0.8, "Frame": 0.7,
       "Hammer": 0.9, "Trigger": 1.0, "ThumbSafety": 0.9, "GripSafety": 0.8, "SlideStop": 0.9, "MagazineCatch": 0.8,
       "MainspringHousing": 0.6, "PlungerTube": 0.7, "Pins": 0.6, "LanyardLoop": 0.9, "GripLeft": 0.5,
       "GripRight": 0.5, "GripScrews": 0.8, "Magazine": 0.7, "Floorplate": 0.9}
MARKED = ("Slide", "Frame")
POINTS = {"MainspringHousing": "back_points", "Hammer": "top_points", "MagazineCatch": "side_points",
          "SlideStop": "pad_points", "ThumbSafety": "pad_points", "Trigger": "cross_ribs",
          "Magazine": "sight_holes"}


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
        put(name, "thin_" + name.lower())
    for name, prop in POINTS.items():
        put(name, prop)
    put("MagazineCatch", "catch_screw")
