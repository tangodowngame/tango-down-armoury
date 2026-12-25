import os

import outdir

from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "m1911a1")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


SLIDE = _names("Slide", "RearSight", "Bushing", "SpringPlug", "Barrel", "Magazine", "Floorplate", "Rounds")
FRAME = _names("Frame", "MainspringHousing", "LanyardLoop", "PlungerTube", "GripLeft", "GripRight", "GripScrews",
               "Hammer", "Trigger", "GripSafety", "ThumbSafety", "SlideStop", "MagazineCatch", "Pins")

TEXSETS = TextureSets(PREFIX, TEXTURES, {"Slide": SLIDE, "Frame": FRAME})
