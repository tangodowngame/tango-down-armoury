from attachments.cans import RifleCan

from . import frame

SEAT = frame.mm(12.2)


def build():
    """The shared rifle can over the muzzle nut, its rear face just clear of the front sight."""
    RifleCan.place(frame.SUPPRESSOR, frame.PREFIX, (0.0, frame.MUZZLE_Y, frame.BORE_Z), SEAT)
