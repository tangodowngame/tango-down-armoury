import math
import os

from weapon_kit import live
from weapon_kit.frame import Frame
from weapon_kit.pistol import Maker
from weapon_kit.pistol.relief import Relief
from weapon_kit.revolver import Cylinder, Hinge

WEAPON = "colt_python"
REFERENCES = os.path.join(live.main_tree(), "refs", "colt-python", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-02-Colt-Python.jpg")
REF_W, REF_H = 700, 411

# the scale is the published 4 inch barrel, from the crown to its rear end in the cylinder window
MUZZLE_COL, BREECH_COL, BUTT_COL = 4.4, 300.9, 696.0
BARREL = 0.1016
OVERALL = BARREL * (BUTT_COL - MUZZLE_COL) / (BREECH_COL - MUZZLE_COL)

FRAME = Frame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, 560.0, 215.0)
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P
MM = 1 / FRAME.mm_per_px  # picture columns to a millimetre
RELIEF = Relief(FRAME)

BORE_ROW, HUB_ROW = 63.0, 162.0
BORE_Z, MUZZLE_Y = Z(BORE_ROW), Y(MUZZLE_COL)
PITCH = mm(12.0)

# half widths in mm. No picture shows the gun from the front or above, so these are judged
FRAME_HALF, GUARD_HALF, TUBE_R = 7.0, 4.7, 8.4

WINDOW = (296.0, 418.0, 39.8, 156.4)  # columns and rows
CYL = Cylinder(Y(301.5), Y(413.2), BORE_Z - PITCH, mm(19.5), PITCH)
HINGE = Hinge(CYL, mm(4.35), Z(HUB_ROW), mm(3.6))

HAMMER_PIN = P(477.0, 141.0)
TRIGGER_PIN = P(396.0, 168.0)

COLLECTIONS = ("Base", "Cutters")
ROOT = "colt_python_master"
PREFIX = "Python"
made = Maker(PREFIX)


def ellipse(reach, drop, steps=3):
    """(how far in, how far down) round an edge from its outside to the flat, as Relief rounds one."""
    return [(reach * (1 - math.cos(a)), drop * (1 - math.sin(a))) for a in (math.pi / 2 * k / steps for k in range(steps + 1))]
