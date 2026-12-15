import os

import bpy
from weapon_kit import live, mesh
from weapon_kit.frame import RightFrame
from weapon_kit.scene import finish, part

from . import barrel, fitted, frame, receiver, sights, studied
from .frame import mm
from .shading import material
from .shape import groove, notches, section_loft, stations

REFERENCE = os.path.join(live.main_tree(), "refs", "aks-74u", "images", "wp-01-AKS74U-noBG.jpg")
REF_W, REF_H = 1280, 536
MUZZLE_COL, BUTT_COL = 1251.0, 19.0
OVERALL = 0.735
K = OVERALL / (MUZZLE_COL - BUTT_COL)

TRUNNION_COL = 848.0
TANG_COL = 400.0
BORE_ROW = 142.0
_ROW = BORE_ROW + frame.BORE_Z / K
FRONT = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL,
                   TRUNNION_COL + frame.RECEIVER_FRONT_Y / K, _ROW)
REAR = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL,
                  TANG_COL + frame.RECEIVER_REAR_Y / K, _ROW)

WOOD = material("Wood")
BLUED = material("Blued")
STEEL = material("Steel")
PLUM = material("Plum")

BORE_Z = FRONT.Z(BORE_ROW)
HINGE_BLOCK = [(820, 62), (872, 62), (872, 112), (820, 112)]
SIGHT_HUMP = [(652, 72), (662, 45), (668, 38), (700, 40), (712, 55), (716, 72)]
FLIP_COL, FLIP_TOP_ROW = 685, 43
HUMP_WALL_HALF = mm(8.0)
UPPER_TOP = [(872, 68), (1067, 68)]
UPPER_BOTTOM = [(872, 112), (1067, 112)]
LOWER_TOP = [(850, 113), (1068, 113)]
LOWER_BOTTOM = [(850, 200), (862, 203), (880, 198), (1000, 186), (1068, 180)]
SIGHT_BASE = [(1067, 80), (1113, 80), (1113, 167), (1067, 167)]
SIGHT_TOWER = [(1072, 86), (1080, 45), (1088, 40), (1106, 40), (1110, 50), (1110, 86)]
SIGHT_DRUM, SIGHT_DRUM_R = (1097, 66), mm(5.2)
SIGHT_HALF = mm(9.0)
BOOSTER = (1110, 1207)
BOOSTER_R = mm(13.9)
CONE_NECK_R, CONE_MOUTH_R = mm(6.0), mm(11.9)
STOCK_HINGE = [(350, 130), (400, 130), (400, 210), (350, 210)]
UPPER_STRUT = [(390, 145), (40, 166)]
LOWER_STRUT = [(372, 200), (55, 305)]
BUTT = [(20, 163), (60, 163), (62, 187), (66, 215), (78, 265), (80, 300), (70, 314),
        (42, 316), (35, 290), (28, 240), (22, 190)]
HINGE_PIN = (352, 170)
GRIP = [(418, 200), (518, 200), (505, 240), (495, 280), (485, 320), (477, 355), (470, 372),
        (440, 374), (410, 368), (404, 340), (408, 300), (413, 250)]


def _f(cols_rows):
    return [FRONT.P(c, r) for c, r in cols_rows]


def _r(cols_rows):
    return [REAR.P(c, r) for c, r in cols_rows]


def _lerp(y0, a, y1, b):
    def f(y):
        t = (y - y0) / (y1 - y0)
        return a + (b - a) * max(0.0, min(1.0, t))
    return f


def _hinge_block(bm):
    mesh.slab(bm, _f(HINGE_BLOCK), -mm(12.5), mm(12.5), mm(1.5))


HUMP_SINK = mm(5.0)


def _hump(c, r):
    top = frame.Z(receiver.COVER_TOP[-1][1]) - HUMP_SINK
    return (FRONT.Y(c), top + (SIGHT_HUMP[0][1] - r) * K)


def _sight(bm):
    hump = [_hump(c, r) for c, r in SIGHT_HUMP]
    for s in (1, -1):
        x0, x1 = sorted((s * (HUMP_WALL_HALF - mm(2.5)), s * HUMP_WALL_HALF))
        mesh.slab(bm, hump, x0, x1, mm(0.8))
    y0, z0 = _hump(656, 72)
    y1, z1 = _hump(712, 66)
    inner = HUMP_WALL_HALF - mm(2.3)
    mesh.box(bm, (-inner, y1, z0), (inner, y0, z1))


def _flip(bm):
    y, z0 = _hump(FLIP_COL, 66)
    _, z1 = _hump(FLIP_COL, FLIP_TOP_ROW)
    inner = HUMP_WALL_HALF - mm(2.3)
    mesh.box(bm, (-inner, y - mm(1.0), z0 - mm(0.5)), (inner, y + mm(1.0), z1))


def _barrel(bm):
    y0 = frame.RECEIVER_FRONT_Y + mm(10.0)
    y1 = FRONT.Y(BOOSTER[0] + 20)
    n = y0 - y1
    mesh.lathe(bm, [(0, mm(7.6)), (n, mm(7.6)), (n, mm(2.73)), (n - mm(40.0), mm(2.73)),
                    (n - mm(40.0), 0.0)], (0, y0, BORE_Z), (0, -1, 0), 24)


GAS_ROW = BORE_ROW - 23.3 / (K * 1000.0)


def _front_sight(bm):
    c0, c1 = SIGHT_BASE[0][0], SIGHT_BASE[1][0]
    y0, y1 = FRONT.Y(c0), FRONT.Y(c1)
    z_gas = FRONT.Z(GAS_ROW)
    inset = 3.0 / (K * 1000.0)
    web = _f([(c0 + inset, GAS_ROW), (c1 - inset, GAS_ROW), (c1 - inset, BORE_ROW),
              (c0 + inset, BORE_ROW)])
    barrel.gas_block(bm, y0, y1, y1 + mm(1.0), z_gas, web, web_r=0.0)
    top = SIGHT_BASE[0][1]
    foot = GAS_ROW - 4.0 / (K * 1000.0)
    block = [(c0 + inset, top), (c1 - inset, top), (c1 - inset, foot), (c0 + inset, foot)]
    half = SIGHT_HALF - mm(1.1)
    mesh.prism(bm, _f(block), -half, half)
    bottom = SIGHT_BASE[2][1]
    lug_top = BORE_ROW + 8.0 / (K * 1000.0)
    lug = [(c0 + inset, lug_top), (c1 - inset, lug_top), (c1 - inset, bottom),
           (c0 + inset, bottom)]
    mesh.slab(bm, _f(lug), -mm(4.5), mm(4.5), mm(1.5))


def _booster(bm):
    y0, y1 = FRONT.Y(BOOSTER[0]), FRONT.Y(BOOSTER[1])
    crown = FRONT.px(20.0)
    mesh.lathe(bm, [(0, mm(7.7)), (0, BOOSTER_R), (y0 - y1, BOOSTER_R), (y0 - y1, mm(3.5)),
                    (crown, mm(3.5)), (crown, mm(7.7))],
               (0, y0, BORE_Z), (0, -1, 0), 24, closed=True)


def _cone(bm):
    y0, y1 = FRONT.Y(BOOSTER[1]), FRONT.Y(MUZZLE_COL)
    neck = FRONT.px(10.0)
    mesh.lathe(bm, [(-mm(2.0), mm(3.5)), (-mm(2.0), CONE_NECK_R), (neck, CONE_NECK_R),
                    (y0 - y1, CONE_MOUTH_R), (y0 - y1, mm(9.0))], (0, y0, BORE_Z), (0, -1, 0),
               24, closed=True)


def _upper(bm):
    section_loft(bm, _f(UPPER_TOP), _f(UPPER_BOTTOM), mm(15.0),
                 stations(FRONT.Y(872), FRONT.Y(1067), 4), mm(2.0), mm(12.0))


LOWER_SLOTS = [(912, 957), (990, 1030)]
LOWER_SLOT_ROW = 120
GROOVE = (855, 1035, 132)
GROOVE_R = mm(9.0)
GROOVE_DEPTH = mm(2.5)


def _lower_half():
    return _lerp(FRONT.Y(850), mm(21.0), FRONT.Y(1068), mm(19.0))


def _lower(bm):
    y0, y1 = FRONT.Y(850), FRONT.Y(1068)
    section_loft(bm, _f(LOWER_TOP), _f(LOWER_BOTTOM), _lower_half(),
                 stations(y0, y1, 10), mm(11.0), mm(3.0))


def _lower_cut(bm):
    top = FRONT.Z(LOWER_TOP[0][1])
    notches(bm, [(FRONT.Y(a), FRONT.Y(b)) for a, b in LOWER_SLOTS], top,
            top - FRONT.Z(LOWER_SLOT_ROW), up=False)
    c0, c1, row = GROOVE
    groove(bm, FRONT.Y(c0), FRONT.Y(c1), FRONT.Z(row), _lower_half(), GROOVE_DEPTH, GROOVE_R)


def _grip(bm):
    fitted.build_grip74(bm)


def _stock_hinge(bm):
    mesh.slab(bm, _r(STOCK_HINGE), -mm(13.0), mm(13.0), mm(1.5))


def _stock(bm):
    mesh.slab(bm, mesh.strip(_r(UPPER_STRUT), REAR.px(20.0)), -mm(7.0), mm(7.0), mm(1.5))
    mesh.slab(bm, mesh.strip(_r(LOWER_STRUT), REAR.px(16.0)), -mm(6.0), mm(6.0), mm(1.5))
    mesh.slab(bm, _r(BUTT), -mm(9.0), mm(9.0), mm(2.0))


def build():
    body = bpy.data.objects["AKM_Receiver"]
    front = FRONT.Y(HINGE_BLOCK[0][0]) - mm(1.5)
    cover = part("AKSU_TopCover", "Top_AKS74U", receiver.cover_build(front_y=front), STEEL,
                 parent=body)
    receiver.finish_cover(cover, front)
    receiver.cover_ribs("AKSU_TopCoverRibs", "Top_AKS74U", cover)
    receiver.cover_button("AKSU_CoverButton", "Top_AKS74U", cover)
    sight = part("AKSU_RearSight", "Top_AKS74U", _sight, STEEL, parent=cover)
    finish(sight, mm(0.4), segments=1)
    fy, fz = _hump(FLIP_COL, 66)
    _, ftop = _hump(FLIP_COL, FLIP_TOP_ROW)
    flip = part("AKSU_RearSightFlip", "Top_AKS74U", _flip, STEEL, parent=sight,
                origin=(0.0, fy, fz))
    finish(flip, mm(0.2), segments=1, cut=sights.notch(fy - mm(1.0), fy + mm(1.0), ftop))
    hinge = part("AKSU_HingeBlock", "Top_AKS74U", _hinge_block, STEEL, parent=body)
    finish(hinge, mm(0.4), segments=1)
    b = part("AKSU_Barrel", "Front_AKS74U", _barrel, BLUED)
    finish(b, mm(0.4), segments=1)
    fs = part("AKSU_FrontSight", "Front_AKS74U", _front_sight, BLUED, parent=b)
    finish(fs, mm(0.8), segments=1)
    ears = part("AKSU_FrontSightEars", "Front_AKS74U", sights.ears(_f(SIGHT_TOWER), SIGHT_HALF),
                BLUED, parent=fs)
    finish(ears, mm(0.4), segments=1)
    drum = FRONT.P(*SIGHT_DRUM)
    post = part("AKSU_FrontSightPost", "Front_AKS74U",
                sights.post(drum, SIGHT_DRUM_R, FRONT.Z(40) - mm(2.5), SIGHT_HALF), BLUED,
                parent=fs, origin=(0.0,) + drum)
    finish(post, mm(0.1), segments=1)
    booster = part("AKSU_Booster", "Front_AKS74U", _booster, BLUED, parent=b,
                   origin=(0.0, FRONT.Y(BOOSTER[0]), BORE_Z))
    finish(booster, mm(0.5), segments=1)
    cone = part("AKSU_FlashCone", "Front_AKS74U", _cone, BLUED, parent=booster,
                origin=(0.0, FRONT.Y(BOOSTER[1]), BORE_Z))
    finish(cone, mm(0.4), segments=1)
    upper = part("AKSU_HandguardUpper", "Furniture_AKS74U", _upper, WOOD)
    finish(upper, mm(0.6), segments=1)
    lower = part("AKSU_HandguardLower", "Furniture_AKS74U", _lower, WOOD)
    finish(lower, mm(0.6), segments=1, cut=_lower_cut)
    grip = part("AKSU_Grip", "Furniture_AKS74U", _grip, PLUM)
    finish(grip, mm(0.3), segments=1)
    fitted.unbevel(grip)
    sh = part("AKSU_StockHinge", "Stock_AKS74U", _stock_hinge, STEEL, parent=body)
    finish(sh, mm(0.4), segments=1)
    stock = part("AKSU_Stock", "Stock_AKS74U", _stock, STEEL, parent=sh,
                 origin=(frame.RECEIVER_HALF,) + REAR.P(*HINGE_PIN))
    finish(stock, mm(0.5), segments=1)
    return b
