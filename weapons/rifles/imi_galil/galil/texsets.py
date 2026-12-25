import os

import outdir

from attachments import texture as attachments
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "galil")
CAN, MAGAZINE = "RifleCan", "GalilMag35"
FRONT_END = ("Barrel", "GasTube", "GasBlock", "FrontSight", "FrontSightScrew", "FlashHider", "GuardCollars", "GuardScrews", "Handguard")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


# split by area, so that both sets come out about as sharp
BODY = _names("Receiver", "ReceiverPins", "TopCover", "CoverCatch", "BoltCarrier", "ChargingHandle", "Selector", "SelectorAxle", "SelectorThumb",
              "Trigger", "TriggerGuard", "CatchRivet", "MagCatch", "RearSight", "RearSightAperture", "RearSightNight", "RearSightPin", "StockHinge",
              "HingePin", "Stock")
FRONT = _names(*FRONT_END, "StockTubes", "StockButt", "ButtRivets", "Grip", "GripSole")
FRONT_ARM = _names(*(p + "ARM" for p in FRONT_END))


def _each(load):
    """The can stands on both muzzles, so its UVs are loaded once for each."""
    def loader(obs):
        for ob in obs:
            load([ob])
    return loader


def texsets():
    can = attachments.fit(CAN, PREFIX)
    cans = can["sets"][CAN] + attachments.SHIPPED.objects(CAN, PREFIX + "L")
    return TextureSets(PREFIX, TEXTURES,
                       {"Body": BODY, "Front": FRONT, "FrontARM": FRONT_ARM, MAGAZINE: magazines.objects(MAGAZINE, "GALILMAG"), CAN: cans},
                       ("FrontARM",), homes={MAGAZINE: magazines.home(), **can["homes"]},
                       shipped={MAGAZINE: magazines.loader(MAGAZINE), CAN: _each(can["shipped"][CAN])})


TEXSETS = texsets()
