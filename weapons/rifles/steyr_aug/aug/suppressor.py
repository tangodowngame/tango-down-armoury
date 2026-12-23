from attachments.cans import RifleCan
from weapon_kit.mesh import mm_ as mm

from . import barrel, frame

COLLECTION = "Suppressor"
SEAT = mm(barrel.HIDER[-1][0] + 1.0)


def build():
    """The shared rifle can over the flash hider, up against the barrel behind it."""
    RifleCan.place(COLLECTION, "AUG", (0.0, frame.MUZZLE_Y, frame.BORE_Z), SEAT)
