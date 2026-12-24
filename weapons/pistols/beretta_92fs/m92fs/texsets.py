import os

import outdir

from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "m92fs")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


SLIDE = _names("Slide", "Extractor", "RearSight", "Safety", "Barrel", "RecoilRod")
FRAME = _names("Frame", "LanyardLoop", "PanelLeft", "PanelRight", "GripScrews", "Hammer", "Trigger",
               "SlideRelease", "TakedownLever", "TriggerBar", "Pins", "MagazineCatch")
MAGAZINE = _names("Magazine", "Floorplate", "Rounds")

TEXSETS = TextureSets(PREFIX, TEXTURES, {"Slide": SLIDE, "Frame": FRAME, "Magazine": MAGAZINE},
                      ("Magazine",))
