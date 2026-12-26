import bpy
from weapon_kit import shading as kit
from weapon_kit.engraving import Engraving
from weapon_kit.laminate import Colours, Laminate
from weapon_kit.laminate import SPEC as LAMINATE
from weapon_kit.val import sizes, surfaces

from . import markings
from .frame import PREFIX, mm

# birch veneers under a reddish brown varnish gone dull
WOOD_COLOURS = Colours(dark=(0.137, 0.036, 0.0062), glue=(0.046, 0.0145, 0.0050), line=(0.200, 0.060, 0.0085),
                       pale=(0.390, 0.147, 0.0240), pore=(0.090, 0.030, 0.0100), cross=(0.100, 0.033, 0.0100),
                       stain=(0.190, 0.052, 0.0140), dent=(0.100, 0.044, 0.0200))
LAYERS = Laminate(ply=mm(1.1), colours=WOOD_COLOURS)

FINISHES = {
    **surfaces.FINISHES,
    # this rifle's plastic is greyer than the Val's
    "Pebble": dict(surfaces.FINISHES["Pebble"], base=(0.0250, 0.0245, 0.0235), wear_col=(0.066, 0.064, 0.060)),
    "Wood": dict(LAMINATE, base=(0.300, 0.096, 0.0125), wear_col=(0.340, 0.155, 0.045), wear=0.40),
    "Rubber": kit.FINISHES["Rubber"],
}
STEEL, GLOSS, CHEQUER, PEBBLE, BRIGHT, WOOD, RUBBER = (PREFIX + "_" + n for n in FINISHES)

ENGRAVING = Engraving(markings.decal, sizes.RIGHT - mm(0.4), sizes.Z(900), white=(0.42, 0.41, 0.39))
RUB = {**surfaces.RUB, "Stock": 0.8, "ButtPad": 0.6, "StockBracket": 0.8, "GripFrame": 0.7, "StockPins": 0.3,
       "ButtSwivel": 0.9}

EXTRAS = {**surfaces.EXTRAS, "Steel": ENGRAVING.paint, "Wood": LAYERS.paint}
HEIGHTS = {**surfaces.HEIGHTS, "Steel": ENGRAVING.height, "Wood": LAYERS.height}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    bpy.data.objects[PREFIX + "_Receiver"]["markings"] = 1
