import bpy
from weapon_kit import shading as kit
from weapon_kit.engraving import Engraving

from . import markings
from .frame import PREFIX, mm

_STEEL = kit.FINISHES["Steel"]
_PLASTIC = kit.FINISHES["Furniture"]
FINISHES = {
    # stoved black paint over phosphated sheet
    "Steel": dict(_STEEL, base=(0.0125, 0.0127, 0.0131), rough=(0.44, 0.58), wear=0.7, wear_col=(0.15, 0.148, 0.143)),
    "Phosphate": dict(kit.FINISHES["Blued"], base=(0.0215, 0.0215, 0.022), rough=(0.50, 0.64), metal=0.1, wear=0.55),
    "Bare": dict(kit.FINISHES["Blued"], base=(0.105, 0.099, 0.086), rough=(0.40, 0.54), metal=0.55, wear_col=(0.27, 0.26, 0.24), wear=0.5),
    "Carrier": dict(kit.FINISHES["Blued"], base=(0.082, 0.077, 0.062), rough=(0.42, 0.55), metal=0.45, wear_col=(0.24, 0.23, 0.20), wear=0.6),
    "Paint": dict(_STEEL, base=(0.092, 0.087, 0.056), rough=(0.50, 0.64), wear=0.6, wear_col=(0.20, 0.19, 0.16)),
    "Alloy": dict(_STEEL, base=(0.052, 0.0525, 0.0535), rough=(0.46, 0.60), wear=0.6, wear_col=(0.26, 0.26, 0.26)),
    "AlloyDark": dict(_STEEL, base=(0.041, 0.0405, 0.038), rough=(0.48, 0.62), wear=0.6, wear_col=(0.24, 0.238, 0.23)),
    "Green": dict(_PLASTIC, base=(0.114, 0.109, 0.046), rough=(0.56, 0.70), wear_col=(0.165, 0.162, 0.098), wear=0.4, grime=0.45),
    "Brown": dict(_PLASTIC, base=(0.090, 0.072, 0.029), rough=(0.58, 0.72), wear_col=(0.150, 0.128, 0.070), wear=0.45, grime=0.5),
    "Optic": dict(_STEEL, base=(0.0185, 0.0187, 0.0195), rough=(0.42, 0.56), wear=0.7, wear_col=(0.20, 0.198, 0.19)),
    "Rubber": dict(kit.FINISHES["Rubber"], base=(0.024, 0.0238, 0.0225)),
    "Glass": dict(kit.FINISHES["Lens"], base=(0.020, 0.024, 0.036)),
    "Red": dict(_STEEL, base=(0.36, 0.022, 0.012), rough=(0.45, 0.58), wear=0.3, wear_col=(0.36, 0.05, 0.03)),
}
STEEL, PHOSPHATE, BARE, CARRIER, PAINT, ALLOY, ALLOY_DARK, GREEN, BROWN, OPTIC, RUBBER, GLASS, RED = (PREFIX + "_" + n for n in FINISHES)

RECEIVER = Engraving(markings.decal("Receiver"), mm(15.6), -1.0)
GUARD = Engraving(markings.decal("Guard"), mm(23.2), -1.0)
RUB = {"Upper": 0.8, "Lower": 0.8, "EndCap": 0.9, "Fixings": 0.8, "Pins": 1.0, "SightRail": 0.7, "TriggerGuard": 0.9, "Handguard": 0.7,
       "TopCover": 0.7, "Grip": 0.8, "GripCap": 0.7, "Butt": 0.9, "CheekPiece": 0.8, "Barrel": 0.4, "GrenadeCollar": 1.0, "FlashHider": 1.0,
       "GasBlock": 0.8, "GasRegulator": 1.0, "GasParts": 0.4, "CoverFrame": 0.7, "CoverClips": 1.0, "GuardScrew": 0.8, "SlingSwivel": 1.0, "SlingLoops": 1.0,
       "Trigger": 1.0, "Safety": 1.0, "ChangeLever": 1.0, "BoltCarrier": 0.9, "CockingHandle": 1.0, "DustCover": 0.9, "DustCoverSpring": 0.8,
       "DustCoverCatch": 1.0, "MagRelease": 1.0, "CarryHandle": 0.8, "RearSightDrum": 1.0, "FrontSight": 0.9,
       "SusatMount": 0.8, "SusatBracket": 0.8, "SusatDial": 0.9, "SusatBody": 0.8, "SusatGlass": 0.0, "SusatEyecup": 0.7, "SusatSpots": 0.3}
MARKED = ("Upper", "Lower", "Handguard")


def sources():
    return kit.sources(PREFIX, FINISHES, {"Steel": RECEIVER.paint, "Green": GUARD.paint}, {"Steel": RECEIVER.height, "Green": GUARD.height})


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    for name in MARKED:
        bpy.data.objects[PREFIX + "_" + name]["markings"] = 1
