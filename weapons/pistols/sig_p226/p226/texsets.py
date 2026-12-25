import os

import outdir

from attachments import texture as attachments
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "p226")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


SLIDE = _names("Slide", "RearSight", "FrontSight", "Barrel", "RecoilRod", "Hammer", "Trigger", "Decocker",
               "SlideCatch", "TakedownLever", "MagazineCatch", "Pins", "GripScrews")
FRAME = _names("Frame", "GripLeft", "GripRight")
MAGAZINE = _names("Magazine", "Floorplate", "Rounds")
CAN = attachments.fit("PistolCan", PREFIX)

TEXSETS = TextureSets(PREFIX, TEXTURES, {"Slide": SLIDE, "Frame": FRAME, "Magazine": MAGAZINE, **CAN["sets"]},
                      ("Magazine",), homes=CAN["homes"], shipped=CAN["shipped"])
