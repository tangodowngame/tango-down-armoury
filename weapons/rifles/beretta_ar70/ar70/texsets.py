import os

import outdir

from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "ar70")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


METAL = _names("Upper", "RearBlock", "SlotCover", "SlotPanel", "Lower", "Rivets", "Pins", "BoltCarrier", "CockingHandle", "Trigger", "TriggerGuard", "Selector",
               "CatchSeat", "MagRelease", "BoltCatch", "CarryHandle", "HandleMount", "RearSight", "SightLeaf", "SightKnobs", "Barrel", "GrenadeSleeve",
               "FlashHider", "GasTube", "GasBlock", "FrontSight", "SightPost", "GasValve", "TubeCollar", "GuardScrews")
FURNITURE = _names("Handguard", "Grip", "Stock", "SlingBar", "ButtPad")
SKELETON = _names("SkeletonStock", "HingeBlock", "HingePin", "StockLatch")
MAGAZINE = "STANAG30"

TEXSETS = TextureSets(PREFIX, TEXTURES, {"Metal": METAL, "Furniture": FURNITURE, "Skeleton": SKELETON, MAGAZINE: magazines.objects(MAGAZINE, "STANAG")},
                      ("Skeleton",), homes={MAGAZINE: magazines.home()}, shipped={MAGAZINE: magazines.loader(MAGAZINE)})
