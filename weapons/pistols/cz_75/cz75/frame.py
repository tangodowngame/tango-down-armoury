import os

from weapon_kit import live
from weapon_kit.frame import Frame
from weapon_kit.pistol import Maker
from weapon_kit.pistol.magazine import Column

WEAPON = "cz_75"
REFERENCES = os.path.join(live.main_tree(), "refs", "cz-75", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-01-Cz75b9mm.jpg")
REF_W, REF_H = 2000, 1365
MUZZLE_COL, BUTT_COL = 3.7, 1991.2  # of the levelled picture
OVERALL = 0.2063

FRAME = Frame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 1670.0, 590.0)
px, mm, Y, Z = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z

# the picture leans: the slide's top climbs 10 rows from front to back. Y and Z take columns and
# rows of the levelled picture, and P takes them as read off the picture itself
LEAN, PIVOT = 0.0063, (1000.0, 600.0)


def level(col, row):
    return col - LEAN * (row - PIVOT[1]), row + LEAN * (col - PIVOT[0])


def P(col, row):
    col, row = level(col, row)
    return Y(col), Z(row)


def raw(y, z):
    """The point of the picture that P puts at y and z."""
    col, row = 1670 + y / px(1), 590 - z / px(1)
    row = (row + LEAN * PIVOT[0] - LEAN * (col - LEAN * PIVOT[1])) / (1 + LEAN * LEAN)
    return col + LEAN * (row - PIVOT[1]), row


def outline(pts):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in pts]


def spline(pts, steps=2):
    """A smooth line through points of any number of values, its last point included."""
    out = []
    for i in range(len(pts) - 1):
        a, b, c, d = (pts[max(0, min(len(pts) - 1, k))] for k in (i - 1, i, i + 1, i + 2))
        for s in range(steps):
            t = s / steps
            out.append(tuple(0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - u) * t ** 2
                                    + (3 * q - p - 3 * r + u) * t ** 3) for p, q, r, u in zip(a, b, c, d)))
    return out + [tuple(pts[-1])]


BORE_ROW, SPRING_ROW = 163.4, 309.0
BORE_Z, SPRING_Z = Z(BORE_ROW), Z(SPRING_ROW)
BARREL = mm(120.0)
MUZZLE_Y = Y(3.7)
BREECH_Y = MUZZLE_Y + BARREL

SLIDE_HALF, NOSE_HALF, TUNNEL_HALF = mm(11.2), mm(8.65), mm(7.6)
FRAME_HALF = mm(12.8)
GAP = mm(0.15)

HAMMER_PIN = P(1722, 272)
HAMMER_PEG = P(1743, 369)
TRIGGER_PIN = P(1050, 378)
SLIDE_STOP_PIN = P(1066, 286)
SAFETY_PIN = P(1577, 316)
MAG_BUTTON = P(1305, 652)
MAG_CATCH = (0.0, *MAG_BUTTON)
RED_DOT = P(1411, 252)
SCREW, SCREW_R = P(1770, 893), mm(3.2)

COLUMN = Column(Y(1541), Y(1858), Z(1335), 16.5)

MAG = "Mag_16"
COLLECTIONS = ("Base", MAG, "Cutters")
ROOT = "cz75_master"
PREFIX = "CZ75"
made = Maker(PREFIX)
magazine = Maker(PREFIX, MAG)
