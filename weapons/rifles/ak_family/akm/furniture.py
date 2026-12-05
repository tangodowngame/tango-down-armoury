from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import fitted, frame, studied, tang
from .frame import P, Y, Z, mm
from .shading import material
from .shape import notches, profiled_butt_plate, profiled_loft, stations

WOOD = material("Wood")
STEEL = material("Steel")

UPPER_TOP = [(774, 37), (918, 37)]
UPPER_BOTTOM = [(774, 67), (918, 67)]
LOWER_TOP = [(712, 67), (918, 67)]
LOWER_BOTTOM = [(712, 131), (730, 135), (750, 131), (770, 124), (800, 122), (918, 117)]
GRIP = [(385, 140), (456, 138), (450, 160), (440, 178), (430, 208), (420, 237), (414, 262),
        (410, 272), (395, 274), (375, 270), (366, 258), (366, 240), (375, 215), (381, 190)]
STOCK_TOP = [(47, 95), (245, 95), (265, 100), (300, 96), (362, 82)]
STOCK_BOTTOM = [(47, 222), (100, 210), (150, 197), (200, 183), (250, 170), (300, 156),
                (350, 146), (362, 144)]
SWIVEL = [(112, 203), (138, 196), (140, 211), (114, 214)]


def _pts(cols_rows):
    return [P(c, r) for c, r in cols_rows]


UPPER_CAP = (774, 783)


def _upper(bm):
    profiled_loft(bm, _pts(UPPER_TOP), _pts(UPPER_BOTTOM),
                  stations(Y(UPPER_CAP[1]), Y(918), 4), studied.upper)


def _upper_cap(bm):
    profiled_loft(bm, _pts(UPPER_TOP), _pts(UPPER_BOTTOM),
                  stations(Y(UPPER_CAP[0]), Y(UPPER_CAP[1] + 0.5), 2), studied.upper_cap)


UPPER_SLOTS = [(792, 832), (862, 897)]
UPPER_SLOT_ROW = 62


def _upper_cut(bm):
    edge = Z(UPPER_BOTTOM[0][1])
    notches(bm, [(Y(a), Y(b)) for a, b in UPPER_SLOTS], edge, Z(UPPER_SLOT_ROW) - edge)


def _lower(bm):
    y0, y1 = Y(712), Y(918)
    profiled_loft(bm, _pts(LOWER_TOP), _pts(LOWER_BOTTOM), stations(y0, y1, 24),
                  studied.lower(y0, y1))


def _grip(bm):
    fitted.build_grip(bm)


def _stock(bm):
    y0, y1 = Y(47), frame.RECEIVER_REAR_Y
    profiled_loft(bm, _pts(STOCK_TOP), _pts(STOCK_BOTTOM), stations(y0, y1, 24),
                  studied.stock(y1, y0))


BUTT_HOLLOW = mm(3.0)


def _butt_plate(bm):
    section = studied.stock(frame.RECEIVER_REAR_Y, Y(47), proud=mm(0.5))
    profiled_butt_plate(bm, Y(48), Y(38), Z(223), Z(94), section(Y(47)), BUTT_HOLLOW)


def _swivel(bm):
    mesh.slab(bm, _pts(SWIVEL), -mm(2.0), mm(2.0), mm(0.6))


def build():
    upper = part("AKM_HandguardUpper", "Furniture_AKM", _upper, WOOD)
    finish(upper, mm(0.6), segments=1, cut=_upper_cut)
    cap = part("AKM_HandguardCap", "Furniture_AKM", _upper_cap, STEEL, parent=upper)
    finish(cap, mm(0.4), segments=1)
    lower = part("AKM_HandguardLower", "Furniture_AKM", _lower, WOOD)
    finish(lower, mm(0.6), segments=1)
    grip = part("AKM_Grip", "Furniture_AKM", _grip, material("Grip"))
    finish(grip, mm(0.3), segments=1)
    fitted.unbevel(grip)
    stock = part("AKM_Stock", "Stock_AKM", _stock, WOOD)
    finish(stock, mm(0.8), segments=1, cut=tang.inlet(_pts(STOCK_TOP)))
    tang.build("AKM", "Stock_AKM", stock, _pts(STOCK_TOP), STEEL)
    plate = part("AKM_ButtPlate", "Stock_AKM", _butt_plate, STEEL, parent=stock)
    finish(plate, mm(0.5), segments=1)
    swivel = part("AKM_SlingSwivel", "Stock_AKM", _swivel, STEEL, parent=stock)
    finish(swivel, mm(0.3), segments=1)
    return stock
