import os

import outdir

from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "fal")

RECEIVERS = ("FAL_Receiver", "FAL_ReceiverFittings", "FAL_TriggerFrame", "FAL_TriggerGuard",
             "FAL_Trigger", "FAL_Selector", "FAL_MagCatch", "FAL_BoltCarrier",
             "FAL_CockingHandle")
BARREL = ("FAL_Barrel", "FAL_FlashHider", "FAL_FrontSight")
FURNITURE = ("FAL_Butt", "FAL_Grip", "FAL_Forend")
SPLIT = {"Receivers": RECEIVERS, "Barrel": BARREL, "Furniture": FURNITURE}
OPTIONS = {"CarryHandle": ("FAL_CarryHandle",), "Folder": ("FAL_FolderStock",)}
MAGAZINES = {"FAL20": "FAL20"}


def texsets():
    sets = dict(SPLIT)
    sets.update(OPTIONS)
    sets.update({name: magazines.objects(name, prefix) for name, prefix in MAGAZINES.items()})
    homes = {name: magazines.home() for name in MAGAZINES}
    shipped = {name: magazines.loader(name) for name in MAGAZINES}
    return TextureSets("FAL", TEXTURES, sets, tuple(OPTIONS), homes=homes, shipped=shipped)


TEXSETS = texsets()
