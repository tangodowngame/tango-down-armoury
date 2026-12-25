import bpy
from magazines import shading as magazines
from weapon_kit import shading as kit
from weapon_kit.engraving import Engraving

from . import markings
from .frame import PREFIX, RECEIVER, Z, mm

FINISHES = {
    # moulded nylon: dull olive with a fine grain
    "Polymer": dict(base=(0.103, 0.106, 0.057), rough=(0.60, 0.70), metal=0.0, wear_col=(0.165, 0.168, 0.105),
                    wear_rough=0.52, wear=0.35, grime=0.55, peel=0.25, micro="stipple"),
    "Receiver": dict(kit.FINISHES["Blued"], base=(0.043, 0.0435, 0.044), rough=(0.50, 0.62), metal=0.2, wear=0.55),
    "Steel": dict(kit.FINISHES["Steel"], base=(0.0175, 0.0178, 0.0188), rough=(0.42, 0.55), wear=0.65),
    "Phosphate": dict(kit.FINISHES["Blued"], base=(0.0165, 0.0170, 0.0178), rough=(0.48, 0.60), metal=0.3, wear=0.5),
    "Bright": dict(base=(0.25, 0.247, 0.242), rough=(0.24, 0.36), metal=0.9, wear_col=(0.55, 0.55, 0.54), wear_rough=0.24,
                   wear=0.3, grime=0.7, peel=0.1, micro="fine"),
    "Bolts": dict(base=(0.105, 0.105, 0.103), rough=(0.40, 0.54), metal=0.5, wear_col=(0.36, 0.36, 0.35), wear_rough=0.32,
                  wear=0.6, grime=0.9, peel=0.1, micro="fine"),
    "Magazine": dict(kit.FINISHES["Blued"], base=(0.038, 0.0385, 0.040), rough=(0.48, 0.62), metal=0.2, wear=0.8),
    "Rubber": dict(kit.FINISHES["Rubber"], base=(0.032, 0.0320, 0.0325)),
    "Cheek": dict(kit.FINISHES["Polymer"], base=(0.0185, 0.0185, 0.0190), rough=(0.52, 0.64)),
    "Brass": magazines.FINISHES["Brass"],
    "Copper": magazines.FINISHES["Copper"],
}
POLYMER, RECEIVER_STEEL, STEEL, PHOSPHATE, BRIGHT, BOLTS, MAGAZINE, RUBBER, CHEEK, BRASS, COPPER = (
    PREFIX + "_" + n for n in FINISHES)

ENGRAVING = Engraving(markings.decal, RECEIVER - mm(0.8), Z(400))
RUB = {"Stock": 0.7, "StockBolts": 0.7, "ButtPad": 0.5, "CheekPiece": 0.7, "SlingMounts": 0.9, "ForeRail": 0.6,
       "BipodSocketCap": 0.8, "Barrel": 0.4, "MuzzleBrake": 0.9, "SightBlock": 0.7, "Receiver": 0.7, "TopRail": 0.8,
       "Bolt": 0.9, "Safety": 1.0, "Trigger": 0.9, "MagCatch": 1.0, "Magazine": 1.0, "Rounds": 0.4}


def _polymer_grain(g, co):
    return g.math("MULTIPLY", g.noise(co, 1500.0, detail=3.0, rough=0.6), 0.55)


EXTRAS = {"Receiver": ENGRAVING.paint}
HEIGHTS = {"Receiver": ENGRAVING.height, "Polymer": _polymer_grain}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    bpy.data.objects[PREFIX + "_Receiver"]["markings"] = 1
