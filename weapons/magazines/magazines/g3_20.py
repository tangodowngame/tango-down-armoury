import math

from mathutils import Matrix

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import round762

mm = mesh.mm_

COLLECTION = "Mag_20"
BEVEL_ANGLE = 50.0
DEPTH = mm(76.0)
HALF = mm(12.5)
WALL = mm(0.8)
CAP_Z = mm(40.0)
LIPS_Z = mm(52.0)
LIP_OUT, LIP_IN = mm(9.0), mm(4.0)
FLOOR_REAR_Z, FLOOR_FRONT_Z = -mm(100.0), -mm(92.0)
RIBS_Y = (-mm(22.0), -mm(52.0))

ROUND_BASE_Y = -mm(2.5)
_R = round762.DIAMETER / 2
TOP = (mm(2.4), LIPS_Z - mm(0.5) - _R)
_NEXT_X = -(HALF - WALL - _R)
_NEXT_Z = TOP[1] - math.sqrt(round762.DIAMETER ** 2 - (TOP[0] - _NEXT_X) ** 2)
NEXT = (_NEXT_X, _NEXT_Z)
TOP_ARC, NEXT_ARC = ((-125.0, 125.0), 8), ((-55.0, 55.0), 4)


def _r(points, r):
    return [(p[0], p[1], r) for p in points]


def _body(bm):
    body = _r([(0.0, FLOOR_REAR_Z + mm(4)), (0.0, CAP_Z), (-DEPTH, CAP_Z),
               (-DEPTH, FLOOR_FRONT_Z + mm(4))], mm(2.0))
    mesh.slab(bm, body, -HALF, HALF, mm(1.5), steps=1)
    lips = _r([(-mm(2), CAP_Z - mm(1)), (-mm(2), LIPS_Z), (-mm(60), LIPS_Z),
               (-mm(66), CAP_Z - mm(1))], mm(2.0))
    for side in (1, -1):
        x0, x1 = side * LIP_IN, side * LIP_OUT
        mesh.slab(bm, lips, min(x0, x1), max(x0, x1), mm(1.0), steps=1)
    floor = [(mm(1.5), FLOOR_REAR_Z), (mm(1.5), FLOOR_REAR_Z + mm(5)),
             (-DEPTH - mm(1.5), FLOOR_FRONT_Z + mm(5)), (-DEPTH - mm(1.5), FLOOR_FRONT_Z)]
    mesh.slab(bm, _r(floor, mm(1.5)), -HALF - mm(1.2), HALF + mm(1.2), mm(1.0), steps=1)
    for y in RIBS_Y:
        rib = mesh.strip([(y, -mm(4.0)), (y, FLOOR_REAR_Z + mm(14))], mm(6.0))
        for side in (1, -1):
            x0 = side * (HALF - mm(0.5))
            x1 = side * (HALF + mm(1.6))
            mesh.slab(bm, rib, min(x0, x1), max(x0, x1), mm(0.5), steps=1)


def _rounds(bm):
    for (x, z), (arc, sides) in ((TOP, TOP_ARC), (NEXT, NEXT_ARC)):
        round762.build(bm, (x, ROUND_BASE_Y, z), (0, -1, 0), (0, 0, 1), 0, 1, sides=sides,
                       arc=arc)


def place(collection, origin, tilt, body_mat, brass_mat, copper_mat, prefix="G3"):
    turn = Matrix.Rotation(math.radians(tilt), 4, "X")
    move = Matrix.Translation(origin)

    def placed(build):
        def b(bm):
            with mesh.transformed(bm, move @ turn):
                build(bm)
        return b

    body = part(prefix + "_Mag20", collection, placed(_body), body_mat, origin=tuple(origin))
    finish(body, mm(0.5), angle=BEVEL_ANGLE)
    part(prefix + "_Rounds", collection, placed(_rounds), [brass_mat, copper_mat],
         origin=tuple(origin), parent=body)
    return body
