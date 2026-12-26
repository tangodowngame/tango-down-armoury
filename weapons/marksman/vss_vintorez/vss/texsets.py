import os

import outdir

from attachments import texture as attachments
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "vss_vintorez")
SCOPE, MAGAZINE = "PSO1", "Vss939Mag10"


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


METAL = _names("Receiver", "TopCover", "CoverButton", "TailLug", "BoltCarrier", "CockingHandle", "Safety", "SafetyAxle",
               "Trigger", "TriggerGuard", "CatchHousing", "FireSelector", "MagCatch", "GripFrame", "StockBracket",
               "Suppressor", "FrontSight", "RearSight", "RearSightLeaf", "RearSightSlider", "Collar", "Barrel")
WOOD = _names("Stock", "ButtPad", "StockPins", "ButtSwivel", "Handguard", "SlingEye")


def texsets():
    scope = attachments.fit(SCOPE, PREFIX)
    return TextureSets(PREFIX, TEXTURES,
                       {"Metal": METAL, "Wood": WOOD, MAGAZINE: magazines.objects(MAGAZINE, "VSSMAG10"), **scope["sets"]},
                       ("Wood",), homes={MAGAZINE: magazines.home(), **scope["homes"]},
                       shipped={MAGAZINE: magazines.loader(MAGAZINE), **scope["shipped"]})


TEXSETS = texsets()
