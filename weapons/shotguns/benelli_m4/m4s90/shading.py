from weapon_kit import shading as kit
from weapon_kit.shotgun import surfaces

from . import markings
from .frame import PREFIX, mm

# matt black throughout, light enough that the shapes still read from across a room
PHOSPHATE = dict(kit.FINISHES["Blued"], base=(0.048, 0.0485, 0.050), rough=(0.56, 0.70),
                 metal=0.3)
ANODISED = dict(surfaces.ALLOY, base=(0.043, 0.043, 0.0455), rough=(0.50, 0.63))
POLYMER = dict(kit.FINISHES["Furniture"], base=(0.029, 0.0285, 0.028), rough=(0.58, 0.74))
FINISHES = surfaces.finishes(PHOSPHATE, POLYMER, alloy=ANODISED)
STEEL, ALLOY, FURNITURE, RUBBER, BRIGHT, BRASS, HULL = (PREFIX + "_" + n for n in FINISHES)

ENGRAVING = surfaces.engraving(markings.decal, mm(16.5))
BARREL_ENGRAVING = surfaces.engraving(markings.barrel_decal, mm(6.0))
RUB = {"Receiver": 0.5, "TriggerGroup": 0.6, "TriggerGuard": 0.7, "Trigger": 0.9, "Safety": 0.7,
       "BoltRelease": 0.8,
       "Bolt": 0.6, "Lifter": 0.7, "Rail": 0.8, "RearSight": 0.7, "FrontSight": 0.7,
       "FrontPost": 0.6, "Barrel": 0.4, "MagTube": 0.5, "TubeCap": 0.8, "GasBlock": 0.6,
       "FrontRing": 0.6,
       "SlingPlate": 0.8, "Forend": 0.7, "Grip": 0.6, "GripPin": 0.7, "StockTube": 0.8,
       "Stock": 0.6, "StockPad": 0.5, "CheekPiece": 0.6, "FixedStock": 0.5, "FixedPad": 0.5,
       "FixedFittings": 0.7, "M68Clamp": 0.7}


def sources():
    return kit.sources(PREFIX, FINISHES,
                       {"Alloy": ENGRAVING.paint, "Steel": BARREL_ENGRAVING.paint},
                       {"Alloy": ENGRAVING.height, "Steel": BARREL_ENGRAVING.height})


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    surfaces.set_properties(PREFIX, RUB, marked=("Receiver", "Barrel"))
