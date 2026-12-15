import os

import outdir

from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "m4a1")

RECEIVERS = ("M4_Lower", "M4_Upper", "M4_Rail", "M4_TriggerGuard", "M4_PivotPin",
             "M4_TakedownPin", "M4_MagRelease", "M4_BoltCatch", "M4_Trigger", "M4_Selector",
             "M4_PortCover", "M4_ChargingHandle", "M4_BoltCarrier", "M4_ForwardAssist",
             "M4_Grip")
BARREL = ("M4_Barrel", "M4_FlashHider", "M4_BarrelNut", "M4_FrontSightBase", "M4_HandguardCap",
          "M4_ReceiverExtension", "M4_SlingLoop")
FURNITURE = ("M4_HandguardTop", "M4_HandguardBottom", "M4_StockSlide")

SPLIT = {"Receivers": RECEIVERS, "Barrel": BARREL, "Furniture": FURNITURE}

OPTIONS = {
    "CarryHandle": ("M4_CarryHandle", "M4_CarryHandleKnobs"),
    "M68": ("M4_M68Mount", "M4_M68Riser", "M4_M68Knob", "M4_SightM68"),
    "KAC": ("M4_KACHider", "M4_KACCan", "M4_KACCap"),
    "Torch": ("M4_TorchClamp", "M4_TorchRing", "M4_Torch"),
}
MAGAZINES = {"STANAG30": "STANAG", "STANAG30Window": "STANAGW", "CMag100": "CMAG"}


def texsets():
    sets = dict(SPLIT)
    sets.update(OPTIONS)
    sets.update({name: magazines.objects(name, prefix) for name, prefix in MAGAZINES.items()})
    homes = {name: magazines.home() for name in MAGAZINES}
    shipped = {name: magazines.loader(name) for name in MAGAZINES}
    return TextureSets("M4A1", TEXTURES, sets, tuple(OPTIONS), homes=homes, shipped=shipped)


TEXSETS = texsets()
