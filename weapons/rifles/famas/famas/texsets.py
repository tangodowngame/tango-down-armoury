import os

import outdir

from attachments import texture as attachments
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "famas")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


HOUSING = _names("Upper", "Lower", "Button", "Grip")
STOCK = _names("Stock", "WellPlate", "CheekPiece", "ButtPad", "SlingBar", "BurstHousing",
               "BurstSelector", "MagCatch", "Bolt", "Pins")
METAL = _names("Barrel", "GrenadeRing", "FlashHider", "FrontSight", "RearSight", "GrenadeSight",
               "CockingLever", "Trigger", "Selector", "SideScrews", "GuardF1")
OPTIONS = _names("GuardG2", "M68Mount")
MAGAZINE = "FAMASMag25"


def texsets():
    sets = {"Housing": HOUSING, "Stock": STOCK, "Metal": METAL, "Options": OPTIONS,
            MAGAZINE: magazines.objects(MAGAZINE, PREFIX)}
    homes, shipped = {MAGAZINE: magazines.home()}, {MAGAZINE: magazines.loader(MAGAZINE)}
    for name in ("RifleCan", "CCO"):
        fit = attachments.fit(name, PREFIX)
        sets.update(fit["sets"])
        homes.update(fit["homes"])
        shipped.update(fit["shipped"])
    return TextureSets(PREFIX, TEXTURES, sets, ("Metal", "Options"), homes=homes, shipped=shipped)


TEXSETS = texsets()
