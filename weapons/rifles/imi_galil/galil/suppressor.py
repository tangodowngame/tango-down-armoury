from attachments.cans import RifleCan

from . import frame

SEAT = frame.mm(45.0)


def build():
    """The shared rifle can over either flash hider."""
    RifleCan.place(frame.SUPPRESSOR, frame.PREFIX, (0.0, frame.MUZZLE_SAR, frame.BORE_Z), SEAT)
    RifleCan.place(frame.SUPPRESSOR_ARM, frame.PREFIX + "L", (0.0, frame.MUZZLE_ARM, frame.BORE_Z), SEAT)
