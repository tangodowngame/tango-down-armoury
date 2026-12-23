from weapon_kit import shading as kit
from weapon_kit.hk_rifle import marks, surfaces

from . import markings
from .frame import PREFIX, mm

FINISHES = surfaces.finishes(kit.FINISHES["Furniture"], butt=(0.018, 0.018, 0.018))
STEEL, BLUED, FURNITURE, CARRIER, BUTT = (PREFIX + "_" + n for n in FINISHES)

ENGRAVING = marks.Engraving(markings.decal, mm(12.0), markings.RED_BELOW, red=(0.36, 0.030, 0.018))
EXTRAS = {n: ENGRAVING.paint for n in ("Steel", "Furniture")}
HEIGHTS = {n: ENGRAVING.height for n in ("Steel", "Furniture")}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    surfaces.set_properties(PREFIX)
