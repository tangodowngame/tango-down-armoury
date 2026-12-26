import bpy
from weapon_kit import shading as kit
from weapon_kit.engraving import Engraving

from . import markings
from .frame import PREFIX, mm

_STEEL, _BLUED, _PLASTIC = kit.FINISHES["Steel"], kit.FINISHES["Blued"], kit.FINISHES["Furniture"]
FINISHES = {
    # dull black paint stoved over phosphated sheet
    "Receiver": dict(_STEEL, base=(0.0390, 0.0415, 0.0472), rough=(0.50, 0.64), wear=0.65, wear_col=(0.19, 0.19, 0.195)),
    "Steel": dict(_STEEL, base=(0.0340, 0.0360, 0.0405), rough=(0.42, 0.56), wear=0.75, wear_col=(0.21, 0.21, 0.21)),
    "Alloy": dict(_STEEL, base=(0.0295, 0.0312, 0.0355), rough=(0.50, 0.64), wear=0.6, wear_col=(0.24, 0.24, 0.245)),
    "Phosphate": dict(_BLUED, base=(0.0190, 0.0190, 0.0198), rough=(0.48, 0.62), metal=0.2, wear=0.6),
    "Barrel": dict(_BLUED, base=(0.0240, 0.0236, 0.0242), rough=(0.48, 0.62), metal=0.2, wear=0.5),
    "Bright": dict(_BLUED, base=(0.090, 0.088, 0.088), rough=(0.38, 0.52), metal=0.45, wear_col=(0.30, 0.29, 0.28), wear=0.5),
    "Guard": dict(_PLASTIC, base=(0.0245, 0.0250, 0.0282), rough=(0.52, 0.66), wear=0.45, wear_col=(0.060, 0.060, 0.063)),
    "Polymer": dict(_PLASTIC, base=(0.0145, 0.0148, 0.0158), rough=(0.48, 0.60), wear=0.4, wear_col=(0.044, 0.044, 0.046)),
    "Rubber": dict(kit.FINISHES["Rubber"], base=(0.0135, 0.0134, 0.0136)),
}
RECEIVER, STEEL, ALLOY, PHOSPHATE, BARREL, BRIGHT, GUARD, POLYMER, RUBBER = (PREFIX + "_" + n for n in FINISHES)

MARKS = Engraving(markings.receiver, mm(21.4), -1.0)
RED, WHITE = (0.36, 0.030, 0.020), (0.56, 0.55, 0.52)
SETTINGS = [Engraving(lambda side, c=name: markings.settings(side, c), mm(25.2), -1.0, white=fill) for name, fill in (("red", RED), ("white", WHITE))]

RUB = {"Upper": 0.45, "RearBlock": 0.5, "SlotCover": 0.5, "SlotPanel": 0.5, "Lower": 0.5, "Rivets": 0.8, "Pins": 0.8, "BoltCarrier": 0.6, "CockingHandle": 1.0,
       "Trigger": 1.0, "TriggerGuard": 0.6, "Selector": 1.0, "CatchSeat": 0.7, "MagRelease": 1.0, "BoltCatch": 0.9, "CarryHandle": 0.35, "HandleMount": 0.5,
       "RearSight": 0.5, "SightLeaf": 0.5, "SightKnobs": 0.9, "Barrel": 0.3, "GrenadeSleeve": 0.9, "FlashHider": 0.9, "GasTube": 0.4, "GasBlock": 0.8,
       "FrontSight": 0.9, "SightPost": 0.4, "GasValve": 0.9, "TubeCollar": 0.8, "Handguard": 0.6, "GuardScrews": 0.6, "Grip": 0.7, "Stock": 0.6, "SlingBar": 0.8,
       "ButtPad": 0.6, "SkeletonStock": 0.7, "HingeBlock": 0.45, "HingePin": 0.8, "StockLatch": 0.9}
MARKED = ("Upper", "Lower", "Selector")


def _set(g, co, m, col, rough, wear):
    paints = [e.paint(g, co, m, col, rough, wear)[3] for e in SETTINGS]

    def paint(*look):
        for p in paints:
            look = p(*look)
        return look
    return col, rough, wear, paint


def sources():
    return kit.sources(PREFIX, FINISHES, {"Receiver": MARKS.paint, "Bright": _set}, {"Receiver": MARKS.height})


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    for name in MARKED:
        bpy.data.objects[PREFIX + "_" + name]["markings"] = 1
