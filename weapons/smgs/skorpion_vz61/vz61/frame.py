import os

from weapon_kit import live
from weapon_kit.frame import Frame

WEAPON = "vz61"
OUT = live.out(WEAPON)
REFS = os.path.join(live.main_tree(), "refs", "skorpion-vz-61", "images")
REFERENCE = os.path.join(REFS, "wp-01-Sa-vz-61-korpion.jpg")
RIGHT_REFERENCE = os.path.join(REFS, "imfdb-01-CZ-Vz-61.jpg")
REF_W, REF_H = 1280, 790
MUZZLE_COL, BUTT_COL = 17.0, 1262.0
OVERALL_FOLDED = 0.270
PUBLISHED_OPEN = 0.517
OVERALL_OPEN = 0.5313

GRIP_COL, GRIP_ROW = 1110.0, 330.0

FRAME = Frame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL_FOLDED, GRIP_COL,
              GRIP_ROW)
MM_PER_PX = FRAME.mm_per_px
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P

MUZZLE_Y = Y(MUZZLE_COL)
BORE_ROW = 168.0
BORE_Z = Z(BORE_ROW)
BARREL = mm(115)
CHAMBER_Y = MUZZLE_Y + BARREL
SIGHT_RADIUS = mm(148)
FRONT_POST_Y = Y(338)
REAR_SIGHT_Y = FRONT_POST_Y + SIGHT_RADIUS
WIDTH = mm(43)

RECEIVER_TOP_ROW = 76.0
SPLIT_ROW = 188.0
RECEIVER_FRONT_COL = 290.0
RECEIVER_REAR_COL = 1192.0
UPPER_HALF = mm(13.5)
LOWER_HALF = mm(12.0)

HINGE = (Y(1240), Z(150))

MAG_CATCH = (0.0, Y(720), Z(300))

COLLECTIONS = ("Base", "Stock", "Mag_20", "Cutters")
ROOT = "vz61_master"
