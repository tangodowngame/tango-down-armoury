import bpy
from weapon_kit import shading as kit
from weapon_kit.ak import surfaces
from weapon_kit.engraving import Engraving

from . import markings
from .frame import PREFIX, RECEIVER, mm

FINISHES = {
    # black enamel over phosphate, knocked through to the steel along its edges
    "Steel": dict(surfaces.BLUED, base=(0.0190, 0.0194, 0.0205), rough=(0.44, 0.58), metal=0.0, wear=0.95),
    "Barrel": dict(surfaces.BLUED, base=(0.0235, 0.0234, 0.0225), rough=(0.48, 0.60), metal=0.2, wear=0.6),
    "Carrier": dict(surfaces.BLUED, base=(0.040, 0.0395, 0.038), rough=(0.38, 0.52), metal=0.45, wear=0.8, wear_col=(0.28, 0.275, 0.26)),
    "Polymer": dict(kit.FINISHES["Furniture"], base=(0.0165, 0.0168, 0.0178), rough=(0.52, 0.64), wear=0.45),
    "Wood": dict(surfaces.BIRCH, base=(0.088, 0.0335, 0.0135), rough=(0.50, 0.62)),
}
STEEL, BARREL, CARRIER, POLYMER, WOOD = (PREFIX + "_" + n for n in FINISHES)

ENGRAVING = Engraving(markings.decal, RECEIVER - mm(2.0), -1.0, white=(0.50, 0.49, 0.45))
RUB = {"Receiver": 0.9, "ReceiverPins": 1.0, "TopCover": 0.9, "CoverCatch": 0.9, "BoltCarrier": 0.8, "ChargingHandle": 1.0, "Selector": 1.0,
       "SelectorAxle": 1.0, "SelectorThumb": 1.0, "Trigger": 1.0, "TriggerGuard": 0.9, "CatchRivet": 0.9, "MagCatch": 0.9, "RearSight": 0.9,
       "RearSightAperture": 0.8, "RearSightNight": 0.9, "RearSightPin": 0.9, "StockHinge": 1.0, "HingePin": 1.0, "Stock": 1.0, "StockTubes": 0.8,
       "StockButt": 1.0, "ButtRivets": 1.0, "Grip": 0.6, "GripSole": 0.8}
FRONT_RUB = {"Barrel": 0.4, "GasTube": 0.7, "GasBlock": 0.9, "FrontSight": 0.9, "FrontSightScrew": 1.0, "FlashHider": 0.9, "GuardCollars": 1.0,
             "GuardScrews": 0.7, "Handguard": 0.7}


def _steel(g, co, m, col, rough, wear):
    return ENGRAVING.paint(g, co, m, *surfaces.worn(g, co, m, wear, col, rough, satin=(0.030, 0.0302, 0.0308), bare=0.85, keen=1.2))


def _plain(g, co, m, col, rough, wear):
    return (*surfaces.worn(g, co, m, wear, col, rough, bare=0.6, keen=1.0), None)


_wood = surfaces.Birch(dark=(0.040, 0.0140, 0.0068), pale=(0.225, 0.105, 0.045), ply=mm(6.0), bare=0.30)
EXTRAS = {"Steel": _steel, "Barrel": _plain, "Wood": _wood.paint}
HEIGHTS = {"Steel": ENGRAVING.height, "Wood": _wood.height}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in {**RUB, **FRONT_RUB, **{n + "ARM": r for n, r in FRONT_RUB.items()}}.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    bpy.data.objects[PREFIX + "_Receiver"]["markings"] = 1
