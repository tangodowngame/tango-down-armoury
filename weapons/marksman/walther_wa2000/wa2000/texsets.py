import os

import outdir
from attachments import texture as attachments
from attachments.scope_3x9 import SCOPE
from magazines import texture as magazines
from magazines import wa2000_6
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "walther_wa2000")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


METAL = _names("Receiver", "ScopeBase", "Frame", "Screws", "Deflector", "Barrel", "BarrelCollar", "FlashHider", "Bolt", "CockingHandle", "TriggerHousing", "Trigger", "Safety", "MagCatch",
               "ButtPlate", "ButtRods", "ButtPad", "CheekCap", "ForendScrews", "ScopeRisers")
WOOD = _names("Stock", "CheekPiece", "Forend")


def texsets():
    scope = attachments.fit(SCOPE.set_name, PREFIX)
    magazine = wa2000_6.SET
    return TextureSets(PREFIX, TEXTURES, {"Metal": METAL, "Wood": WOOD, magazine: magazines.objects(magazine, wa2000_6.PREFIX), **scope["sets"]}, (),
                       homes={magazine: magazines.home(), **scope["homes"]}, shipped={magazine: magazines.loader(magazine), **scope["shipped"]})


TEXSETS = texsets()
