import os

import outdir

from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "pkm")
BOX = "PKMBox100"


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


BODY = _names("Receiver", "Rivets", "EjectionCover", "TriggerHousing", "Trigger", "Safety", "BoxBracket",
              "ChargingHandle", "BoltCarrier", "RecoilSpring", "FeedTray", "FeedCover", "CoverFittings", "FeedPawls",
              "PortCover", "ExitCover", "RearSight", "RearSightLeaf", "RearSightSlider")
ENDS = _names("Barrel", "FlashHider", "GasBlock", "GasTube", "FrontSight", "FrontSightPost", "CarryHandle", "CarryGrip",
              "CarryScrews", "Stock", "StockFittings", "ButtPlate", "ShoulderRest", "Grip")

TEXSETS = TextureSets(PREFIX, TEXTURES,
                      {"Body": BODY, "Ends": ENDS, BOX: magazines.objects(BOX, "PKMBOX")},
                      homes={BOX: magazines.home()}, shipped={BOX: magazines.loader(BOX)})
