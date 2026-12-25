import math
import os

from weapon_kit import live
from weapon_kit.frame import Frame
from weapon_kit.pistol import Maker
from weapon_kit.pistol.magazine import Column

WEAPON = "sig_p226"
REFERENCES = os.path.join(live.main_tree(), "refs", "sig-sauer-p226", "images")
REFERENCE = os.path.join(REFERENCES, "wp-01-SIG-Sauer-P226-neu.jpg")
RIGHT_REFERENCE = os.path.join(REFERENCES, "imfdb-01-SigP226.jpg")
REF_W, REF_H = 1280, 960
MUZZLE_COL, BUTT_COL = 47.0, 1242.0
OVERALL = 0.196

FRAME = Frame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 1088.0, 385.0)
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P


def outline(pts):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in pts]


def curve(pts, steps=3):
    """A smooth line through (col, row) points, as points of radius 0 for an outline."""
    out = []
    for i in range(len(pts) - 1):
        a, b, c, d = (pts[max(0, min(len(pts) - 1, k))] for k in (i - 1, i, i + 1, i + 2))
        for s in range(steps):
            t = s / steps
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t ** 2
                                    + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)) + (0,))
    return tuple(out) + ((*pts[-1], 0),)


BORE_ROW = 124.0
BORE_Z = Z(BORE_ROW)
BARREL = mm(112.0)
MUZZLE_Y = Y(MUZZLE_COL)
BREECH_Y = MUZZLE_Y + BARREL
ROD_Z = Z(232)

SLIDE_HALF, SLIDE_UPPER = mm(13.4), mm(11.8)
FRAME_HALF, WIDE_HALF = mm(13.2), mm(15.3)
HANDLE_HALF = mm(14.2)
LUG_HALF = mm(10.7)

HAMMER_PIN = P(1092, 248)
TRIGGER_PIN = P(701, 277)
TAKEDOWN_PIN = P(569, 226)
DECOCKER_PIN = P(1000, 300)
SLIDE_CATCH_PIN = P(760, 240)
MAG_BUTTON = P(853, 407)
MAG_CATCH = (0.0, *MAG_BUTTON)

COLUMN = Column(Y(900), Y(1110), Z(650), 15.64)

MAG, SUPPRESSOR = "Mag_15", "Suppressor"
COLLECTIONS = ("Base", MAG, SUPPRESSOR, "Cutters")
ROOT = "p226_master"
PREFIX = "P226"
made = Maker(PREFIX)
magazine = Maker(PREFIX, MAG)


def lug(col, bottom, inset, grow=0.0, top=139.0, steps=4):
    """The slide's nose block across the gun: flat sides and a deep, rounded underside. The dust
    cover is hollowed to the same shape, `grow` larger, because the block slides back inside it."""
    half, z = LUG_HALF - inset + grow, Z(bottom) - grow
    side = Z(236 - (283 - bottom) * 0.6)
    right = [(half, Z(top))]
    for i in range(steps + 1):
        a = math.pi / 2 * i / steps
        right.append((half - mm(7.7) * (1 - math.cos(a)), side - (side - z) * math.sin(a)))
    return [(x, Y(col), z_) for x, z_ in right + [(-x, z_) for x, z_ in reversed(right)]]
