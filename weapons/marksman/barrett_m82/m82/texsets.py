import os

import outdir
from attachments import texture as attachments
from attachments.scope_10x import SCOPE
from magazines import m82_10
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "barrett_m82")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


RECEIVER = _names("Receiver", "Lower")
PARTS = _names("Barrel", "MuzzleBrake", "BarrelSprings", "BoltCarrier", "ChargingHandle", "RearSight", "RearSightPeep", "FrontSight", "TriggerGuard", "Trigger",
               "Safety", "MagCatch", "CarryHandle", "CarryHandleGrip", "Pins", "ButtLoop", "Grip", "ButtPad")


def texsets():
    scope = attachments.fit(SCOPE.set_name, PREFIX)
    magazine = m82_10.SET
    return TextureSets(PREFIX, TEXTURES, {"Receiver": RECEIVER, "Parts": PARTS, magazine: magazines.objects(magazine, m82_10.PREFIX), **scope["sets"]}, ("Parts",),
                       homes={magazine: magazines.home(), **scope["homes"]}, shipped={magazine: magazines.loader(magazine), **scope["shipped"]})


TEXSETS = texsets()
