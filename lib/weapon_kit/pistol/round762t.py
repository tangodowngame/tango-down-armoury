"""The bottlenecked 7.62 x 25 mm Tokarev round. `base` is the middle of the head's rear face."""
import math

from mathutils import Vector

from .. import mesh
from ..mesh import mm_ as mm

LENGTH = mm(34.8)
CASE = ((0.0, 0.0), (0.0, 4.6), (0.35, 4.97), (1.25, 4.97), (1.4, 4.2), (2.2, 4.2), (3.0, 4.9), (18.4, 4.74), (20.6, 4.24),
        (25.0, 4.22), (25.0, 0.0))
BULLET = ((24.9, 0.0), (24.9, 3.92), (27.6, 3.88), (30.6, 3.25), (33.0, 2.2), (34.4, 1.0), (34.8, 0.0))


def build(bm, base, rise=0.0, case=0, bullet=1, segs=12):
    """`rise` tips the nose up by so many degrees; `case` and `bullet` are material slots."""
    a = math.radians(rise)
    axis = Vector((0.0, -math.cos(a), math.sin(a)))
    for slot, profile in ((case, CASE), (bullet, BULLET)):
        with mesh.material(slot):
            mesh.lathe(bm, [(mm(d), mm(r)) for d, r in profile], base, axis, segs)
