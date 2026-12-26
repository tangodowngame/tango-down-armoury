import os

import outdir
from magazines import groza_20
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "ots_14_groza")
MAGAZINE = groza_20.SET


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


BODY = _names("Receiver", "Rivets", "Pins", "RearBlock", "TopCover", "CoverCatch", "BoltCarrier", "Housing", "Panels", "Trunnion", "CoverHinge", "BodyPins", "Selector", "SelectorAxle", "Trigger",
              "TriggerGuard", "GuardLug", "CatchHousing", "MagCatch")
FRONT = _names("Handle", "GasBlock", "FrontSight", "RearSight", "Barrel", "GasTube", "Sleeve", "Foregrip", "ButtPad", "ButtBracket", "SlingLoop", "Grip", "Handguard", "HandguardCaps")
CAN = _names("Suppressor")

TEXSETS = TextureSets(PREFIX, TEXTURES, {"Body": BODY, "Front": FRONT, "Can": CAN, MAGAZINE: magazines.objects(MAGAZINE, groza_20.PREFIX)}, ("Can",),
                      homes={MAGAZINE: magazines.home()}, shipped={MAGAZINE: magazines.loader(MAGAZINE)})
