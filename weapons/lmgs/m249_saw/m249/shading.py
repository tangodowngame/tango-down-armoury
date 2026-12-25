import bpy
from weapon_kit import shading as kit
from weapon_kit.engraving import Engraving

from . import markings
from .frame import PREFIX, mm

FINISHES = {
    "Phosphate": dict(kit.FINISHES["Blued"], base=(0.031, 0.0308, 0.0295), rough=(0.52, 0.66), metal=0.25,
                      wear_col=(0.17, 0.168, 0.16), wear=0.5),
    "BarrelSteel": dict(kit.FINISHES["Blued"], base=(0.0275, 0.0262, 0.0250), rough=(0.48, 0.62), metal=0.35,
                        wear_col=(0.18, 0.175, 0.165), wear=0.45),
    "Housing": dict(kit.FINISHES["Cerakote"], base=(0.0165, 0.0168, 0.0178), rough=(0.50, 0.64)),
    "Polymer": dict(kit.FINISHES["Furniture"], base=(0.0125, 0.0127, 0.0137), rough=(0.42, 0.56), wear=0.45),
    "Rubber": dict(kit.FINISHES["Rubber"], base=(0.016, 0.0165, 0.018), rough=(0.62, 0.76)),
    "WornSteel": dict(kit.FINISHES["Blued"], base=(0.034, 0.033, 0.031), rough=(0.42, 0.56), metal=0.55, wear=0.8),
    "BoltSteel": dict(kit.FINISHES["Blued"], base=(0.060, 0.059, 0.057), rough=(0.34, 0.48), metal=0.8, wear=0.6),
}
STEEL, BARREL, HOUSING, POLYMER, RUBBER, WORN, BRIGHT = (PREFIX + "_" + n for n in FINISHES)

ENGRAVING = Engraving(markings.decal, mm(17.0), -1.0)
RUB = {"Receiver": 0.6, "FeedCover": 0.6, "FeedTray": 0.9, "Pins": 0.8, "CoverFittings": 0.8, "RearSight": 0.7,
       "ChargingHandle": 1.0, "Bolt": 0.7, "PortCover": 0.8, "FeedPawls": 0.6, "TriggerHousing": 0.5, "Grip": 0.6,
       "Trigger": 0.9, "Safety": 0.9, "Stock": 0.6, "ButtPlate": 0.9, "Handguard": 0.7, "GasCylinder": 0.6,
       "Barrel": 0.4, "FlashHider": 0.8, "GasBlock": 0.5, "FrontSight": 0.7, "ShieldArm": 0.6, "HeatShield": 0.6,
       "CarryHandle": 0.7, "CarryGrip": 0.6}
MARKED = ("Receiver", "TriggerHousing")


def sources():
    return kit.sources(PREFIX, FINISHES, {"Phosphate": ENGRAVING.paint, "Housing": ENGRAVING.paint},
                       {"Phosphate": ENGRAVING.height, "Housing": ENGRAVING.height})


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    for name in MARKED:
        bpy.data.objects[PREFIX + "_" + name]["markings"] = 1
