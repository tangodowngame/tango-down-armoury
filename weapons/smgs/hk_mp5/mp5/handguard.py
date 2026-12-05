import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import Y, Z, mm, px

REAR_HALF, NOSE_HALF = frame.WIDTH / 2, mm(20.5)
SHOULDER = 0.70
WIDEST = 0.42
R_BOTTOM, R_SHOULDER = mm(13), mm(6.5)
NOSE_R = mm(9)
NOSE_COL, REAR_COL = 55, 229
TOP_ROW = 52
STEPS = (4, 2, 3)


def _bottom_row(col):
    return 89 + (107 - 89) * (col - 60) / (226 - 60)


def _half(col):
    t = min(1.0, max(0.0, (col - NOSE_COL) / (REAR_COL - 3.5 - NOSE_COL)))
    return NOSE_HALF + (REAR_HALF - NOSE_HALF) * t


def _stations():
    out = []
    r = NOSE_R / px(1)
    for k in range(5):
        a = math.radians(90 * k / 4)
        inset = r * (1 - math.sin(a))
        col = NOSE_COL + r * (1 - math.cos(a))
        out.append((col, _half(col) - px(inset), TOP_ROW + inset * 0.25,
                    _bottom_row(col) - inset))
    out.append((225.5, _half(225.5), TOP_ROW, _bottom_row(225.5)))
    out.append((REAR_COL, REAR_HALF - mm(1), TOP_ROW + 1, 102))
    return out


def _side(h, z0, z1, r_bottom=R_BOTTOM):
    widest = z0 + (z1 - z0) * WIDEST
    shoulder = max(h * SHOULDER, mm(12.5))
    corners = [(h, z0, r_bottom), (h, widest, mm(30)), (shoulder, z1, R_SHOULDER)]
    poly = [(0.0, z0, 0.0)] + corners + [(mm(9.6), z1, mm(1.2)), (mm(8.4), z1 + mm(1.5), 0.0),
                                         (mm(7.4), frame.TUBE_Z - mm(1), 0.0)]
    steps = [0, *STEPS, 1, 0, 0]
    return mesh.fillet(poly, 0.0, closed=False, steps=steps)


def _handguard(bm):
    rings = []
    for col, h, top, bottom in _stations():
        side = _side(h, Z(bottom), Z(top))
        ring = side + [(-x, z) for x, z in reversed(side[1:])]
        rings.append([(x, Y(col), z) for x, z in ring])
    mesh.loft(bm, rings)


def build():
    ob = part("MP5_Handguard", "Base", _handguard, "MP5_Furniture")
    ob["stipple"] = 1.0
    ob["od"] = 1.0
    finish(ob, mm(0.6), segments=2, angle=50)
