import os

import outdir

from attachments import texture as attachments
from weapon_kit.texsets import TextureSets

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "glock")

STEEL = ("G17_Slide", "G17_Extractor", "G17_Barrel", "G17_Guide", "G17_SlideStop",
         "G17_SlideLock")
POLYMER = ("G17_Frame", "G17_Tang", "G17_Grip", "G17_Guard", "G17_Sights", "G17_Trigger",
           "G17_TriggerBlade", "G17_MagRelease")
MAGAZINE = ("G17_Magazine",)

CAN = attachments.fit("PistolCan", "G17")

TEXSETS = TextureSets("G17", TEXTURES, dict(Steel=STEEL, Polymer=POLYMER, Magazine=MAGAZINE,
                                         **CAN["sets"]),
                      variant_sets=("Magazine",), homes=CAN["homes"], shipped=CAN["shipped"])
