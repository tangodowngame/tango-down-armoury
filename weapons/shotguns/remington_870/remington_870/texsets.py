import os

import outdir

from weapon_kit.texsets import TextureSets

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "remington_870")

METAL = ("R870_Receiver", "R870_Pins", "R870_TriggerPlate", "R870_Guard", "R870_Trigger",
         "R870_Safety", "R870_ActionRelease", "R870_Bolt", "R870_Carrier", "R870_Barrel",
         "R870_Tube", "R870_Lug", "R870_Clamp", "R870_Swivel", "R870_StockStud")
FURNITURE = ("R870_Stock", "R870_Pad", "R870_Forend")

TEXSETS = TextureSets("R870", TEXTURES, {"Metal": METAL, "Furniture": FURNITURE})
