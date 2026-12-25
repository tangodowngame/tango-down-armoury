import os

import outdir

from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "m249")
BOX = "M249Box200"


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


BODY = _names("Receiver", "Pins", "FeedTray", "ChargingHandle", "Bolt", "PortCover", "FeedCover", "CoverFittings",
              "FeedPawls", "RearSight", "TriggerHousing", "Trigger", "Safety", "GasCylinder")
ENDS = _names("Barrel", "FlashHider", "GasBlock", "FrontSight", "ShieldArm", "HeatShield", "CarryHandle",
              "CarryGrip", "Handguard", "Grip", "Stock", "ButtPlate")

TEXSETS = TextureSets(PREFIX, TEXTURES,
                      {"Body": BODY, "Ends": ENDS, BOX: magazines.objects(BOX, "M249BOX")},
                      homes={BOX: magazines.home()}, shipped={BOX: magazines.loader(BOX)})
