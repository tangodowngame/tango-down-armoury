import os

import outdir

from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "aug")

POLYMER = ("AUG_Housing", "AUG_Foregrip", "AUG_ChargingHandle", "AUG_Trigger")
METAL = ("AUG_Receiver", "AUG_Scope", "AUG_Barrel", "AUG_Pins", "AUG_Button",
         "AUG_GasBlock", "AUG_SlingLoop", "AUG_Safety", "AUG_MagRelease",
         "AUG_BoltCarrier")
SPLIT = {"Polymer": POLYMER, "Metal": METAL}
MAGAZINES = {"AUG30": "AUG30"}


def texsets():
    sets = dict(SPLIT)
    sets.update({name: magazines.objects(name, prefix) for name, prefix in MAGAZINES.items()})
    homes = {name: magazines.home() for name in MAGAZINES}
    shipped = {name: magazines.loader(name) for name in MAGAZINES}
    return TextureSets("AUG", TEXTURES, sets, homes=homes, shipped=shipped)


TEXSETS = texsets()
