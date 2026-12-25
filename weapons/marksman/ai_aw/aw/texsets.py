import os

import outdir
from attachments import texture as attachments
from attachments.day_scope import DAY56
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "aw")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


METAL = _names("Receiver", "TopRail", "Bolt", "BoltShroud", "Safety", "Trigger", "MagCatch", "Barrel", "MuzzleBrake", "SightBlock",
               "StockBolts", "SlingMounts", "ForeRail", "BipodSocketCap", "Magazine", "Rounds")
STOCK = _names("Stock", "ButtPad", "CheekPiece")


def texsets():
    scope = attachments.fit(DAY56.set_name, PREFIX)
    return TextureSets(PREFIX, TEXTURES, {"Metal": METAL, "Stock": STOCK, **scope["sets"]}, ("Stock",),
                       homes=scope["homes"], shipped=scope["shipped"])


TEXSETS = texsets()
