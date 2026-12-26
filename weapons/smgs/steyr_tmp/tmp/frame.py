import os

from weapon_kit import live, mesh
from weapon_kit.frame import Frame
from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm
from weapon_kit.pistol.curve import curve
from weapon_kit.shapes import lerp_line

WEAPON = "steyr_tmp"
REFERENCE = os.path.join(live.main_tree(), "refs", "steyr-tmp", "images", "wp-01-Steyr-TMP-9mmPara-001.jpg")
MUZZLE_COL, HEEL_COL = 102.0, 1131.0
OVERALL = mm(282.0)  # published. It fits the bare threaded tube; with the long sleeve on, the gun is 322 mm

FRAME = Frame(REFERENCE, 1280, 960, MUZZLE_COL, HEEL_COL, OVERALL, 790.0, 430.0)
Y, Z, P, px = FRAME.Y, FRAME.Z, FRAME.P, FRAME.px

BORE_ROW = 194.5
BORE_Z = Z(BORE_ROW)
MOUTH = Y(MUZZLE_COL)
BARREL = mm(130.0)
BREECH = Y(704.0)  # the port's front edge, just ahead of the magazine
# 130 mm of barrel does not reach the mouth of the tube, so the muzzle stands back inside it
MUZZLE = BREECH - BARREL
JACKET = mm(10.8)
THREAD = (102.0, 150.0)

# No picture shows the gun from the front, the rear or above. These half widths come from the magazine, which has to
# hold a double column of 9 mm rounds, and from the walls that have to stand round it.
HALF = mm(18.5)
SPINE_HALF = mm(8.5)

ROOM_HALF = mm(13.6)
BOLT_TRAVEL = mm(38.0)  # the cocking handle goes with it

GRIP_FOOT = 650.0
MAG_AT = (0.0, Y(844.4), Z(GRIP_FOOT))
TRIGGER = P(590.0, 270.0)
SELECTOR = P(692.0, 281.5)
CATCH = P(693.0, 361.0)
# the pins: middle, radius on the left and on the right, all in mm; the ring moulded round each is only drawn
PINS = ((P(1006.0, 226.0), 1.9, 3.8), (P(865.0, 236.0), 0.0, 3.0))  # the front one ends inside the left wall

MAG, SLEEVE, SUPPRESSOR = "Mag_TMP", "Barrel_Sleeve", "Suppressor"
OPTIONS = (SLEEVE, SUPPRESSOR)
COLLECTIONS = ("Base", MAG, *OPTIONS, "Cutters")
ROOT = "steyr_tmp_master"
PREFIX = "TMP"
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


def box(bm, c0, c1, r0, r1, x0, x1):
    mesh.box(bm, (min(x0, x1), Y(c0), Z(r1)), (max(x0, x1), Y(c1), Z(r0)))
