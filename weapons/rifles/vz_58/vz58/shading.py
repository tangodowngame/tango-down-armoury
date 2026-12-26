import bpy
from weapon_kit import shading as kit
from weapon_kit.ak import surfaces
from weapon_kit.engraving import Engraving

from . import chips, markings
from .frame import PREFIX, mm

FINISHES = {
    # black enamel over phosphate, worn to the steel along its edges
    "Steel": dict(surfaces.BLUED, base=(0.0165, 0.0170, 0.0185), rough=(0.40, 0.54), metal=0.0, wear=0.70),
    "Barrel": dict(surfaces.BLUED, base=(0.0185, 0.0188, 0.0198), rough=(0.44, 0.57), metal=0.15, wear=0.65),
    "Carrier": dict(surfaces.BLUED, base=(0.025, 0.0253, 0.0262), rough=(0.36, 0.50), metal=0.45, wear=0.85, wear_col=(0.28, 0.275, 0.265)),
    "Wood": chips.SPEC,
    "Grip": dict(chips.SPEC, base=(0.066, 0.0225, 0.0110)),
}
STEEL, BARREL, CARRIER, WOOD, GRIP = (PREFIX + "_" + n for n in FINISHES)

ENGRAVING = Engraving(markings.decal, mm(12.4), -1.0)
RUB = {"Receiver": 0.9, "ReceiverPins": 1.0, "TakedownPin": 1.0, "TopCover": 1.0, "BoltCarrier": 0.7, "ChargingHandle": 1.0, "Selector": 1.0,
       "Trigger": 1.0, "TriggerGuard": 0.4, "CatchSpring": 0.4, "MagCatch": 1.0, "MuzzleNut": 0.9, "Barrel": 0.4, "GasBlock": 0.8, "GuardLatch": 1.0,
       "SlingLug": 0.8, "SlingRing": 1.0, "FrontSight": 0.9, "FrontSightPost": 0.8, "RearSight": 0.8, "RearSightPin": 0.9, "RearSightLeaf": 0.8,
       "RearSightSlider": 1.0, "GuardPin": 0.9, "Grip": 0.8, "GripPlate": 0.8, "HandguardLower": 0.8, "LowerCap": 0.9, "HandguardUpper": 0.7,
       "UpperCaps": 0.8, "Stock": 0.8, "StockCollar": 0.8, "ButtPlate": 1.0, "StockSlingBar": 1.0, "HingeBracket": 0.9, "HingePin": 1.0,
       "FoldingStock": 0.8, "FoldingButt": 0.9, "FoldingWeb": 0.7}
MARKED = ("Receiver", "RearSight")


def _steel(g, co, m, col, rough, wear):
    return ENGRAVING.paint(g, co, m, *surfaces.worn(g, co, m, wear, col, rough, satin=(0.028, 0.0287, 0.0305), bare=0.65, keen=1.5))


def _plain(g, co, m, col, rough, wear):
    return (*surfaces.worn(g, co, m, wear, col, rough, bare=0.6, keen=1.0), None)


EXTRAS = {"Steel": _steel, "Barrel": _plain, "Wood": chips.paint, "Grip": chips.paint}
HEIGHTS = {"Steel": ENGRAVING.height, "Wood": chips.height, "Grip": chips.height}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    for name in MARKED:
        bpy.data.objects[PREFIX + "_" + name]["markings"] = 1
