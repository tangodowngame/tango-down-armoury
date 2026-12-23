import bpy

from attachments.cans import PistolCan

from . import frame
from .frame import mm

COLLECTION = "Suppressor"
CROWN = (0.0, frame.SLIDE_FRONT_Y + mm(0.8), frame.BORE_Z)
GAP = mm(4.2)


def build():
    """The shared pistol can on the threaded end of a longer barrel: it moves with the barrel,
    and stands clear of the slide."""
    PistolCan.place(COLLECTION, "USP", CROWN, GAP, parent=bpy.data.objects["USP_Barrel"])
