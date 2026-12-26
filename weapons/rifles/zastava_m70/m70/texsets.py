import os

import outdir

from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "m70")
MAGAZINE = "AK762Mag30"


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


# split by area, so that both sets come out about as sharp
BODY = _names("Receiver", "Rivets", "TopCover", "CoverCatch", "BoltCarrier", "TriggerGuard", "Trigger", "MagCatch",
              "Selector", "SelectorAxle", "GripMount", "RearSightBlock", "GasTubeLever", "RearSightLeaf",
              "RearSightSlider", "RearSightNotch", "StockHinge", "StockButton", "GrenadeSight", "Grip")
FRONT = _names("Barrel", "MuzzlePiece", "GasBlock", "SightPivot", "SlingRing", "GasTube", "CleaningRod", "FrontSight",
               "FrontSightPost", "HandguardLower", "HandguardUpper", "HandguardRing", "HandguardCap", "UpperFerrules",
               "StockArms", "StockRivets", "ButtPlate")

TEXSETS = TextureSets(PREFIX, TEXTURES,
                      {"Body": BODY, "Front": FRONT, MAGAZINE: magazines.objects(MAGAZINE, "AK762")},
                      homes={MAGAZINE: magazines.home()}, shipped={MAGAZINE: magazines.loader(MAGAZINE)})
