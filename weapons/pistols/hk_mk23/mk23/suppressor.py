"""The shared pistol can, screwed on the gun's own thread, so its spare threaded end is left out."""
import bpy

from attachments.cans import PistolCan, _finish
from attachments.placing import fitted
from attachments.shading import material
from attachments.texture import SHIPPED

from . import frame
from .frame import Y

REAR_COL = 40.0
NAME = frame.PREFIX + PistolCan.SUFFIX


def build():
    can = fitted(NAME, frame.SUPPRESSOR, PistolCan.build, [material("CanBlack"), material("Bore")], (0.0, Y(REAR_COL), frame.BORE_Z),
                 bpy.data.objects[frame.PREFIX + "_Barrel"])
    _finish(can)


def load(obs):
    """The shared set's UVs cover the can and its spare end together: make the end, load both, and
    throw it away."""
    spare = fitted("_spare_thread", frame.SUPPRESSOR, PistolCan.thread, material("Steel"), (0.0, 0.0, 0.0))
    SHIPPED.loader(PistolCan.SET)([*obs, spare])
    data = spare.data
    bpy.data.objects.remove(spare)
    bpy.data.meshes.remove(data)
