import os

import outdir

from magazines import saiga12_8
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "saiga_12")
MAGAZINE = saiga12_8.SET


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


METAL = _names("Receiver", "Rivets", "Pins", "StockLatch", "FrontBars", "SightMount", "MountRivet", "TopCover", "CoverCatch", "BoltCarrier", "PortFlap",
               "TriggerGuard", "Trigger", "MagCatch", "Selector", "SelectorAxle", "GripMount", "GripNut", "RearSightBase", "TubeCatch", "RearSightLeaf",
               "Barrel", "MuzzleCollar", "GasTube", "GasBlock", "GasPlug", "FrontSightBead", "FrontSlingLoop", "StockHinge", "StockRelease", "StockTongue",
               "StockHook", "StockKnuckle", "StockScrew", "StockCatch", "StockSlingLoop", "ButtButton")
PLASTIC = _names("ForeEnd", "Grip", "Stock", "StockLid", "ButtPlate", "ButtRibs")

TEXSETS = TextureSets(PREFIX, TEXTURES, {"Metal": METAL, "Plastic": PLASTIC, MAGAZINE: magazines.objects(MAGAZINE, saiga12_8.PREFIX)},
                      homes={MAGAZINE: magazines.home()}, shipped={MAGAZINE: magazines.loader(MAGAZINE)})
