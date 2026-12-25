import bpy

from attachments.cans import PistolCan

from . import frame
from .frame import mm


def build():
    """The shared can and the threaded end of the longer barrel it needs, both moving with the
    barrel. The can stands 4.2 mm clear of the muzzle, and the end's plain neck fills the gap: set
    any deeper, its bore would lie inside the barrel's own."""
    neck = mm(3.9)
    PistolCan.place(frame.SUPPRESSOR, frame.PREFIX, (0.0, frame.MUZZLE_Y - neck, frame.BORE_Z), mm(4.2) - neck,
                    parent=bpy.data.objects[frame.PREFIX + "_Barrel"])
