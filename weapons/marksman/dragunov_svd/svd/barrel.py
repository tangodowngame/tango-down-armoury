"""The barrel with its slotted flash hider, and the gas block and tube over it."""
import math

from mathutils import Matrix

from weapon_kit import mesh
from weapon_kit.maker import TURNED
from weapon_kit.shapes import across, crease, side_slab, turned

from . import frame, shading
from .frame import BORE_Z, FRONT, GAS_Z, P, Y, made, mm, pts

BORE = mm(3.96)
MUZZLE = frame.BREECH_Y - frame.BARREL
HIDER = [(1863, 9.2), (1864.2, 9.9), (1874, 9.9), (1878.5, 9.25), (1930, 9.2), (1974, 8.95), (1975.2, 8.4),
         (1982, 8.4), (1983, 7.3), (1987, 7.3), (1988.2, 8.3), (1994.5, 8.3), (1997, 7.7), (1998, 6.9)]
HIDER_BORE = mm(5.9)
SLOTS = 5
SLOT_OUT, SLOT_IN = (1875.5, 1969.5, 3.3), (1883, 1962, 1.55)

COLLAR = [(1463.5, 9.5), (1464.3, 10.0), (1469, 10.0), (1470, 9.6), (1504, 9.6), (1505, 10.0), (1516.5, 10.0),
          (1517.5, 9.5)]
WEB = [(1466.4, 134, 0), (1481.6, 131, 1), (1487, 139.5, 4), (1498, 149, 8), (1514.6, 155.0, 0.5), (1514.6, 164, 0),
       (1466.4, 164, 0)]
CHAMBER = [(1461.6, 7.8), (1462.6, 8.5), (1483.6, 8.5), (1484.8, 7.8)]
TUBE = [(905, 6.2), (1387, 5.4), (1388, 6.6), (1399, 6.6), (1400, 7.4), (1403, 7.4), (1403.6, 8.3),
        (1410, 8.3), (1410.6, 7.4), (1431, 7.4), (1431.6, 8.3), (1436.4, 8.3), (1437, 7.4), (1463, 7.4)]


def line(points):
    return [(Y(c), mm(r)) for c, r in points]


def _barrel(bm):
    y0, y1 = MUZZLE, frame.BREECH_Y
    turned(bm, [(y0, BORE), (y0, mm(7.4)), (y0 + mm(0.8), mm(8.05)), (Y(1500), mm(8.05)), (Y(1480), mm(8.35)),
                (Y(1100), mm(8.4)), (Y(1090), mm(9.0)), (Y(905), mm(9.0)), (Y(904), mm(8.6)), (y1, mm(8.6)),
                (y1, BORE)], BORE_Z, 32, closed=True)


def _hider(bm):
    prof = line(HIDER)
    turned(bm, prof + [(prof[-1][0], mm(6.6)), (Y(1994), HIDER_BORE), (Y(1873), HIDER_BORE),
                       (Y(1872), mm(5.2)), (Y(1863), mm(5.2))], BORE_Z, 28, closed=True)


def _lens(size, r):
    c0, c1, half = size
    mid, reach = (Y(c0) + Y(c1)) / 2, abs(Y(c1) - Y(c0)) / 2
    out = []
    for i in range(10):
        a = 2 * math.pi * (i + 0.5) / 10
        c, s = math.cos(a), math.sin(a)
        out.append((mm(half) * math.copysign(abs(s) ** 0.75, s),
                    mid + reach * math.copysign(abs(c) ** 0.6, c), r))
    return out


def _hider_cuts(bm):
    for k in range(SLOTS):
        turn = Matrix.Translation((0, 0, BORE_Z)) @ Matrix.Rotation(2 * math.pi * k / SLOTS, 4, "Y")
        with mesh.transformed(bm, turn):
            mesh.loft(bm, [_lens(SLOT_IN, mm(4.0)), _lens(SLOT_IN, mm(6.6)), _lens(SLOT_OUT, mm(9.7))])


def _gas_block(bm):
    turned(bm, line(COLLAR), BORE_Z, 28)
    turned(bm, line(CHAMBER), GAS_Z, 22)
    mesh.slab(bm, pts(WEB), -mm(6.2), mm(6.2), mm(2.4), steps=2)
    for side in (1, -1):
        across(bm, P(1474, 130.2), mm(1.7), side * mm(3), side * mm(7.9), 8)
        across(bm, P(1511, 183), mm(1.8), side * mm(3), side * mm(7.5), 8)


def _sling_loop(bm):
    """The sling's eye, on the left of the gas block."""
    y, z = P(1473, 160)
    path = [(mm(7.5), y, z + mm(5)), (mm(13.5), y, z + mm(4.6)), (mm(15.6), y, z + mm(1.5)),
            (mm(15.6), y, z - mm(4)), (mm(13.5), y, z - mm(7.2)), (mm(7.5), y, z - mm(7.6))]
    mesh.sweep(bm, path, mm(1.5), 8)


def _tube(bm):
    turned(bm, line(TUBE), GAS_Z, 20)


def _cap_ring(bm):
    """The ring that locks the handguard's cap, with its catch above and its screw below."""
    turned(bm, line([(1355, 9.6), (1370, 9.6), (1371.5, 8.9)]), BORE_Z, 22)
    lug = pts(FRONT([(76, 180, 1), (112, 180, 2), (118, 196, 2), (112, 216, 1.5), (100, 226, 0), (100, 260, 0),
                     (76, 260, 0)]))
    mesh.slab(bm, lug, -mm(4), mm(4), mm(0.8), steps=1)
    y, z = P(1364.6, 184.3)
    across(bm, (y, z), mm(2.8), -mm(2), -mm(8.4), 12)
    across(bm, (y, z), mm(2.8), mm(2), mm(8.4), 12)
    side_slab(bm, -1, pts([(1361, 174, 1), (1368, 174, 1), (1368, 183, 0), (1361, 183, 0)]), mm(5), mm(7.2),
              mm(0.5))


def _cap_ring_cuts(bm):
    y, z = P(1364.6, 184.3)
    mesh.box(bm, (-mm(10), y - mm(0.6), z - mm(4)), (-mm(7.5), y + mm(0.6), z + mm(4)))


def _turned(name, build, material, **kw):
    return crease(made(name, build, material, 0.2, angle=TURNED, segments=1, **kw))


def build():
    steel = shading.PHOSPHATE
    _turned("Barrel", _barrel, steel)
    made("FlashHider", _hider, steel, 0.25, (0.0, frame.MUZZLE_Y, BORE_Z), TURNED, sharp=34, segments=1,
         cut=_hider_cuts)
    crease(made("GasBlock", _gas_block, steel, 0.35, angle=179, segments=1), 40)
    crease(made("SlingLoop", _sling_loop, steel, 0.2, angle=TURNED, segments=1), 50)
    _turned("GasTube", _tube, steel)
    made("CapRing", _cap_ring, steel, 0.25, angle=179, sharp=40, segments=1, cut=_cap_ring_cuts)
