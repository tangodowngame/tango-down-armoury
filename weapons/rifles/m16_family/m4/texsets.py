import os

import outdir

from attachments import texture as attachments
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
    "M68": ("M4_M68Mount", "M4_M68Knob"),
    "KAC": ("M4_KACHider", "M4_KACCan", "M4_KACCap"),
    "Torch": ("M4_TorchClamp", "M4_TorchRing", "M4_Torch"),
}
VARIANTS = {
    "M16Metal": ("M16_Lower", "M16_Barrel", "M16_FlashHider", "M16_BarrelNut",
                 "M16_FrontSightBase", "M16_HandguardCap", "M16_ButtScrews",
                 "M16_SlingSwivel"),
    "M16Furniture": ("M16_HandguardTop", "M16_HandguardBottom", "M16_Stock", "M16_ButtPlate"),
    "M16A2": ("M16A2_Upper", "M16A2_Lower", "M16A2_Trigger", "M16A2_RearSight",
              "M16A2_PortCover", "M16A2_ChargingHandle", "M16A2_BarrelNut",
              "M16A2_HandguardCap"),
    "M733": ("M733_Upper", "M733_Lower", "M733_RearSight", "M733_PortCover", "M733_Barrel",
             "M733_FlashHider", "M733_HandguardCap"),
    "M733Furniture": ("M733_HandguardTop", "M733_HandguardBottom", "M733_Tube",
                      "M733_StockSlide", "M733_StockLatch"),
    "M203Fit": ("M4_M203Shield", "M4_M203Saddle", "M4_M203Cap", "M16_M203Cover",
                "M16_M203Shield", "M16_M203Cap"),
}
MAGAZINES = {"STANAG30": "STANAG", "STANAG30Window": "STANAGW", "CMag100": "CMAG"}


def texsets():
    sets = dict(SPLIT)
    sets.update(OPTIONS)
    sets.update(VARIANTS)
    sets.update({name: magazines.objects(name, prefix) for name, prefix in MAGAZINES.items()})
    homes = {name: magazines.home() for name in MAGAZINES}
    shipped = {name: magazines.loader(name) for name in MAGAZINES}
    for shared in ("CCO", "M203", "Round40x46"):
        fit = attachments.fit(shared, "M4")
        sets.update(fit["sets"])
        homes.update(fit["homes"])
        shipped.update(fit["shipped"])
    return TextureSets("M4A1", TEXTURES, sets, tuple(OPTIONS) + tuple(VARIANTS), homes=homes,
                       shipped=shipped)


TEXSETS = texsets()
