import os

import outdir

from attachments import texture as attachments
from magazines import mp7_46x30
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "hk_mp7")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


RECEIVER = _names("Receiver")
FURNITURE = _names("FrontCap", "FrontGrip", "FrontGripSlide", "SlingLoops", "EndCap", "Buffer", "Stock", "CockingHandle", "Trigger", "MagCatch")
METAL = _names("Strips", "Bolt", "Pins", "FlashHider", "Barrel", "BarrelExtension", "FrontGripButton", "Rail", "FrontSight", "FrontSightLeaf",
               "RearSight", "RearSightLeaf", "RearSightDrum", "Screws", "StockBars", "StockRelease", "CockingRod", "SelectorLeft", "SelectorRight",
               "BoltCatch", "M68Saddle", "CanBush")


def texsets():
    sets = {"Receiver": RECEIVER, "Furniture": FURNITURE, "Metal": METAL}
    homes, shipped = {}, {}
    for magazine in mp7_46x30.MAGAZINES:
        sets[magazine.set] = magazines.objects(magazine.set, magazine.prefix)
        homes[magazine.set], shipped[magazine.set] = magazines.home(), magazines.loader(magazine.set)
    for name in ("CCO", "RifleCan"):
        entry = attachments.fit(name, PREFIX)
        sets.update(entry["sets"])
        homes.update(entry["homes"])
        shipped.update(entry["shipped"])
    return TextureSets(PREFIX, TEXTURES, sets, homes=homes, shipped=shipped)


TEXSETS = texsets()
