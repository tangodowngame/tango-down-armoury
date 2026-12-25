import os

import outdir

from attachments import texture as attachments
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "svd")
SCOPE, MAGAZINE = "PSO1", "SVDMag10"


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


METAL = _names("Receiver", "ReceiverPins", "CoverLatch", "TopCover", "BoltCarrier", "TriggerGuard",
               "Trigger", "MagCatch", "Safety", "SafetyAxle", "Barrel", "FlashHider", "GasBlock",
               "SlingLoop", "GasTube", "CapRing", "FrontSight", "RearSightBase", "RearSightLeaf",
               "RearSightSlider", "HandguardShoe", "HandguardCap", "StockScrew", "SlingBar",
               "CheekClamp")
WOOD = _names("Handguard", "Stock", "CheekSaddle", "CheekPad", "ButtPlate")


def texsets():
    scope = attachments.fit(SCOPE, PREFIX)
    return TextureSets(PREFIX, TEXTURES,
                       {"Metal": METAL, "Wood": WOOD,
                        MAGAZINE: magazines.objects(MAGAZINE, "SVDMAG"), **scope["sets"]},
                       ("Wood",), homes={MAGAZINE: magazines.home(), **scope["homes"]},
                       shipped={MAGAZINE: magazines.loader(MAGAZINE), **scope["shipped"]})


TEXSETS = texsets()
