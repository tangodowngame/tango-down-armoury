import os

import outdir

from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "p90")

SHELL = ("P90_Lower", "P90_Tray", "P90_Stock", "P90_Butt", "P90_Trigger", "P90_Selector",
         "P90_MagRelease")
RECEIVER = ("P90_Housing", "P90_Rail", "P90_Sight", "P90_SideRails", "P90_ChargingHandle_L",
            "P90_ChargingHandle_R")
STEEL = ("P90_Barrel", "P90_Track", "P90_Screws")
MAGAZINE = "P90Mag50"
MAGAZINE_PREFIX = "P90MAG"


def texsets():
    sets = {"Shell": SHELL, "Receiver": RECEIVER, "Steel": STEEL,
            MAGAZINE: magazines.objects(MAGAZINE, MAGAZINE_PREFIX)}
    return TextureSets("P90", TEXTURES, sets, homes={MAGAZINE: magazines.home()},
                       shipped={MAGAZINE: magazines.loader(MAGAZINE)})


TEXSETS = texsets()
