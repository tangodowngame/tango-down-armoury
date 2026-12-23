import os

import outdir

from attachments import texture as attachments
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "g3a3")


def _names(*parts):
    return tuple("G3A3_" + p for p in parts)


RECEIVER = _names("Receiver", "EndCap", "CockingTube", "CockingPiece",
                  "BoltCarrier", "FrontSight", "FrontSightFittings", "RearSight",
                  "RearSightDrum", "TriggerHousing", "Trigger", "TriggerGuard", "Selector",
                  "SelectorAxle", "MagRelease", "MagButton", "MagCatch", "Pins")
BARREL = _names("Barrel", "FlashHider", "CockingHandle", "SlingStud", "StockFittings",
                "GripScrew")
FURNITURE = _names("Handguard", "Stock", "ButtPlate", "Grip")
MAGAZINE = "G3Mag20"


def texsets():
    sets = {"Receiver": RECEIVER, "Barrel": BARREL, "Furniture": FURNITURE,
            MAGAZINE: magazines.objects(MAGAZINE, "G3")}
    can = attachments.fit("RifleCan", "G3A3")
    sets.update(can["sets"])
    return TextureSets("G3A3", TEXTURES, sets, ("Barrel",),
                       homes={MAGAZINE: magazines.home(), **can["homes"]},
                       shipped={MAGAZINE: magazines.loader(MAGAZINE), **can["shipped"]})


TEXSETS = texsets()
