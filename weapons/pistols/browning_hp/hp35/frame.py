import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.pistol import Maker
from weapon_kit.pistol.magazine import Column
from weapon_kit.pistol.relief import Relief

WEAPON = "browning_hp"
REFERENCES = os.path.join(live.main_tree(), "refs", "browning-hi-power", "images")
REFERENCE = os.path.join(REFERENCES, "wp-01-FN-Hi-Power.jpg")
LEFT_REFERENCE = os.path.join(REFERENCES, "imfdb-08-BrowningHiPowerNickel.jpg")
REF_W, REF_H = 1280, 894
MUZZLE_COL, BUTT_COL = 1214.6, 56.3  # of the levelled picture
OVERALL = 0.199

# the picture leans: the slide's foot climbs a pixel in 56 towards the muzzle. Y and Z take columns
# and rows of the levelled picture, and P takes them as read off the picture itself
LEAN, PIVOT = 0.018, (640.0, 450.0)


def level(col, row):
    return col - LEAN * (row - PIVOT[1]), row + LEAN * (col - PIVOT[0])


def raw(col, row):
    """The point of the picture that `level` puts at a column and row."""
    c, r = col - PIVOT[0], row - PIVOT[1]
    k = 1 + LEAN * LEAN
    return PIVOT[0] + (c + LEAN * r) / k, PIVOT[1] + (r - LEAN * c) / k


class Levelled(RightFrame):
    def P(self, col, row):
        return super().P(*level(col, row))


FRAME = Levelled(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 228.0, 400.0)
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P
RELIEF = Relief(FRAME)


def left(col, row):
    """(y, z) of a point read off the left side picture, whose landmarks lie on these lines."""
    return Y(1226.3 - 1.678 * col), Z(208 + 1.686 * (row - 112 - 0.0064 * (col - 164)))


def outline(pts, at=P):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*at(c, r), mm(k)) for c, r, k in pts]


BORE_ROW, SPRING_ROW = 153.0, 233.4
BORE_Z, SPRING_Z = Z(BORE_ROW), Z(SPRING_ROW)
SLIDE_FOOT, FRAME_TOP = 208.0, 208.2
BARREL = mm(118.0)
MUZZLE_Y = Y(MUZZLE_COL)
BREECH_Y = MUZZLE_Y + BARREL
BREECH_COL = MUZZLE_COL - BARREL / px(1)
FACE_COL = 1205.5

# half widths in mm. No square front or top view was found: they are judged from the height of the
# slide's arch at its two widths and from the magazine the handle has to hold
SLIDE_HALF, NOSE_HALF, HOUSING_HALF, HOUSING_R = 11.4, 9.7, 7.3, 9.6
FRAME_HALF, GRIP_HALF, REAR_HALF, GUARD_HALF = 10.8, 12.6, 11.4, 5.2
PANEL_OUT = 15.7

HAMMER_PIN = SAFETY_PIN = P(177, 250)
TRIGGER_PIN = P(558, 280)
SLIDE_STOP_PIN = P(633, 229)
CATCH_SCREW = P(437, 410)
MAG_BUTTON = P(432, 408)
MAG_CATCH = (0.0, *MAG_BUTTON)
SCREW, SCREW_R = P(185, 535), mm(3.35)

# the grooves along the safety's and slide stop's thumb pads: the ends of the first and last, and how many
PAD_GROOVES = (P(236, 238.6), P(306, 231), P(236, 263), P(306, 247.6), 7)
STOP_GROOVES = (left(448, 117.6), left(482, 117.6), left(448, 134), left(482, 134), 7)

COLUMN = Column(Y(336.6), Y(143.6), Z(800), 12.6)

MAG = "Mag_13"
COLLECTIONS = ("Base", MAG, "Cutters")
ROOT = "browning_hp_master"
PREFIX = "HP35"
made = Maker(PREFIX)
magazine = Maker(PREFIX, MAG)
