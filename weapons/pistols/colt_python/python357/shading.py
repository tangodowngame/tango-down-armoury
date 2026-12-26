"""Colt's polished royal blue, bright steel, brown walnut and a gold medallion."""
import math

import bpy

from weapon_kit import markings as marks
from weapon_kit import shading as kit
from weapon_kit import wear
from weapon_kit.decal import project
from weapon_kit.engraving import SIGN
from weapon_kit.pistol import surfaces

from . import markings
from .frame import PREFIX, Y, Z, mm

BLUED = dict(base=(0.0229, 0.0229, 0.0245), rough=(0.12, 0.155), metal=1.0, wear_col=(0.36, 0.36, 0.37), wear_rough=0.24, wear=0.5, grime=0.25, peel=0.0)
STEEL = dict(base=(0.27, 0.262, 0.25), rough=(0.20, 0.27), metal=1.0, wear_col=(0.60, 0.59, 0.57), wear_rough=0.2, wear=0.3, grime=0.4, peel=0.05, micro="fine")
FINISHES = {
    "Blue": BLUED,
    "Frame": BLUED,
    "Sight": dict(BLUED, base=(0.0200, 0.0200, 0.0210), rough=(0.40, 0.48), metal=0.5, wear=0.4),
    "Rod": dict(BLUED, rough=(0.20, 0.26)),
    "Bare": dict(STEEL, base=(0.30, 0.30, 0.30)),
    "Hammer": STEEL,
    "Screw": dict(BLUED, base=(0.0180, 0.0180, 0.0194), rough=(0.22, 0.28)),
    # half metal, so that the sheen of the varnish is red-brown too and not grey
    "Walnut": dict(kit.WALNUT, metal=0.5, base=(0.090, 0.0150, 0.0014), figure=(0.050, 0.0080, 0.0009), rough=(0.36, 0.43), wear_col=(0.118, 0.026, 0.004), wear_rough=0.34, wear=0.3, peel=0.05),
    "Gold": dict(base=(0.48, 0.32, 0.12), rough=(0.24, 0.32), metal=1.0, wear_col=(0.60, 0.42, 0.18), wear_rough=0.2, wear=0.1, grime=0.6, peel=0.05),
    "Brass": dict(base=(0.62, 0.44, 0.18), rough=(0.22, 0.32), metal=1.0, wear_col=(0.70, 0.52, 0.25), wear_rough=0.2, wear=0.3, grime=0.5, peel=0.05),
    "Copper": dict(base=(0.52, 0.26, 0.14), rough=(0.24, 0.36), metal=1.0, wear_col=(0.62, 0.34, 0.20), wear_rough=0.2, wear=0.3, grime=0.5, peel=0.05),
}
BLUE, FRAME, SIGHT, ROD, BARE, HAMMER, SCREW, WOOD, GOLD, BRASS, COPPER = (PREFIX + "_" + n for n in FINISHES)

EDGE = mm(0.4)
CUT, LETTER, PALE = (0.010, 0.010, 0.012), (0.036, 0.036, 0.037), (0.052, 0.052, 0.053)  # the floors of seams, and of the lettering, and the horse
NICKEL, DARK = (0.50, 0.49, 0.46), (0.012, 0.009, 0.007)
CHEQUER, LEAN = (mm(1.25), mm(2.05)), 0.18  # how far the points lie apart, and how the rows lean with the handle
PRIMER_R = mm(2.2)


def _edges(g, co, m, strength, reach=EDGE):
    worn = m["rub"] = wear.edges(g, co, m, reach)
    return g.math("MULTIPLY", worn, strength)


def _both(g, co, decal, channel, least=0.5):
    """What a decal of each side shows on the faces turned to that side."""
    w, n = marks.world(g, co), marks.normal(g)
    total = 0.0
    for side, s in SIGN.items():
        u = w["Y"] if s > 0 else g.math("MULTIPLY", w["Y"], -1.0)
        gate = g.math("MULTIPLY", g.ramp(g.math("MULTIPLY", w["X"], float(s)), mm(4.0), mm(4.4)), g.ramp(g.math("MULTIPLY", n["X"], float(s)), least, least + 0.12))
        total = g.math("ADD", project(g, decal(side), u, w["Z"], gate, channel), total, clamp=True)
    return total


def _metal_marks(g, co, channel):
    return g.math("MULTIPLY", _both(g, co, markings.metal, channel), g.attr("marks"))


def _top(g, co):
    """The matt top of the rib and of the strap, which keeps light out of the shooter's eyes."""
    w, n = marks.world(g, co), marks.normal(g)
    return g.math("MULTIPLY", g.math("MULTIPLY", g.ramp(n["Z"], 0.90, 0.97), g.ramp(w["Z"], Z(27), Z(25))), g.attr("matt_top"))


def _blue(g, co, m, col, rough, _):
    top, cut, letter, horse = _top(g, co), *(_metal_marks(g, co, c) for c in ("Red", "Green", "Blue"))

    def paint(col, rough, metal):
        col = g.mixc(horse, g.mixc(letter, g.mixc(cut, g.mixc(top, col, (0.018, 0.018, 0.019)), CUT), LETTER), PALE)
        rough = g.mixf(g.math("MAXIMUM", letter, horse), g.mixf(cut, g.mixf(top, rough, 0.50), 0.60), 0.45)
        return col, rough, g.mixf(cut, g.mixf(top, metal, 0.4), 0.0)
    return col, rough, _edges(g, co, m, 0.22), paint


def _blue_height(g, co):
    return g.math("ADD", g.math("MULTIPLY", _metal_marks(g, co, "Red"), -0.5), g.math("MULTIPLY", _metal_marks(g, co, "Green"), -0.15))


def _plain(strength):
    def extra(g, co, m, col, rough, _):
        return col, rough, _edges(g, co, m, strength), None
    return extra


def _star(g, co):
    """The ejector's star is bare steel, though its rod is blued."""
    at = marks.xyz(g, co)
    return g.ramp(at["Y"], mm(-2.6), mm(-2.5))


def _rod(g, co, m, col, rough, _):
    star = _star(g, co)

    def paint(col, rough, metal):
        return g.mixc(star, col, STEEL["base"]), g.mixf(star, rough, 0.36), metal
    return col, rough, _edges(g, co, m, 0.3), paint


def _rod_height(g, co):
    """The knurled head."""
    at, w = marks.xyz(g, co), marks.world(g, co)
    head = g.math("ADD", kit.band(g, w["Y"], Y(155.8), Y(163.2), mm(0.1)), kit.band(g, w["Y"], Y(170.6), Y(185.2), mm(0.1)))
    head = g.math("MULTIPLY", head, g.ramp(kit.radius(g, co), mm(2.1), mm(2.3)))
    return g.math("MULTIPLY", g.math("MULTIPLY", kit.knurl(g, g.math("ARCTAN2", at["Z"], at["X"]), w["Y"], 11, mm(1.3)), head), 0.35)


def _hammer_height(g, co):
    """Ribs across the top of the spur."""
    w, n = marks.world(g, co), marks.normal(g)
    ribs = g.ramp(g.math("COSINE", g.math("MULTIPLY", w["Y"], 2 * math.pi / mm(1.0))), -0.4, 0.6)
    on = g.math("MULTIPLY", kit.band(g, w["Y"], Y(507), Y(534), mm(0.3)), g.ramp(w["Z"], Z(50), Z(48)))
    return g.math("MULTIPLY", g.math("MULTIPLY", ribs, g.math("MULTIPLY", g.ramp(n["Z"], 0.55, 0.75), on)), 0.6)


def _points(g, co):
    w = marks.world(g, co)
    y = g.math("ADD", w["Y"], g.math("MULTIPLY", w["Z"], LEAN))
    return surfaces.diamonds(g, y, w["Z"], *CHEQUER)


def _wood(g, co, m, col, rough, _):
    field, groove = _both(g, co, markings.grip, "Green", 0.35), _both(g, co, markings.grip, "Blue", 0.35)
    points = _points(g, co)
    low = g.math("MULTIPLY", field, g.math("SUBTRACT", 1.0, g.ramp(points, 0.05, 0.45)))
    sunk = g.math("MAXIMUM", g.math("MULTIPLY", low, 0.28), g.math("MULTIPLY", groove, 0.7))
    rough = g.mixf(field, rough, 0.52)
    return g.mixc(sunk, col, DARK), g.mixf(sunk, rough, 0.75), _edges(g, co, m, 0.25, mm(0.8)), None


def _wood_height(g, co):
    raised = g.math("MULTIPLY", _both(g, co, markings.grip, "Green", 0.35), g.math("SUBTRACT", g.math("MULTIPLY", _points(g, co), 1.0), 0.8))
    return g.math("SUBTRACT", raised, g.math("MULTIPLY", _both(g, co, markings.grip, "Blue", 0.35), 0.8))


def _gold(g, co, m, col, rough, _):
    low = g.math("SUBTRACT", 1.0, _both(g, co, markings.grip, "Red", 0.8))
    return g.mixc(g.math("MULTIPLY", low, 0.45), col, (0.20, 0.11, 0.035)), g.mixf(low, rough, 0.45), _edges(g, co, m, 0.1), None


def _gold_height(g, co):
    return g.math("MULTIPLY", _both(g, co, markings.grip, "Red", 0.8), 0.5)


def _primer(g, co, r, soft=mm(0.05)):
    at = marks.xyz(g, co)
    return g.math("MULTIPLY", g.math("SUBTRACT", 1.0, g.ramp(kit.radius(g, co), r - soft, r + soft)), g.ramp(at["Y"], mm(-0.2), mm(-0.1)))


def _brass(g, co, m, col, rough, _):
    cap, ring = _primer(g, co, PRIMER_R), _primer(g, co, PRIMER_R + mm(0.2))
    col = g.mixc(cap, g.mixc(ring, col, DARK), NICKEL)
    return col, rough, _edges(g, co, m, 0.3), None


def _brass_height(g, co):
    return g.math("MULTIPLY", g.math("SUBTRACT", _primer(g, co, PRIMER_R + mm(0.2)), _primer(g, co, PRIMER_R)), -0.4)


EXTRAS = {"Blue": _blue, "Frame": _blue, "Rod": _rod, "Walnut": _wood, "Gold": _gold, "Brass": _brass,
          **{n: _plain(0.35) for n in ("Sight", "Bare", "Hammer", "Screw", "Copper")}}
HEIGHTS = {"Blue": _blue_height, "Frame": _blue_height, "Rod": _rod_height, "Hammer": _hammer_height, "Walnut": _wood_height, "Gold": _gold_height, "Brass": _brass_height}
PROPERTIES = (("Barrel", "marks"), ("Frame", "marks"), ("Barrel", "matt_top"), ("Frame", "matt_top"))


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, prop in PROPERTIES:
        bpy.data.objects[PREFIX + "_" + name][prop] = 1.0
