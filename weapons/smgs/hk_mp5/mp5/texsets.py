import os

import outdir

from attachments import texture as attachments
from weapon_kit import bake
from weapon_kit.texsets import TextureSets

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "mp5")

SETS = {
    "Steel": ("MP5_Receiver", "MP5_CockingTube", "MP5_Bolt", "MP5_CockingHandle", "MP5_Barrel",
              "MP5_FrontSight", "MP5_RearSight", "MP5_RearSightDrum", "MP5_Trigger",
              "MP5_Selector", "MP5_MagRelease", "MP5_MagButton", "MP5_Pins",
              "MP5_StockSlideMount", "MP5_StockLatch"),
    "Furniture": ("MP5_TriggerHousing", "MP5_TriggerGuard", "MP5_Handguard", "MP5_StockFixed",
                  "MP5_StockSlide", "MP5_HandguardLight"),
    "Mag": ("MP5_Mag30", "MP5_MagCMag"),
    "Accessory": ("MP5_Suppressor", "MP5_ClawMount", "MP5_ClawLever", "MP5_SightDot"),
    "K": ("MP5K_Receiver", "MP5K_CockingHandle", "MP5K_FrontSight", "MP5K_Barrel",
          "MP5K_StockCap", "MP5K_TriggerHousing", "MP5K_Foregrip", "MP5K_StockPDW"),
    "KPlain": ("MP5K_EndCap", "MP5K_BarrelPlain"),
    "SD": ("MP5SD_Barrel", "MP5SD_Tube", "MP5SD_FrontSight", "MP5SD_Handguard"),
    "MagWindow": ("MP5_Mag30Window", "MP5_Mag30WindowRounds"),
    "M68Mount": ("MP5_M68Mount", "MP5_M68Lever"),
}
VARIANT_SETS = ("K", "KPlain", "SD", "MagWindow", "M68Mount")
CCO = attachments.fit("CCO", "MP5")
SETS.update(CCO["sets"])

OD = "FurnitureOD"
TEXSETS = TextureSets("MP5", TEXTURES, SETS, VARIANT_SETS, {OD: "Furniture"},
                      homes=CCO["homes"], shipped=CCO["shipped"])
material, image, images_present = TEXSETS.material, TEXSETS.image, TEXSETS.images_present


def recolour(image_name):
    from . import shading
    from weapon_kit.shading import FINISHES
    shading.furniture_colour(shading.OD_GREEN if image_name == OD
                             else FINISHES["Furniture"]["base"])


def furniture(variant="black"):
    bake.use_alternate(TEXSETS, "Furniture", OD if variant == "od" else None)
