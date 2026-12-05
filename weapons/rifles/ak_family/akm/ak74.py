import os

from weapon_kit import live, mesh
from weapon_kit.frame import RightFrame
from weapon_kit.scene import finish, part

from . import barrel, fitted, frame, sights, studied, tang
from .frame import mm
from .shading import material
from .shape import groove, notches, profiled_butt_plate, profiled_loft, section_loft, stations

REFERENCE = os.path.join(live.main_tree(), "refs", "ak-74", "images", "imfdb-01-AK-74.jpg")
REF_W, REF_H = 4000, 1111
MUZZLE_COL, BUTT_COL = 3999.0, 2.0
OVERALL = 0.943
K = OVERALL * 1000.0 / (MUZZLE_COL - BUTT_COL) / 1000.0

TRUNNION_COL = 2117.0
TANG_COL = 1004.5
BORE_ROW = 223.5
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
BORE_R = mm(2.73)
BRAKE_BORE_R = mm(4.45)
CROWN_COL = 3800
BRAKE_REAR_COL = 3640
GAS_ROW, GAS_R = 115.5, mm(9.6)
GAS_BLOCK = [(3110, 76), (3160, 80), (3182, 92), (3192, 140), (3218, 165), (3248, 180),
             (3258, 200), (3258, 270), (3110, 270)]
BAYONET_LUG = [(3205, 268), (3255, 268), (3255, 300), (3205, 300)]
SIGHT_BASE = [(3485, 185), (3642, 185), (3642, 283), (3485, 283)]
SIGHT_TOWER = [(3540, 196), (3578, 15), (3600, 3), (3630, 5), (3642, 30), (3642, 196)]
SIGHT_WINDOW = [(3565, 120), (3612, 120), (3612, 157), (3565, 157)]
SIGHT_DRUM, SIGHT_DRUM_R = (3605, 82), mm(5.3)
SIGHT_HALF = mm(8.5)
ROD_ROW = 280
UPPER_TOP = [(2315, 41), (2800, 49)]
UPPER_BOTTOM = [(2315, 160), (2800, 160)]
LOWER_TOP = [(2119, 160), (2800, 160)]
LOWER_BOTTOM = [(2119, 350), (2150, 363), (2175, 367), (2225, 353), (2275, 336), (2325, 329),
                (2475, 324), (2625, 319), (2800, 310)]
BRAKE_PORT = [(3890, 191), (3950, 191), (3950, 255), (3890, 255)]

STOCK_TOP = [(8, 241), (75, 231), (175, 227), (325, 223), (575, 222), (625, 231), (675, 256),
             (725, 263), (775, 254), (825, 241), (875, 227), (925, 214), (975, 202),
             (1004, 201)]
STOCK_BOTTOM = [(8, 658), (75, 657), (125, 647), (175, 635), (225, 620), (325, 593),
                (425, 565), (525, 536), (625, 504), (725, 475), (825, 446), (925, 417),
                (1004, 394)]
CUT = [(245, 402), (600, 402), (612, 420), (600, 440), (245, 440), (233, 420)]
BUTT_PLATE = (2, 8)
GRIP = [(1080, 385), (1310, 385), (1300, 440), (1275, 500), (1250, 580), (1225, 660),
        (1210, 740), (1200, 799), (1175, 813), (1125, 810), (1075, 792), (1050, 781),
        (1045, 720), (1050, 651), (1075, 566), (1100, 478), (1092, 420)]


def _f(cols_rows):
    return [FRONT.P(c, r) for c, r in cols_rows]


def _r(cols_rows):
    return [REAR.P(c, r) for c, r in cols_rows]


def _lerp(y0, a, y1, b):
    def f(y):
        t = (y - y0) / (y1 - y0)
        return a + (b - a) * max(0.0, min(1.0, t))
    return f


def _barrel(bm):
    y0 = frame.RECEIVER_FRONT_Y + mm(10.0)
    length = y0 - FRONT.Y(CROWN_COL)
    t_gas = y0 - FRONT.Y(3140)
    mesh.lathe(bm, [(0, mm(7.6)), (t_gas, mm(7.6)), (t_gas + mm(30), mm(7.0)),
                    (length, mm(7.0)), (length, BORE_R), (length - barrel.BORE_DEPTH, BORE_R),
                    (length - barrel.BORE_DEPTH, 0.0)], (0, y0, BORE_Z), (0, -1, 0), 24)


def _gas(bm):
    z = FRONT.Z(GAS_ROW)
    barrel.gas_tube(bm, FRONT.Y(3120), z)
    web = _f([(3119, GAS_ROW), (3185, GAS_ROW), (3185, BORE_ROW), (3119, BORE_ROW)])
    barrel.gas_block(bm, FRONT.Y(3110), FRONT.Y(3258), FRONT.Y(3185), z, web)
    mesh.slab(bm, _f(BAYONET_LUG), -mm(5.0), mm(5.0), mm(1.5))


def _gas_cut(bm):
    barrel.gas_flutes(bm, FRONT.Z(GAS_ROW))


SIGHT_COLLAR_R = mm(9.1)


def _sight(bm):
    c0, c1 = SIGHT_BASE[0][0], SIGHT_BASE[1][0]
    mesh.cylinder(bm, (0, FRONT.Y(c0), BORE_Z), (0, FRONT.Y(c1), BORE_Z), SIGHT_COLLAR_R, 24)
    inset = 1.5 / K / 1000.0
    foot = BORE_ROW - 4.0 / K / 1000.0
    top = SIGHT_TOWER[-1][1] - 4.0
    block = [(c0 + inset, top), (c1 - inset, top), (c1 - inset, foot), (c0 + inset, foot)]
    mesh.prism(bm, _f(block), -SIGHT_HALF, SIGHT_HALF)
    bottom = SIGHT_BASE[2][1]
    lug_top = BORE_ROW + 8.0 / K / 1000.0
    lug = [(c0 + 2 * inset, lug_top), (c1 - 2 * inset, lug_top), (c1 - 2 * inset, bottom),
           (c0 + 2 * inset, bottom)]
    mesh.slab(bm, _f(lug), -mm(4.5), mm(4.5), mm(1.5))


BRAKE_COLLAR = (mm(14.15), mm(23.6))
BRAKE_R = mm(12.65)
BRAKE_FACE_R = mm(9.0)
BRAKE_MOUTH_R = mm(3.65)


def _brake(bm):
    y0 = FRONT.Y(BRAKE_REAR_COL)
    length = y0 - FRONT.Y(MUZZLE_COL)
    crown = y0 - FRONT.Y(CROWN_COL)
    rc, lc = BRAKE_COLLAR
    ch = mm(0.8)
    mesh.lathe(bm, [(0, mm(7.1)), (0, rc), (lc, rc), (lc + ch, BRAKE_R),
                    (length - mm(6.0), BRAKE_R), (length, BRAKE_FACE_R),
                    (length, BRAKE_MOUTH_R), (length - mm(12.0), BRAKE_MOUTH_R),
                    (length - mm(12.0), BRAKE_BORE_R), (crown, BRAKE_BORE_R),
                    (crown, mm(7.1))], (0, y0, BORE_Z), (0, -1, 0), 24, closed=True)


def _brake_ports(bm):
    mesh.prism(bm, _f(BRAKE_PORT), -mm(16.0), mm(16.0))


def _rod(bm):
    z = FRONT.Z(ROD_ROW)
    mesh.cylinder(bm, (0, FRONT.Y(2812), z), (0, FRONT.Y(3600), z), mm(2.4), 16)


def _retainer(bm):
    lower = _lower_section()(FRONT.Y(2800))
    barrel.retainer(bm, FRONT.Y(2800), FRONT.Z(LOWER_BOTTOM[-1][1]),
                    FRONT.Z(UPPER_TOP[-1][1]), lower[0], lower[3], lower[4])


UPPER_CAP = (2315, 2343)


def _upper(bm):
    profiled_loft(bm, _f(UPPER_TOP), _f(UPPER_BOTTOM),
                  stations(FRONT.Y(UPPER_CAP[1]), FRONT.Y(2780), 4), studied.upper)


def _upper_cap(bm):
    profiled_loft(bm, _f(UPPER_TOP), _f(UPPER_BOTTOM),
                  stations(FRONT.Y(UPPER_CAP[0]), FRONT.Y(UPPER_CAP[1] + 2), 2),
                  studied.upper_cap)


UPPER_SLOTS = [(2380, 2550), (2590, 2730)]
UPPER_SLOT_DEPTH = mm(3.0)
GROOVE = (2410, 2660, 222)
GROOVE_R = mm(8.0)
GROOVE_DEPTH = mm(2.5)


def _upper_cut(bm):
    notches(bm, [(FRONT.Y(a), FRONT.Y(b)) for a, b in UPPER_SLOTS], FRONT.Z(UPPER_BOTTOM[0][1]),
            UPPER_SLOT_DEPTH)


def _lower_section():
    return studied.lower(FRONT.Y(2119), FRONT.Y(2800), studied.AK74_LOWER_SECTIONS)


def _lower_half():
    section = _lower_section()
    return lambda y: section(y)[0]


def _lower(bm):
    y0, y1 = FRONT.Y(2119), FRONT.Y(2800)
    profiled_loft(bm, _f(LOWER_TOP), _f(LOWER_BOTTOM), stations(y0, y1, 24), _lower_section())


def _lower_cut(bm):
    c0, c1, row = GROOVE
    groove(bm, FRONT.Y(c0), FRONT.Y(c1), FRONT.Z(row), _lower_half(), GROOVE_DEPTH, GROOVE_R)


def _grip(bm):
    fitted.build_grip74(bm)


def _section():
    return studied.stock(frame.RECEIVER_REAR_Y, REAR.Y(BUTT_PLATE[1]))


def _stock(bm):
    y0, y1 = REAR.Y(BUTT_PLATE[1]), frame.RECEIVER_REAR_Y
    profiled_loft(bm, _r(STOCK_TOP), _r(STOCK_BOTTOM), stations(y0, y1, 24), _section())


CUT_DEPTH = mm(3.5)


def _stock_cut(bm):
    tang.inlet(_r(STOCK_TOP))(bm)
    c = (CUT[0][0] + CUT[1][0]) / 2
    x0 = _section()(REAR.Y(c))[0] - CUT_DEPTH
    for a, b in ((x0, mm(30.0)), (-mm(30.0), -x0)):
        mesh.prism(bm, _r(CUT), a, b)


def _butt_plate(bm):
    c0, c1 = BUTT_PLATE
    section = studied.stock(frame.RECEIVER_REAR_Y, REAR.Y(c1), proud=mm(0.5))
    profiled_butt_plate(bm, REAR.Y(c1), REAR.Y(c0), REAR.Z(659), REAR.Z(240),
                        section(REAR.Y(c1)), 0.0)


def build():
    b = part("AK74_Barrel", "Front_AK74", _barrel, BLUED)
    finish(b, mm(0.4), segments=1)
    gas = part("AK74_GasBlock", "Front_AK74", _gas, BLUED, parent=b)
    finish(gas, mm(0.8), segments=1, cut=_gas_cut)
    sight = part("AK74_FrontSight", "Front_AK74", _sight, BLUED, parent=b)
    finish(sight, mm(0.8), segments=1)
    ears = part("AK74_FrontSightEars", "Front_AK74", sights.ears(_f(SIGHT_TOWER), SIGHT_HALF),
                BLUED, parent=sight)
    finish(ears, mm(0.4), segments=1, cut=sights.window(_f(SIGHT_WINDOW)))
    drum = FRONT.P(*SIGHT_DRUM)
    post = part("AK74_FrontSightPost", "Front_AK74",
                sights.post(drum, SIGHT_DRUM_R, FRONT.Z(3) - mm(2.5), SIGHT_HALF), BLUED,
                parent=sight, origin=(0.0,) + drum)
    finish(post, mm(0.1), segments=1)
    brake = part("AK74_Brake", "Front_AK74", _brake, BLUED, parent=b,
                 origin=(0.0, FRONT.Y(BRAKE_REAR_COL), BORE_Z))
    finish(brake, mm(0.4), segments=1, cut=_brake_ports)
    rod = part("AK74_CleaningRod", "Front_AK74", _rod, BLUED, parent=b)
    finish(rod, mm(0.3), segments=1)
    ret = part("AK74_HandguardRetainer", "Front_AK74", _retainer, BLUED, parent=b)
    finish(ret, mm(0.4), segments=1)
    upper = part("AK74_HandguardUpper", "Furniture_AK74", _upper, WOOD)
    finish(upper, mm(0.6), segments=1, cut=_upper_cut)
    cap = part("AK74_HandguardCap", "Furniture_AK74", _upper_cap, STEEL, parent=upper)
    finish(cap, mm(0.4), segments=1)
    lower = part("AK74_HandguardLower", "Furniture_AK74", _lower, WOOD)
    finish(lower, mm(0.6), segments=1, cut=_lower_cut)
    grip = part("AK74_Grip", "Furniture_AK74", _grip, PLUM)
    finish(grip, mm(0.3), segments=1)
    fitted.unbevel(grip)
    stock = part("AK74_Stock", "Stock_AK74", _stock, WOOD)
    finish(stock, mm(0.8), segments=1, cut=_stock_cut)
    tang.build("AK74", "Stock_AK74", stock, _r(STOCK_TOP), STEEL)
    plate = part("AK74_ButtPlate", "Stock_AK74", _butt_plate, STEEL, parent=stock)
    finish(plate, mm(0.5), segments=1)
    return b
