import os

import outdir

from weapon_kit.texsets import TextureSets

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "uzi")

SETS = {
    "Steel": ("UZI_Receiver", "UZI_ReceiverDetail", "UZI_Cover", "UZI_RearSight",
              "UZI_FrontSight", "UZI_Housing", "UZI_HousingPins", "UZI_GripFrame",
              "UZI_TriggerGuard", "UZI_GripSafety"),
    "Parts": ("UZI_Barrel", "UZI_BarrelNut", "UZI_Bolt", "UZI_CockingKnob", "UZI_SlingSwivel",
              "UZI_Trigger", "UZI_Selector", "UZI_MagRelease", "UZI_GripPanels",
              "UZI_Handguard", "UZI_StockFolded"),
    "Mag": ("UZI_Mag32",),
    "StockExtended": ("UZI_StockExtended",),
}
VARIANT_SETS = ("StockExtended",)

TEXSETS = TextureSets("UZI", TEXTURES, SETS, VARIANT_SETS)
