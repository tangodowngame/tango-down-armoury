from attachments.cans import RifleCan

from . import frame

SEAT = frame.mm(45.0)


def build():
    """The shared rifle can over either flash hider, its rear face clear of the gas valve's tab."""
    RifleCan.place(frame.SUPPRESSOR, frame.PREFIX, (0.0, frame.MUZZLE_552, frame.BORE_Z), SEAT)
    RifleCan.place(frame.SUPPRESSOR_551, frame.PREFIX + "L", (0.0, frame.MUZZLE_551, frame.BORE_Z), SEAT)
