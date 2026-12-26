import os

import outdir

from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "tt33")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


SLIDE = _names("Slide", "RearSight", "Extractor", "SlidePins", "Bushing", "SpringGuide", "Barrel", "Hammer", "Trigger", "SlideStop", "StopClip", "Pins",
               "MagazineCatch", "LanyardLoop", "Magazine", "Floorplate", "MagazineRing", "Rounds")
FRAME = _names("Frame", "GripLeft", "GripRight", "GripStuds")

TEXSETS = TextureSets(PREFIX, TEXTURES, {"Slide": SLIDE, "Frame": FRAME})
