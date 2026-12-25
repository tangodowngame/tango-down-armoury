import os

import outdir

from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "ak47")
MAGAZINE, SLAB = "AK762Mag30", "AK762SlabMag30"


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


# split by area, so that both sets come out about as sharp
BODY = _names("Receiver", "ReceiverPins", "SlingLoop", "TopCover", "CoverCatch", "BoltCarrier", "TriggerGuard",
              "Trigger", "MagCatch", "Selector", "SelectorAxle", "GripMount", "Tang", "TangScrews",
              "RearSightBlock", "GasTubeLever", "RearSightLeaf", "RearSightSlider")
FRONT = _names("Stock", "ButtPlate", "Grip", "HandguardLower", "HandguardUpper", "HandguardRing", "HandguardCap",
               "HandguardRivet", "UpperFerrules", "Barrel", "MuzzleNut", "GasBlock", "SwivelBand", "GasTube",
               "CleaningRod", "FrontSight", "FrontSightPost")

TEXSETS = TextureSets(PREFIX, TEXTURES,
                      {"Body": BODY, "Front": FRONT, MAGAZINE: magazines.objects(MAGAZINE, "AK762"),
                       SLAB: magazines.objects(SLAB, "AK762SLAB")},
                      homes={MAGAZINE: magazines.home(), SLAB: magazines.home()},
                      shipped={MAGAZINE: magazines.loader(MAGAZINE), SLAB: magazines.loader(SLAB)})
