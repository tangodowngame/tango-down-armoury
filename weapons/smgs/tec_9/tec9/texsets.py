import os

import outdir

from magazines import tec9_32
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "tec9")
MAGAZINE = tec9_32.SET

GUN = tuple(PREFIX + "_" + n for n in ("Lower", "Pins", "SerialPlate", "Receiver", "RearSight", "FrontSight", "SlingLoops", "Barrel", "Bolt", "CockingHandle", "Trigger", "MagCatch"))

TEXSETS = TextureSets(PREFIX, TEXTURES, {"Gun": GUN, MAGAZINE: magazines.objects(MAGAZINE, tec9_32.PREFIX)},
                      homes={MAGAZINE: magazines.home()}, shipped={MAGAZINE: magazines.loader(MAGAZINE)})
