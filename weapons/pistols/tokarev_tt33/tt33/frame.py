import math
import os

import numpy as np

from weapon_kit import live
from weapon_kit.frame import Frame
from weapon_kit.pistol import Maker
from weapon_kit.pistol.magazine import Column
from weapon_kit.pistol.relief import Relief

WEAPON = "tokarev_tt33"
REFERENCES = os.path.join(live.main_tree(), "refs", "tt-pistol", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-06-Polish-M48-Tokarev.jpg")
RIGHT_REFERENCE = os.path.join(REFERENCES, "imfdb-03-TT-33.jpg")
REF_W, REF_H = 2000, 1375
MUZZLE_COL, BUTT_COL = 1.0, 1997.0
OVERALL = 0.195

FRAME = Frame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 1333.0, 620.0)
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P
RELIEF = Relief(FRAME)
MM = 1 / px(1000)  # picture columns in a millimetre

# the right side picture's columns and rows beside the left one's, at the same landmarks: muzzle,
# slide's nose, dust cover, slide stop pin, magazine button, rear sight and tang; slide's top and
# foot, pin, dust cover, button, trigger guard, handle's foot and magazine's foot
RIGHT_COLS = ((6.6, 1997), (101, 1718), (231, 1333), (326, 1067), (525, 480), (680, 30), (692.7, 1))
RIGHT_ROWS = ((7, 1), (32, 67), (108.5, 282), (127, 337), (151, 412), (227, 633), (254, 711), (444, 1276), (458, 1326))


def right(col, row):
    """A point read off the right side picture, as a column and row of the left one."""
    return float(np.interp(col, *zip(*RIGHT_COLS))), float(np.interp(row, *zip(*RIGHT_ROWS)))


def outline(pts, at=None):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(*(at(c, r) if at else (c, r))), mm(k)) for c, r, k in pts]


def belly(half, sag, steps=6, row=338.0):
    """The rounded underside of the recoil spring's tunnel as (x, z), from its left side's foot at
    `row` round to the right; `half` and `sag` in mm."""
    r = (half * half + sag * sag) / (2 * sag)
    a0 = math.asin(half / r)
    return [(mm(r * math.sin(a)), Z(row) - mm(sag - r * (1 - math.cos(a)))) for a in (a0 - a0 * k / steps for k in range(2 * steps + 1))]


TOP, CREASE, SLIDE_FOOT, FRAME_TOP = 67.0, 109.0, 283.2, 283.6
BORE_ROW, SPRING_ROW = 178.0, 300.0
BORE_Z, SPRING_Z = Z(BORE_ROW), Z(SPRING_ROW)
BARREL = mm(116.0)
MUZZLE_Y = Y(MUZZLE_COL)
NOSE_COL = 31.0
# the barrel's hood runs on over the breech: the published length is taken to its end
BREECH_COL = 1146.0
HOOD_COL = MUZZLE_COL + BARREL / px(1)
TRAVEL = 46.0  # mm, from the notch in the slide to the lug of the slide stop

# half widths in mm. No square front or top view was found
SLIDE_HALF, FRAME_HALF, GUARD_HALF, TUNNEL_HALF = 11.0, 11.1, 5.0, 9.6
PANEL_OUT = 14.7

HAMMER_PIN = P(1850, 318)
SLIDE_STOP_PIN = P(1067, 337)
MAG_BUTTON = P(1333, 633)
MAG_CATCH = (0.0, *MAG_BUTTON)
CROSS_PIN = P(1610, 131)

LEAN = 0.203  # how far the handle goes back for its drop
COLUMN = Column(Y(1486), Y(1877), Z(1290), math.degrees(math.atan(LEAN)))

STAR = P(*right(137, 293))
MEDAL_R, STAR_R, STAR_INNER = mm(10.9), mm(10.0), mm(3.85)

MAG = "Mag_8"
COLLECTIONS = ("Base", MAG, "Cutters")
ROOT = "tokarev_tt33_master"
PREFIX = "TT33"
made = Maker(PREFIX)
magazine = Maker(PREFIX, MAG)
