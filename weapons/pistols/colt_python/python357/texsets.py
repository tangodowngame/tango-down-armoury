import os

import outdir

from weapon_kit.texsets import TextureSets

from .frame import CYL, PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "python")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


FRAME = _names("Frame", "Barrel", "Crane", "CraneCollar", "FrontSight", "RearSight", "ThumbLatch")
WHEEL = _names("GripLeft", "GripRight", "Medallions", "GripScrew", "Cylinder", "Ejector", "Hammer", "Trigger", *("Round_%d" % (k + 1) for k in range(CYL.count)))

TEXSETS = TextureSets(PREFIX, TEXTURES, {"Frame": FRAME, "Cylinder": WHEEL})
