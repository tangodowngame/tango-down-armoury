from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Y, Z, mm

REAR_COL, FRONT_COL = 408.0, 598.0
TOP_ROWS = (75.0, 70.0)
BOTTOM_ROW = 137.0
SCREWS = ((440, 122), (559, 122))
STEPS = 14


def _top(col):
    t = (col - REAR_COL) / (FRONT_COL - REAR_COL)
    return Z(TOP_ROWS[0] + t * (TOP_ROWS[1] - TOP_ROWS[0]))


def _forend(bm):
    half = frame.FOREND_HALF
    bottom = Z(BOTTOM_ROW)
    end_r = mm(6.0)
    rings = []
    import math
    y_rear, y_front = Y(REAR_COL), Y(FRONT_COL)
    for i in range(STEPS + 1):
        t = i / STEPS
        y = y_rear + (y_front - y_rear) * t
        d = min(abs(y - y_rear), abs(y - y_front))
        k = 1.0 if d >= end_r else math.sqrt(max(0.0, 1 - ((end_r - d) / end_r) ** 2))
        ease = 0.55 + 0.45 * k
        col = REAR_COL + (FRONT_COL - REAR_COL) * t
        top = _top(col)
        z0 = top - (top - bottom) * ease
        rings.append(mesh.rounded_rect(y, half * (0.8 + 0.2 * k), z0, top, mm(17.0) * ease,
                                       mm(3.0), corner=5))
    mesh.loft(bm, rings)
    for c, r in SCREWS:
        y, z = P(c, r)
        for s in (-1, 1):
            mesh.cylinder(bm, (s * (half - mm(1.0)), y, z), (s * (half + mm(0.8)), y, z),
                          mm(3.0), 12)


def build():
    guard = part("UZI_Handguard", "Base", _forend, "UZI_Furniture")
    guard["ribs"] = 1
    finish(guard, mm(0.6), segments=1)
    return guard
