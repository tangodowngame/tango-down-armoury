"""Finishes and wear the HK rifles share."""
import bpy

from .. import shading

CARRIER = dict(shading.FINISHES["Blued"], base=(0.12, 0.12, 0.122), rough=(0.34, 0.44), metal=0.9,
               grime=0.25, micro="fine")
RUB = {"Receiver": 0.5, "TriggerHousing": 0.5, "EndCap": 0.5, "CockingTube": 0.5,
       "CockingHandle": 0.9, "Selector": 1.0, "Trigger": 0.9, "TriggerGuard": 0.7,
       "MagRelease": 0.9, "FrontSight": 0.6, "RearSight": 0.6, "RearSightDrum": 0.7,
       "Barrel": 0.4, "FlashHider": 0.9, "Handguard": 0.8, "Grip": 0.8, "Stock": 0.6,
       "ButtPlate": 0.8}
MARKED = ("Receiver", "TriggerHousing")


def finishes(furniture, butt):
    """The five finishes, for this furniture and the colour of its butt plate."""
    return {"Steel": shading.FINISHES["Steel"], "Blued": shading.FINISHES["Blued"],
            "Furniture": furniture, "Carrier": CARRIER,
            "Butt": dict(furniture, base=butt, rough=(0.74, 0.88), micro="mottle")}


def set_properties(prefix):
    for name, rub in RUB.items():
        ob = bpy.data.objects.get(prefix + "_" + name)
        if ob is not None:
            ob["rub"] = rub
            if name in MARKED:
                ob["markings"] = 1
