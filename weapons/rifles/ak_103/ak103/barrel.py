"""The barrel group: the barrel with its long muzzle brake, the gas block and tube, the cleaning rod and
the front sight."""
import math

from weapon_kit import mesh
from weapon_kit.ak import barrel as ak
from weapon_kit.maker import TURNED
from weapon_kit.shapes import across, crease, turned

from . import frame, shading
from .frame import BORE_Z, GAS_Z, P, Y, Z, line, made, mm, pts

BARREL = [(frame.CROWN, 5.6), (frame.CROWN - 1.4, 7.0), (1475, 7.0), (1405, 7.2), (1302, 7.2), (1299, 7.6), (1262, 7.6), (1258, 9.2)]
# round the outside from the back, then the inside from the front
BRAKE = [(1635.2, 9.6), (1639.6, 12.7), (1690, 12.7), (1691.4, 12.2), (1775, 12.0), (1778.4, 10.8), (1779.4, 7.9), (1793, 7.8),
         (1796, 6.4), (1796, 4.4), (1769.4, 4.4), (1767, 5.6), (1706.4, 5.6), (1706.4, 7.1), (1635.2, 7.1)]
# its ends, its top, and its foot at the bore and a brake's width out, where it slopes away
BRAKE_PORT = (1745.6, 1768.4, 90.6, 120.6, 134.0)
BRAKE_HOLE = 1695.0

COLLAR = [(1470.4, 7.4), (1469, 8.4), (1403.4, 8.4), (1402, 7.4)]
CHAMBER = [(1433.6, 3.6), (1433.2, 5.6), (1431, 7.6), (1427, 8.7), (1423, 9.0), (1371.4, 9.0), (1370.4, 8.6)]
WEB = [(1408, 68, 0), (1428, 68, 0), (1433.4, 78, 2), (1434.4, 84, 6), (1444.4, 95, 2), (1446, 106, 0), (1403, 106, 0),
       (1403, 95.4, 0.6), (1408.6, 90, 4), (1409.4, 83, 4), (1404.4, 78.6, 1)]
WEB_HALF = mm(6.2)
LUG = [(1448, 112, 0), (1449, 126, 2), (1451.4, 130, 1.6), (1452.4, 145, 0.8), (1469.8, 145, 0.8), (1470, 112, 0)]
LOOP_BOSS = [(1403.4, 114, 0), (1403.4, 128, 1.4), (1406, 130.4, 1.4), (1415, 130.4, 1.4), (1418.6, 126, 1.4), (1418.6, 114, 0)]
LOOP_PIN = (1411, 126.4)
VENTS = (1376.8, (58.0, 69.6))

TUBE = [(1371.8, 8.4), (1371, 9.1), (1290, 9.1), (1286, 10.0), (1262, 10.0)]
FLUTES = (1292, 1361)
ROD_ROW = 134.8

SLEEVE = [(1572.4, 7.4), (1574, 8.1), (1633.4, 8.1), (1635, 7.4)]
TOWER = [(1591, 104, 0), (1590.4, 85, 2), (1598, 52, 0), (1603.6, 33, 0), (1605.6, 26, 0), (1632.6, 26, 0), (1632.6, 104, 0)]
TOWER_HALF = mm(7.0)
# column, top row: the hood round the post, whose rear edge follows the tower's
HOOD = [(1604.6, 25), (1606.6, 18.6), (1610, 13.4), (1615, 10.8), (1626, 11.0), (1630.4, 13.0), (1632.4, 17.4)]
HOOD_HALF, HOOD_FOOT = mm(7.4), 40.0
WINDOW = (1613.4, 70.6, 13.4, 10.6)
SIGHT_LUG = [(1570.4, 112, 0), (1570.4, 144.6, 0.8), (1587, 144.6, 0.8), (1589.6, 126, 1.4), (1591, 112, 0)]
SIGHT_FOOT = [(1605, 112, 0), (1606.6, 130, 1), (1618, 130, 1), (1619.4, 112, 0)]
DRUM = P(1620, 46)


def _barrel(bm):
    end = [(Y(frame.CROWN) + frame.BARREL, mm(9.2))]
    ak.barrel(bm, BORE_Z, line(BARREL) + end, segs=22)


def _brake(bm):
    turned(bm, line(BRAKE), BORE_Z, 24, closed=True)


def _brake_cuts(bm):
    c0, c1, top, foot, low = BRAKE_PORT
    ring = [(-mm(20), Z(top)), (-mm(20), Z(low)), (-mm(5), Z(foot)), (mm(5), Z(foot)), (mm(20), Z(low)), (mm(20), Z(top))]
    mesh.loft(bm, [[(x, Y(c), z) for x, z in ring] for c in (c1, c0)])
    y = Y(BRAKE_HOLE)
    mesh.cylinder(bm, (-mm(8.4), y, BORE_Z), (-mm(16), y, BORE_Z), mm(2.6), 14)
    mesh.cylinder(bm, (0, y, BORE_Z + mm(8.4)), (0, y, BORE_Z + mm(16)), mm(2.0), 12)


def _gas_block(bm):
    turned(bm, line(COLLAR), BORE_Z, 20)
    turned(bm, line(CHAMBER), GAS_Z, 22)
    mesh.slab(bm, pts(WEB), -WEB_HALF, WEB_HALF, mm(1.6), steps=1)
    mesh.slab(bm, pts(LUG), -mm(4.8), mm(4.8), mm(0.8), steps=1)
    mesh.slab(bm, pts(LOOP_BOSS), -mm(4.6), mm(7.6), mm(1.0), steps=1)
    ak.pins(bm, [P(1419.4, 110.6), P(1457.6, 110.6)], mm(1.6), mm(8.9))


def _gas_block_cuts(bm):
    col, rows = VENTS
    for row in rows:
        for s in (1, -1):
            across(bm, P(col, row), mm(1.3), s * mm(5.6), s * mm(14), 9)
    across(bm, P(1460.6, 138), mm(1.4), -mm(9), mm(9), 10)


def _sling_loop(bm):
    """The front sling loop, hung on a pin at the block's left and folded back along the barrel."""
    y, z = P(*LOOP_PIN)
    x = mm(9.4)
    bow = [(0, 0, 0), (0, -4.5, 3), (12, -9.5, 3.4), (27, -6.5, 3.4), (25, 4.5, 3.4), (9, 4.5, 3), (0, 1.5, 0)]
    path = mesh.fillet([(y + mm(a), z + mm(b), mm(r)) for a, b, r in bow], 0.0, segs=3, closed=False)
    mesh.sweep(bm, [(x, a, b) for a, b in path], mm(1.3), 7)
    across(bm, (y, z), mm(1.9), mm(6.6), mm(11.2), 12, mm(0.4))


def _gas_tube(bm):
    turned(bm, line(TUBE), GAS_Z, 24)


def _gas_tube_cuts(bm):
    y0, y1 = Y(FLUTES[1]), Y(FLUTES[0])
    ak.flutes(bm, GAS_Z, mm(9.1), y0, y1, angles=(90.0, -90.0, 34.0, -34.0, 146.0, -146.0), depth=mm(1.1), round_r=mm(4.4))


def _front_sight(bm):
    turned(bm, line(SLEEVE), BORE_Z, 20)
    mesh.slab(bm, pts(TOWER), -TOWER_HALF, TOWER_HALF, mm(1.0), steps=1)
    mesh.slab(bm, pts(SIGHT_LUG), -mm(4.8), mm(4.8), mm(0.8), steps=1)
    mesh.slab(bm, pts(SIGHT_FOOT), -mm(4.0), mm(4.0), mm(0.8), steps=1)
    foot = Z(HOOD_FOOT)
    mesh.loft(bm, [mesh.rounded_rect(Y(c), HOOD_HALF, foot, Z(row), mm(1), mm(6.8), corner=5) for c, row in HOOD])
    ak.pins(bm, [P(1596, 110.6), P(1631, 110.4)], mm(1.6), mm(8.8))
    # the plunger that keeps the brake from turning
    z = BORE_Z + mm(12.0)
    for s in (1, -1):
        across(bm, P(1601, 86.6), mm(2.0), s * mm(4), s * (TOWER_HALF + mm(1.2)), 10, mm(0.4))
    mesh.cylinder(bm, (0, Y(1628), z), (0, Y(1640.6), z), mm(1.7), 10)


def _front_sight_cuts(bm):
    """The window through the tower, and the hollow of the hood, open at the top."""
    col, row, wide, high = WINDOW
    turn = [math.tau * k / 20 for k in range(20)]
    mesh.prism(bm, [P(col + wide * math.cos(a), row + high * math.sin(a)) for a in turn], -mm(12), mm(12))
    y0, y1 = Y(1645), Y(1590)
    mesh.loft(bm, [mesh.rounded_rect(y, mm(5.0), Z(35), Z(14.4), mm(1.6), mm(4.6), corner=5) for y in (y0, y1)])
    mesh.box(bm, (-mm(2.6), y0 - mm(1), Z(20)), (mm(2.6), y1 + mm(1), Z(0)))


def _post(bm):
    y, z = DRUM
    for s in (1, -1):
        across(bm, DRUM, mm(5.3), s * mm(2), s * (TOWER_HALF + mm(1.6)), 20, mm(0.4))
    mesh.lathe(bm, [(0, mm(2.4)), (mm(6.4), mm(2.4)), (mm(7.2), mm(1.1)), (Z(16.4) - z, mm(1.0))], (0, y, z), (0, 0, 1), 10)


def _turned(name, build, material, **kw):
    return crease(made(name, build, material, 0.2, angle=TURNED, segments=1, **kw))


def build():
    steel = shading.BLUED
    _turned("Barrel", _barrel, steel)
    made("MuzzleBrake", _brake, steel, 0.2, (0.0, Y(1634), BORE_Z), angle=TURNED, sharp=32, segments=1, cut=_brake_cuts)
    made("GasBlock", _gas_block, steel, 0.2, angle=179, sharp=40, segments=1, cut=_gas_block_cuts)
    crease(made("FrontSlingLoop", _sling_loop, steel, 0.2, (mm(9.4), *P(*LOOP_PIN)), 179, segments=1), 40)
    made("GasTube", _gas_tube, steel, 0.2, angle=TURNED, sharp=32, segments=1, cut=_gas_tube_cuts)
    _turned("CleaningRod", lambda bm: ak.rod(bm, Y(1631), Y(1262), Z(ROD_ROW)), steel)
    made("FrontSight", _front_sight, steel, 0.2, angle=179, sharp=40, segments=1, cut=_front_sight_cuts)
    _turned("FrontSightPost", _post, steel, origin=(0.0, *DRUM))
