import os

import outdir

from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "rpg7v")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


TUBE = _names("Tube", "TubeLiner", "Venturi", "SlingRing", "SightRail", "Straps", "StrapEars",
              "ForeGripPost")
FURNITURE = _names("HeatGuard", "PistolGrip", "ForeGrip", "GripScrews", "TriggerHousing",
                   "HousingScrews", "Trigger", "Hammer", "Safety", "FrontSightBase",
                   "RearSightBase", "SightPins", "FrontSightLeaf", "RearSightLeaf",
                   "RearSightSlide")
ROCKET = _names("PG7V")
OPTIC = _names("PGO7_Bracket", "PGO7_Lever", "PGO7_Body", "PGO7_Objective", "PGO7_Fittings",
               "PGO7_Eyecup", "PGO7_BrowArm", "PGO7_BrowPad", "PGO7_Lenses")

TEXSETS = TextureSets(PREFIX, TEXTURES,
                      {"Tube": TUBE, "Furniture": FURNITURE, "Rocket": ROCKET,
                       "Sight": OPTIC}, ("Rocket", "Sight"))
