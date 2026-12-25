import bpy
from weapon_kit import markings as kit_markings
from weapon_kit import shading as kit
from weapon_kit.ak import surfaces
from weapon_kit.engraving import Engraving

from . import markings
from .frame import PREFIX, RECEIVER, SELECTOR, Y, Z, mm

BIRCH = surfaces.BIRCH
FINISHES = {
    "Steel": surfaces.BLUED,
    "Blued": dict(surfaces.BLUED, base=(0.0170, 0.0172, 0.0180), rough=(0.44, 0.58), wear=0.7),
    "Carrier": dict(surfaces.BLUED, base=(0.052, 0.051, 0.049), rough=(0.34, 0.48), metal=0.55, wear=0.8,
                    wear_col=(0.30, 0.295, 0.28)),
    "Wood": BIRCH,
    "Upper": dict(BIRCH, base=(0.041, 0.0142, 0.0090)),
    "Grip": dict(BIRCH, base=(0.056, 0.0215, 0.0102), rough=(0.48, 0.60)),
}
STEEL, BLUED, CARRIER, WOOD, UPPER, GRIP = (PREFIX + "_" + n for n in FINISHES)

ENGRAVING = Engraving(markings.decal, RECEIVER - mm(2.0), Z(500))
RUB = {"Receiver": 0.9, "TopCover": 0.9, "Selector": 1.0, "SelectorAxle": 1.0, "Trigger": 0.9, "TriggerGuard": 0.9,
       "MagCatch": 1.0, "BoltCarrier": 0.9, "MuzzleNut": 0.9, "Barrel": 0.4, "GasBlock": 0.7, "GasTube": 0.7,
       "FrontSight": 0.9, "RearSightLeaf": 0.7, "RearSightSlider": 0.9, "RearSightBlock": 0.7, "GasTubeLever": 0.9,
       "ButtPlate": 1.0, "HandguardCap": 0.9, "HandguardRing": 0.8, "UpperFerrules": 0.8, "ReceiverPins": 1.0,
       "Stock": 0.9, "Grip": 0.9, "HandguardLower": 0.9, "HandguardUpper": 0.8, "Tang": 0.8}


SWEEP = mm(90.2)  # from the selector's pivot to the dents its tab drops into


def _selector_path(g, co):
    """The arc the selector's tab has scraped on the receiver's right side."""
    p = kit_markings.xyz(g, co)
    y, z = (g.math("SUBTRACT", p[k], v) for k, v in zip("YZ", SELECTOR))
    r = g.math("SQRT", g.math("ADD", g.math("MULTIPLY", y, y), g.math("MULTIPLY", z, z)))
    arc = g.ramp(g.math("ABSOLUTE", g.math("SUBTRACT", r, SWEEP)), mm(1.7), mm(0.5))
    ends = g.math("MULTIPLY", g.ramp(p["Z"], Z(182), Z(172)), g.ramp(p["Z"], Z(108), Z(114)))
    front = g.ramp(p["Y"], SELECTOR[0] - mm(60), SELECTOR[0] - mm(70))
    side = g.math("MULTIPLY", g.ramp(p["X"], -RECEIVER + mm(1), -RECEIVER + mm(0.6)), g.attr("markings"))
    scratches = g.ramp(g.noise(g.node("ShaderNodeCombineXYZ", {"X": r, "Y": g.math("MULTIPLY", p["Z"], 0.05)}).outputs[0],
                               3000.0, detail=3.0), 0.35, 0.65)
    out = g.math("MULTIPLY", g.math("MULTIPLY", arc, ends), g.math("MULTIPLY", front, side))
    return g.math("MULTIPLY", out, scratches)


def _real_edges(g, co):
    """Where wear may show. Not along the top cover's round back, which is tight enough to pass for
    an edge: only its lower edge, the bend at the rear and the port's rim. Nor on the floor of the
    receiver's milled cuts, where the wall is so thin that the magazine well's corners show through."""
    p = kit_markings.xyz(g, co)
    low = g.ramp(p["Z"], Z(82), Z(90))
    bend = g.math("MULTIPLY", g.ramp(p["Y"], Y(626), Y(612)), 0.75)
    rim = g.math("MULTIPLY", g.math("MULTIPLY", g.ramp(p["Y"], Y(893), Y(899)), g.ramp(p["X"], -mm(5), -mm(8))),
                 g.ramp(p["Z"], Z(49), Z(53)))
    kept = g.math("MAXIMUM", low, g.math("MAXIMUM", bend, rim))
    out = g.ramp(g.math("ABSOLUTE", p["X"]), RECEIVER - mm(3.3), RECEIVER - mm(2.6))
    return g.math("MULTIPLY", g.mixf(g.attr("cover"), 1.0, kept), g.mixf(g.attr("markings"), 1.0, out))


def _steel(g, co, m, col, rough, wear):
    col, rough, wear = surfaces.worn(g, co, m, wear, col, rough)
    kept = _real_edges(g, co)
    wear, m["rub"] = g.math("MULTIPLY", wear, kept), g.math("MULTIPLY", m["rub"], kept)
    wear = g.math("MAXIMUM", wear, g.math("MULTIPLY", _selector_path(g, co), 0.45))
    return ENGRAVING.paint(g, co, m, col, rough, wear)


def _plain(g, co, m, col, rough, wear):
    return (*surfaces.worn(g, co, m, wear, col, rough, bare=0.6, keen=1.0), None)


_wood = surfaces.Birch()
_upper = surfaces.Birch(dark=(0.030, 0.0085, 0.0052), pale=(0.125, 0.058, 0.032), bare=0.40)
_grip = surfaces.Birch(dark=(0.034, 0.0125, 0.0066), pale=(0.175, 0.080, 0.032), bare=0.35, turn=74.0)
EXTRAS = {"Steel": _steel, "Blued": _plain, "Wood": _wood.paint, "Upper": _upper.paint, "Grip": _grip.paint}
HEIGHTS = {"Steel": ENGRAVING.height, "Wood": _wood.height, "Upper": _upper.height, "Grip": _grip.height}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    bpy.data.objects[PREFIX + "_Receiver"]["markings"] = 1
    bpy.data.objects[PREFIX + "_TopCover"]["cover"] = 1
