import math

import bpy
from weapon_kit import markings as kit_markings
from weapon_kit import shading as kit
from weapon_kit.ak import surfaces
from weapon_kit.engraving import Engraving

from . import markings
from .frame import PREFIX, RECEIVER, SELECTOR, Y, Z, mm

FINISHES = {
    "Steel": dict(surfaces.BLUED, base=(0.0135, 0.0137, 0.0146), rough=(0.40, 0.54)),
    "Blued": dict(surfaces.BLUED, base=(0.0145, 0.0148, 0.0158), rough=(0.43, 0.57), wear=0.7),
    "Pins": dict(surfaces.BLUED, base=(0.030, 0.030, 0.030), rough=(0.36, 0.50), metal=0.45, wear=0.6,
                 wear_col=(0.20, 0.197, 0.19)),
    # the bolt carrier is left bare
    "Bright": dict(kit.FINISHES["Blued"], base=(0.315, 0.300, 0.265), rough=(0.34, 0.46), metal=0.85, wear=0.5,
                   wear_col=(0.46, 0.45, 0.42), grime=0.9, peel=0.1, micro="fine"),
    "Wood": dict(base=(0.168, 0.0730, 0.0262), rough=(0.54, 0.64), metal=0.0, wear_col=(0.200, 0.100, 0.046),
                 wear_rough=0.62, wear=0.45, grime=0.6, peel=0.10),
    "Grip": dict(kit.FINISHES["Polymer"], base=(0.0135, 0.0133, 0.0130), rough=(0.42, 0.56), micro="fine", wear=0.45),
}
STEEL, BLUED, PINS, BRIGHT, WOOD, GRIP = (PREFIX + "_" + n for n in FINISHES)

ENGRAVING = Engraving(markings.decal("Receiver"), RECEIVER - mm(1.0), -1.0)
COVER_NUMBER = Engraving(markings.decal("TopCover"), RECEIVER - mm(2.0), -1.0)
CARRIER_NUMBER = Engraving(markings.decal("BoltCarrier"), mm(12.4), -1.0)
RUB = {"Receiver": 0.8, "Rivets": 0.6, "TopCover": 0.9, "CoverCatch": 0.9, "BoltCarrier": 0.8, "TriggerGuard": 0.9,
       "Trigger": 0.9, "MagCatch": 1.0, "Selector": 1.0, "SelectorAxle": 0.7, "Barrel": 0.4, "MuzzlePiece": 0.6,
       "GasBlock": 0.8, "SightPivot": 0.9, "SlingRing": 0.8, "GasTube": 0.6, "FrontSight": 0.7, "RearSightBlock": 0.6,
       "GasTubeLever": 0.9, "RearSightLeaf": 0.7, "RearSightSlider": 0.9, "RearSightNotch": 0.9, "GrenadeSight": 0.65,
       "HandguardLower": 0.7, "HandguardUpper": 0.7, "HandguardRing": 0.6, "HandguardCap": 0.6, "UpperFerrules": 0.6,
       "Grip": 0.8, "GripMount": 0.7, "StockHinge": 0.6, "StockButton": 0.8, "StockArms": 0.55, "StockRivets": 0.6,
       "ButtPlate": 0.7}
MARKED = ("Receiver", "TopCover", "BoltCarrier")

SWEEP = mm(88.0)  # from the selector's pivot to its tab
RIBS = (150.0, 235.0)  # the grip's ribbed rows
RIB = mm(2.76)


def _ramp_abs(g, x, wide, narrow):
    return g.ramp(g.math("ABSOLUTE", x), wide, narrow)


def _selector_path(g, co):
    """The arc the selector's tab has scraped on the receiver's right side."""
    p = kit_markings.xyz(g, co)
    y, z = (g.math("SUBTRACT", p[k], v) for k, v in zip("YZ", SELECTOR))
    r = g.math("SQRT", g.math("ADD", g.math("MULTIPLY", y, y), g.math("MULTIPLY", z, z)))
    arc = _ramp_abs(g, g.math("SUBTRACT", r, SWEEP), mm(1.7), mm(0.5))
    ends = g.math("MULTIPLY", g.ramp(p["Z"], SELECTOR[1] - mm(22), SELECTOR[1] - mm(18)),
                  g.ramp(p["Z"], SELECTOR[1] + mm(10), SELECTOR[1] + mm(7)))
    front = g.ramp(p["Y"], SELECTOR[0] - mm(60), SELECTOR[0] - mm(70))
    side = g.math("MULTIPLY", g.ramp(p["X"], -RECEIVER + mm(1), -RECEIVER + mm(0.6)), g.attr("markings"))
    scratches = g.ramp(g.noise(g.node("ShaderNodeCombineXYZ", {"X": r, "Y": g.math("MULTIPLY", p["Z"], 0.05)}).outputs[0],
                               3000.0, detail=3.0), 0.35, 0.65)
    out = g.math("MULTIPLY", g.math("MULTIPLY", arc, ends), g.math("MULTIPLY", front, side))
    return g.math("MULTIPLY", out, scratches)


def _real_edges(g, co):
    """Where wear may show on the top cover: not along its round back, which is tight enough to pass
    for an edge, only its lower edge, the bend at the rear and the port's rim."""
    p = kit_markings.xyz(g, co)
    low = g.ramp(p["Z"], Z(88), Z(92))
    bend = g.math("MULTIPLY", g.ramp(p["Y"], Y(271), Y(264)), 0.75)
    rim = g.math("MULTIPLY", g.math("MULTIPLY", g.ramp(p["Y"], Y(392), Y(396)), g.ramp(p["X"], -mm(5), -mm(8))),
                 g.ramp(p["Z"], Z(73), Z(76)))
    return g.mixf(g.attr("cover"), 1.0, g.math("MAXIMUM", low, g.math("MAXIMUM", bend, rim)))


def _steel(g, co, m, col, rough, wear):
    col, rough, wear = surfaces.worn(g, co, m, wear, col, rough)
    kept = _real_edges(g, co)
    wear, m["rub"] = g.math("MULTIPLY", wear, kept), g.math("MULTIPLY", m["rub"], kept)
    wear = g.math("MAXIMUM", wear, g.math("MULTIPLY", _selector_path(g, co), 0.45))
    col, rough, wear, stamps = ENGRAVING.paint(g, co, m, col, rough, wear)
    number = COVER_NUMBER.paint(g, co, m, col, rough, wear)[3]
    return col, rough, wear, lambda *c: number(*stamps(*c))


def _steel_height(g, co):
    return g.math("ADD", ENGRAVING.height(g, co), COVER_NUMBER.height(g, co))


def _plain(g, co, m, col, rough, wear):
    return (*surfaces.worn(g, co, m, wear, col, rough, bare=0.6, keen=1.0), None)


def _bright(g, co, m, col, rough, wear):
    """Bare steel drawn along its length, with the handle blued."""
    strokes = g.noise(kit._stretched(g, co, (1.0, 0.03, 1.0)), 1600.0, detail=3.0)
    dull = g.ramp(g.noise(kit._stretched(g, co, (1.0, 0.4, 1.0)), 40.0, detail=4.0), 0.40, 0.72)
    col = g.mixc(g.math("MULTIPLY", g.ramp(strokes, 0.35, 0.70), 0.35), col, (0.215, 0.203, 0.178))
    col = g.mixc(g.math("MULTIPLY", dull, 0.45), col, (0.185, 0.172, 0.146))
    rough = g.math("ADD", rough, g.math("MULTIPLY", dull, 0.10))
    handle = g.ramp(kit_markings.world(g, co)["X"], -mm(17.6), -mm(18.4))
    col = g.mixc(handle, col, FINISHES["Blued"]["base"])
    col, rough, wear, stamps = CARRIER_NUMBER.paint(g, co, m, col, rough, wear)

    def paint(col, rough, metal):
        col, rough, metal = stamps(col, rough, metal)
        return col, rough, g.math("MULTIPLY", metal, g.mixf(handle, 1.0, g.mixf(wear, 0.2, 1.0)))
    return col, rough, wear, paint


def _wood_lines(g, co):
    """Straight dark grain along the gun, a broad figure and fine pores."""
    x = kit_markings.xyz(g, co)
    drift = g.noise(kit._stretched(g, co, (1.0, 0.12, 1.0)), 34.0, detail=2.0)
    ring = g.math("ADD", g.math("ADD", x["Z"], g.math("MULTIPLY", x["X"], 0.55)), g.math("MULTIPLY", drift, mm(13)))
    rings = g.math("SINE", g.math("MULTIPLY", ring, 2 * math.pi / mm(3.1)))
    lines = g.noise(kit._stretched(g, co, (1.0, 0.018, 1.0)), 620.0, detail=4.0, distortion=0.3)
    pores = g.noise(kit._stretched(g, co, (1.0, 0.028, 1.0)), 2300.0, detail=2.0)
    return rings, lines, pores


def _wood(g, co, m, col, rough, wear):
    rings, lines, pores = _wood_lines(g, co)

    def over(col, colour, much, how):
        return g.mixc(g.math("MULTIPLY", how, much), col, colour)
    patch = g.ramp(g.noise(kit._stretched(g, co, (1.0, 0.25, 1.0)), 38.0, detail=2.0), 0.36, 0.64)
    col = over(col, (0.044, 0.0165, 0.0068), 0.74, g.math("MULTIPLY", g.ramp(rings, 0.10, 0.95), g.math("ADD", 0.35, g.math("MULTIPLY", patch, 0.65))))
    col = over(col, (0.038, 0.0142, 0.0060), 0.72, g.ramp(lines, 0.50, 0.68))
    col = over(col, (0.205, 0.0980, 0.0420), 0.35, g.ramp(lines, 0.46, 0.30))
    col = over(col, (0.034, 0.0130, 0.0060), 0.50, g.ramp(pores, 0.56, 0.72))
    col = over(col, (0.055, 0.0230, 0.0105), 0.45, g.ramp(g.noise(co, 15.0, detail=3.0), 0.50, 0.74))
    dents = g.ramp(g.noise(kit._stretched(g, co, (1.0, 0.4, 1.0)), 120.0, detail=3.0, rough=0.6), 0.67, 0.74)
    col = over(col, (0.040, 0.0170, 0.0085), 0.25, dents)
    return over(col, FINISHES["Wood"]["wear_col"], 0.8, wear), g.mixf(dents, rough, 0.72), 0.0, None


def _wood_height(g, co):
    _, lines, pores = _wood_lines(g, co)
    return g.math("MULTIPLY", g.math("ADD", g.ramp(pores, 0.52, 0.72), g.math("MULTIPLY", g.ramp(lines, 0.5, 0.7), 0.5)), -0.12)


def _ribs(g, co):
    """The grip's cross ribs on its two flat sides, inside a plain border: 1 on a rib, 0 in a groove."""
    p, n = kit_markings.xyz(g, co), kit_markings.normal(g)
    lean = g.math("ADD", p["Z"], g.math("MULTIPLY", p["Y"], 0.03))
    wave = g.math("SINE", g.math("MULTIPLY", lean, 2 * math.pi / RIB))
    rib = g.ramp(wave, -0.45, 0.15)
    flat = g.ramp(g.math("ABSOLUTE", n["X"]), 0.90, 0.955)
    rows = g.math("MULTIPLY", g.ramp(p["Z"], Z(RIBS[0]), Z(RIBS[0] + 0.6)), g.ramp(p["Z"], Z(RIBS[1]), Z(RIBS[1] - 0.6)))
    return g.mixf(g.math("MULTIPLY", flat, rows), 1.0, rib)


def _grip(g, co, m, col, rough, wear):
    rib = _ribs(g, co)
    col = g.mixc(rib, (0.0045, 0.0044, 0.0043), col)
    return col, g.mixf(rib, 0.72, rough), g.math("MULTIPLY", wear, rib), None


def _grip_height(g, co):
    return g.math("MULTIPLY", _ribs(g, co), 1.9)


EXTRAS = {"Steel": _steel, "Blued": _plain, "Pins": _plain, "Bright": _bright, "Wood": _wood, "Grip": _grip}
HEIGHTS = {"Steel": _steel_height, "Bright": CARRIER_NUMBER.height, "Wood": _wood_height, "Grip": _grip_height}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    for name in MARKED:
        bpy.data.objects[PREFIX + "_" + name]["markings"] = 1
    bpy.data.objects[PREFIX + "_TopCover"]["cover"] = 1
