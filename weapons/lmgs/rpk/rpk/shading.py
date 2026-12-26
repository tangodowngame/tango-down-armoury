import bpy
from weapon_kit import markings as kit_markings
from weapon_kit import shading as kit
from weapon_kit.ak import surfaces
from weapon_kit.engraving import Engraving
from weapon_kit.laminate import Laminate, spec

from . import markings
from .frame import PREFIX, RECEIVER, SELECTOR, Y, Z, mm

TINT, PALER = (0.80, 0.70, 0.66), (0.98, 0.88, 0.80)
FINISHES = {
    "Steel": dict(surfaces.BLUED, base=(0.0160, 0.0164, 0.0174), rough=(0.42, 0.56)),
    "Blued": dict(surfaces.BLUED, base=(0.0155, 0.0158, 0.0168), rough=(0.44, 0.58), wear=0.7),
    "Carrier": dict(surfaces.BLUED, base=(0.052, 0.051, 0.049), rough=(0.34, 0.48), metal=0.55, wear=0.8,
                    wear_col=(0.30, 0.295, 0.28)),
    "Wood": spec(TINT),
    "Upper": spec(PALER),
    "Grip": spec(PALER),
}
STEEL, BLUED, CARRIER, WOOD, UPPER, GRIP = (PREFIX + "_" + n for n in FINISHES)

ENGRAVING = Engraving(markings.decal, RECEIVER - mm(2.0), Z(500))
RUB = {"Receiver": 0.8, "TopCover": 0.9, "Selector": 1.0, "SelectorAxle": 1.0, "Trigger": 0.9, "TriggerGuard": 0.9,
       "MagCatch": 1.0, "BoltCarrier": 0.9, "MuzzleNut": 0.9, "Barrel": 0.4, "GasBlock": 0.7, "GasTube": 0.7,
       "BarrelBand": 0.8, "FrontSight": 0.9, "RearSightLeaf": 0.7, "RearSightSlider": 0.9, "RearSightWindage": 0.9,
       "RearSightBlock": 0.7, "GasTubeLever": 0.9, "ButtPlate": 1.0, "HandguardCap": 0.9, "HandguardRing": 0.8,
       "UpperFerrules": 0.8, "Rivets": 1.0, "Stock": 0.8, "Grip": 0.8, "HandguardLower": 0.8, "HandguardUpper": 0.7,
       "Tang": 0.35, "SlingLoop": 0.8}

SWEEP = mm(90.2)  # from the selector's pivot to the dents its tab drops into


def _selector_path(g, co):
    """The arc the selector's tab has scraped on the receiver's right side."""
    p = kit_markings.xyz(g, co)
    y, z = (g.math("SUBTRACT", p[k], v) for k, v in zip("YZ", SELECTOR))
    r = g.math("SQRT", g.math("ADD", g.math("MULTIPLY", y, y), g.math("MULTIPLY", z, z)))
    arc = g.ramp(g.math("ABSOLUTE", g.math("SUBTRACT", r, SWEEP)), mm(1.7), mm(0.5))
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
    low = g.ramp(p["Z"], Z(74), Z(79))
    bend = g.math("MULTIPLY", g.ramp(p["Y"], Y(1278), Y(1287)), 0.75)
    rim = g.math("MULTIPLY", g.math("MULTIPLY", g.ramp(p["Y"], Y(1072), Y(1067)), g.ramp(p["X"], -mm(5), -mm(8))),
                 g.ramp(p["Z"], Z(49), Z(52)))
    kept = g.math("MAXIMUM", low, g.math("MAXIMUM", bend, rim))
    return g.mixf(g.attr("cover"), 1.0, kept)


def _steel(g, co, m, col, rough, wear):
    col, rough, wear = surfaces.worn(g, co, m, wear, col, rough)
    kept = _real_edges(g, co)
    wear, m["rub"] = g.math("MULTIPLY", wear, kept), g.math("MULTIPLY", m["rub"], kept)
    wear = g.math("MAXIMUM", wear, g.math("MULTIPLY", _selector_path(g, co), 0.45))
    return ENGRAVING.paint(g, co, m, col, rough, wear)


def _plain(g, co, m, col, rough, wear):
    return (*surfaces.worn(g, co, m, wear, col, rough, bare=0.6, keen=1.0), None)


_wood, _upper, _grip = Laminate(tint=TINT), Laminate(ply=mm(1.9), tint=PALER), Laminate(tint=PALER, turn=-76.0)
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
