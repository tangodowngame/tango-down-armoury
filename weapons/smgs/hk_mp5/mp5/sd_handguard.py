import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame, handguard
from .frame import Y, Z, mm

COLLECTION = "Handguard_SD"
R = mm(30)
GROOVES = 8
GROOVE_DEPTH = mm(1.2)
GROOVE_FLOOR = mm(3)
REAR_Y = Y(handguard.REAR_COL)
NOSE_Y = Y(57) - mm(1)
NOSE_R = mm(3)
TOP = Z(handguard.TOP_ROW)
ARC_STEPS = 6


def _ring(y, r):
    bz = frame.BORE_Z
    top = math.asin(min(1.0, (TOP - bz) / r))
    side = []
    for k in range(ARC_STEPS + 1):
        a = -math.pi / 2 + (top + math.pi / 2) * k / ARC_STEPS
        side.append((r * math.cos(a), bz + r * math.sin(a)))
    side += [(mm(9.6), TOP), (mm(8.4), TOP + mm(1.5))]
    ring = side + [(-x, z) for x, z in reversed(side[1:])]
    return [(x, y, z) for x, z in ring]


def _stations():
    out = [(REAR_Y, R - mm(1.2)), (REAR_Y - mm(1.2), R)]
    y0, y1 = REAR_Y - mm(8), NOSE_Y + NOSE_R + mm(4)
    pitch = (y0 - y1) / GROOVES
    for k in range(GROOVES):
        y = y0 - pitch * k - (pitch - GROOVE_FLOOR - 2 * GROOVE_DEPTH) / 2
        out += [(y, R), (y - GROOVE_DEPTH, R - GROOVE_DEPTH),
                (y - GROOVE_DEPTH - GROOVE_FLOOR, R - GROOVE_DEPTH),
                (y - 2 * GROOVE_DEPTH - GROOVE_FLOOR, R)]
    for k in range(4):
        a = math.radians(90 * k / 3)
        out.append((NOSE_Y + NOSE_R * (1 - math.sin(a)), R - NOSE_R * (1 - math.cos(a))))
    return out


def _handguard(bm):
    mesh.loft(bm, [_ring(y, r) for y, r in _stations()])


def build():
    ob = part("MP5SD_Handguard", COLLECTION, _handguard, "MP5_Furniture")
    ob["stipple"] = 0.5
    ob["od"] = 1.0
    finish(ob, mm(0.6), segments=2, angle=60)
