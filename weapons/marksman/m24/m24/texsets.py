import os

import outdir
from attachments import texture as attachments
from attachments.scope_10x import SCOPE
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "m24")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


METAL = _names("Receiver", "Tang", "FrontBase", "RearBase", "Bolt", "BoltShroud", "Safety", "Trigger", "Rounds", "Barrel", "RecoilLug", "FrontSightBase",
               "TriggerGuard", "Floorplate", "SlingStuds", "ButtRods", "LengthWheel")
STOCK = _names("Stock", "ButtPad")


def texsets():
    scope = attachments.fit(SCOPE.set_name, PREFIX)
    return TextureSets(PREFIX, TEXTURES, {"Metal": METAL, "Stock": STOCK, **scope["sets"]}, ("Stock",), homes=scope["homes"], shipped=scope["shipped"])


TEXSETS = texsets()
