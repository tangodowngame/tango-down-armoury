from attachments.cans import RifleCan
from weapon_kit.mesh import mm_ as mm

from . import frame

COLLECTION = frame.SUPPRESSOR
SEAT = frame.HIDER_LENGTH + mm(1.0)


def build():
    """The shared rifle can over the flash hider, its rear face just behind the hider's."""
    RifleCan.place(COLLECTION, "G3A3", (0.0, frame.MUZZLE_Y, frame.BORE_Z), SEAT)
