import os

import outdir

from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "psg1")

RECEIVER = ("PSG1_Receiver", "PSG1_BoltCarrier", "PSG1_CockingHandle", "PSG1_TriggerHousing",
            "PSG1_Trigger", "PSG1_TriggerGuard", "PSG1_MagRelease", "PSG1_Selector")
BARREL = ("PSG1_Barrel", "PSG1_HandguardScrews")
FURNITURE = ("PSG1_Handguard", "PSG1_Stock", "PSG1_ButtPlate", "PSG1_CheekPiece",
             "PSG1_PalmShelf", "PSG1_Grip")
SCOPE = ("PSG1_Scope", "PSG1_Mount")
MAGAZINE = "G3Mag20"


def texsets():
    sets = {"Receiver": RECEIVER, "Barrel": BARREL, "Furniture": FURNITURE, "Scope": SCOPE,
            MAGAZINE: magazines.objects(MAGAZINE, "G3")}
    return TextureSets("PSG1", TEXTURES, sets, ("Barrel",),
                       homes={MAGAZINE: magazines.home()},
                       shipped={MAGAZINE: magazines.loader(MAGAZINE)})


TEXSETS = texsets()
