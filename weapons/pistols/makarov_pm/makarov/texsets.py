import os

import outdir

from weapon_kit.texsets import TextureSets

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "makarov")

STEEL = ("MAK_Slide", "MAK_RearSight", "MAK_Frame", "MAK_TriggerGuard", "MAK_Trigger",
         "MAK_Hammer", "MAK_Safety", "MAK_SlideStop", "MAK_MagCatch", "MAK_Lanyard",
         "MAK_Barrel", "MAK_Magazine")
GRIP = ("MAK_Grip",)

TEXSETS = TextureSets("MAKAROV", TEXTURES, {"Steel": STEEL, "Grip": GRIP})
