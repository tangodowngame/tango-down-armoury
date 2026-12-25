import bpy
from weapon_kit import shading as kit
from weapon_kit.engraving import Engraving

from . import markings
from .frame import K, PREFIX, mm

FINISHES = {
    "Polymer": dict(kit.FINISHES["Furniture"], base=(0.0205, 0.0208, 0.0215), rough=(0.56, 0.70),
                    wear=0.45),
    "Steel": dict(kit.FINISHES["Blued"], base=(0.030, 0.0305, 0.0315)),
    "Phosphate": dict(kit.FINISHES["Blued"], base=(0.066, 0.070, 0.064), rough=(0.50, 0.64),
                      metal=0.35, wear=0.45),
    "Alloy": dict(kit.FINISHES["Cerakote"], base=(0.023, 0.023, 0.0245), rough=(0.48, 0.62)),
    "Rubber": kit.FINISHES["Rubber"],
    "Lens": dict(kit.FINISHES["Lens"], base=(0.012, 0.020, 0.030)),
}
POLYMER, STEEL, CARRIER, ALLOY, RUBBER, LENS = (PREFIX + "_" + n for n in FINISHES)

ENGRAVING = Engraving(markings.decal, mm(20.0), K.Z(511), white=(0.42, 0.41, 0.39),
                      red=(0.36, 0.030, 0.018))
RUB = {"Receiver": 0.5, "MagWell": 0.6, "TriggerHousing": 0.6, "Selector": 0.9, "SelectorRight": 0.9,
       "Trigger": 0.9, "MagRelease": 0.9, "ChargingHandle": 1.0, "BoltCarrier": 0.7,
       "Handguard": 0.7, "HandguardC": 0.7, "FlashHider": 0.9, "FlashHiderC": 0.9,
       "Barrel": 0.4, "BarrelC": 0.4, "CarryHandle": 0.7, "RailHandle": 0.8, "Rail": 0.9, "FrontSight": 0.7,
       "RearSight": 0.6, "Stock": 0.6, "StockC": 0.6, "ButtPad": 0.7, "ButtPadC": 0.7,
       "SlingMount": 0.8, "SlingMountC": 0.8}
MARKED = ("Receiver", "TriggerHousing", "Selector", "SelectorRight")


def sources():
    return kit.sources(PREFIX, FINISHES, {"Polymer": ENGRAVING.paint},
                       {"Polymer": ENGRAVING.height})


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    for name in MARKED:
        bpy.data.objects[PREFIX + "_" + name]["markings"] = 1
