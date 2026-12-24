import bpy

from weapon_kit import shading as kit
from weapon_kit.engraving import Engraving

from . import markings
from .frame import PREFIX, Z, mm

FINISHES = {
    # charcoal rather than black, the upper a shade lighter than the rest
    "Polymer": dict(kit.FINISHES["Furniture"], base=(0.036, 0.036, 0.0375),
                    wear_col=(0.075, 0.074, 0.073)),
    "UpperPolymer": dict(kit.FINISHES["Furniture"], base=(0.047, 0.047, 0.0482),
                         wear_col=(0.090, 0.089, 0.089)),
    "Alloy": dict(kit.FINISHES["Steel"], base=(0.046, 0.046, 0.049), rough=(0.50, 0.64)),
    "Steel": kit.FINISHES["Steel"],
    "Parkerised": dict(kit.FINISHES["Blued"], base=(0.050, 0.048, 0.045)),
    "Carrier": dict(kit.FINISHES["Blued"], base=(0.155, 0.135, 0.105), rough=(0.42, 0.54), metal=0.6,
                    grime=0.3, micro="fine"),
    "Rubber": kit.FINISHES["Rubber"],
}
POLYMER, UPPER, ALLOY, STEEL, PARKERISED, CARRIER, RUBBER = (
    PREFIX + "_" + n for n in FINISHES)

ENGRAVING = Engraving(markings.decal, mm(15.8), Z(2000))
MARKED = ("Polymer", "Alloy")
RUB = {"Upper": 0.7, "Lower": 0.6, "Grip": 0.8, "Stock": 0.6, "WellPlate": 0.8, "CheekPiece": 0.7,
       "ButtPad": 0.8, "BurstHousing": 0.5, "BurstSelector": 0.8, "CockingLever": 1.0,
       "Trigger": 0.9, "Selector": 0.9, "MagCatch": 0.9, "Barrel": 0.4, "GrenadeRing": 0.9,
       "FlashHider": 0.9, "GuardF1": 0.8, "GuardG2": 0.7,
       "M68Mount": 0.6, "GrenadeSight": 0.7}
MARKINGS_ON = ("WellPlate", "Lower", "BurstHousing", "Stock")


def sources():
    return kit.sources(PREFIX, FINISHES, {n: ENGRAVING.paint for n in MARKED},
                       {n: ENGRAVING.height for n in MARKED})


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        ob = bpy.data.objects[PREFIX + "_" + name]
        ob["rub"] = rub
        if name in MARKINGS_ON:
            ob["markings"] = 1
