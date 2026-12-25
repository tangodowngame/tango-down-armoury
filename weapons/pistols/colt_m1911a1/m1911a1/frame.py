import math
import os

import numpy as np

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.pistol import Maker
from weapon_kit.pistol.magazine import Column

WEAPON = "colt_m1911a1"
REFERENCES = os.path.join(live.main_tree(), "refs", "m1911-pistol", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-06-M1911A1USAF.jpg")
LEFT_REFERENCE = os.path.join(REFERENCES, "wp-01-M1911-and-M1911A1-pistols.jpg")
REF_W, REF_H = 2000, 1259
MUZZLE_COL, BUTT_COL = 1997.0, 2.0
OVERALL = 0.216

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 330.0, 560.0)
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P

# the left side picture's columns and rows beside the right one's, at the same landmarks
LEFT_COLS = ((24.5, 1997), (39, 1971), (224, 1603), (453, 1128), (580, 878), (673, 701), (754, 540),
             (815, 405), (886, 250), (988, 37))
LEFT_ROWS = ((671, 50), (704, 99), (783, 254), (861, 399), (937, 560), (972, 650))


def left(col, row):
    """A point read off the left side picture, as a column and row of the right one."""
    return (float(np.interp(col, *zip(*LEFT_COLS))), float(np.interp(row, *zip(*LEFT_ROWS))))


def outline(pts):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in pts]


def left_outline(pts):
    return [(*P(*left(c, r)), mm(k)) for c, r, k in pts]


def curve(pts, steps=2):
    """A smooth line through (col, row) points, as points of radius 0 for an outline."""
    out = []
    for i in range(len(pts) - 1):
        a, b, c, d = (pts[max(0, min(len(pts) - 1, k))] for k in (i - 1, i, i + 1, i + 2))
        for s in range(steps):
            t = s / steps
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t ** 2
                                    + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)) + (0,))
    return tuple(out) + ((*pts[-1], 0),)


def eased(run, reach, crisp, steps):
    """(along, in) from a flat side round to the face across it, 0 to `run` and 0 to `reach`.
    `crisp` is the angle in degrees at which it leaves the flat: 0 leaves no crease."""
    a0 = math.radians(crisp)
    out = []
    for k in range(steps + 1):
        a = a0 + (math.pi / 2 - a0) * k / steps
        out.append((run * (math.sin(a) - math.sin(a0)) / (1 - math.sin(a0)),
                    reach * (math.cos(a0) - math.cos(a)) / math.cos(a0)))
    return out


# the top of the slide runs downhill in the picture by 15 rows and its foot does not: it is built
# level, at the middle of the two
SLIDE_TOP, FLAT_TOP, SLIDE_FOOT, FRAME_TOP = 50.0, 99.0, 254.0, 254.6
BORE_ROW, SPRING_ROW = 156.0, 300.0
BORE_Z, SPRING_Z = Z(BORE_ROW), Z(SPRING_ROW)
BARREL = mm(127.0)
MUZZLE_Y = Y(MUZZLE_COL)
BREECH_Y = MUZZLE_Y + BARREL
BREECH_COL = MUZZLE_COL - BARREL / px(1)
NOSE_COL = 1971.0

SLIDE_HALF, FRAME_HALF = mm(11.7), mm(9.55)
PANEL_IN, PANEL_X = mm(9.5), mm(15.9)

HAMMER_PIN = P(295, 303)
SAFETY_PIN = P(200, 355)
SEAR_PIN = P(381, 365)
HOUSING_PIN = P(104, 1148)
SLIDE_STOP_PIN = P(988, 308)
MAG_BUTTON = P(713, 560)
MAG_CATCH = (0.0, *MAG_BUTTON)

LEAN = math.degrees(math.atan(132 / 426))
COLUMN = Column(Y(492), Y(177), Z(1224), LEAN)

MAG = "Mag_7"
COLLECTIONS = ("Base", MAG, "Cutters")
ROOT = "m1911a1_master"
PREFIX = "M1911A1"
made = Maker(PREFIX)
magazine = Maker(PREFIX, MAG)
