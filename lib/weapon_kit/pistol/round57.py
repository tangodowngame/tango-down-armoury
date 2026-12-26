"""The bottlenecked 5.7 x 28 mm round. `base` is the middle of the head's rear face."""
import math

from mathutils import Vector

from .. import mesh
from ..mesh import mm_ as mm

LENGTH = mm(40.5)
CASE = ((0.0, 0.0), (0.0, 3.6), (0.3, 3.96), (1.1, 3.96), (1.3, 3.2), (2.1, 3.2), (2.9, 3.96), (22.4, 3.9), (24.6, 3.2),
        (28.8, 3.18), (28.8, 0.0))
BULLET = ((28.7, 0.0), (28.7, 2.85), (31.4, 2.8), (34.8, 2.2), (38.0, 1.3), (40.2, 0.45), (40.5, 0.0))


def build(bm, base, rise=0.0, case=0, bullet=1, segs=12, headless=False):
    """`rise` tips the nose up by so many degrees; `case` and `bullet` are material slots.
    `headless` leaves off the head of a round that lies under another."""
    a = math.radians(rise)
    axis = Vector((0.0, -math.cos(a), math.sin(a)))
    for slot, profile in ((case, CASE[7:] if headless else CASE), (bullet, BULLET)):
        with mesh.material(slot):
            mesh.lathe(bm, [(mm(d), mm(r)) for d, r in profile], base, axis, segs)
