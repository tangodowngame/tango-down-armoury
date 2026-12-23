import os

import outdir

from attachments import texture as attachments
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "hk33a2")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


RECEIVER = _names("Receiver", "EndCap", "CockingTube", "CockingPiece", "BoltCarrier",
                  "FrontSight", "FrontSightFittings", "RearSight", "RearSightDrum", "Trigger",
                  "Selector", "SelectorAxle", "MagRelease", "MagButton", "MagCatch", "Pins")
BARREL = _names("Barrel", "FlashHider", "CockingHandle", "SlingStud", "StockFittings")
FURNITURE = _names("Handguard", "Stock", "ButtPlate", "TriggerHousing")
MAGAZINE = "HK33Mag25"


def texsets():
    sets = {"Receiver": RECEIVER, "Barrel": BARREL, "Furniture": FURNITURE,
            MAGAZINE: magazines.objects(MAGAZINE, "HK33")}
    can = attachments.fit("RifleCan", PREFIX)
    sets.update(can["sets"])
    return TextureSets(PREFIX, TEXTURES, sets, ("Barrel",),
                       homes={MAGAZINE: magazines.home(), **can["homes"]},
                       shipped={MAGAZINE: magazines.loader(MAGAZINE), **can["shipped"]})


TEXSETS = texsets()
