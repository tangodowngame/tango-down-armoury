import math

import bpy

from weapon_kit import engraving
from weapon_kit import markings as marks
from weapon_kit import shading as kit
from weapon_kit.pistol import surfaces

from . import frame, markings
from .frame import COLUMN, PREFIX, Y, Z, mm, px

# polycoat: a smooth black paint that wears through to grey steel at the edges
COAT = dict(kit.FINISHES["Steel"], base=(0.0115, 0.0118, 0.0128), rough=(0.29, 0.39), wear_col=(0.15, 0.15, 0.155), wear_rough=0.32,
            wear=0.65, grime=0.6, peel=0.12, micro="fine")
FINISHES = {
    "Slide": COAT,
    "Frame": dict(COAT, base=(0.0122, 0.0124, 0.0134), rough=(0.31, 0.41)),
    "Barrel": dict(kit.FINISHES["Blued"], base=(0.30, 0.29, 0.28), rough=(0.28, 0.40), metal=0.9, wear_col=(0.42, 0.41, 0.40),
                   wear_rough=0.26, wear=0.5, grime=0.7, peel=0.1, micro="fine"),
    "Controls": dict(COAT, base=(0.0135, 0.0138, 0.0150), rough=(0.28, 0.38), wear=0.85),
    "BrightSteel": dict(kit.FINISHES["Blued"], base=(0.34, 0.34, 0.35), rough=(0.30, 0.40), metal=0.95, wear_col=(0.48, 0.48, 0.49),
                        wear_rough=0.24, wear=0.5, grime=0.6, peel=0.05, micro="fine"),
    "GripPlastic": dict(kit.FINISHES["Polymer"], base=(0.0120, 0.0120, 0.0126), rough=(0.33, 0.45), micro="fine"),
    "MagSteel": dict(kit.FINISHES["MagSteel"], base=(0.026, 0.0265, 0.029), rough=(0.34, 0.46), wear=0.8, peel=0.1),
    "Brass": dict(base=(0.55, 0.38, 0.12), rough=(0.26, 0.40), metal=1.0, wear_col=(0.66, 0.48, 0.20),
                  wear_rough=0.2, wear=0.3, grime=0.5, peel=0.1),
    "Copper": dict(base=(0.50, 0.24, 0.12), rough=(0.28, 0.42), metal=1.0, wear_col=(0.60, 0.32, 0.18),
                   wear_rough=0.22, wear=0.3, grime=0.5, peel=0.1),
}
SLIDE, FRAME, BARREL, STEEL, BRIGHT, GRIP, MAGAZINE, BRASS, COPPER = (PREFIX + "_" + n for n in FINISHES)

WHITE, RED = (0.70, 0.70, 0.66), (0.52, 0.035, 0.015)
DOT_R, FRONT_DOT = mm(0.95), ((0.0, Z(48)),)
REAR_DOTS = ((mm(3.9), Z(34)), (-mm(3.9), Z(34)))
RED_DOT_R = mm(1.75)
# the chequering's two rows of grooves: one point to the next along each, in columns and rows
ALONG, DOWN = (13.5, -5.5), (-2.5, 18.0)
# the magazine's sight holes: (how far back from the front as a share of its depth, row)
HOLES = tuple((0.70, row) for row in (590, 770, 955, 1140))
HOLE_R = mm(1.6)

ENGRAVING = engraving.Engraving(markings.decal, mm(10.6), -1.0)


def _coat(g, co, m, wear):
    """The coat goes first at the muzzle end, where a holster rubs, and along the frame's rails."""
    w = marks.world(g, co)
    nose = g.math("SUBTRACT", 1.0, g.ramp(w["Y"], Y(60), Y(480)))
    rail = g.math("MULTIPLY", kit.band(g, w["Z"], Z(232), Z(196), mm(0.6)), 0.75)
    guard = g.math("MULTIPLY", kit.band(g, w["Y"], Y(760), Y(1240), mm(3)),
                   g.math("MULTIPLY", kit.band(g, w["Z"], Z(765), Z(640), mm(3)), 0.7))
    zone = g.math("MAXIMUM", g.math("ADD", 0.25, g.math("MULTIPLY", nose, 0.7)), g.math("MAXIMUM", rail, guard))
    return kit.zone_wear(g, co, m, wear, zone, 0.7)


def _side_disc(g, co, at, r, soft, prop):
    w, n = marks.world(g, co), marks.normal(g)
    disc = g.math("MULTIPLY", surfaces.disc(g, w["Y"], w["Z"], at, r, soft), g.ramp(n["X"], 0.9, 0.97))
    return g.math("MULTIPLY", disc, g.attr(prop))


def _red(g, co):
    return _side_disc(g, co, frame.RED_DOT, RED_DOT_R, mm(0.06), "red_dot")


def _painted(g, co, m, col, rough, wear, spots):
    col, rough, wear, engrave = ENGRAVING.paint(g, co, m, col, rough, wear)

    def paint(col, rough, metal):
        col, rough, metal = engrave(col, rough, metal)
        for mask, colour in spots:
            col, rough, metal = g.mixc(mask, col, colour), g.mixf(mask, rough, 0.42), g.mixf(mask, metal, 0.0)
        return col, rough, metal
    return col, rough, wear, paint


def _box(g, w, cols, rows, soft):
    (c0, c1), (r0, r1) = cols, rows
    return g.math("MULTIPLY", kit.band(g, w["Y"], Y(c0), Y(c1), soft), kit.band(g, w["Z"], Z(r1), Z(r0), soft))


def _unworn(g, co, m, wear):
    """Keep wear off the open faces of the slide: the walls are thin, and the edges inside them
    would show through as worn lines."""
    w = marks.world(g, co)
    out = g.math("ABSOLUTE", w["X"])
    nose = g.math("MULTIPLY", _box(g, w, (62, 372), (112, 350), mm(0.4)), g.ramp(out, mm(7.0), mm(7.3)))
    flat = g.math("MULTIPLY", _box(g, w, (372, 1755), (128, 260), mm(0.3)), g.ramp(out, mm(10.9), mm(11.0)))
    slope = g.math("MULTIPLY", _box(g, w, (100, 1720), (78, 112), mm(0.25)), g.ramp(w["X"], mm(5.1), mm(5.3)))
    keep = g.math("SUBTRACT", 1.0, g.math("MAXIMUM", g.math("MAXIMUM", nose, flat), slope))
    m["rub"] = g.math("MULTIPLY", m["rub"], keep)
    return g.math("MULTIPLY", wear, keep)


def _slide(g, co, m, col, rough, wear):
    dots = g.math("MAXIMUM", surfaces.sight_dots(g, co, FRONT_DOT, DOT_R, prop="front_dot"),
                  surfaces.sight_dots(g, co, REAR_DOTS, DOT_R, prop="rear_dots"))
    return _painted(g, co, m, col, rough, _unworn(g, co, m, _coat(g, co, m, wear)), ((dots, WHITE),))


def _frame(g, co, m, col, rough, wear):
    return _painted(g, co, m, col, rough, _coat(g, co, m, wear), ((_red(g, co), RED),))


def _frame_height(g, co):
    return g.math("SUBTRACT", ENGRAVING.height(g, co), g.math("MULTIPLY", _red(g, co), 0.6))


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
    """The chequering's pyramids: 1 at each point and 0 in the grooves."""
    w = marks.world(g, co)
    area = ALONG[0] * DOWN[1] - ALONG[1] * DOWN[0]
    low = 1.0
    for a, b in ((DOWN[1], -DOWN[0]), (-ALONG[1], ALONG[0])):
        u = g.math("ADD", g.math("MULTIPLY", w["Y"], a / area / px(1)), g.math("MULTIPLY", w["Z"], -b / area / px(1)))
        off = g.math("ABSOLUTE", g.math("SUBTRACT", g.math("FRACT", g.math("ADD", u, 500.0)), 0.5))
        low = g.math("MINIMUM", g.math("SUBTRACT", 1.0, g.math("MULTIPLY", off, 2.0)), low)
    return low


def _grip(g, co, m, col, rough, wear):
    points, field = _points(g, co), _field(g, co)
    low = g.math("MULTIPLY", field, g.math("SUBTRACT", 1.0, g.ramp(points, 0.05, 0.4)))
    sunk = g.math("MAXIMUM", g.math("MULTIPLY", low, 0.7), g.math("MULTIPLY", _panel(g, co, "Red"), 0.7))
    tips = g.math("MULTIPLY", field, g.ramp(points, 0.6, 0.9))
    col = g.mixc(g.math("MULTIPLY", tips, 0.5), g.mixc(sunk, col, (0.006, 0.006, 0.006)), (0.032, 0.032, 0.033))
    return col, g.mixf(low, rough, 0.75), wear, None


def _grip_height(g, co):
    raised = g.math("MULTIPLY", _field(g, co), g.math("SUBTRACT", g.math("MULTIPLY", _points(g, co), 1.7), 1.3))
    disc = g.math("MULTIPLY", _panel(g, co, "Blue"), -0.7)
    return g.math("SUBTRACT", g.math("ADD", raised, disc), g.math("MULTIPLY", _panel(g, co, "Red"), 0.5))


def _cross(g, co):
    """The crosses in the grips' screws."""
    w, n = marks.world(g, co), marks.normal(g)
    a = math.radians(10)
    dy, dz = (g.math("SUBTRACT", w[k], v) for k, v in zip("YZ", frame.SCREW))
    u = g.math("ABSOLUTE", g.math("ADD", g.math("MULTIPLY", dy, math.cos(a)), g.math("MULTIPLY", dz, math.sin(a))))
    v = g.math("ABSOLUTE", g.math("SUBTRACT", g.math("MULTIPLY", dz, math.cos(a)), g.math("MULTIPLY", dy, math.sin(a))))
    arm = g.math("SUBTRACT", 1.0, g.ramp(g.math("MINIMUM", u, v), mm(0.42), mm(0.56)))
    reach = g.math("SUBTRACT", 1.0, g.ramp(g.math("MAXIMUM", u, v), mm(1.75), mm(1.9)))
    side = g.ramp(g.math("ABSOLUTE", n["X"]), 0.9, 0.97)
    return g.math("MULTIPLY", g.math("MULTIPLY", g.math("MULTIPLY", arm, reach), side), g.attr("cross"))


def _controls(g, co, m, col, rough, wear):
    cross = _cross(g, co)
    return g.mixc(cross, col, (0.004, 0.004, 0.004)), g.mixf(cross, rough, 0.8), wear, None


def _controls_height(g, co):
    return g.math("MULTIPLY", _cross(g, co), -1.5)


def _barrel(g, co, m, col, rough, wear):
    return col, rough, wear, None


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


EXTRAS = {"Slide": _slide, "Frame": _frame, "Barrel": _barrel, "Controls": _controls, "GripPlastic": _grip, "MagSteel": _magazine}
HEIGHTS = {"Slide": ENGRAVING.height, "Frame": _frame_height, "Controls": _controls_height, "GripPlastic": _grip_height, "MagSteel": _magazine_height}
RUB = {"Slide": 0.7, "RearSight": 0.6, "FrontSight": 0.6, "SlidePins": 0.4, "Barrel": 0.6, "Frame": 0.6, "Hammer": 0.9, "Trigger": 0.8,
       "SlideStop": 0.9, "Safety": 0.9, "MagazineCatch": 0.8, "Pins": 0.6, "GripLeft": 0.5, "GripRight": 0.5,
       "GripScrews": 0.8, "Magazine": 0.7, "Floorplate": 0.8}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    def put(name, prop, value=1.0):
        bpy.data.objects[PREFIX + "_" + name][prop] = value
    for name, rub in RUB.items():
        put(name, "rub", rub)
    for name in ("Slide", "Frame"):
        put(name, "markings")
    put("GripScrews", "cross")
    put("Frame", "red_dot")
    put("FrontSight", "front_dot")
    put("RearSight", "rear_dots")
    put("Magazine", "sight_holes")
