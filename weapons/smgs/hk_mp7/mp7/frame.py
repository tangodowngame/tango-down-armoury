import os

import bpy

from weapon_kit import live
from weapon_kit.frame import Frame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm
from weapon_kit.pistol.curve import curve
from weapon_kit.shapes import lerp_line

WEAPON = "hk_mp7"
REFERENCES = os.path.join(live.main_tree(), "refs")
REFERENCE = os.path.join(REFERENCES, "raven-shield", "images", "mp7_original.jpg")
A1 = os.path.join(REFERENCES, "heckler-koch-mp7", "images", "imfdb-03-H-K-MP71A1.jpg")
REF_W, REF_H = 1400, 640
MUZZLE_COL, BUTT_COL = 27.4, 1369.5
# No length is published for the first model. The rail's teeth, and the front grip's pin to the magazine catch's
# pin, take up the same number of pixels here as in a picture of the MP7A1, whose published 415 mm fix the scale.
OVERALL = 0.4222

FRAME = Frame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 860.0, 420.0)
px, Y, Z, P = FRAME.px, FRAME.Y, FRAME.Z, FRAME.P

MUZZLE_Y = Y(MUZZLE_COL)
BORE_ROW = 234.5
BORE_Z = Z(BORE_ROW)
BARREL = mm(180)
RAIL_ROW = 77.5
RAIL_TOP = Z(RAIL_ROW)

# No picture shows the gun from the front or above. These half widths come from the 51 mm over the sling loops, from
# the MP7A1 seen at an angle, and from what has to fit inside.
FRONT_HALF = mm(19.6)
LOWER_HALF = mm(20.2)
GRIP_HALF = mm(15.8)
LOOP_X = mm(25.5)

TRIGGER = P(727.5, 287.5)
SELECTOR = P(767.8, 287.0)
CATCH = P(775, 375)
BOLT_CATCH = P(691, 282)
FRONT_GRIP = P(314.5, 338)
FRONT_SIGHT = P(334.5, 55)
REAR_SIGHT = P(1131, 57)
MAG_AT = (0.0, *P(782, 597))  # its front edge, where the grip's side is cut away

STOCK_TRAVEL = mm(223)
BOLT_TRAVEL = mm(64)
HANDLE_TRAVEL = mm(60)

MAG, MAG_20, SIGHT, SUPPRESSOR = "Mag_40", "Mag_20", "Sight_M68", "Suppressor"
OPTIONS = (MAG_20, SIGHT, SUPPRESSOR)
COLLECTIONS = ("Base", MAG) + OPTIONS + ("Cutters",)
ROOT = "hk_mp7_master"
PREFIX = "MP7"
made = Maker(PREFIX)


def pts(points):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*P(c, r), mm(k)) for c, r, k in points]


def through(points, sag=0.15):
    """A smooth line of (y, z) through (col, row) points."""
    return [P(c, r) for c, r in curve(points, sag)]


def by_row(points):
    """A smooth function of the row from (col, row) points, top to bottom."""
    line = [(r, c) for c, r in curve(points, 0.02)]
    return lambda row: lerp_line(line, row)


def found(name):
    return bpy.data.objects[PREFIX + "_" + name]
