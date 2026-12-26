import bpy

from weapon_kit import engraving
from weapon_kit import markings as marks
from weapon_kit import shading as kit
from weapon_kit.pistol import surfaces

from . import markings
from .frame import CATCH_SCREW, COLUMN, PAD_GROOVES, PREFIX, STOP_GROOVES, Y, Z, mm, px

# a dull black paint over phosphate, worn to dark grey steel at the edges
COAT = dict(kit.FINISHES["Steel"], base=(0.0135, 0.0133, 0.0132), rough=(0.43, 0.54), wear_col=(0.17, 0.17, 0.172), wear_rough=0.34,
            wear=0.6, grime=0.6, peel=0.2, micro="mottle")
FINISHES = {
    "Slide": COAT,
    "Frame": dict(COAT, base=(0.0128, 0.0127, 0.0128), rough=(0.40, 0.51)),
    "Barrel": dict(kit.FINISHES["Blued"], base=(0.43, 0.405, 0.36), rough=(0.30, 0.42), metal=0.95, wear_col=(0.55, 0.53, 0.49),
                   wear_rough=0.26, wear=0.5, grime=0.7, peel=0.1, micro="fine"),
    "Controls": dict(COAT, base=(0.0145, 0.0143, 0.0142), rough=(0.38, 0.48), wear=0.85, micro="fine"),
    # the hammer, trigger and safety levers are a browner, barer grey
    "BareSteel": dict(COAT, base=(0.044, 0.0415, 0.0385), rough=(0.38, 0.50), metal=0.45, wear_col=(0.24, 0.235, 0.23), wear=0.9, micro="fine"),
    "Pins": dict(COAT, base=(0.16, 0.158, 0.155), rough=(0.32, 0.44), metal=0.8, wear_col=(0.36, 0.36, 0.36), wear=0.8, micro="fine"),
    "Screws": dict(COAT, base=(0.045, 0.0445, 0.044), rough=(0.24, 0.34), metal=0.7, wear_col=(0.34, 0.34, 0.34), wear=0.9, peel=0.05, micro="fine"),
    "GripPlastic": dict(kit.FINISHES["Polymer"], base=(0.0085, 0.0085, 0.0088), rough=(0.17, 0.26), wear_col=(0.030, 0.030, 0.030), wear_rough=0.36,
                        peel=0.04, grime=0.5, micro="fine"),
    "MagSteel": dict(kit.FINISHES["MagSteel"], base=(0.024, 0.0242, 0.026), rough=(0.34, 0.46), wear=0.8, peel=0.1),
    "FloorSteel": dict(kit.FINISHES["MagSteel"], base=(0.070, 0.063, 0.055), rough=(0.44, 0.58), metal=0.5, wear_col=(0.30, 0.285, 0.26), wear=0.9,
                       peel=0.4, micro="mottle"),
    "Brass": dict(base=(0.55, 0.38, 0.12), rough=(0.26, 0.40), metal=1.0, wear_col=(0.66, 0.48, 0.20),
                  wear_rough=0.2, wear=0.3, grime=0.5, peel=0.1),
    "Copper": dict(base=(0.50, 0.24, 0.12), rough=(0.28, 0.42), metal=1.0, wear_col=(0.60, 0.32, 0.18),
                   wear_rough=0.22, wear=0.3, grime=0.5, peel=0.1),
}
SLIDE, FRAME, BARREL, STEEL, HAMMER, PINS, SCREWS, GRIP, MAGAZINE, FLOOR, BRASS, COPPER = (PREFIX + "_" + n for n in FINISHES)

# the chequering's two rows of grooves: one point to the next along each, in columns and rows
ALONG, DOWN = (8.8, 1.4), (-3.0, 18.6)
# the magazine's sight holes: (how far back from the front as a share of its depth, row)
HOLES = tuple((0.70, row) for row in (400, 490, 580, 670))
HOLE_R = mm(1.6)

ENGRAVING = engraving.Engraving(markings.decal, mm(10.5), -1.0)
HOOD = engraving.Engraving(markings.decal, mm(7.2), -1.0)


def _worn(g, co, m, wear):
    """The coat goes first at the muzzle end, where a holster rubs, and round the trigger guard."""
    w = marks.world(g, co)
    nose = g.math("SUBTRACT", 1.0, g.ramp(w["Y"], Y(1190), Y(930)))
    guard = g.math("MULTIPLY", kit.band(g, w["Y"], Y(730), Y(480), mm(3)),
                   g.math("MULTIPLY", kit.band(g, w["Z"], Z(470), Z(400), mm(3)), 0.6))
    zone = g.math("MAXIMUM", g.math("ADD", 0.25, g.math("MULTIPLY", nose, 0.55)), guard)
    return kit.zone_wear(g, co, m, wear, zone, 0.6)


def _steel(g, co, m, col, rough, wear):
    return ENGRAVING.paint(g, co, m, col, rough, _worn(g, co, m, wear))


def _barrel(g, co, m, col, rough, wear):
    return HOOD.paint(g, co, m, col, rough, wear)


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
    w = marks.world(g, co)
    return surfaces.lattice(g, w["Y"], w["Z"], *((-px(c), -px(r)) for c, r in (ALONG, DOWN)), ridge=2.4)


def _grip(g, co, m, col, rough, wear):
    points, field = _points(g, co), _field(g, co)
    low = g.math("MULTIPLY", field, g.math("SUBTRACT", 1.0, g.ramp(points, 0.05, 0.4)))
    tips = g.math("MULTIPLY", field, g.ramp(points, 0.55, 0.9))
    col = g.mixc(g.math("MULTIPLY", tips, 0.5), g.mixc(g.math("MULTIPLY", low, 0.7), col, (0.004, 0.004, 0.004)), (0.027, 0.027, 0.027))
    return col, g.mixf(low, g.mixf(field, rough, 0.36), 0.7), wear, None


def _grip_height(g, co):
    return g.math("MULTIPLY", _field(g, co), g.math("SUBTRACT", g.math("MULTIPLY", _points(g, co), 1.5), 1.5))


def _button_height(g, co):
    """Fine chequering on the magazine catch's button."""
    w, n = marks.world(g, co), marks.normal(g)
    end = g.math("MULTIPLY", g.ramp(n["X"], 0.9, 0.97), g.attr("button"))
    return g.math("MULTIPLY", g.math("MULTIPLY", end, surfaces.diamonds(g, w["Y"], w["Z"], mm(0.95), mm(0.95))), 1.2)


def _catch_slot(g, co):
    """The screw's edge and slot in the magazine catch's right end."""
    w, n = marks.world(g, co), marks.normal(g)
    head = surfaces.disc(g, w["Y"], w["Z"], CATCH_SCREW, mm(1.75), mm(0.06))
    ring = g.math("SUBTRACT", surfaces.disc(g, w["Y"], w["Z"], CATCH_SCREW, mm(1.95), mm(0.06)), head)
    off = g.math("ABSOLUTE", g.math("SUBTRACT", w["Y"], CATCH_SCREW[0]))
    slot = g.math("MULTIPLY", head, g.math("SUBTRACT", 1.0, g.ramp(off, mm(0.36), mm(0.44))))
    side = g.math("MULTIPLY", g.ramp(g.math("MULTIPLY", n["X"], -1.0), 0.9, 0.97), g.attr("button"))
    return g.math("MULTIPLY", g.math("MAXIMUM", ring, slot), side)


def _ribs(g, co, ribs):
    """Grooves fanning along a thumb pad on both sides: the ends of the first and last, and how many."""
    (y0, z0), (y1, z1), (_, z2), (_, z3), count = ribs
    w, n = marks.world(g, co), marks.normal(g)
    t = g.math("DIVIDE", g.math("SUBTRACT", w["Y"], y0), y1 - y0)
    first, last = (g.math("ADD", a, g.math("MULTIPLY", t, b - a)) for a, b in ((z0, z1), (z2, z3)))
    u = g.math("MULTIPLY", g.math("DIVIDE", g.math("SUBTRACT", w["Z"], first), g.math("SUBTRACT", last, first)), count - 1.0)
    off = g.math("ABSOLUTE", g.math("SUBTRACT", g.math("FRACT", g.math("ADD", u, 10.0)), 0.5))
    line = g.math("MULTIPLY", g.ramp(off, 0.18, 0.40), kit.band(g, u, -0.45, count - 0.55, 0.05))
    ends = kit.band(g, t, 0.0, 1.0, 0.03)
    return g.math("MULTIPLY", g.math("MULTIPLY", g.math("MULTIPLY", line, ends), g.ramp(g.math("ABSOLUTE", n["X"]), 0.8, 0.9)), g.attr("ribs"))


def _bare(g, co, m, col, rough, wear):
    ribs = _ribs(g, co, PAD_GROOVES)
    return g.mixc(g.math("MULTIPLY", ribs, 0.8), col, (0.008, 0.0075, 0.007)), g.mixf(ribs, rough, 0.7), wear, None


def _bare_height(g, co):
    return g.math("MULTIPLY", _ribs(g, co, PAD_GROOVES), -1.5)


def _controls(g, co, m, col, rough, wear):
    slot = g.math("MAXIMUM", _catch_slot(g, co), g.math("MULTIPLY", _ribs(g, co, STOP_GROOVES), 0.7))
    return g.mixc(slot, col, (0.004, 0.004, 0.004)), g.mixf(slot, rough, 0.8), wear, None


def _controls_height(g, co):
    return g.math("SUBTRACT", _button_height(g, co), g.math("MULTIPLY", g.math("MAXIMUM", _catch_slot(g, co), _ribs(g, co, STOP_GROOVES)), 1.5))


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


EXTRAS = {"Slide": _steel, "Frame": _steel, "Barrel": _barrel, "Controls": _controls, "BareSteel": _bare, "GripPlastic": _grip, "MagSteel": _magazine}
HEIGHTS = {"Slide": ENGRAVING.height, "Frame": ENGRAVING.height, "Barrel": HOOD.height, "Controls": _controls_height, "BareSteel": _bare_height, "GripPlastic": _grip_height,
           "MagSteel": _magazine_height}
RUB = {"Slide": 0.7, "RearSight": 0.6, "Extractor": 0.7, "Barrel": 0.6, "Frame": 0.6, "Hammer": 0.9, "Trigger": 0.9, "SafetyLeft": 0.9,
       "SafetyRight": 0.9, "SlideStop": 0.9, "MagazineCatch": 0.8, "Pins": 0.6, "GuideRod": 0.5, "GripLeft": 0.4, "GripRight": 0.4, "GripScrews": 0.8,
       "Magazine": 0.7, "Floorplate": 0.9}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    def put(name, prop, value=1.0):
        bpy.data.objects[PREFIX + "_" + name][prop] = value
    for name, rub in RUB.items():
        put(name, "rub", rub)
    for name in ("Slide", "Frame", "Barrel"):
        put(name, "markings")
    for name in ("SafetyLeft", "SafetyRight", "SlideStop"):
        put(name, "ribs")
    put("MagazineCatch", "button")
    put("Magazine", "sight_holes")
