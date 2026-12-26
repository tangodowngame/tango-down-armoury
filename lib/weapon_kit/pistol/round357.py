"""The .357 Magnum round with a flat-nosed bullet. `base` is the middle of the head's rear face."""
import math

from mathutils import Vector

from .. import mesh
from ..mesh import mm_ as mm

LENGTH = mm(39.4)
RIM, RIM_R, CASE_R, BULLET_R = 1.45, 5.59, 4.8, 4.53
MOUTH = 32.8
CASE = ((0.0, 0.0), (0.0, RIM_R), (RIM, RIM_R), (RIM, CASE_R), (MOUTH, CASE_R), (MOUTH, BULLET_R))
BULLET = ((34.6, 4.35), (37.3, 3.5), (39.4, 2.1), (39.4, 0.0))


def build(bm, base, rise=0.0, case=0, bullet=1, segs=16):
    """`rise` tips the nose up by so many degrees; `case` and `bullet` are material slots."""
    a = math.radians(rise)
    axis = Vector((0.0, -math.cos(a), math.sin(a)))
    old = set(bm.faces)
    mesh.lathe(bm, [(mm(d), mm(r)) for d, r in (*CASE, *BULLET)], base, axis, segs)
    for f in bm.faces:
        if f not in old:
            depth = (f.calc_center_median() - Vector(base)).dot(axis)
            f.material_index = bullet if depth > mm(MOUTH + 0.05) else case
