import os

import outdir

from attachments import texture as attachments
from weapon_kit.texsets import TextureSets

from . import suppressor
from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "mk23")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


SLIDE = _names("Slide", "RearSight", "FrontSight", "Barrel", "BarrelRing", "RecoilRod", "Magazine", "Rounds", "Hammer", "SlideStop",
               "Decocker", "Safety", "Pins", "SerialPlate")
FRAME = _names("Frame", "StopBlock", "Trigger", "MagazineCatch", "Floorplate")

TEXSETS = TextureSets(PREFIX, TEXTURES, {"Slide": SLIDE, "Frame": FRAME, "PistolCan": (suppressor.NAME,)},
                      homes={"PistolCan": attachments.SHIPPED.home()}, shipped={"PistolCan": suppressor.load})
