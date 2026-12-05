import os

from weapon_kit import live
from weapon_kit.frame import RightFrame

WEAPON = "makarov"
OUT = live.out(WEAPON)
REFERENCE = os.path.join(OUT, "refs", "right_pm.jpg")
LEFT_REFERENCE = os.path.join(OUT, "refs", "left_pm.png")
REF_W, REF_H = 2000, 1582
MUZZLE_COL, BUTT_COL = 1998.0, 2.0
OVERALL = 0.1615

GRIP_COL, GRIP_ROW = 188.0, 660.0

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, GRIP_COL, GRIP_ROW)
MM_PER_PX = FRAME.mm_per_px
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P

MUZZLE_Y = Y(MUZZLE_COL)
REAR_Y = Y(BUTT_COL)
SLIDE_TOP_Z = Z(50)
SLIDE_SHOULDER_Z = Z(198)
SLIDE_BOTTOM_Z = Z(397)
SLIDE_FRONT_Y = Y(1978)
SLIDE_REAR_Y = Y(37)
BORE_Z = Z(200)
BARREL = mm(93.5)
BREECH_Y = MUZZLE_Y + BARREL

GRIP_HALF = mm(29.4) / 2
SLIDE_HALF = mm(11.6)
SLIDE_TOP_HALF = mm(3.6)
FRAME_HALF = mm(11.0)
GRIP_FRAME_HALF = mm(9.2)
GUARD_HALF = mm(4.0)

TRIGGER_PIN = (1098, 478)
HAMMER_PIN = (112, 438)
GUARD_PIN = (845, 795)

MAG_RAKE = (761 - 651) / (1400 - 880)
MAG_CATCH = (0.0,) + P(160, 1546)
MAG_RELEASE_PIN = P(150, 1545)

INFERRED = {
    "slide width": "23.2 mm. No top or front view; a 9x18 single-stack slide about 80% of "
                   "the 29.4 mm grip width, the share the three-quarter picture suggests.",
    "slide top": "a flat 7.2 mm across, the flanks rounding into it from row 198, where the "
                 "picture's crease runs the slide's length.",
    "frame width": "22 mm below the slide, 18.4 mm in the grip under the panel.",
    "trigger guard": "8 mm across, 3.2 mm thick in side view.",
    "bore height": "row 200, the centre of the muzzle's crown in the side picture.",
}

COLLECTIONS = ("Base", "Mag_8", "Cutters")
ROOT = "makarov_master"

LEFT_REFERENCE_WHITE = os.path.join(OUT, "refs", "left_pm_white.png")
