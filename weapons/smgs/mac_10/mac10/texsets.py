import os

import outdir

from magazines import mac10_30
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "mac10")
MAGAZINE = mac10_30.SET


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


GUN = _names("Lower", "Housing", "Upper", "Grip", "RearSight", "FrontSight", "Pins", "Bolt", "CockingKnob", "Trigger", "Selector", "Safety",
             "MagCatch", "StockButton", "Barrel", "StrapPlate", "StockSlide", "StockPin", "StockButt")

TEXSETS = TextureSets(PREFIX, TEXTURES,
                      {"Gun": GUN, "Suppressor": _names("Suppressor"), MAGAZINE: magazines.objects(MAGAZINE, mac10_30.PREFIX)},
                      homes={MAGAZINE: magazines.home()}, shipped={MAGAZINE: magazines.loader(MAGAZINE)})
