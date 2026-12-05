import os

from weapon_kit import live
from weapon_kit.frame import RightFrame

WEAPON = "remington_870"
OUT = live.out(WEAPON)
REFERENCE = os.path.join(OUT, "refs", "right-imfdb04-level.png")
FURNITURE_REFERENCE = os.path.join(OUT, "refs", "right-imfdb06-level.png")
FOREND_REFERENCE = os.path.join(OUT, "refs", "right-imfdb05-level.png")
REF_W, REF_H = 2441, 485
MUZZLE_COL, BUTT_COL = 2436.0, 5.0
OVERALL = 0.978

GRIP_COL, GRIP_ROW = 775.0, 78.0

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, GRIP_COL, GRIP_ROW)
MM_PER_PX = FRAME.mm_per_px
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P

Q_SCALE = 2.79


def Q(col, row):
    return P(1322.0 + (col - 485.0) * Q_SCALE, 16.5 + (row - 10.5) * Q_SCALE)


R_SCALE = 2.76
FOREND_FRAME = RightFrame(FOREND_REFERENCE, 900, 182, 890.6,
                          890.6 - (MUZZLE_COL - BUTT_COL) / R_SCALE, OVERALL,
                          489.6 - (1322.0 - GRIP_COL) / R_SCALE,
                          9.5 + (GRIP_ROW - 16.5) / R_SCALE)
R = FOREND_FRAME.P


BARREL = mm(457.2)
MUZZLE_Y = Y(MUZZLE_COL)

RECEIVER_REAR_TOP = P(831, 50)
RECEIVER_REAR_BOTTOM = P(860, 165)
RECEIVER_FRONT_Y = Y(1322)
RECEIVER_TOP_Z = Z(16.5)
RECEIVER_BOTTOM_Z = Z(159)
RECEIVER_HALF = mm(17.0)
EJECTION_PORT = (1102, 1287, 34, 92)

BORE_Z = Z(51.75)
BARREL_R_MUZZLE = px(26.25)
BARREL_R_BREECH = px(30.75)
BARREL_TAPER_END_Y = Y(1465)
BEAD = P(2398, 14)
BEAD_R = mm(1.6)

TUBE_Z = Z(124)
TUBE_R = px(30.0)
TUBE_FRONT_Y = Y(2436)
COUPLING = (2017, 2065)
COUPLING_R = px(36.5)
LUG = (2006, 2017)

CLAMP = (2252, 2302)
SWIVEL = P(2277, 182)

FOREND_HALF = mm(23.0)
PUMP_STROKE = mm(76.0)

BOLT = (1110, 1290, 40, 88)
BOLT_HALF = mm(12.0)

TRIGGER_PIVOT = P(893, 166)
SAFETY = P(866, 175)
SAFETY_R = mm(4.0)
ACTION_RELEASE = P(1030, 180)

STOCK_HALF = mm(21.0)
WRIST_HALF = mm(17.0)

PUMP_PIVOT = (0.0, R(569.5, 0.0)[0], TUBE_Z)
BOLT_PIVOT = (0.0, Y(BOLT[1]), Z((BOLT[2] + BOLT[3]) / 2))
CARRIER_PIVOT = (0.0, Y(1112), RECEIVER_BOTTOM_Z + mm(8.0))

BUILT_LENGTH = px(MUZZLE_COL - (1322.0 + (10.0 - 485.0) * Q_SCALE))

COLLECTIONS = ("Base", "Cutters")
ROOT = "remington_870_master"
