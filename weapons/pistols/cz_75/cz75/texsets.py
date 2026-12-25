import os

import outdir

from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "cz75")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


SLIDE = _names("Slide", "RearSight", "FrontSight", "SlidePins", "Barrel", "Magazine", "Floorplate", "Rounds", "Hammer",
               "Trigger", "SlideStop", "Safety", "MagazineCatch", "Pins")
FRAME = _names("Frame", "GripLeft", "GripRight", "GripScrews")

TEXSETS = TextureSets(PREFIX, TEXTURES, {"Slide": SLIDE, "Frame": FRAME})
