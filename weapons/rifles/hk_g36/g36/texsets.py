import os

import outdir

from attachments import texture as attachments
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "g36")
CAN, MAGAZINE = "RifleCan", "G36Mag30"
ENDS = ("Handguard", "Barrel", "GasPiston", "FlashHider", "SlingMount", "Stock", "StockLatch",
        "ButtPad")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


BODY = _names("Receiver", "MagWell", "HandleMount", "Pins", "BoltCarrier", "ChargingHandle",
              "TriggerHousing", "Trigger", "Selector", "SelectorRight", "MagRelease", "BoltCatch")
LONG = _names(*ENDS, "CarryHandle", "HandleScrews")
SHORT = _names(*(p + "C" for p in ENDS), "RailHandle", "Rail", "FrontSight", "RearSight")


def _each(load):
    """The can stands on both muzzles, so its UVs are loaded once for each."""
    def loader(obs):
        for ob in obs:
            load([ob])
    return loader


def texsets():
    can = attachments.fit(CAN, PREFIX)
    cans = can["sets"][CAN] + attachments.SHIPPED.objects(CAN, PREFIX + "C")
    return TextureSets(PREFIX, TEXTURES,
                       {"Body": BODY, "Long": LONG, "Short": SHORT,
                        MAGAZINE: magazines.objects(MAGAZINE, "G36MAG"), CAN: cans},
                       ("Short",), homes={MAGAZINE: magazines.home(), **can["homes"]},
                       shipped={MAGAZINE: magazines.loader(MAGAZINE), CAN: _each(can["shipped"][CAN])})


TEXSETS = texsets()
