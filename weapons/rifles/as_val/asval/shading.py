import bpy
from weapon_kit import shading as kit
from weapon_kit.engraving import Engraving
from weapon_kit.val import sizes, surfaces

from . import markings
from .frame import PREFIX, mm

FINISHES = surfaces.FINISHES
STEEL, GLOSS, CHEQUER, PEBBLE, BRIGHT = (PREFIX + "_" + n for n in FINISHES)

ENGRAVING = Engraving(markings.decal, sizes.RIGHT - mm(0.4), sizes.Z(900), white=(0.42, 0.41, 0.39))
RUB = {**surfaces.RUB, "GripFrame": 0.7, "Grip": 0.8, "StockBracket": 0.9, "HingePin": 0.9, "SlingLoop": 1.0,
       "Stock": 1.0, "CrossPlate": 1.0, "ButtPlate": 1.0}

EXTRAS = {**surfaces.EXTRAS, "Steel": ENGRAVING.paint}
HEIGHTS = {**surfaces.HEIGHTS, "Steel": ENGRAVING.height}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    bpy.data.objects[PREFIX + "_Receiver"]["markings"] = 1
