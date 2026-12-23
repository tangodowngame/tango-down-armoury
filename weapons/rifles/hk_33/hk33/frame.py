import os

from weapon_kit import live
from weapon_kit.frame import Frame
from weapon_kit.hk_rifle import G3_BORE_ROW, Maker, placed

WEAPON = "hk33"
REFERENCES = os.path.join(live.main_tree(), "refs", "heckler-koch-hk33", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-02-HK33w25rdMag.jpg")
REF_W, REF_H = 850, 201
MUZZLE_COL, BUTT_COL = 4.0, 845.5
OVERALL = 0.920

GRIP_COL, GRIP_ROW = 578.4, 115.5

FRAME = Frame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, GRIP_COL, GRIP_ROW)
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P

MUZZLE_Y = Y(MUZZLE_COL)
BORE_Z = Z(62.2)
TUBE_Z = Z(36.6)
TUBE_R = mm(8.1)

# where the parts that are the G3's stand on this gun
FRONT = placed((276, G3_BORE_ROW), (Y(129), BORE_Z))
HANDLE = placed((493, 75), (Y(192), TUBE_Z))
CLIP = placed((846, 125), P(341, 57))
GROUP = placed((1147, 235), P(469.7, 108.9))
REAR_SIGHT = placed((1438, G3_BORE_ROW), (Y(591), BORE_Z))
CAP = placed((1541, G3_BORE_ROW), (Y(630.5), BORE_Z))
# the press waists 2 mm higher than the G3's
DIMPLES = placed((1541, G3_BORE_ROW), (Y(630.5), BORE_Z + mm(2)))
STOCK = placed((1998.5, 224), P(BUTT_COL, 101.55))

HIDER_R = mm(10.5)
HIDER_LENGTH = mm(53.0)
BARREL = mm(390)
BARREL_MUZZLE_Y = Y(32.7)
BREECH_Y = BARREL_MUZZLE_Y + BARREL

RECEIVER_FRONT = Y(384)

# (x, z) in mm from the bore, crown to floor: the G3's section, with the tube 1 mm higher and
# the shoulder and channel 3 mm higher, where the side picture has them.
SECTION = [(0.0, 37.6), (2.6, 37.3), (5.4, 36.2), (8.4, 33.8), (10.4, 31.0), (12.1, 28.6),
           (12.5, 26.0), (12.1, 23.4), (11.5, 22.0), (8.9, 20.4), (8.1, 18.6),
           (11.1, 17.0), (14.0, 14.4), (15.8, 11.6), (17.4, 8.6), (18.1, 5.4), (18.1, -3.0),
           (17.8, -5.6), (17.0, -8.6), (13.5, -15.4)]
RECEIVER_HALF = mm(18.1)
WELL_HALF = mm(13.6)
HOUSING_HALF = mm(14.5)
ARM_HALF = mm(15.6)

MAG_CATCH = (0.0, Y(459.4), Z(118))

SUPPRESSOR = "Suppressor"
COLLECTIONS = ("Base", "Mag_25", SUPPRESSOR, "Cutters")
ROOT = "hk33a2_master"
PREFIX = "HK33A2"
made = Maker(PREFIX)
