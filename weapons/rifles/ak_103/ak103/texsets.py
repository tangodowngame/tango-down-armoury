import os

import outdir

from magazines import ak762_plastic
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "ak_103")
MAGAZINE = ak762_plastic.SET


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


METAL = _names("Receiver", "Rivets", "Pins", "StockLatch", "SightRail", "SightRailRivets", "TopCover", "CoverCatch", "BoltCarrier",
               "TriggerGuard", "Trigger", "MagCatch", "Selector", "SelectorAxle", "GripMount", "RearSightBlock", "GasTubeLever",
               "RearSightLeaf", "RearSightSlider", "Barrel", "MuzzleBrake", "GasBlock", "FrontSlingLoop", "GasTube", "CleaningRod",
               "FrontSight", "FrontSightPost", "UpperFerrules", "HandguardCap", "StockHinge", "StockRelease", "StockTongue",
               "StockKnuckle", "StockSlingLoop", "ButtButton")
PLASTIC = _names("HandguardLower", "HandguardUpper", "Grip", "Stock", "ButtPlate", "ButtRibs")

TEXSETS = TextureSets(PREFIX, TEXTURES,
                      {"Metal": METAL, "Plastic": PLASTIC, MAGAZINE: magazines.objects(MAGAZINE, ak762_plastic.PREFIX)},
                      homes={MAGAZINE: magazines.home()}, shipped={MAGAZINE: magazines.loader(MAGAZINE)})
