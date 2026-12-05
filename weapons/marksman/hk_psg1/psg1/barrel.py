import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame, shading
from .frame import Y, Z, mm

FRONT_TOP_COL, FRONT_BOTTOM_COL = 881.0, 895.5
BOTTOM_R = mm(16.0)
SCREWS = ((563.0, 131.0), (629.0, 129.0), (676.0, 125.0), (773.0, 124.0), (870.0, 124.0))
SCREW_R = mm(3.2)


def _bottom_row(col):
    pts = ((frame.HANDGUARD_REAR_COL, 135.0), (FRONT_TOP_COL - 40, 129.5),
           (FRONT_TOP_COL, 129.0))
    for (c0, r0), (c1, r1) in zip(pts, pts[1:]):
        if col <= c1:
            return r0 + (r1 - r0) * (col - c0) / (c1 - c0)
    return pts[-1][1]


def _barrel(bm):
    t = frame.BARREL
    r = frame.BARREL_R
    mesh.lathe(bm, [(0.0, r), (t - mm(1.5), r), (t, r - mm(1.5)), (t, mm(4.0)),
                    (t - mm(3.0), mm(3.8)), (t - mm(3.0), 0.0)],
               (0.0, frame.BOLT_FACE_Y, frame.BORE_Z), (0, -1, 0), 24)


def _ring(col, bottom, top):
    return mesh.rounded_rect(Y(col), frame.HANDGUARD_HALF, Z(bottom), Z(top), BOTTOM_R,
                             mm(6.0))


def _handguard(bm):
    mesh.loft(bm, [_ring(frame.HANDGUARD_REAR_COL, 135, 68.5),
                   _ring(FRONT_TOP_COL - 40, 129.5, 68.5),
                   _ring(FRONT_TOP_COL, 129, 68.5),
                   _ring(FRONT_BOTTOM_COL, 128, 112)])


def _screws(bm):
    for col, row in SCREWS:
        up = Z(row) - Z(_bottom_row(col))
        k = max(0.0, min(1.0, (BOTTOM_R - up) / BOTTOM_R))
        nx, nz = math.sqrt(1.0 - k * k), -k
        for side in (1, -1):
            cx = side * (frame.HANDGUARD_HALF - BOTTOM_R + BOTTOM_R * nx)
            cz = Z(_bottom_row(col)) + BOTTOM_R + BOTTOM_R * nz
            n = (side * nx, 0.0, nz)
            y = Y(col)
            mesh.cylinder(bm, (cx - n[0] * mm(1.5), y, cz - n[2] * mm(1.5)),
                          (cx + n[0] * mm(1.0), y, cz + n[2] * mm(1.0)), SCREW_R, 12)


def build():
    barrel = part("PSG1_Barrel", "Base", _barrel, shading.BLUED)
    finish(barrel, mm(0.5), angle=frame.BEVEL_ANGLE)
    hg = part("PSG1_Handguard", "Base", _handguard, shading.FURNITURE)
    finish(hg, mm(1.5), angle=frame.BEVEL_ANGLE)
    screws = part("PSG1_HandguardScrews", "Base", _screws, shading.STEEL)
    finish(screws, mm(0.3), angle=frame.BEVEL_ANGLE)
