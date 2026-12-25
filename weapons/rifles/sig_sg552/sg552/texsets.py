import os

import outdir

from attachments import texture as attachments
from magazines import texture as magazines
from weapon_kit.texsets import TextureSets

from .frame import PREFIX

HERE = os.path.dirname(os.path.abspath(__file__))
TEXTURES = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "sg552")
CAN, MAGAZINE = "RifleCan", "SG550Mag30"
FRONT = ("Barrel", "GasTube", "GasBlock", "FrontSight", "GasValve", "FlashHider", "Handguard")


def _names(*parts):
    return tuple(PREFIX + "_" + p for p in parts)


METAL = _names("Receiver", "CoverRivets", "BoltCarrier", "ChargingHandle", "LowerReceiver", "Pins", "LeftFittings", "Selector", "Trigger",
               "TriggerGuard", "MagRelease", "RearSight", "RearSightFittings", "RearSightDrum", "SlingLoop", "StockLatch", "SlingBar", *FRONT[:-1])
FURNITURE = _names("Grip", "Stock", "ButtPad", "Handguard")
FRONT_551 = _names(*(p + "551" for p in FRONT))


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
                       {"Metal": METAL, "Furniture": FURNITURE, "Front551": FRONT_551, MAGAZINE: magazines.objects(MAGAZINE, "SG550MAG"),
                        CAN: cans},
                       ("Front551",), homes={MAGAZINE: magazines.home(), **can["homes"]},
                       shipped={MAGAZINE: magazines.loader(MAGAZINE), CAN: _each(can["shipped"][CAN])})


TEXSETS = texsets()
