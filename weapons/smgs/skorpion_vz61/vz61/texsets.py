import os

import outdir

from weapon_kit.texsets import TextureSets

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "vz61")

METAL = ("VZ61_Receiver", "VZ61_Nose", "VZ61_Barrel", "VZ61_FrontSight", "VZ61_RearSight",
         "VZ61_RearEnd", "VZ61_Bolt", "VZ61_Lower", "VZ61_Fittings", "VZ61_TriggerGuard",
         "VZ61_Trigger", "VZ61_Selector", "VZ61_Stock")
SETS = {"Metal": METAL, "Grip": ("VZ61_Grip",), "Mag20": ("VZ61_Mag20",)}

TEXSETS = TextureSets("VZ61", TEXTURES, SETS)
