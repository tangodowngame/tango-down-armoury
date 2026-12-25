"""Four side pictures at one scale, laid over one another at the receiver's lower front corner.
K is a large picture of the earlier PK, which has the same receiver, trigger and box; its published
1203 mm sets the scale. C is the PKM built here and B another PKM, sharper but with a shorter flash
hider. L is the left side of a later gun on the same receiver. On that scale C is 1172 mm long."""
import os

from magazines import pkm_100
from weapon_kit import live
from weapon_kit.frame import Frame, RightFrame
from weapon_kit.maker import Maker, points
from weapon_kit.mesh import mm_ as mm

WEAPON = "pkm"
IMAGES = os.path.join(live.main_tree(), "refs", "pk-machine-gun", "images")
K = RightFrame(None, 1900, 644, 1898.0, 3.5, 1.203, 505.0, 230.0)
CORNER = (987.2, 168.4)


def _laid(kind, scale, landmark, at=None, reference=None, size=(0, 0)):
    """A picture whose pixel is `scale` of K's, with its landmark at `at`, by default K's corner."""
    f = kind(reference, *size, 0.0, 1000.0, scale * K.mm_per_px, 0.0, 0.0)
    y, z = at or K.P(*CORNER)
    f.grip_col = landmark[0] - f.SIDE * y / f.px(1)
    f.grip_row = landmark[1] + z / f.px(1)
    return f


B = _laid(RightFrame, 2.098, (472.4, 113.0))
C = _laid(RightFrame, 2.3315, (419.6, 102.7), reference=os.path.join(IMAGES, "imfdb-02-PKM-mg.jpg"), size=(800, 175))
L = _laid(Frame, 2.2236, (344.0, 152.0))

BORE_Z = K.Z(99.1)
GAS_Z = K.Z(143.2)
MUZZLE_Y, BUTT_Y = C.Y(795.7), C.Y(4.4)
# the front sight is the same part on the PK, but stands further back here
F = _laid(RightFrame, 1.0, (1735.0, 99.1), (C.Y(727.0), BORE_Z))

# Half widths, from cameras fitted to the two three-quarter pictures; good to about 3 mm.
BODY = mm(19.0)
COVER = mm(18.4)
WALL = mm(14.5)
HOUSING = mm(14.0)
TRIGGER_BOX = mm(11.0)

BOX_AT = (0.0, K.Y(821.0), K.Z(185.0))
ROUND_Z, HEAD_Y = BOX_AT[2] + pkm_100.FEED_Z, BOX_AT[1] + pkm_100.HEAD_Y
TRAY_Z = ROUND_Z - mm(7.7)
LIP_X, LIP_R = pkm_100.LIP_X, pkm_100.LIP_R - mm(7.7)

HINGE = K.P(911.6, 61.6)
TRIGGER = B.P(283.1, 116.8)
SAFETY = B.P(280.5, 119.2)
FLAP_HINGE = (-mm(43.0), B.Z(50.5))
HANDLE_X, HANDLE_TRAVEL = -mm(17.0), mm(120.0)

BOX, BELT = pkm_100.COLLECTION, "Belt_PKM"
COLLECTIONS = ("Base", BOX, BELT, "Cutters")
ROOT = "pkm_master"
PREFIX = "PKM"
made = Maker(PREFIX)


def k(points_):
    return points(K, points_)


def b(points_):
    return points(B, points_)


def c(points_):
    return points(C, points_)


def left(points_):
    return points(L, points_)


def f(points_):
    return points(F, points_)


def line(frame, points_):
    """(col, radius in mm) to (y, radius)."""
    return [(frame.Y(col), mm(r)) for col, r in points_]
