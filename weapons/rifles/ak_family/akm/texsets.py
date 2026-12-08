import os

import outdir

from magazines import ak_options
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "akm")

RECEIVER = ("AKM_Receiver", "AKM_ReceiverDetail", "AKM_TriggerGuard", "AKM_Trigger",
            "AKM_MagCatch", "AKM_Selector", "AKM_BoltCarrier", "AKM_TopCover",
            "AKM_TopCoverRibs", "AKM_RearSight", "AKM_RearSightLeaf", "AKM_CoverButton")
BARREL = ("AKM_Barrel", "AKM_GasBlock", "AKM_FrontSight", "AKM_FrontSightEars",
          "AKM_FrontSightPost", "AKM_Brake", "AKM_CleaningRod", "AKM_HandguardRetainer",
          "AKM_ButtPlate", "AKM_SlingSwivel", "AKM_HandguardCap", "AKM_StockTang",
          "AKM_TangScrew")
WOOD = ("AKM_HandguardUpper", "AKM_HandguardLower", "AKM_Grip", "AKM_Stock")
SPLIT = {"Receiver": RECEIVER, "Barrel": BARREL, "Wood": WOOD}

VARIANT_SETS = {
    "AK74Barrel": ("AK74_Barrel", "AK74_GasBlock", "AK74_FrontSight", "AK74_FrontSightEars",
                   "AK74_FrontSightPost", "AK74_Brake", "AK74_CleaningRod",
                   "AK74_HandguardRetainer", "AK74_ButtPlate", "AK74_HandguardCap",
                   "AK74_StockTang", "AK74_TangScrew"),
    "AK74Wood": ("AK74_HandguardUpper", "AK74_HandguardLower", "AK74_Grip", "AK74_Stock"),
    "AKSUTop": ("AKSU_TopCover", "AKSU_TopCoverRibs", "AKSU_RearSight", "AKSU_RearSightFlip",
                "AKSU_HingeBlock", "AKSU_CoverButton"),
    "AKSUFront": ("AKSU_Barrel", "AKSU_FrontSight", "AKSU_FrontSightEars",
                  "AKSU_FrontSightPost", "AKSU_Booster", "AKSU_FlashCone", "AKSU_StockHinge",
                  "AKSU_Stock"),
    "AKSUWood": ("AKSU_HandguardUpper", "AKSU_HandguardLower", "AKSU_Grip"),
}
MAGAZINES = {"AK762Mag30": "AK762", "AK545Mag30": "AK545"}
MAGAZINES.update({o.set_name: o.prefix for o in ak_options.OPTIONS})


def texsets():
    sets = dict(SPLIT)
    sets.update(VARIANT_SETS)
    sets.update({name: magazines.objects(name, prefix) for name, prefix in MAGAZINES.items()})
    homes = {name: magazines.home() for name in MAGAZINES}
    shipped = {name: magazines.loader(name) for name in MAGAZINES}
    return TextureSets("AKM", TEXTURES, sets, tuple(VARIANT_SETS), homes=homes,
                       shipped=shipped)


TEXSETS = texsets()
