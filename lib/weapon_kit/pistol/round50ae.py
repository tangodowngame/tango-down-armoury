"""The .50 Action Express round, its rim smaller than its case. `base` is the middle of the head's rear face."""
import math

from mathutils import Vector

from .. import mesh
from ..mesh import mm_ as mm

LENGTH = mm(40.9)
CASE = ((0.0, 0.0), (0.0, 6.1), (0.35, 6.53), (1.45, 6.53), (1.65, 5.7), (2.7, 5.7), (3.7, 6.94), (32.6, 6.82), (32.6, 0.0))
BULLET = ((32.5, 0.0), (32.5, 6.35), (35.8, 6.05), (38.8, 4.75), (40.9, 2.3), (39.0, 0.0))


def build(bm, base, rise=0.0, case=0, bullet=1, segs=12):
    """`rise` tips the nose up by so many degrees; `case` and `bullet` are material slots."""
    a = math.radians(rise)
    axis = Vector((0.0, -math.cos(a), math.sin(a)))
    for slot, profile in ((case, CASE), (bullet, BULLET)):
        with mesh.material(slot):
            mesh.lathe(bm, [(mm(d), mm(r)) for d, r in profile], base, axis, segs)
