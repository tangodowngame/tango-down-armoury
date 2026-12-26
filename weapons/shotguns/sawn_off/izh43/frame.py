"""A cut-down Baikal IZh-43, read off a photograph of the whole gun's right side. The one published size
is the barrels' length, so the scale comes from the breech and the muzzle in that picture."""
import os

from weapon_kit import live
from weapon_kit.frame import RightFrame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm

WEAPON = "sawn_off"
REFERENCES = os.path.join(live.main_tree(), "refs", "izh-43", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-01-Dubeltowkaizh43emjg6.jpg")
REF_W, REF_H = 1024, 202
WHOLE_BARRELS = mm(722.5)  # published: 720 to 725 mm
BREECH_COL, MUZZLE_COL = 345.0, 1010.0
GRIP_COL, GRIP_ROW = 232.0, 82.0


class Level(RightFrame):
    """The picture's bores climb 8 rows from the breech to the muzzle. Here they are level."""

    TILT = 8.0 / (MUZZLE_COL - BREECH_COL)

    def P(self, col, row):
        return self.Y(col), self.Z(row + self.TILT * (col - BREECH_COL))


FRAME = Level(REFERENCE, REF_W, REF_H, MUZZLE_COL, BREECH_COL, WHOLE_BARRELS, GRIP_COL, GRIP_ROW)
px, Y, P = FRAME.px, FRAME.Y, FRAME.P

BARREL = mm(305.0)  # judged: 12 inches, which leaves 24 mm of barrel in front of the wood
BREECH_Y = Y(BREECH_COL)
MUZZLE_Y = BREECH_Y - BARREL
BORE_Z = P(BREECH_COL, 30.0)[1]

HALF = mm(22.5)  # half the action's width, judged: no picture shows it from above
PIN = P(384.0, 53.7)
KNUCKLE = P(384.0, 41.3)[1] - PIN[1]
OPEN = 36.0  # degrees

LEVER_AT = P(329.0, 25.0)
LEVER_TURN = 30.0
EJECT = mm(6.0)

COLLECTIONS = ("Base", "Cutters")
ROOT = "sawn_off_master"
PREFIX = "SawnOff"
made = Maker(PREFIX)


def line(points):
    """(col, row) points to (y, z)."""
    return [P(*p) for p in points]


def pts(points):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in points]
