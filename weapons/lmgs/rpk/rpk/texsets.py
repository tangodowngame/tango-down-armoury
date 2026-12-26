import os

import outdir

from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "rpk")
MAGAZINE, DRUM = "AK762Mag40", "AK762Drum75"


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


# split by area, so that both sets come out about as sharp
BODY = _names("Receiver", "Rivets", "TopCover", "CoverCatch", "BoltCarrier", "TriggerGuard", "Trigger", "MagCatch",
              "Selector", "SelectorAxle", "GripMount", "RearSightBlock", "GasTubeLever", "RearSightLeaf",
              "RearSightSlider", "RearSightWindage", "GasBlock", "BarrelBand", "MuzzleNut", "GasTube", "CleaningRod",
              "FrontSight", "FrontSightPost", "Barrel")
WOOD = _names("Stock", "ButtPlate", "ButtScrews", "Tang", "TangScrew", "SlingLoop", "Grip", "HandguardLower",
               "HandguardUpper", "HandguardRing", "HandguardCap", "HandguardRivet", "UpperFerrules")

TEXSETS = TextureSets(PREFIX, TEXTURES,
                      {"Body": BODY, "Wood": WOOD, MAGAZINE: magazines.objects(MAGAZINE, "AK762RPK"),
                       DRUM: magazines.objects(DRUM, "AK762DRUM")},
                      homes={MAGAZINE: magazines.home(), DRUM: magazines.home()},
                      shipped={MAGAZINE: magazines.loader(MAGAZINE), DRUM: magazines.loader(DRUM)})
