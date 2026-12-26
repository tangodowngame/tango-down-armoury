import os

import outdir
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "sawn_off")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


# steel and wood share both sets, so that each part gets the same share of the picture
ACTION = _names("Action", "HingePin", "TopTang", "TriggerPlate", "TriggerGuard", "TriggerFront", "TriggerRear", "TopLever", "Safety", "Handle",
                "ForendIron", "ForendTip", "ForendLatch", "Extractor", "ShellLeft", "ShellRight")
BARRELS = _names("Barrels", "Forend")
TEXSETS = TextureSets(PREFIX, TEXTURES, {"Action": ACTION, "Barrels": BARRELS})
