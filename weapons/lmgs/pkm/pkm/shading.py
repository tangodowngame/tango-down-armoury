import bpy
from weapon_kit import markings as kit_markings
from weapon_kit import shading as kit
from weapon_kit.ak.surfaces import BLUED as AK_BLUED
from weapon_kit.ak.surfaces import worn
from weapon_kit.engraving import WHITE_FILL, Engraving
from weapon_kit.laminate import Laminate, spec

from . import markings
from .frame import PREFIX

RED = (1.12, 0.90, 0.80)
FINISHES = {
    "Steel": dict(AK_BLUED, base=(0.0175, 0.0180, 0.0190), rough=(0.44, 0.58)),
    "Cover": dict(AK_BLUED, base=(0.0170, 0.0175, 0.0186), rough=(0.42, 0.56)),
    "Leaf": dict(AK_BLUED, base=(0.0150, 0.0152, 0.0160), rough=(0.44, 0.58)),
    "Blued": dict(AK_BLUED, base=(0.0160, 0.0164, 0.0176), rough=(0.40, 0.54)),
    "Barrel": dict(AK_BLUED, base=(0.0215, 0.0210, 0.0206), rough=(0.48, 0.62), metal=0.3),
    "Worn": dict(AK_BLUED, base=(0.0225, 0.0225, 0.0228), rough=(0.38, 0.52), metal=0.35),
    "Arm": dict(AK_BLUED, base=(0.0260, 0.0262, 0.0270), rough=(0.44, 0.58), metal=0.3),
    "Carrier": dict(kit.FINISHES["Blued"], base=(0.105, 0.103, 0.098), rough=(0.34, 0.48), metal=0.8, wear=0.6),
    "Wood": spec(),
    "GripWood": spec(RED),
    "HandleWood": spec(RED),
}
STEEL, COVER, LEAF, BLUED, BARREL, WORN, ARM, CARRIER, WOOD, GRIP, HANDLE = (
    PREFIX + "_" + n for n in FINISHES)

ENGRAVING = Engraving(markings.decal, markings.SKIN, -1.0)
STOCK_WOOD, GRIP_WOOD, HANDLE_WOOD = Laminate(), Laminate(tint=RED, turn=78.0), Laminate(tint=RED, turn=11.0)

RUB = {"Receiver": 0.7, "Rivets": 0.9, "EjectionCover": 0.9, "TriggerHousing": 0.45, "Trigger": 0.9, "Safety": 1.0,
       "BoxBracket": 0.7, "ChargingHandle": 1.0, "BoltCarrier": 0.6, "RecoilSpring": 0.4, "FeedTray": 0.9, "GasTube": 0.6,
       "FeedCover": 0.9, "CoverFittings": 0.9, "FeedPawls": 0.6, "PortCover": 0.9, "ExitCover": 0.8, "RearSight": 0.8,
       "RearSightLeaf": 0.7, "RearSightSlider": 0.9, "Barrel": 0.4, "FlashHider": 0.8, "GasBlock": 0.6,
       "FrontSight": 0.8, "FrontSightPost": 0.7, "CarryHandle": 0.9, "CarryGrip": 0.8, "CarryScrews": 0.9, "Stock": 0.9,
       "StockFittings": 0.8, "ButtPlate": 0.9, "ShoulderRest": 1.0, "Grip": 0.9}
MARKED = ("TriggerHousing", "FeedCover", "RearSightLeaf")


def _worn(g, co, m, col, rough, wear):
    return (*worn(g, co, m, wear, col, rough), None)


def _steel(g, co, m, col, rough, wear):
    col, rough, wear = worn(g, co, m, wear, col, rough)
    return ENGRAVING.paint(g, co, m, col, rough, wear)


def _crown(g, co, m, col, rough, wear):
    """The feed cover's and the sight's figures, read from above."""
    col, rough, wear = worn(g, co, m, wear, col, rough)
    mark, filled = markings.crown(g, co), markings.crown(g, co, "Green")

    def paint(col, rough, metal):
        col = g.mixc(g.math("MULTIPLY", mark, 0.85), col, kit_markings.ENGRAVED)
        col = g.mixc(g.math("MULTIPLY", filled, 0.9), col, WHITE_FILL)
        return col, g.mixf(mark, rough, kit_markings.ENGRAVED_ROUGH), g.mixf(mark, metal, 0.0)
    return col, rough, wear, paint


def _crown_height(g, co):
    return g.math("MULTIPLY", markings.crown(g, co), -kit_markings.ENGRAVE)


EXTRAS = {n: _worn for n in ("Blued", "Barrel", "Worn", "Arm")}
EXTRAS.update({"Steel": _steel, "Cover": _crown, "Leaf": _crown, "Wood": STOCK_WOOD.paint, "GripWood": GRIP_WOOD.paint,
               "HandleWood": HANDLE_WOOD.paint})
HEIGHTS = {"Steel": ENGRAVING.height, "Cover": _crown_height, "Leaf": _crown_height, "Wood": STOCK_WOOD.height,
           "GripWood": GRIP_WOOD.height, "HandleWood": HANDLE_WOOD.height}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    for name in MARKED:
        bpy.data.objects[PREFIX + "_" + name]["markings"] = 1
