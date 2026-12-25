import os

import outdir
from attachments import texture as attachments
from attachments.scope_3x9 import SCOPE
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX
from .paint import ALTERNATES

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "m21")
MAGAZINE = "M14Mag20"


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


METAL = _names("Receiver", "OperatingRod", "Bolt", "BoltLock", "Barrel", "FrontBand", "GasCylinder", "GasLock", "GasPlug", "GasValve", "FlashHider",
               "HiderNut", "FrontSight", "TriggerHousing", "Trigger", "Safety", "MagLatch", "SelectorLock", "RearAperture", "WindageKnob",
               "ElevationKnob", "HandguardClip", "ButtPlate", "ShoulderRest", "StockLiner", "SlingSwivels", "ScopeMount", "MountKnob")
STOCK = _names("Stock", "Handguard")
SUPPRESSOR = _names("Suppressor")


def texsets():
    scope = attachments.fit(SCOPE.set_name, PREFIX)
    return TextureSets(PREFIX, TEXTURES, {"Metal": METAL, "Stock": STOCK, "Suppressor": SUPPRESSOR, MAGAZINE: magazines.objects(MAGAZINE, PREFIX), **scope["sets"]}, ("Stock", "Suppressor"), ALTERNATES,
                       homes={MAGAZINE: magazines.home(), **scope["homes"]},
                       shipped={MAGAZINE: magazines.loader(MAGAZINE), **scope["shipped"]})


TEXSETS = texsets()
