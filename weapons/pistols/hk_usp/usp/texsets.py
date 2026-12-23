import os

import outdir

from attachments import texture as attachments
from weapon_kit.texsets import TextureSets

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "usp")

STEEL = ("USP_Slide", "USP_Sights", "USP_Barrel", "USP_Hammer", "USP_SlideStop",
         "USP_ControlLever", "USP_FramePins")
POLYMER = ("USP_Frame", "USP_Grip", "USP_Guard", "USP_FrameRidges", "USP_Trigger",
           "USP_MagRelease")
MAGAZINE = ("USP_Magazine",)

CAN = attachments.fit("PistolCan", "USP")

TEXSETS = TextureSets("USP", TEXTURES, dict(Steel=STEEL, Polymer=POLYMER, Magazine=MAGAZINE,
                                         **CAN["sets"]),
                      variant_sets=("Magazine",), homes=CAN["homes"], shipped=CAN["shipped"])
