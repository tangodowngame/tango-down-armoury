import os

from weapon_kit.frame import Frame

HERE = os.path.dirname(os.path.abspath(__file__))
REFERENCE = os.path.join(os.path.normpath(os.path.join(HERE, '..', '..', '..', '..')), "out", "mp5", "reference_mp5a2.png")
REF_W, REF_H = 695, 287
MUZZLE_COL, BUTT_COL = 3.0, 693.0
OVERALL = 0.680

GRIP_COL, GRIP_ROW = 388.0, 140.0

FRAME = Frame(os.path.normpath(REFERENCE), REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL,
              GRIP_COL, GRIP_ROW)
MM_PER_PX = FRAME.mm_per_px
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P


MUZZLE_Y = Y(MUZZLE_COL)
BUTT_Y = Y(BUTT_COL)
BARREL = mm(225)
CHAMBER_Y = MUZZLE_Y + BARREL
SLIDE_EXTENDED = mm(660)
SLIDE_COLLAPSED = mm(490)
HEIGHT_WITH_MAG = mm(260)
SIGHT_RADIUS = mm(340)
WIDTH = mm(50)

BORE_Z = Z(76)
TUBE_Z = Z(48)

FRONT_POST_Y = Y(50)
REAR_SIGHT_Y = FRONT_POST_Y + SIGHT_RADIUS

HOOD_TOP_ROW = 11.0
TOP_Z = Z(HOOD_TOP_ROW)
MAG_BOTTOM_Z = TOP_Z - HEIGHT_WITH_MAG

COLLECTIONS = ("Base", "Stock_Fixed", "Stock_Slide", "Mag_30", "Mag_CMag", "Sight_Dot", "Sight_M68",
               "Suppressor", "Handguard_Light", "Receiver_K", "Foregrip_K", "Stock_PDW", "Plain_K",
               "Suppressor_SD", "Handguard_SD", "Mag_Window", "Cutters")
ROOT = "mp5_master"
