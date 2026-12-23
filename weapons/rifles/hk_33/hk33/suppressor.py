from attachments.cans import RifleCan

from . import frame

COLLECTION = frame.SUPPRESSOR
SEAT = frame.HIDER_LENGTH + frame.mm(1.0)


def build():
    """The shared rifle can over the flash hider, its rear face just behind the hider's."""
    RifleCan.place(COLLECTION, frame.PREFIX, (0.0, frame.MUZZLE_Y, frame.BORE_Z), SEAT)
