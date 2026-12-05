import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame, shape, sights, studied
from .frame import P, Y, Z, mm
from .shading import material

BLUED = material("Blued")
COLLECTION = "Front_AKM"
SEGS = 24

GAS_BLOCK = [(1028, 44), (1036, 50), (1072, 80), (1074, 102), (1028, 102)]
BAYONET_LUG = [(1038, 100), (1072, 100), (1072, 113), (1038, 113)]
SIGHT_BASE = [(1166, 72), (1202, 72), (1202, 108), (1166, 108)]
SIGHT_TOWER = [(1172, 75), (1180, 26), (1186, 22), (1196, 22), (1200, 30), (1200, 75)]
SIGHT_DRUM, SIGHT_DRUM_R = (1189, 45), mm(5.5)
SIGHT_WINDOW = [(1177, 59), (1192, 59), (1192, 70), (1177, 70)]
SIGHT_HALF = mm(8.5)
POST_TOP_Z = Z(22) - mm(2.5)
BRAKE_CUT = [(1206, 60), (1206, 75), (1250, 99), (1262, 99), (1262, 60)]
ROD_Z = Z(106.5)
BORE_R = mm(3.81)
BORE_DEPTH = mm(60.0)
BRAKE_BORE_R = mm(4.5)


def _barrel(bm):
    y0 = frame.RECEIVER_FRONT_Y + mm(10.0)
    length = y0 - frame.CROWN_Y
    t_gas = y0 - Y(1030)
    mesh.lathe(bm, [(0, mm(7.8)), (t_gas, mm(7.8)), (t_gas + mm(30), mm(7.0)),
                    (length, mm(7.0)), (length, BORE_R), (length - BORE_DEPTH, BORE_R),
                    (length - BORE_DEPTH, 0.0)],
               (0, y0, frame.BORE_Z), (0, -1, 0), SEGS)


GAS_BLOCK_R = mm(9.0)
GAS_WEB_HALF = mm(3.5)
GAS_BLOCK_CUT = [(1036, 30), (1036, 50), (1072, 80), (1090, 80), (1090, 30)]
SIGHT_COLLAR_R = mm(9.0)


def gas_tube(bm, y_end, z):
    r, rc, rf = (mm(v) for v in (studied.GAS_TUBE_R, studied.GAS_COLLAR[2],
                                 studied.GAS_FRONT_R))
    c0, c1 = (mm(v) for v in studied.GAS_COLLAR[:2])
    y0 = frame.SIGHT_BLOCK_FRONT_Y
    ch = mm(0.8)
    prof = [(0.0, r), (y0 - c0 - ch, r), (y0 - c0, rc), (y0 - c1, rc), (y0 - c1 + ch, rf),
            (y0 - y_end, rf)]
    mesh.lathe(bm, prof, (0, y0, z), (0, -1, 0), SEGS, phase=math.pi / SEGS)


def gas_flutes(bm, z):
    f0, f1, floor, half_deg = studied.GAS_FLUTES
    w = mm(studied.GAS_TUBE_R) * math.sin(math.radians(half_deg))
    for k in range(6):
        with mesh.transformed(bm, mesh.about((0, 0, z), (0, 1, 0), -60.0 * k)):
            mesh.box(bm, (mm(floor), mm(f1), z - w), (mm(floor) + mm(5.0), mm(f0), z + w))


def gas_block(bm, y0, y1, y_chamber, z_gas, web, web_r=mm(1.0)):
    mesh.cylinder(bm, (0, y0, frame.BORE_Z), (0, y1, frame.BORE_Z), GAS_BLOCK_R, SEGS)
    mesh.cylinder(bm, (0, y0 - mm(1.0), z_gas), (0, y_chamber, z_gas), GAS_BLOCK_R + mm(0.6),
                  SEGS)
    if web_r > 0:
        mesh.slab(bm, web, -GAS_WEB_HALF, GAS_WEB_HALF, web_r)
    else:
        mesh.prism(bm, web, -GAS_WEB_HALF, GAS_WEB_HALF)


def _gas(bm):
    gas_tube(bm, Y(1034), frame.GAS_Z)
    web = [P(c, r) for c, r in [(1030, 58), (1066, 75), (1072, 80), (1073, 92), (1030, 92)]]
    gas_block(bm, Y(GAS_BLOCK[0][0]), Y(GAS_BLOCK[3][0]), Y(GAS_BLOCK[2][0]), frame.GAS_Z,
              web)
    mesh.slab(bm, [P(c, r) for c, r in BAYONET_LUG], -mm(5.0), mm(5.0), mm(1.5))


def _gas_cut(bm):
    mesh.prism(bm, [P(c, r) for c, r in GAS_BLOCK_CUT], -mm(15.0), mm(15.0))
    gas_flutes(bm, frame.GAS_Z)


def _sight(bm):
    y0, y1 = Y(SIGHT_BASE[0][0]), Y(SIGHT_BASE[1][0])
    mesh.cylinder(bm, (0, y0, frame.BORE_Z), (0, y1, frame.BORE_Z), SIGHT_COLLAR_R, SEGS)
    block = [(1167.5, 72), (1200.5, 72), (1200.5, 84), (1167.5, 84)]
    mesh.slab(bm, [P(c, r) for c, r in block], -SIGHT_HALF, SIGHT_HALF, mm(2.5))
    lug = [(1168.5, 100), (1199.5, 100), (1199.5, 108), (1168.5, 108)]
    mesh.slab(bm, [P(c, r) for c, r in lug], -mm(4.5), mm(4.5), mm(1.5))


def _brake(bm):
    length = frame.BRAKE_REAR_Y - frame.MUZZLE_Y
    crown = frame.BRAKE_REAR_Y - frame.CROWN_Y
    mesh.lathe(bm, [(0, mm(7.1)), (0, mm(9.2)), (length, mm(9.2)), (length, BRAKE_BORE_R),
                    (crown, BRAKE_BORE_R), (crown, mm(7.1))],
               (0, frame.BRAKE_REAR_Y, frame.BORE_Z), (0, -1, 0), SEGS, closed=True)


def _brake_cut(bm):
    mesh.prism(bm, [P(c, r) for c, r in BRAKE_CUT], -mm(15.0), mm(15.0))


def _rod(bm):
    mesh.cylinder(bm, (0, Y(930), ROD_Z), (0, Y(1168), ROD_Z), mm(3.0), 16)


def retainer(bm, y_wood, z_bottom, z_top, lower_half, bottom, bottom_depths):
    y0, y1 = y_wood + mm(3.0), y_wood + mm(3.0) - mm(studied.RETAINER_LONG)
    p = mm(studied.RETAINER_PROUD)
    _, top, _, _, (d_top, _), spans = studied.upper(y_wood)
    half = max(lower_half, mm(studied.UPPER_SECTION[0])) + p
    rings = [shape.profiled_ring(y, half, z_bottom - p, z_top + p, top, (1.0, 1.0, 1.0),
                                 bottom, (d_top, bottom_depths), spans) for y in (y0, y1)]
    mesh.loft(bm, rings)
    zl = z_bottom + (z_top - z_bottom) * 0.3
    mesh.box(bm, (-half - mm(2.5), y1 + mm(1.0), zl - mm(4.0)), (-half + mm(1.0), y0 - mm(1.0),
                                                                  zl + mm(4.0)))


def _retainer(bm):
    from .furniture import LOWER_BOTTOM, UPPER_TOP
    y_wood = Y(918)
    lower = studied.lower(Y(712), Y(918))(y_wood)
    retainer(bm, y_wood, Z(LOWER_BOTTOM[-1][1]), Z(UPPER_TOP[-1][1]), lower[0], lower[3],
             lower[4])


def build():
    b = part("AKM_Barrel", COLLECTION, _barrel, BLUED)
    finish(b, mm(0.4), segments=1)
    gas = part("AKM_GasBlock", COLLECTION, _gas, BLUED, parent=b)
    finish(gas, mm(0.8), segments=1, cut=_gas_cut)
    sight = part("AKM_FrontSight", COLLECTION, _sight, BLUED, parent=b)
    finish(sight, mm(0.8), segments=1)
    ears = part("AKM_FrontSightEars", COLLECTION,
                sights.ears([P(c, r) for c, r in SIGHT_TOWER], SIGHT_HALF), BLUED, parent=sight)
    finish(ears, mm(0.4), segments=1,
           cut=sights.window([P(c, r) for c, r in SIGHT_WINDOW]))
    drum = P(*SIGHT_DRUM)
    post = part("AKM_FrontSightPost", COLLECTION,
                sights.post(drum, SIGHT_DRUM_R, POST_TOP_Z, SIGHT_HALF), BLUED, parent=sight,
                origin=(0.0,) + drum)
    finish(post, mm(0.1), segments=1)
    brake = part("AKM_Brake", COLLECTION, _brake, BLUED, parent=b,
                 origin=(0.0, frame.BRAKE_REAR_Y, frame.BORE_Z))
    finish(brake, mm(0.4), segments=1, cut=_brake_cut)
    rod = part("AKM_CleaningRod", COLLECTION, _rod, BLUED, parent=b)
    finish(rod, mm(0.3), segments=1)
    ret = part("AKM_HandguardRetainer", COLLECTION, _retainer, BLUED, parent=b)
    finish(ret, mm(0.4), segments=1)
    return b
