import os

import outdir

from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "spas12")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


RECEIVER = _names("Receiver", "ReceiverPins", "BoltRelease", "TriggerGroup", "Trigger", "Safety",
                  "Bolt", "Lifter", "Shell", "RecoilSpring")
BARREL = _names("Barrel", "MuzzleRing", "MagTube", "TubeNut", "SlingPlate", "FrontSight",
                "HeatShield", "ShieldScrew", "RearSight")
FURNITURE = _names("Forend", "Grip", "GripFittings")
STOCK = _names("StockPin", "Stock", "ButtPlate", "ButtHook")
FIXED = _names("FixedStock", "FixedPad", "FixedFittings")

TEXSETS = TextureSets(PREFIX, TEXTURES, {"Receiver": RECEIVER, "Barrel": BARREL,
                                         "Furniture": FURNITURE, "Stock": STOCK,
                                         "FixedStock": FIXED}, ("FixedStock",))
