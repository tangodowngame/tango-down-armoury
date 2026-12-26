import os

import outdir

from attachments import texture as attachments
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "as_val")
SCOPE, MAGAZINE = "PSO1", "Vss939Mag20"


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


METAL = _names("Receiver", "TopCover", "CoverButton", "TailLug", "BoltCarrier", "CockingHandle", "Safety",
               "SafetyAxle", "Trigger", "TriggerGuard", "CatchHousing", "FireSelector", "MagCatch", "GripFrame",
               "StockBracket", "HingePin", "SlingLoop", "Stock", "CrossPlate", "ButtPlate")
FRONT = _names("Suppressor", "FrontSight", "RearSight", "RearSightLeaf", "RearSightSlider", "Collar", "SlingEye", "Barrel",
               "Handguard", "Grip", "GripFramePin", "LatchSpring")


def texsets():
    scope = attachments.fit(SCOPE, PREFIX)
    return TextureSets(PREFIX, TEXTURES,
                       {"Metal": METAL, "Front": FRONT, MAGAZINE: magazines.objects(MAGAZINE, "VSSMAG20"), **scope["sets"]},
                       ("Front",), homes={MAGAZINE: magazines.home(), **scope["homes"]},
                       shipped={MAGAZINE: magazines.loader(MAGAZINE), **scope["shipped"]})


TEXSETS = texsets()
