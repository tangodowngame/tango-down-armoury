import os

import outdir
from attachments import texture as attachments
from attachments.scope_10x import SCOPE
from magazines import sr25_20
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "sr_25")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


METAL = _names("Upper", "UpperRail", "Lower", "Pins", "TriggerGuard", "BoltCarrier", "PortCover", "CoverSpring", "ChargingHandle", "Trigger", "Selector", "BoltCatch",
               "MagCatch", "BarrelNut", "Barrel", "GasBlock", "GasBlockRail", "GasBlockPins", "Collar", "FrontSightBase", "FrontSight", "FrontPost", "RearSightBase",
               "RearSight", "SightDrum", "SightWindage", "ScopeRings")
FURNITURE = _names("ForeEnd", "TopRail", "SideRails", "RailScrews", "CoverRight", "CoverLeft", "CoverBottom", "CoverClips", "Stock", "ButtPlate", "ButtScrews",
                   "StockCollar", "SlingSwivel", "Grip")
SUPPRESSOR = _names("Suppressor")


def texsets():
    scope, magazine = attachments.fit(SCOPE.set_name, PREFIX), sr25_20.SET
    return TextureSets(PREFIX, TEXTURES, {"Metal": METAL, "Furniture": FURNITURE, "Suppressor": SUPPRESSOR, magazine: magazines.objects(magazine, sr25_20.PREFIX),
                                          **scope["sets"]},
                       ("Suppressor",), homes={magazine: magazines.home(), **scope["homes"]}, shipped={magazine: magazines.loader(magazine), **scope["shipped"]})


TEXSETS = texsets()
