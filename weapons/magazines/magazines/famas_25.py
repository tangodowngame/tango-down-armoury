"""The FAMAS F1's straight 25-round magazine, with its two narrow ribs and one broad one a
side."""
import math

from mathutils import Matrix

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import round556

mm = mesh.mm_

COLLECTION = "Mag_25"
HALF = mm(11.4)
WALL = mm(0.8)
DEPTH = 61.0
CAP_Z, LIPS_Z = 30.0, mm(39.0)
LIP_OUT, LIP_IN = mm(8.0), mm(3.2)
REAR_FOOT, FRONT_FOOT = -115.5, -101.0
BACK_LEAN, FRONT_LEAN = 0.0242, 0.0125

# each rib's middle forward of the back edge, and its width, in mm
RIBS = ((7.6, 2.2), (23.6, 2.2), (43.4, 9.6))
RIB = mm(1.3)

_R = round556.DIAMETER / 2
TOP = (mm(2.2), LIPS_Z - mm(0.5) - _R)
_NEXT_X = -(HALF - WALL - _R)
NEXT = (_NEXT_X, TOP[1] - math.sqrt(round556.DIAMETER ** 2 - (TOP[0] - _NEXT_X) ** 2))
TOP_ARC, NEXT_ARC = ((-125.0, 125.0), 8), ((-55.0, 55.0), 4)
ROUND_BASE_Y = mm(0.2)


def back(z):
    """The back edge at a height, both in mm: it leans a little forward down to the foot."""
    return BACK_LEAN * z


def front(z):
    return -DEPTH + FRONT_LEAN * z


def foot(forward):
    """The foot's height that far forward of the back edge."""
    if forward < 7.0:
        return REAR_FOOT
    return REAR_FOOT + (FRONT_FOOT - REAR_FOOT) * (forward - 7.0) / (DEPTH - 9.5)


def _p(y, z, r=0.0):
    return (mm(y), mm(z), mm(r))


def _body(bm):
    mesh.slab(bm, [_p(back(CAP_Z), CAP_Z, 1), _p(front(CAP_Z), CAP_Z, 1),
                   _p(front(-98.5), -98.5, 0.6), _p(front(-101) + 2.4, FRONT_FOOT, 0.6),
                   _p(back(REAR_FOOT) - 7.0, REAR_FOOT, 0.6), _p(back(REAR_FOOT), REAR_FOOT + 0.4, 0.8)],
              -HALF, HALF, mm(2.0), steps=2)
    top = LIPS_Z * 1000
    y = back(CAP_Z)
    lips = [_p(y - 1.5, CAP_Z - 1, 1), _p(y - 1.5, top, 2), _p(y - 42, top, 2),
            _p(y - 49, CAP_Z - 1, 1)]
    for side in (1, -1):
        x0, x1 = sorted((side * LIP_IN, side * LIP_OUT))
        mesh.slab(bm, lips, x0, x1, mm(1.0), steps=1)
    for forward, width in RIBS:
        a, b = forward - width / 2, forward + width / 2
        rib = [_p(back(24) - a, 24, 0.8), _p(back(24) - b, 24, 0.8),
               _p(back(foot(b)) - b, foot(b) + 0.6), _p(back(foot(a)) - a, foot(a) + 0.6)]
        for side in (1, -1):
            x0, x1 = sorted((side * (HALF - mm(0.5)), side * (HALF + RIB)))
            mesh.slab(bm, rib, x0, x1, mm(0.6), steps=1)
    # the stop on the back, just under the well
    mesh.slab(bm, [_p(1.6, 0.0, 0.3), _p(-2.0, 0.0), _p(-2.0, -7.4), _p(1.6, -7.4, 0.3)], -mm(4), mm(4),
              mm(0.4), steps=1)


def _rounds(bm):
    for (x, z), (arc, sides) in ((TOP, TOP_ARC), (NEXT, NEXT_ARC)):
        round556.build(bm, (x, ROUND_BASE_Y, z), (0, -1, 0), (0, 0, 1), 0, 1, sides=sides,
                       arc=arc)


def place(collection, origin, body_mat, brass_mat, copper_mat, prefix="FAMAS"):
    """The origin is the back edge where it leaves the well."""
    def placed(build):
        def b(bm):
            with mesh.transformed(bm, Matrix.Translation(origin)):
                build(bm)
        return b

    body = part(prefix + "_Mag25", collection, placed(_body), body_mat, origin=tuple(origin))
    finish(body, mm(0.4), angle=50.0, segments=1)
    part(prefix + "_Rounds", collection, placed(_rounds), [brass_mat, copper_mat],
         origin=tuple(origin), parent=body)
    return body
