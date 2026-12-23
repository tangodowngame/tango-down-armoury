"""The HK33's 25-round steel magazine: 5.56, curved, with four pressed ribs a side."""
import math

from mathutils import Matrix

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import round556

mm = mesh.mm_

COLLECTION = "Mag_25"
BEVEL_ANGLE = 50.0
DEPTH = mm(62.2)
HALF = mm(11.4)
WALL = mm(0.8)
CAP_Z = mm(40.0)
LIPS_Z = mm(49.2)
LIP_OUT, LIP_IN = mm(8.0), mm(3.2)
FLOOR_REAR_Z, FLOOR_FRONT_Z = -mm(85.3), -mm(71.6)
PLATE = mm(5.0)

# each rib's distance forward of the back, width, top and bottom, all in mm
RIBS = ((15.6, 4.8, -9.0, -67.0), (25.2, 4.8, -5.5, -65.0), (34.6, 4.8, -2.0, -62.5),
        (47.0, 8.0, 8.0, -60.0))
# the stops under the well: (y, z) in mm along each
STOPS = (((-51.0, 17.5), (-40.5, 13.0)), ((-20.5, 4.5), (-10.0, 0.2)))

ROUND_BASE_Y = mm(1.4)
_R = round556.DIAMETER / 2
TOP = (mm(2.2), LIPS_Z - mm(0.5) - _R)
_NEXT_X = -(HALF - WALL - _R)
_NEXT_Z = TOP[1] - math.sqrt(round556.DIAMETER ** 2 - (TOP[0] - _NEXT_X) ** 2)
NEXT = (_NEXT_X, _NEXT_Z)
TOP_ARC, NEXT_ARC = ((-125.0, 125.0), 8), ((-55.0, 55.0), 4)


def back(z):
    """The back edge: nearly straight in the well, then curving forward."""
    d = -z
    return -(0.1376 * d + 0.000847 * 1000 * d * d) if d > 0 else -0.08 * d


def _r(points, r):
    return [(p[0], p[1], r) for p in points]


def _body(bm):
    levels = [CAP_Z, 0.0, -mm(22), -mm(44), -mm(62)]
    rear = [(back(z), z) for z in levels] + [(back(FLOOR_REAR_Z + mm(3)), FLOOR_REAR_Z + mm(3))]
    front = [(back(z) - DEPTH, z) for z in levels]
    low = FLOOR_FRONT_Z + mm(3)
    front.append((back(low) - DEPTH, low))
    mesh.slab(bm, _r(rear + front[::-1], mm(2.0)), -HALF, HALF, mm(1.8), steps=2)
    y = back(CAP_Z)
    lips = _r([(y - mm(2), CAP_Z - mm(1)), (y - mm(2), LIPS_Z), (y - mm(44), LIPS_Z),
               (y - mm(50), CAP_Z - mm(1))], mm(2.0))
    for side in (1, -1):
        x0, x1 = sorted((side * LIP_IN, side * LIP_OUT))
        mesh.slab(bm, lips, x0, x1, mm(1.0), steps=1)
    r0, f0 = back(FLOOR_REAR_Z) + mm(1.2), back(FLOOR_FRONT_Z) - DEPTH - mm(1.2)
    plate = [(r0, FLOOR_REAR_Z), (r0, FLOOR_REAR_Z + PLATE), (f0, FLOOR_FRONT_Z + PLATE),
             (f0, FLOOR_FRONT_Z)]
    mesh.slab(bm, _r(plate, mm(1.5)), -HALF - mm(1.3), HALF + mm(1.3), mm(1.0), steps=1)
    for forward, width, top, bottom in RIBS:
        zs = [mm(top + (bottom - top) * k / 4) for k in range(5)]
        rib = mesh.strip([(back(z) - mm(forward), z) for z in zs], mm(width))
        for side in (1, -1):
            x0, x1 = sorted((side * (HALF - mm(0.5)), side * (HALF + mm(1.4))))
            mesh.slab(bm, rib, x0, x1, mm(0.9), steps=1)
    for ends in STOPS:
        stop = mesh.strip([(mm(y), mm(z)) for y, z in ends], mm(3.2))
        for side in (1, -1):
            x0, x1 = sorted((side * (HALF - mm(0.5)), side * (HALF + mm(1.9))))
            mesh.slab(bm, stop, x0, x1, mm(0.9), steps=1)


def _rounds(bm):
    for (x, z), (arc, sides) in ((TOP, TOP_ARC), (NEXT, NEXT_ARC)):
        round556.build(bm, (x, ROUND_BASE_Y, z), (0, -1, 0), (0, 0, 1), 0, 1, sides=sides,
                       arc=arc)


def place(collection, origin, body_mat, brass_mat, copper_mat, prefix="HK33"):
    """The origin is the back edge where it leaves the well."""
    def placed(build):
        def b(bm):
            with mesh.transformed(bm, Matrix.Translation(origin)):
                build(bm)
        return b

    body = part(prefix + "_Mag25", collection, placed(_body), body_mat, origin=tuple(origin))
    finish(body, mm(0.4), angle=BEVEL_ANGLE, segments=1)
    part(prefix + "_Rounds", collection, placed(_rounds), [brass_mat, copper_mat],
         origin=tuple(origin), parent=body)
    return body
