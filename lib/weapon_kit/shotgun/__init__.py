"""Shapes the 12 gauge shotguns share, with every position and size an argument. Metres in the
master frame: muzzle -Y, up +Z, left +X; a side view point is (y, z)."""
import math

import bpy
from mathutils import Matrix

from .. import scene
from ..gun import Gun
from ..hk_rifle import TURNED, Maker, points
from ..mesh import mm_ as mm

BORE_R = mm(9.25)
SEGS = 32

__all__ = ["BORE_R", "SEGS", "TURNED", "Maker", "ShotgunGun", "attach", "incline", "mm",
           "points"]


def attach(child, parent):
    """Parent a made part to another, leaving it where it stands."""
    scene._parent(child, parent, scene.world(child))
    return child


def incline(ob, degrees, parent=None):
    """Turn a made part's own axes by degrees about X without moving its shape, so that a slide
    along a sloping tube is one move in Y. A parent is a part already inclined by the same."""
    turn = Matrix.Rotation(math.radians(degrees), 4, "X")
    ob.data.transform(turn.inverted())
    if parent is None:
        ob.rotation_euler.x = math.radians(degrees)
    else:
        bpy.context.view_layer.update()
        ob.location = parent.matrix_world.inverted() @ ob.matrix_world.translation
        ob.parent = parent
    bpy.context.view_layer.update()
    return ob


class ShotgunGun(Gun):
    """`replaces` maps an option collection to the standard one whose place it takes, which
    hides while the option shows."""

    def __init__(self, *args, replaces=None, **kw):
        super().__init__(*args, **kw)
        self.replaces = dict(replaces or {})

    def show_options(self, *names):
        super().show_options(*names)
        for option, standard in self.replaces.items():
            col = bpy.data.collections[standard]
            col.hide_render = col.hide_viewport = option in names
