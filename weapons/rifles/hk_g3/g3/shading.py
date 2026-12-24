import bpy

from weapon_kit import shading as kit
from weapon_kit.hk_rifle import marks, surfaces

from . import markings
from .frame import mm

PREFIX = "G3A3"
GREEN = (0.068, 0.066, 0.045)
WORN_GREEN = (0.115, 0.110, 0.080)
FINISHES = surfaces.finishes(dict(kit.FINISHES["Furniture"], base=GREEN, wear_col=WORN_GREEN),
                             butt=(0.055, 0.054, 0.039))
FINISHES["Rubber"] = kit.FINISHES["Rubber"]
STEEL, BLUED, FURNITURE, CARRIER, BUTT, RUBBER = (PREFIX + "_" + n for n in FINISHES)

ENGRAVING = marks.Engraving(markings.decal, mm(12.0), markings.RED_BELOW)
EXTRAS = {"Steel": ENGRAVING.paint}
HEIGHTS = {"Steel": ENGRAVING.height}

RUB = {"SlideCap": 0.5, "SlideStock": 0.8, "SlideLever": 0.9, "SlideSling": 0.6,
       "ScopeMount": 0.5}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    surfaces.set_properties(PREFIX)
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
