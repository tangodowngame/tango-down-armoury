import math

import bpy
from weapon_kit import markings as kit_markings
from weapon_kit import shading as kit
from weapon_kit import wear

from . import markings
from .frame import PREFIX, mm

# fine blasted black; the wear is a thin dark grey line along the edges
_BLACK = dict(kit.FINISHES["Blued"], base=(0.0205, 0.0205, 0.0198), rough=(0.52, 0.64), metal=0.2, wear_col=(0.17, 0.17, 0.168), wear_rough=0.40, wear=0.5, grime=0.5,
              peel=0.10, micro="fine")
FINISHES = {
    "Plates": _BLACK,
    "Steel": dict(_BLACK, base=(0.0165, 0.0166, 0.0168), rough=(0.46, 0.58)),
    "Barrel": dict(_BLACK, base=(0.0150, 0.0153, 0.0158), rough=(0.38, 0.50), metal=0.35),
    "Hider": dict(_BLACK, base=(0.0170, 0.0168, 0.0160), rough=(0.48, 0.60)),
    "Collar": dict(_BLACK, base=(0.0160, 0.0162, 0.0165), rough=(0.40, 0.52), metal=0.35),
    "Screws": dict(_BLACK, base=(0.0300, 0.0300, 0.0300), rough=(0.44, 0.56), metal=0.35),
    "Safety": dict(_BLACK, base=(0.0190, 0.0190, 0.0186)),
    "Bolt": dict(base=(0.46, 0.455, 0.44), rough=(0.24, 0.34), metal=1.0, wear_col=(0.56, 0.555, 0.54), wear_rough=0.22, wear=0.3, grime=0.7, peel=0.04, micro="fine"),
    "Rod": dict(base=(0.060, 0.060, 0.058), rough=(0.34, 0.46), metal=0.8, wear_col=(0.20, 0.20, 0.195), wear_rough=0.32, wear=0.4, grime=0.7, peel=0.05, micro="fine"),
    "Rubber": dict(kit.FINISHES["Rubber"], base=(0.0190, 0.0188, 0.0180), rough=(0.66, 0.80)),
    "Walnut": dict(base=(0.0840, 0.0322, 0.0172), rough=(0.48, 0.58), metal=0.0, wear_col=(0.100, 0.046, 0.026), wear_rough=0.54, wear=0.35, grime=0.5, peel=0.05),
}
PLATES, STEEL, BARREL, HIDER, COLLAR, SCREWS, SAFETY, BOLT, ROD, RUBBER, WOOD = (PREFIX + "_" + n for n in FINISHES)

RUB = {"Receiver": 0.5, "ScopeBase": 0.6, "Frame": 0.5, "Screws": 0.5, "Deflector": 0.6, "Barrel": 0.3, "BarrelCollar": 0.3, "FlashHider": 0.5, "Bolt": 0.5, "CockingHandle": 0.9,
       "TriggerHousing": 0.6, "Trigger": 0.9, "Safety": 0.8, "MagCatch": 0.8, "ButtPlate": 0.6, "ButtRods": 0.5, "ButtPad": 0.4, "Stock": 0.6, "CheekPiece": 0.5, "Forend": 0.6, "CheekCap": 0.5,
       "ForendScrews": 0.4, "ScopeRisers": 0.6}

DARK, FIGURE, PALE = (0.0250, 0.0090, 0.0052), (0.0480, 0.0175, 0.0095), (0.1220, 0.0510, 0.0280)


def _edges(level, share, reach=0.8):
    def extra(g, co, m, col, rough, worn):
        m["rub"] = wear.edges(g, co, m, mm(reach), level)
        return col, rough, g.math("MULTIPLY", m["rub"], share), None
    return extra


def _lettered(g, co, m, col, rough, worn):
    col, rough, worn, _ = _edges(0.55, 0.65, 0.9)(g, co, m, col, rough, worn)
    return markings.LETTERS.paint(g, co, m, col, rough, worn)


def _stretched(g, co, scale, freq, **kw):
    return g.noise(kit._stretched(g, co, scale), freq, **kw)


def _pores(g, co):
    """Short open pores, long along the rifle."""
    return g.ramp(_stretched(g, co, (1.0, 0.030, 1.0), 2300.0, detail=2.0), 0.54, 0.74)


def _walnut(g, co, m, col, rough, worn):
    def over(col, colour, much, how):
        return g.mixc(g.math("MULTIPLY", how, much), col, colour)
    # growth rings: a few long lines that bend slowly along the blank
    field = _stretched(g, co, (1.3, 0.15, 1.0), 13.0, detail=1.0, rough=0.35)
    rings = g.math("SINE", g.math("MULTIPLY", field, 96.0))
    streaks = _stretched(g, co, (1.0, 0.030, 1.0), 260.0, detail=3.0, distortion=0.3)
    broad = _stretched(g, co, (1.0, 0.16, 1.0), 26.0, detail=1.5)
    col = over(col, FIGURE, 0.55, g.ramp(broad, 0.40, 0.68))
    col = over(col, PALE, 0.30, g.ramp(broad, 0.46, 0.28))
    col = over(col, DARK, 0.36, g.math("MULTIPLY", g.ramp(rings, 0.76, 1.0), g.ramp(streaks, 0.20, 0.50)))
    col = over(col, PALE, 0.22, g.ramp(streaks, 0.48, 0.30))
    col = over(col, FIGURE, 0.45, g.ramp(streaks, 0.52, 0.72))
    col = over(col, DARK, 0.40, _pores(g, co))
    return over(col, FINISHES["Walnut"]["wear_col"], 0.6, worn), rough, 0.0, None


def _walnut_height(g, co):
    return g.math("MULTIPLY", _pores(g, co), -0.10)


def _threaded(g, co):
    """Fine turned lines round the collar."""
    y = kit_markings.xyz(g, co)["Y"]
    return g.math("MULTIPLY", g.math("SINE", g.math("MULTIPLY", y, 2 * math.pi / mm(2.0))), 0.35)


def _ribs(g, co):
    """Upright ribs over the front and the back of the safety's sides, with the dots between them left plain."""
    p, n = kit_markings.xyz(g, co), kit_markings.normal(g)
    ribs = g.math("SINE", g.math("MULTIPLY", p["Y"], 2 * math.pi / mm(1.5)))
    return g.math("MULTIPLY", g.math("MULTIPLY", ribs, g.ramp(g.math("ABSOLUTE", n["X"]), 0.8, 0.95)), g.math("MULTIPLY", g.ramp(p["Z"], -mm(0.6), mm(0.2)), 0.7))


EXTRAS = {n: _edges(0.55, 0.65) for n in ("Steel", "Barrel", "Hider", "Collar", "Screws")}
EXTRAS.update({"Plates": _lettered, "Safety": _lettered, "Walnut": _walnut})
HEIGHTS = {"Plates": markings.LETTERS.height, "Walnut": _walnut_height, "Collar": _threaded, "Safety": _ribs}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    for name in ("Receiver", "Safety"):
        bpy.data.objects[PREFIX + "_" + name]["markings"] = 1
