"""The barrel, the muzzle nut, the gas block with its sling ring, and the front sight."""
import math

from weapon_kit import mesh
from weapon_kit.maker import TURNED
from weapon_kit.shapes import across, crease, side_slab, turned

from . import frame, shading
from .frame import BORE_Z, BREECH_Y, GAS_Z, MUZZLE_Y, P, Y, Z, line, made, mm, pts

BORE = 3.95
BARREL = [(1994, 6.0), (1972, 6.0), (1971.6, 6.6), (1629, 6.6), (1628, 7.4), (1569, 7.4), (1568, 8.7), (1530, 8.7), (1529, 9.0), (1110, 9.0)]
NUT = [(1965.6, 9.0), (1967, 9.4), (1971.4, 9.4), (1972.6, 8.8), (1973.6, 7.15), (1989, 7.15), (1990, 7.45), (1995.4, 7.45), (1997.5, 6.6)]
COLLAR = [(1568, 9.4), (1570.4, 10.4), (1622.6, 10.4), (1627.6, 9.4)]
SLEEVE = [(1509, 8.25), (1558.4, 8.25), (1561, 7.4)]
# what joins the sleeve to the barrel, with daylight between them only in front
BRIDGE = ([(1505, 66, 0), (1530, 66, 0), (1530, 100, 0), (1505, 100, 0)], [(1520, 66, 0), (1575, 66, 0), (1575, 86, 0), (1520, 86, 0)])
BLOCK = [(1558, 47.8, 0.8), (1591.6, 47.8, 1.4), (1600.4, 63.0, 5), (1612.6, 76.0, 8), (1626, 84.6, 1.6), (1626, 108, 0), (1569, 108, 0), (1569, 84.6, 1.5), (1558, 81.4, 0.8)]
LATCH = [(1570.6, 58.6, 0.6), (1592.6, 58.6, 0.6), (1597.6, 69.4, 0.6), (1570.6, 69.4, 0.6)]
RING_LUG = P(1612, 108.7)
RING_R, RING_WIRE = mm(12.2), mm(1.05)

SIGHT_TUBE = [(1843, 7.6), (1845.4, 8.3), (1962.6, 8.3), (1965, 7.6)]
SIGHT_BASE = [(1843.6, 124.8, 1.6), (1843.6, 86.8, 1.2), (1917, 79.0, 5), (1926, 70, 2.4), (1926, 30, 0), (1961.4, 30, 0), (1961.4, 124.8, 1.6)]
SIGHT_OVAL = [(1871.6, 94.4, 5.0), (1944.4, 94.4, 5.0), (1944.4, 118.6, 5.0), (1871.6, 118.6, 5.0)]
LUG = [(1841.6, 122, 0), (1939, 122, 0), (1937.6, 136.2, 1.0), (1841.6, 136.2, 1.0)]
LUG_SLOT = [(1859, 129.4, 0.6), (1905, 129.4, 0.6), (1905, 134.0, 0.6), (1859, 134.0, 0.6)]
PLUNGER = [(1942.4, 122, 0), (1963, 122, 0), (1963, 136, 1.2), (1956.4, 141, 1.0), (1949, 141, 1.6)]
HOOD = (1924.4, 1963.0)
HOOD_R, HOOD_IN = mm(8.7), mm(6.7)
HOOD_Z = Z(2.6) - HOOD_R
TOWER_HALF = mm(6.2)


def _barrel(bm):
    y1 = BREECH_Y
    # it starts in the chamber, whose mouth shows when the action is open
    prof = [(-mm(9), 0), (-mm(9), mm(5.3)), (-mm(1.2), mm(5.6)), (0, mm(6.2)), (0, mm(9.0))]
    prof += [(y - y1, r) for y, r in reversed(line(BARREL[:-1]))] + [(Y(1994) - y1, mm(BORE)), (MUZZLE_Y + mm(75) - y1, mm(BORE))]
    mesh.lathe(bm, prof, (0, y1, BORE_Z), (0, 1, 0), 28)


def _nut(bm):
    y0 = MUZZLE_Y
    prof = [(y - y0, r) for y, r in line(NUT)] + [(0, mm(5.3)), (mm(1.0), mm(4.7)), (mm(1.0), mm(6.3)), (Y(1967) - y0, mm(6.8))]
    mesh.lathe(bm, prof, (0, y0, BORE_Z), (0, 1, 0), 28, closed=True)


def _nut_cuts(bm):
    # notches in its flange that the plunger clicks into
    for k in range(6):
        a = math.radians(30 + 60 * k)
        mesh.extrude_y(bm, mesh.radial_block(0, BORE_Z, a, mm(8.3), mm(12), mm(2.2)), Y(1969.6), Y(1960))


def _gas_block(bm):
    turned(bm, line(COLLAR), BORE_Z, 28)
    turned(bm, line(SLEEVE), GAS_Z, 28)
    mesh.slab(bm, pts(BLOCK), -mm(7.7), mm(7.7), mm(3.0), steps=2, segs=4)
    for shape in BRIDGE:
        mesh.slab(bm, pts(shape), -mm(5.0), mm(5.0), mm(0.6), steps=1)
    for s in (1, -1):
        across(bm, P(1598, 128.6), mm(1.7), s * mm(2), s * mm(8.4), 10, mm(0.4))


def _gas_block_cuts(bm):
    side_slab(bm, -1, pts(LATCH), mm(6.4), mm(12))


def _latch(bm):
    """The catch that lets the upper handguard off."""
    side_slab(bm, -1, pts([(1572, 60, 0.5), (1591.6, 60, 0.5), (1595.4, 68, 0.5), (1572, 68, 0.5)]), mm(5.6), mm(8.6), mm(0.5))


def _ring(bm):
    """The sling's ring, hanging from a lug on the left."""
    y, z = RING_LUG
    mesh.slab(bm, [(y - mm(3.2), z - mm(3.4), mm(1.4)), (y + mm(3.2), z - mm(3.4), mm(1.4)), (y + mm(3.2), z + mm(3.4), mm(1.4)), (y - mm(3.2), z + mm(3.4), mm(1.4))],
              mm(9.4), mm(15.4), mm(0.6), steps=1)


def _ring_hole(bm):
    y, z = RING_LUG
    mesh.cylinder(bm, (mm(13.0), y - mm(8), z), (mm(13.0), y + mm(8), z), mm(1.35), 10)


def _wire(bm):
    y, z = RING_LUG
    segs, n = 26, 8
    # it hangs across the lug's hole, swung a little to the rear
    rings = []
    for k in range(segs):
        a = 2 * math.pi * k / segs
        out = (math.sin(a) * 0.30, math.sin(a) * 0.954, math.cos(a))
        side = (0.954, -0.30, 0.0)
        c = (mm(13.0) + out[0] * RING_R, y + out[1] * RING_R, z - RING_R + out[2] * RING_R)
        rings.append([bm.verts.new(tuple(c[i] + RING_WIRE * (math.cos(b) * out[i] + math.sin(b) * side[i]) for i in range(3)))
                      for b in (2 * math.pi * j / n for j in range(n))])
    for r0, r1 in zip(rings, rings[1:] + rings[:1]):
        for i in range(n):
            mesh._face(bm, (r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i]))


def _front_sight(bm):
    turned(bm, line(SIGHT_TUBE), BORE_Z, 28)
    base = pts(SIGHT_BASE)
    low = base[:3] + [(base[3][0], base[2][1] - mm(3), 0.0), (base[6][0], base[2][1] - mm(3), 0.0), base[6]]
    mesh.slab(bm, low, -mm(8.0), mm(8.0), mm(2.0), steps=2, segs=4)
    mesh.slab(bm, base, -TOWER_HALF, TOWER_HALF, mm(1.0), steps=1, segs=4)
    mesh.slab(bm, pts(LUG), -mm(5.6), mm(5.6), mm(0.8), steps=1)
    mesh.slab(bm, pts(PLUNGER), -mm(3.6), mm(3.6), mm(1.0), steps=1)
    y0, y1 = Y(HOOD[1]), Y(HOOD[0])
    e = mm(0.6)
    turned(bm, [(y0, HOOD_IN), (y0, HOOD_R - e), (y0 + e, HOOD_R), (y1 - e, HOOD_R), (y1, HOOD_R - e), (y1, HOOD_IN)], HOOD_Z, 32, closed=True)


def _front_sight_cuts(bm):
    y0, y1 = Y(HOOD[1]) - mm(4), Y(HOOD[0]) + mm(4)
    turned(bm, [(y0, HOOD_IN), (y1, HOOD_IN)], HOOD_Z, 32)
    # the two ears do not meet at the top, and their corners are rounded
    mesh.box(bm, (-mm(3.7), y0, HOOD_Z), (mm(3.7), y1, HOOD_Z + mm(20)))
    r, top = mm(3.6), HOOD_Z + HOOD_R
    for end, s in ((Y(HOOD[1]), 1), (Y(HOOD[0]), -1)):
        arc = [(end + s * r * (1 - math.sin(a)), top - r * (1 - math.cos(a))) for a in (math.radians(15 * k) for k in range(7))]
        mesh.prism(bm, [(end + s * r, top + mm(2)), *arc, (end - s * mm(2), top - r), (end - s * mm(2), top + mm(2))], -mm(20), mm(20))
    for s in (1, -1):
        mesh.flared_cut(bm, pts(SIGHT_OVAL), s * mm(7.1), s * mm(8.0), mm(0.6), steps=1, segs=6)
        side_slab(bm, s, pts(LUG_SLOT), mm(1.6), mm(12))


def _post(bm):
    y, z = frame.FRONT_POST
    for s in (1, -1):
        across(bm, (y, z), mm(4.4), s * mm(3), s * (TOWER_HALF + mm(1.5)), 20, mm(0.5))
        for c, r in ((1861.6, 89.6), (1946.6, 90.2)):
            across(bm, P(c, r), mm(1.7), s * mm(5), s * mm(9.3), 10, mm(0.3))
    low = HOOD_Z - HOOD_IN - mm(1.0)
    top = Z(13.6)
    mesh.lathe(bm, [(0, mm(2.7)), (mm(2.0), mm(2.7)), (mm(2.6), mm(1.1)), (top - low, mm(0.95))], (0, y, low), (0, 0, 1), 12)


def _turned(name, build, **kw):
    return crease(made(name, build, shading.BARREL, 0.2, angle=TURNED, segments=1, **kw), 34)


def build():
    steel = shading.BARREL
    _turned("Barrel", _barrel)
    made("MuzzleNut", _nut, steel, 0.2, angle=TURNED, sharp=34, segments=1, cut=_nut_cuts)
    made("GasBlock", _gas_block, steel, 0.3, angle=TURNED, sharp=34, segments=1, merge=mm(0.12), cut=_gas_block_cuts)
    crease(made("GuardLatch", _latch, shading.CARRIER, 0.2, angle=179, segments=1), 40)
    lug = made("SlingLug", _ring, steel, 0.2, angle=179, sharp=40, segments=1, cut=_ring_hole)
    crease(made("SlingRing", _wire, shading.CARRIER, 0.1, (mm(13.0), *RING_LUG), 179, segments=1, parent=lug), 80)
    made("FrontSight", _front_sight, steel, 0.25, angle=TURNED, sharp=36, merge=mm(0.12), segments=1, cut=_front_sight_cuts)
    crease(made("FrontSightPost", _post, shading.CARRIER, 0.2, (0.0, *frame.FRONT_POST), 179, segments=1), 40)
