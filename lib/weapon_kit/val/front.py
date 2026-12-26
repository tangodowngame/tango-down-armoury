"""The handguard, the barrel in its suppressor and the sights the suppressor carries."""
from .. import mesh
from ..mesh import mm_ as mm
from ..shapes import across, crease, oval, side_slab, turned
from . import sizes
from .sizes import BORE_Z, P, Y, Z, pts

# column, top row, bottom row, half width in mm
GUARD = [(1364.0, 305, 477, 19.0), (1366, 301.4, 483.6, 20.4), (1371, 300, 487, 21.0), (1440, 301, 478.6, 20.9),
         (1530, 302.4, 464.4, 20.6), (1604, 303.6, 452.8, 20.3), (1613, 304.6, 449.6, 20.0), (1620, 308.6, 443, 19.2),
         (1624, 316, 434, 17.6)]
GUARD_SQUARE = 4.4

# column, radius in mm
COLLAR = [(1621, 19.4), (1626.4, 19.4), (1628, 20.2), (1642, 20.2), (1643.6, 19.5), (1643.6, 16.6), (1652, 16.6),
          (1652, 11.0), (1621, 11.0)]
TUBE = [(1645.4, 18.0), (1647, 18.7), (1823, 18.7), (1824, 19.15), (1907, 19.15), (1908, 18.6), (1910, 18.6),
        (1911, 19.15), (1928, 19.15), (1930, 18.8), (2372, 18.7), (2374, 18.2), (2376, 18.2), (2377.4, 18.7),
        (2470.6, 18.7), (2475.4, 17.4), (2478, 15.6)]
CHEQUERED = (1930.0, 2372.0)
HOLE = mm(5.9)
CAVITY = mm(15.6)
BAFFLE = 2457.0  # the back of the first one, all that shows from the muzzle

EAR = [(2426, 352, 0), (2426, 310, 8), (2431, 300, 6), (2438, 296.6, 6), (2449, 298, 4), (2453, 304, 6),
       (2455, 314, 4), (2462.4, 319, 4), (2466.4, 326, 4), (2467, 352, 0)]
EAR_X = (mm(4.8), mm(8.6))
SIGHT_FOOT = [(2430, 348.6, 0), (2430, 338, 0.6), (2462.4, 338, 0.6), (2462.4, 348.6, 0)]
FOOT_HALF = mm(7.3)
POST = (2441.0, 303.0)
SCREW = (2441, 327)

BASE = [(1649.6, 347, 0), (1649.6, 320, 1), (1654, 317.4, 0.8), (1670, 316.6, 3), (1690, 312.8, 3), (1738, 313.4, 12), (1749, 304, 14),
        (1762, 296.8, 14), (1775, 295.4, 12), (1786, 299, 12), (1800, 313, 8), (1806, 321, 2), (1806, 347, 0)]
BASE_HALF = mm(7.4)
LEAF = [(1641, 300.6, 0.3), (1752, 300.6, 3), (1772, 302, 4), (1788, 305, 3), (1789.4, 315, 3), (1779, 319, 3),
        (1768, 316, 3), (1752, 308.6, 3), (1642, 308.8, 0.3)]
LEAF_HALF = mm(4.4)
NOTCH_PLATE = [(1624.4, 289, 0.3), (1638, 288.6, 0.9), (1647, 299.6, 1.5), (1650.4, 309.4, 0.6), (1644.6, 309.4, 0.4),
               (1641, 306.6, 0.5), (1624.4, 306.6, 0.3)]
PLATE_HALF = mm(6.6)
SLIDER = (1660, 303.6)


def handguard(bm):
    mesh.loft(bm, [oval(Y(c), mm(h), Z(foot), Z(top), GUARD_SQUARE, 44) for c, top, foot, h in GUARD])


def barrel(bm):
    """Two hundred millimetres of it, with the gas ports' two bands; the suppressor covers it all."""
    y1 = sizes.BREECH_Y
    y0 = y1 - sizes.BARREL
    bore = mm(4.6)
    turned(bm, [(y0, bore), (y0, mm(7.2)), (y0 + mm(0.8), mm(8.0)), (y0 + mm(60), mm(8.0)), (y0 + mm(61), mm(9.0)),
                (y1, mm(9.0)), (y1, bore)], BORE_Z, 20, closed=True)


def collar(bm):
    """The ring at the handguard's front that the suppressor locks on to."""
    turned(bm, [(Y(c), mm(r)) for c, r in COLLAR], BORE_Z, 40, closed=True)


def sling_eye(bm):
    y = Y(1635)
    path = [(mm(x), y, BORE_Z + mm(z)) for x, z in ((17.4, 5.0), (23.4, 4.6), (26.4, 1.4), (26.6, -5.0), (24.0, -9.4),
                                                    (15.4, -11.6))]
    mesh.sweep(bm, path, mm(1.5), 8)


def suppressor(bm):
    outer = [(Y(c), mm(r)) for c, r in TUBE]
    inside = [(sizes.MUZZLE_Y, mm(7.6)), (Y(2473), HOLE), (Y(BAFFLE), HOLE), (Y(BAFFLE), CAVITY), (Y(1656), CAVITY),
              (Y(1645.4), mm(16.9))]
    turned(bm, outer + inside, BORE_Z, 44, closed=True)
    y1, y0 = (Y(c) for c in CHEQUERED)
    for f in bm.faces:
        c = f.calc_center_median()
        if y0 < c.y < y1 and (c.x ** 2 + (c.z - BORE_Z) ** 2) ** 0.5 > mm(17):
            f.material_index = 1


def front_sight(bm):
    """A post between two ears, moved sideways by the screws through them."""
    mesh.slab(bm, pts(SIGHT_FOOT), -FOOT_HALF, FOOT_HALF, mm(0.6), steps=1)
    y, z = P(*SCREW)
    for side in (1, -1):
        side_slab(bm, side, pts(EAR), *EAR_X, mm(0.6), segs=5)
        mesh.lathe(bm, [(-mm(1), mm(3.2)), (mm(1.4), mm(3.2)), (mm(1.6), mm(2.9)), (mm(1.6), mm(2.2)), (mm(1.2), mm(1.8))],
                   (side * EAR_X[1], y, z), (side, 0, 0), 16)
        across(bm, (y, z), mm(1.5), side * mm(1.2), side * mm(5.4), 8)
    y, foot = Y(POST[0]), Z(342)
    mesh.lathe(bm, [(0, mm(2.5)), (mm(8.0), mm(2.5)), (mm(8.8), mm(1.05)), (Z(POST[1]) - foot, mm(1.0))],
               (0, y, foot), (0, 0, 1), 10)


def rear_base(bm):
    mesh.slab(bm, pts(BASE), -BASE_HALF, BASE_HALF, mm(0.7), steps=1, segs=8)
    for side in (1, -1):
        across(bm, sizes.LEAF_PIVOT, mm(2.0), side * mm(6), side * (BASE_HALF + mm(1.2)), 12, mm(0.4))


def rear_base_cuts(bm):
    w = LEAF_HALF + mm(0.4)
    mesh.prism(bm, [P(1720, 280), P(1794, 280), P(1794, 321), P(1766, 321), P(1746, 316.5), P(1720, 316.5)], -w, w)


def leaf(bm):
    mesh.slab(bm, pts(LEAF), -LEAF_HALF, LEAF_HALF, mm(0.4), steps=1)
    mesh.slab(bm, pts(NOTCH_PLATE), -PLATE_HALF, PLATE_HALF, mm(0.4), steps=1)


def leaf_cuts(bm):
    w, top = mm(0.95), Z(288.6)
    mesh.extrude_y(bm, [(-w, top + mm(3)), (-w, top - mm(2.2)), (w, top - mm(2.2)), (w, top + mm(3))], Y(1660), Y(1610))


def slider(bm):
    y, z = P(*SLIDER)
    x = LEAF_HALF + mm(1.3)
    mesh.box(bm, (-x, y - mm(3.0), z - mm(3.0)), (x, y + mm(3.0), z + mm(2.7)))
    for s in (1, -1):
        r = mm(4.2)
        mesh.lathe(bm, [(0, r - mm(0.5)), (mm(0.5), r), (mm(4.2), r), (mm(4.8), r - mm(0.6)), (mm(5.0), r * 0.5)],
                   (s * (x - mm(0.6)), y, z), (s, 0, 0), 18)


def fit(made, steel, blued, chequered, pebbled):
    axis = (0.0, Y(1645.4), BORE_Z)
    crease(made("Handguard", handguard, pebbled, 0.2, angle=179, segments=1), 40)
    crease(made("Barrel", barrel, steel, 0.2, angle=179, segments=1), 25)
    crease(made("Collar", collar, blued, 0.2, angle=179, segments=1), 25)
    crease(made("SlingEye", sling_eye, steel, 0.2, angle=179, segments=1), 50)
    can = crease(made("Suppressor", suppressor, [blued, chequered], 0.2, axis, 179, segments=1), 25)
    made("FrontSight", front_sight, blued, 0.25, (0.0, *P(2441, 340)), 55, segments=1, parent=can)
    base = made("RearSight", rear_base, blued, 0.25, (0.0, *P(1720, 340)), segments=1, cut=rear_base_cuts, parent=can)
    swing = made("RearSightLeaf", leaf, blued, 0.15, (0.0, *sizes.LEAF_PIVOT), 60, segments=1, cut=leaf_cuts, parent=base)
    crease(made("RearSightSlider", slider, steel, 0.2, (0.0, *P(*SLIDER)), 179, segments=1, parent=swing), 40)
    return can
