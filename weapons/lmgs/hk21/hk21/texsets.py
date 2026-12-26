import os

import outdir

from magazines import hk21_100
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "hk21")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


BODY = _names("Receiver", "ReceiverStuds", "EndCap", "Pins", "BoltCarrier", "CockingTube", "CockingPiece", "Collar")
METAL = _names("Barrel", "FlashHider", "BarrelArm", "BarrelHandle", "BarrelCatch", "Handguard", "HandguardNose", "HandguardFittings",
               "FeedLips", "FeedCover", "FeedWheel", "CockingHandle", "RearSight",
               "RearSightScrew", "RearSightDrum", "Trigger")
FURNITURE = _names("TriggerHousing", "Selector", "SelectorAxle", "Stock", "ButtPad", "StockFittings", "FrontSight", "FrontSightFittings")
SET = hk21_100.SET

TEXSETS = TextureSets(PREFIX, TEXTURES, {"Body": BODY, "Metal": METAL, "Furniture": FURNITURE, SET: magazines.objects(SET, hk21_100.PREFIX)},
                      homes={SET: magazines.home()}, shipped={SET: magazines.loader(SET)})
