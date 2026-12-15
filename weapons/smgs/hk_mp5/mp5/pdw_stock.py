from weapon_kit import mesh
from weapon_kit.scene import finish, part

from .frame import Y, Z, mm
from .k_receiver import HOUSING_BOTTOM_ROW, MUZZLE_Y

COLLECTION = "Stock_PDW"
CAP_FRONT_Y = Y(418)
CAP_REAR_Y = MUZZLE_Y + mm(349)
CAP_HALF = mm(19.3)
BUTT_Y = MUZZLE_Y + mm(603)
FOLDED = mm(368)
STOCK_FRONT_Y = CAP_REAR_Y + mm(0.4)
HINGE_Y = (MUZZLE_Y + FOLDED + STOCK_FRONT_Y) / 2
STOCK_HALF = mm(7)
FOLDED_WIDTH, LEFT_REACH = mm(71), mm(23.3)
HINGE_X = -(FOLDED_WIDTH - LEFT_REACH - STOCK_HALF) / 2
KNUCKLE_R = mm(5)
BAR = (Z(39) - mm(14.5), Z(39) - mm(1.5))
KNUCKLES = ((BAR[0] - mm(2), BAR[0] + mm(4.6)), (BAR[0] + mm(4.9), BAR[1] - mm(4.9)),
            (BAR[1] - mm(4.6), BAR[1] + mm(2)))
BUTT_DEPTH = mm(20)
BUTT_BOTTOM = BAR[1] - mm(120)
BRACE = mm(12)
BRACE_REACH = mm(150)
TEETH = 9
TOOTH = mm(0.8)
HINGE = (HINGE_X, HINGE_Y, (BAR[0] + BAR[1]) / 2)
BUTT_MID_Z = (BAR[1] - mm(8) + BUTT_BOTTOM + mm(5)) / 2
SLING = ((CAP_FRONT_Y + CAP_REAR_Y) / 2 + mm(2), Z(HOUSING_BOTTOM_ROW) + mm(9))


def _cap(bm):
    y0, y1 = CAP_FRONT_Y, CAP_REAR_Y
    zb = Z(HOUSING_BOTTOM_ROW)
    cap = [(y0, Z(39), mm(3)), (y1 - mm(5), Z(39), mm(5)), (y1, Z(46), mm(3)),
           (y1, zb, mm(3)), (y0, zb, mm(0.6))]
    mesh.slab(bm, cap, -CAP_HALF, CAP_HALF, mm(2), steps=2)
    for z0, z1 in (KNUCKLES[0], KNUCKLES[2]):
        ear = [(y1 - mm(6), z0, 0.0), (HINGE_Y, z0, 0.0), (HINGE_Y, z1, 0.0), (y1 - mm(6), z1, 0.0)]
        mesh.slab(bm, ear, HINGE_X - KNUCKLE_R, HINGE_X + KNUCKLE_R, mm(0.8), steps=1)
        mesh.lathe(bm, [(0, 0), (0, KNUCKLE_R), (z1 - z0, KNUCKLE_R), (z1 - z0, 0)],
                   (HINGE_X, HINGE_Y, z0), (0, 0, 1), 12)
    mesh.lathe(bm, [(0, 0), (0, mm(3.2)), (mm(1.6), mm(3.2)), (mm(2.2), 0)],
               (HINGE_X, HINGE_Y, KNUCKLES[2][1]), (0, 0, 1), 8)


def _cap_cuts(bm):
    y, z = SLING
    slot = mesh.fillet([(y - mm(6), z - mm(2.5)), (y + mm(6), z - mm(2.5)),
                        (y + mm(6), z + mm(2.5)), (y - mm(6), z + mm(2.5))], mm(2.4), segs=2)
    mesh.prism(bm, slot, -CAP_HALF - mm(2), CAP_HALF + mm(2))


def _line(a, b, y=None, z=None):
    (ya, za), (yb, zb) = a, b
    if y is not None:
        return (y, za + (zb - za) * (y - ya) / (yb - ya))
    return (ya + (yb - ya) * (z - za) / (zb - za), z)


def _brace():
    heel = (BUTT_Y - mm(5), BUTT_BOTTOM)
    toe = (BUTT_Y - BRACE_REACH, BAR[0])
    dy, dz = toe[0] - heel[0], toe[1] - heel[1]
    n = (dy * dy + dz * dz) ** 0.5
    ny, nz = dz / n, -dy / n
    up = ((heel[0] + ny * BRACE, heel[1] + nz * BRACE), (toe[0] + ny * BRACE, toe[1] + nz * BRACE))
    return heel, toe, up


def _serrations(y1, z0, z1):
    pts = []
    for k in range(2 * TEETH + 1):
        z = z0 + (z1 - z0) * k / (2 * TEETH)
        pts.append((y1 - (TOOTH if k % 2 else 0.0), z, 0.0))
    return pts


def _stock(bm):
    y0, y1 = STOCK_FRONT_Y, BUTT_Y
    heel, toe, _ = _brace()
    outline = [(y0, BAR[1], mm(2)), (y1 - mm(6), BAR[1], mm(5)), (y1, BAR[1] - mm(6), mm(3))]
    outline += _serrations(y1, BAR[1] - mm(8), BUTT_BOTTOM + mm(5))
    outline += [(y1, BUTT_BOTTOM + mm(3), mm(2)), (y1 - mm(3), BUTT_BOTTOM, mm(2)),
                (heel[0] - mm(3), heel[1], mm(3)), (toe[0], toe[1], mm(12)), (y0, BAR[0], mm(2))]
    mesh.slab(bm, outline, -STOCK_HALF, STOCK_HALF, mm(2.5), steps=2)
    z0, z1 = KNUCKLES[1]
    with mesh.material(1):
        leaf = [(HINGE_Y - mm(2), z0, 0.0), (y0 + mm(34), z0, mm(2)), (y0 + mm(34), z1, mm(2)),
                (HINGE_Y - mm(2), z1, 0.0)]
        mesh.slab(bm, leaf, HINGE_X, -STOCK_HALF + mm(1), mm(0.6), steps=1)
        mesh.lathe(bm, [(0, 0), (0, KNUCKLE_R), (z1 - z0, KNUCKLE_R), (z1 - z0, 0)],
                   (HINGE_X, HINGE_Y, z0), (0, 0, 1), 12)


def _stock_cuts(bm):
    _, _, up = _brace()
    front = _line(*up, z=BAR[0])
    rear_y = BUTT_Y - BUTT_DEPTH
    low = _line(*up, y=rear_y)
    hole = mesh.fillet([front, (rear_y, BAR[0]), low], mm(4), segs=3)
    mesh.prism(bm, hole, -STOCK_HALF - mm(2), STOCK_HALF + mm(2))


def build():
    cap = part("MP5K_StockCap", COLLECTION, _cap, "MP5_Steel")
    cap["rub"] = 0.5
    finish(cap, mm(0.6), segments=1, angle=40, cut=_cap_cuts)
    stock = part("MP5K_StockPDW", COLLECTION, _stock, ["MP5_Furniture", "MP5_Steel"],
                 origin=HINGE)
    stock["stipple"] = 1.0
    stock["od"] = 0.85
    finish(stock, mm(0.8), segments=2, angle=50, cut=_stock_cuts)
