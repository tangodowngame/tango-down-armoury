import os

import outdir

from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "l85a1")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


METAL = _names("Upper", "Lower", "EndCap", "Fixings", "Pins", "SightRail", "TriggerGuard", "Barrel", "GrenadeCollar", "FlashHider", "GasBlock",
               "GasRegulator", "GasParts", "CoverFrame", "CoverClips", "GuardScrew", "SlingSwivel", "SlingLoops", "Trigger", "Safety", "ChangeLever",
               "BoltCarrier", "CockingHandle", "DustCover", "DustCoverSpring", "DustCoverCatch", "MagRelease", "CarryHandle",
               "RearSightDrum", "FrontSight")
FURNITURE = _names("Handguard", "TopCover", "Grip", "GripCap", "Butt", "CheekPiece")
SUSAT = _names("SusatMount", "SusatBracket", "SusatDial", "SusatBody", "SusatGlass", "SusatEyecup", "SusatSpots")
MAGAZINE = "STANAG30"

TEXSETS = TextureSets(PREFIX, TEXTURES, {"Metal": METAL, "Furniture": FURNITURE, "Susat": SUSAT, MAGAZINE: magazines.objects(MAGAZINE, "STANAG")},
                      ("Susat",), homes={MAGAZINE: magazines.home()}, shipped={MAGAZINE: magazines.loader(MAGAZINE)})
