"""The 9 x 19 mm round. `base` is the middle of the head's rear face."""
import math

from mathutils import Vector

from .. import mesh
from ..mesh import mm_ as mm

LENGTH = mm(29.7)
CASE = ((0.0, 0.0), (0.0, 4.6), (0.35, 4.95), (1.1, 4.95), (1.2, 4.35), (1.9, 4.35), (2.4, 4.92),
        (19.1, 4.83), (19.1, 0.0))
BULLET = ((19.0, 0.0), (19.0, 4.5), (22.3, 4.5), (25.2, 3.9), (27.6, 2.8), (29.1, 1.5), (29.7, 0.0))


def build(bm, base, rise=0.0, case=0, bullet=1, segs=12):
    """`rise` tips the nose up by so many degrees; `case` and `bullet` are material slots."""
    a = math.radians(rise)
    axis = Vector((0.0, -math.cos(a), math.sin(a)))
    for slot, profile in ((case, CASE), (bullet, BULLET)):
        with mesh.material(slot):
            mesh.lathe(bm, [(mm(d), mm(r)) for d, r in profile], base, axis, segs)
