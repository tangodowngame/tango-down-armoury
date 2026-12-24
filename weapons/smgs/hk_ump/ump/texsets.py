import os

import outdir

from attachments import texture as attachments
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "ump45")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


RECEIVER = _names("Receiver", "Bolt", "Fittings", "BoltCatch", "CockingHandle", "SlingBracket",
                  "FrontSight", "FrontPost", "RearSight", "RearSightLeaf", "Barrel")
LOWER = _names("TriggerHousing", "Trigger", "Selector", "MagRelease", "Pins")
STOCK = _names("Stock", "ButtPad", "StockRelease")
RAILS = _names("TopRail", "UnderRail", "SideRails", "SideRailScrews", "M68Saddle")
MAGAZINE = "UMP45Mag25"
ATTACHMENTS = ("CCO", "PistolCan", "Foregrip")


def texsets():
    sets = {"Receiver": RECEIVER, "Lower": LOWER, "Stock": STOCK, "Rails": RAILS,
            MAGAZINE: magazines.objects(MAGAZINE, PREFIX)}
    homes, shipped = {MAGAZINE: magazines.home()}, {MAGAZINE: magazines.loader(MAGAZINE)}
    for name in ATTACHMENTS:
        entry = attachments.fit(name, PREFIX)
        sets.update(entry["sets"])
        homes.update(entry["homes"])
        shipped.update(entry["shipped"])
    return TextureSets(PREFIX, TEXTURES, sets, ("Rails",), homes=homes, shipped=shipped)


TEXSETS = texsets()
