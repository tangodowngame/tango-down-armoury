import bpy
from weapon_kit import shading as kit
from weapon_kit.ak import surfaces
from weapon_kit.engraving import Engraving

from . import markings
from .frame import PREFIX, RECEIVER, Z, mm

BIRCH = surfaces.BIRCH
FINISHES = {
    "Steel": surfaces.BLUED,
    "Blued": dict(surfaces.BLUED, base=(0.0170, 0.0172, 0.0180), rough=(0.44, 0.58), wear=0.7),
    "Carrier": dict(surfaces.BLUED, base=(0.052, 0.051, 0.049), rough=(0.34, 0.48), metal=0.55, wear=0.8,
                    wear_col=(0.30, 0.295, 0.28)),
    "Wood": BIRCH,
    "Upper": dict(BIRCH, base=(0.041, 0.0142, 0.0090)),
    "Grip": dict(BIRCH, base=(0.056, 0.0215, 0.0102), rough=(0.48, 0.60)),
}
STEEL, BLUED, CARRIER, WOOD, UPPER, GRIP = (PREFIX + "_" + n for n in FINISHES)

ENGRAVING = Engraving(markings.decal, RECEIVER - mm(2.0), Z(500))
RUB = {"Receiver": 0.9, "TopCover": 0.9, "Selector": 1.0, "SelectorAxle": 1.0, "Trigger": 0.9, "TriggerGuard": 0.9,
       "MagCatch": 1.0, "BoltCarrier": 0.9, "MuzzleNut": 0.9, "Barrel": 0.4, "GasBlock": 0.7, "GasTube": 0.7,
       "FrontSight": 0.9, "RearSightLeaf": 0.7, "RearSightSlider": 0.9, "RearSightBlock": 0.7, "GasTubeLever": 0.9,
       "ButtPlate": 1.0, "HandguardCap": 0.9, "HandguardRing": 0.8, "UpperFerrules": 0.8, "ReceiverPins": 1.0,
       "Stock": 0.9, "Grip": 0.9, "HandguardLower": 0.9, "HandguardUpper": 0.8, "Tang": 0.8}


def _steel(g, co, m, col, rough, wear):
    col, rough = surfaces.worn(g, co, m, wear, col, rough)
    return ENGRAVING.paint(g, co, m, col, rough, wear)


def _plain(g, co, m, col, rough, wear):
    col, rough = surfaces.worn(g, co, m, wear, col, rough, most=0.35)
    return col, rough, wear, None


_wood = surfaces.Birch()
_upper = surfaces.Birch(dark=(0.030, 0.0085, 0.0052), pale=(0.125, 0.058, 0.032), bare=0.40)
_grip = surfaces.Birch(dark=(0.034, 0.0125, 0.0066), pale=(0.175, 0.080, 0.032), bare=0.35, turn=74.0)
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
