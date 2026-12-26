import os

import outdir

from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "deagle")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


SLIDE = _names("Slide", "Bolt", "Piston", "RearSight", "Safety", "SafetyScrews", "Barrel", "FrontSight", "Hammer")
FRAME = _names("Frame", "SpringRods", "Grip", "Trigger", "SlideStop", "TakedownLever", "TakedownButton", "MagazineCatch", "Pins", "Magazine", "Floorplate", "Rounds")

TEXSETS = TextureSets(PREFIX, TEXTURES, {"Slide": SLIDE, "Frame": FRAME})
