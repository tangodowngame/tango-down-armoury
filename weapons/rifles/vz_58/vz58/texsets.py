import os

import outdir

from attachments import texture as attachments
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "vz58")
CAN, MAGAZINE = "RifleCan", "VZ58Mag30"


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


METAL = _names("Receiver", "ReceiverPins", "TakedownPin", "TopCover", "BoltCarrier", "ChargingHandle", "Selector", "Trigger", "TriggerGuard",
               "CatchSpring", "MagCatch", "Barrel", "MuzzleNut", "GasBlock", "GuardLatch", "SlingLug", "SlingRing", "FrontSight", "FrontSightPost",
               "RearSight", "RearSightPin", "RearSightLeaf", "RearSightSlider", "GuardPin")
FURNITURE = _names("Grip", "GripPlate", "HandguardLower", "LowerCap", "HandguardUpper", "UpperCaps", "GuardLiner", "Stock", "StockCollar",
                   "ButtPlate", "StockSlingBar")
STOCK_V = _names("HingeBracket", "HingePin", "FoldingStock", "FoldingButt", "FoldingWeb")


def texsets():
    can = attachments.fit(CAN, PREFIX)
    return TextureSets(PREFIX, TEXTURES,
                       {"Metal": METAL, "Furniture": FURNITURE, "StockV": STOCK_V, MAGAZINE: magazines.objects(MAGAZINE, "VZ58MAG"), **can["sets"]},
                       ("StockV",), homes={MAGAZINE: magazines.home(), **can["homes"]},
                       shipped={MAGAZINE: magazines.loader(MAGAZINE), **can["shipped"]})


TEXSETS = texsets()
