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
STOCK_SLIDE = _names("SlideCap", "SlideStock", "SlideLever", "SlideSling")
MAGAZINE = "G3Mag20"
SHARED = ("RifleCan", "Scope4x24")


def texsets():
    sets = {"Receiver": RECEIVER, "Barrel": BARREL, "Furniture": FURNITURE,
            "StockSlide": STOCK_SLIDE, "ScopeMount": _names("ScopeMount"),
            MAGAZINE: magazines.objects(MAGAZINE, "G3")}
    homes, shipped = {MAGAZINE: magazines.home()}, {MAGAZINE: magazines.loader(MAGAZINE)}
    for name in SHARED:
        shared = attachments.fit(name, "G3A3")
        sets.update(shared["sets"])
        homes.update(shared["homes"])
        shipped.update(shared["shipped"])
    return TextureSets("G3A3", TEXTURES, sets, ("Barrel", "StockSlide", "ScopeMount"),
                       homes=homes, shipped=shipped)


TEXSETS = texsets()
