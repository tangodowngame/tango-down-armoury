import math

import bpy
from weapon_kit import markings as kit_markings
from weapon_kit import shading as kit
from weapon_kit.engraving import Engraving

from . import markings
from .frame import PREFIX, RECEIVER, Y, Z, mm

WOOD_SPEC = dict(base=(0.104, 0.0365, 0.0150), rough=(0.52, 0.62), metal=0.0,
                 wear_col=(0.165, 0.085, 0.042), wear_rough=0.6, wear=0.45, grime=0.5, peel=0.10)
FINISHES = {
    "Steel": dict(kit.FINISHES["Steel"], base=(0.0165, 0.017, 0.0183), rough=(0.42, 0.56), wear=0.75),
    "Phosphate": dict(kit.FINISHES["Blued"], base=(0.0165, 0.0168, 0.0178), rough=(0.50, 0.64), metal=0.3,
                      wear=0.5),
    "Carrier": dict(base=(0.225, 0.218, 0.195), rough=(0.36, 0.50), metal=0.75, wear_col=(0.42, 0.41, 0.39),
                    wear_rough=0.28, wear=0.6, grime=0.9, peel=0.15, micro="mottle"),
    "Wood": WOOD_SPEC,
    "Leather": dict(base=(0.050, 0.026, 0.020), rough=(0.50, 0.66), metal=0.0, wear_col=(0.085, 0.050, 0.038),
                    wear_rough=0.5, wear=0.5, grime=0.6, peel=0.9, micro="stipple"),
    "Rubber": kit.FINISHES["Rubber"],
}
STEEL, PHOSPHATE, CARRIER, WOOD, LEATHER, RUBBER = (PREFIX + "_" + n for n in FINISHES)

ENGRAVING = Engraving(markings.decal, RECEIVER - mm(2.4), Z(400))
RUB = {"Receiver": 0.7, "TopCover": 0.8, "CoverLatch": 0.8, "Safety": 1.0, "SafetyAxle": 0.8, "Trigger": 0.9,
       "TriggerGuard": 0.8, "MagCatch": 1.0, "BoltCarrier": 0.8, "FlashHider": 0.9, "Barrel": 0.4,
       "GasBlock": 0.7, "GasTube": 0.6, "FrontSight": 0.9, "RearSightLeaf": 0.7, "RearSightSlider": 0.9,
       "RearSightBase": 0.6, "HandguardShoe": 0.7, "HandguardCap": 0.7, "CapRing": 0.6, "CheekClamp": 0.8,
       "Handguard": 0.8, "Stock": 0.9, "CheekSaddle": 0.7, "CheekPad": 0.7, "ButtPlate": 0.6}

PLY = mm(1.7)


def _plies(g, co):
    """The veneers lie flat to the rifle's sides, so a curve cut through them shows them as lines
    and a flat side as broad figure where it wanders from one veneer into the next."""
    x = kit_markings.xyz(g, co)["X"]
    slow = g.noise(kit._stretched(g, co, (1.0, 0.30, 1.0)), 24.0, detail=2.0, rough=0.5)
    fine = g.noise(kit._stretched(g, co, (1.0, 0.08, 1.0)), 260.0, detail=2.0)
    shift = g.math("ADD", g.math("MULTIPLY", g.math("SUBTRACT", slow, 0.5), mm(4.2)),
                   g.math("MULTIPLY", g.math("SUBTRACT", fine, 0.5), mm(0.5)))
    return g.math("MULTIPLY", g.math("ADD", x, shift), math.pi / PLY)


def _layers(g, co):
    phase = _plies(g, co)
    wave = g.math("SINE", phase)
    dark = g.ramp(wave, -0.15, 0.55)
    # the glue between two veneers
    glue = g.ramp(g.math("ABSOLUTE", wave), 0.30, 0.05)
    return dark, glue


def _grain(g, co):
    long = g.noise(kit._stretched(g, co, (1.0, 0.030, 1.0)), 420.0, detail=4.0, distortion=0.6)
    pores = g.noise(kit._stretched(g, co, (1.0, 0.020, 1.0)), 1900.0, detail=3.0)
    # the veneers between run the other way
    cross = g.noise(kit._stretched(g, co, (1.0, 1.0, 0.030)), 900.0, detail=3.0)
    return long, pores, cross


def _wood(g, co, m, col, rough, wear):
    dark, glue = _layers(g, co)
    long, pores, cross = _grain(g, co)
    col = g.mixc(g.math("MULTIPLY", dark, 0.78), col, (0.046, 0.0155, 0.0072))
    col = g.mixc(g.math("MULTIPLY", glue, 0.55), col, (0.024, 0.0090, 0.0050))
    along = g.math("MULTIPLY", g.ramp(long, 0.42, 0.68), g.math("SUBTRACT", 1.0, dark))
    col = g.mixc(g.math("MULTIPLY", along, 0.45), col, (0.066, 0.023, 0.0098))
    col = g.mixc(g.math("MULTIPLY", g.ramp(long, 0.50, 0.30), 0.28), col, (0.165, 0.068, 0.028))
    col = g.mixc(g.math("MULTIPLY", g.ramp(pores, 0.54, 0.74), 0.40), col, (0.030, 0.0115, 0.0060))
    col = g.mixc(g.math("MULTIPLY", g.math("MULTIPLY", g.ramp(cross, 0.52, 0.72), dark), 0.35), col,
                 (0.034, 0.0125, 0.0064))
    stain = g.ramp(g.noise(co, 14.0, detail=3.0), 0.46, 0.72)
    col = g.mixc(g.math("MULTIPLY", stain, 0.40), col, (0.052, 0.0190, 0.0088))
    dents = g.ramp(g.noise(kit._stretched(g, co, (1.0, 0.45, 1.0)), 120.0, detail=3.0, rough=0.6), 0.66, 0.73)
    col = g.mixc(g.math("MULTIPLY", dents, 0.45), col, (0.034, 0.0160, 0.0095))
    rough = g.mixf(dents, rough, 0.70)
    col = g.mixc(g.math("MULTIPLY", wear, 0.85), col, WOOD_SPEC["wear_col"])
    return col, rough, 0.0, None


def _wood_height(g, co):
    dark, glue = _layers(g, co)
    _, pores, _ = _grain(g, co)
    return g.math("ADD", g.math("MULTIPLY", pores, -0.10), g.math("MULTIPLY", glue, -0.10))


def _leather(g, co, m, col, rough, wear):
    folds = g.noise(kit._stretched(g, co, (1.0, 0.5, 1.0)), 60.0, detail=5.0, distortion=1.0)
    col = g.mixc(g.math("MULTIPLY", g.ramp(folds, 0.52, 0.72), 0.5), col, (0.026, 0.0135, 0.0105))
    return col, g.mixf(g.ramp(folds, 0.5, 0.7), rough, 0.68), wear, None


def _leather_height(g, co):
    cells = g.node("ShaderNodeTexVoronoi", {"Vector": co, "Scale": 1300.0}, feature="F1").outputs["Distance"]
    folds = g.noise(kit._stretched(g, co, (1.0, 0.5, 1.0)), 60.0, detail=5.0, distortion=1.0)
    return g.math("ADD", g.math("MULTIPLY", cells, -0.35), g.math("MULTIPLY", folds, 1.2))


EXTRAS = {"Steel": ENGRAVING.paint, "Wood": _wood, "Leather": _leather}
HEIGHTS = {"Steel": ENGRAVING.height, "Wood": _wood_height, "Leather": _leather_height}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    bpy.data.objects[PREFIX + "_Receiver"]["markings"] = 1
