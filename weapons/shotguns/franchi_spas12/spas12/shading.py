from weapon_kit import shading as kit
from weapon_kit.shotgun import surfaces

from . import markings
from .frame import PREFIX, Y, mm

# the shield, stock arm and butt plate: phosphated steel, browner and lighter than the receiver
SHEET = dict(kit.FINISHES["Blued"], base=(0.046, 0.045, 0.043), rough=(0.50, 0.64), metal=0.45,
             wear_col=(0.20, 0.198, 0.194), wear=0.6)
FINISHES = surfaces.finishes(kit.FINISHES["Blued"], Sheet=SHEET)
STEEL, ALLOY, FURNITURE, RUBBER, BRIGHT, BRASS, HULL, SHIELD = (PREFIX + "_" + n for n in FINISHES)

ENGRAVING = surfaces.engraving(markings.decal, mm(17.0))
KNURL = (Y(1169) - Y(1131), Y(1152.5) - Y(1131))
RUB = {"Receiver": 0.5, "TriggerGroup": 0.6, "Trigger": 0.9, "Safety": 0.9, "BoltRelease": 0.8,
       "Bolt": 0.6, "HeatShield": 0.7, "Forend": 0.7, "MuzzleRing": 0.8, "Barrel": 0.4,
       "MagTube": 0.5, "TubeNut": 0.7, "SlingPlate": 0.8, "FrontSight": 0.7, "RearSight": 0.7,
       "Grip": 0.6, "GripFittings": 0.7, "StockPin": 0.8, "Stock": 0.7, "ButtPlate": 0.9,
       "ButtHook": 0.9, "FixedStock": 0.5, "FixedPad": 0.5, "FixedFittings": 0.7}


def sources():
    return kit.sources(PREFIX, FINISHES, {"Alloy": ENGRAVING.paint},
                       {"Alloy": ENGRAVING.height, "Steel": surfaces.knurl(*KNURL)})


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    surfaces.set_properties(PREFIX, RUB, marked=("Receiver",), knurled=("MuzzleRing",))
