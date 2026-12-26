import os

import outdir

from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "fn57")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


SLIDE = _names("Slide", "GripPads", "SlidePins", "Breech", "RearSight", "FrontSight", "Barrel", "Magazine", "Rounds", "SlideStop", "TakedownLever", "Pins")
FRAME = _names("Frame", "Trigger", "MagazineCatch", "Floorplate")

TEXSETS = TextureSets(PREFIX, TEXTURES, {"Slide": SLIDE, "Frame": FRAME})
