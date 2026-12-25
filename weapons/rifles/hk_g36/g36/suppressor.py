from attachments.cans import RifleCan

from . import frame
from .frame import mm


def build():
    """The shared rifle can over each flash hider; on the G36C it stops at the handguard."""
    for collection, prefix, muzzle, seat in (
            (frame.SUPPRESSOR, frame.PREFIX, frame.MUZZLE_K, mm(75.0)),
            (frame.SUPPRESSOR_C, frame.PREFIX + "C", frame.MUZZLE_C, mm(33.0))):
        RifleCan.place(collection, prefix, (0.0, muzzle, frame.BORE_Z), seat)
