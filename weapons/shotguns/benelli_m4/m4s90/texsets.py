import os

import outdir

from attachments import texture as attachments
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "xm1014")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


RECEIVER = _names("Receiver", "ReceiverPins", "BoltRelease", "TriggerGroup", "TriggerGuard",
                  "Trigger", "Safety", "Bolt", "Lifter", "Shell", "Rail",
                  "RearSight", "GhostRing", "RearSightScrews", "M68Clamp")
BARREL = _names("Barrel", "MagTube", "GasBlock", "SlingPlate", "FrontRing", "TubeCap",
                "FrontSight", "FrontPost", "ForendCollar", "StockTube")
FURNITURE = _names("Forend", "Grip", "GripPin")
STOCK = _names("Stock", "StockPad", "CheekPiece")
FIXED = _names("FixedStock", "FixedPad", "FixedFittings")

CCO = attachments.fit("CCO", PREFIX)
TEXSETS = TextureSets(PREFIX, TEXTURES,
                      {"Receiver": RECEIVER, "Barrel": BARREL, "Furniture": FURNITURE,
                       "Stock": STOCK, "FixedStock": FIXED, **CCO["sets"]}, ("FixedStock",),
                      homes=CCO["homes"], shipped=CCO["shipped"])
