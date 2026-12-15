import os

from weapon_kit import live
from weapon_kit.frame import Frame

WEAPON = "p90"
OUT = live.out(WEAPON)
REFS = os.path.join(live.main_tree(), "refs", "fn-p90", "images")
REFERENCE = os.path.join(REFS, "wp-01-P90-Official-No-Bg.png")
RIGHT_REFERENCE = os.path.join(REFS, "wp-04-FN-P90-Standard-Submachine-Gun-Right-Side.jpg")
REF_W, REF_H = 1280, 625
MUZZLE_COL, BUTT_COL = 80.0, 1186.0
OVERALL = 0.505

GRIP_COL, GRIP_ROW = 518.0, 373.0

FRAME = Frame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, GRIP_COL, GRIP_ROW)
MM_PER_PX = FRAME.mm_per_px
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P

BARREL = mm(264)
WIDTH = mm(55)

BORE_Z = Z(307)
MUZZLE_Y = Y(MUZZLE_COL)
BUTT_Y = Y(BUTT_COL)
BREECH_Y = Y(145) + BARREL

STOCK_HALF = mm(27.0)
BUTT_HALF = mm(27.5)
TRAY_HALF = mm(25.5)
GRIP_HALF = mm(16.5)
HOOK_HALF = mm(15.0)
HOUSING_HALF = mm(26.0)
RAIL_HALF = mm(21.0)
SIGHT_HALF = mm(15.0)
MAG_HALF = mm(23.0)

MAG_CATCH = (0.0,) + P(842, 248)
MAG_FRONT_Y, MAG_REAR_Y = Y(263), Y(845)
MAG_TOP_Z, MAG_BOTTOM_Z = Z(224), Z(272)

TRIGGER_PIN = P(432, 362)
SELECTOR_AXIS = P(441, 425)
CHARGING_PIVOT = P(279, 318)
CHARGING_STROKE = mm(72.0)
MAG_RELEASE_PIN = P(872, 262)


def outline(cols_rows, min_px=6.0):
    kept = [cols_rows[0]]
    for c, r in cols_rows[1:]:
        pc, pr = kept[-1]
        if ((c - pc) ** 2 + (r - pr) ** 2) ** 0.5 >= min_px:
            kept.append((c, r))
    c0, r0 = kept[0]
    c1, r1 = kept[-1]
    if len(kept) > 3 and ((c1 - c0) ** 2 + (r1 - r0) ** 2) ** 0.5 < min_px:
        kept.pop()
    return [P(c, r) for c, r in kept]


COLLECTIONS = ("Base", "Mag_50", "Cutters")
ROOT = "p90_master"


def weld(ob, before=mm(0.1), after=mm(0.05)):
    ob.modifiers["Weld"].merge_threshold = before
    w = ob.modifiers.new("WeldBevelled", "WELD")
    w.merge_threshold = after
    ob.modifiers.move(len(ob.modifiers) - 1, len(ob.modifiers) - 2)
    return ob
