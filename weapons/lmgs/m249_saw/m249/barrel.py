"""The barrel and what comes away with it: flash hider, gas block, front sight, heat shield and the
folding carry handle."""
import math

from weapon_kit import mesh

from . import frame, shading
from .frame import BORE, BORE_Z, K, SHIELD, made, mm, pts
from .shapes import across, along, block, hole

BORE_R = mm(2.85)
HIDER = 3862.0
SHIELD_COLS, SHIELD_TOP, SHIELD_FOOT = (2062.0, 2766.0), 413.0, 540.0
CORNER = mm(15.0)
HANDLE_ROW = 409.0
HOLES = (2185, 2252, 2319, 2386, 2494, 2561, 2628, 2694)
PIVOT = (-mm(18.0), K.Z(HANDLE_ROW))


def _barrel(bm):
    along(bm, BORE, [(1853.4, 9.4), (1858, 10.2), (1990, 10.2), (1996, 9.8), (3158, 9.0), (3165, 8.3),
                     (3500, 7.5), (3700, 6.7), (3786, 9.0), (3796, 7.0),
                     (3878, 7.0)], 24, BORE_R)
    # the collar the carry handle stands on
    along(bm, BORE, [(2004, 9.8), (2004, 12.4), (2008, 13.0), (2052, 13.0), (2056, 12.4),
                     (2056, 9.8)], 24, mm(9.0))
    mesh.loft(bm, [[(PIVOT[0] + mm(dx), K.Y(c), K.Z(r)) for dx, c in
                    ((a, 2013), (a, 2047), (b, 2047), (b, 2013))]
                   for r, a, b in ((540, 8, 24), (480, 5, 19), (412, -4, 5))])


def _hider(bm):
    """The birdcage, its collar grooved behind the slots."""
    along(bm, BORE, [(3792, 8.0), (3796, 9.6), (3812, 9.6), (3815, 8.6), (3823, 8.6), (3826, 10.2),
                     (3842, 10.2), (3845, 8.8), (3854, 8.8), (3858, 10.8), (3985, 10.8), (3995, 9.9),
                     (3995, 6.8), (3991, 6.2), (3984, 6.2), (3980, 7.2), (3876, 7.2),
                     (3872, 5.8)], 24, mm(5.8))


def _hider_cuts(bm):
    y0, y1 = K.Y(3974), K.Y(3888)
    for k in range(5):
        a = math.radians(90 + 60 * (k - 2))
        w = mm(1.7)
        rings = []
        for r in (mm(4), mm(14)):
            u, t = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            slot = mesh.fillet([(-w, y0), (w, y0), (w, y1), (-w, y1)], w * 0.98, 3)
            rings.append([(u[0] * r + t[0] * s, y, BORE_Z + u[1] * r + t[1] * s) for s, y in slot])
        mesh.loft(bm, rings)


def _gas_block(bm):
    along(bm, BORE, [(3006, 11.2), (3010, 12.4), (3150, 12.4), (3158, 11.0)], 28, mm(8.7))
    # the web down to the gas chamber, and the chamber with the regulator in it
    mesh.slab(bm, pts([(3046, 575, 0), (3155, 575, 0), (3152, 700, 0), (3056, 700, 0), (3046, 648, 2)]),
              -mm(7.4), mm(7.4), mm(2.4), steps=2)
    along(bm, 679, [(3041, 6.6), (3052, 6.6), (3053, 8.6), (3056, 9.0), (3142, 9.0), (3146, 8.4),
                    (3146, 7.4), (3158, 7.4), (3158, 8.3), (3228, 8.3), (3231, 13.2), (3235, 14.2),
                    (3260, 14.2), (3265, 13.4), (3265, 10.6), (3252, 10.2), (3252, 0)], 28)
    # the seat of the front sight
    mesh.slab(bm, pts([(3062, 520, 0), (3062, 491, 1), (3156, 491, 1), (3156, 520, 0)]), -mm(8.0),
              mm(8.0), mm(1.0), steps=1)


def _regulator_cuts(bm):
    y0, y1 = K.Y(3280), K.Y(3240)
    for a in (math.radians(65), math.radians(245)):
        mesh.extrude_y(bm, mesh.radial_block(0, K.Z(679), a, mm(11), mm(18), mm(4.0)), y0, y1)


def _sight(bm):
    neck = [(3066, 492, 0), (3066, 438, 1), (3104, 375, 3), (3110, 340, 1), (3156, 340, 1), (3154, 492, 0)]
    mesh.slab(bm, pts(neck), -mm(5.6), mm(5.6), mm(1.2), steps=1)
    mesh.slab(bm, pts([(3074, 496, 0), (3074, 476, 0.5), (3142, 476, 0.5), (3142, 496, 0)]), -mm(7.0),
              mm(7.0), mm(0.6), steps=1)
    along(bm, 318, [(3110, 6.0), (3113, 6.8), (3155, 6.8), (3158, 6.0)], 24, mm(4.9))
    y = K.Y(3134)
    mesh.lathe(bm, [(0, mm(1.9)), (mm(2.0), mm(1.0)), (mm(7.2), mm(0.85)), (mm(7.2), 0)],
               (0, y, K.Z(339)), (0, 0, 1), 10)


def _sight_cuts(bm):
    across(bm, 3112, 436, 19, -mm(20), mm(20), 18)


def _strap(bm):
    """The sheet arm that carries the front of the heat shield back from the gas block."""
    side = [(2740, 470, 0), (2766, 452, 1), (2905, 478, 4), (2965, 497, 8), (3128, 497, 2),
            (3140, 508, 3), (3134, 540, 5), (2985, 543, 6), (2880, 541, 6), (2740, 531, 0)]
    for s in (1, -1):
        mesh.slab(bm, pts(side), *sorted((s * mm(12.7), s * mm(14.2))), mm(0.4), steps=1)
        rib = mesh.strip([K.P(*p) for p in ((2950, 505), (2978, 530), (3118, 530), (3126, 512))], mm(2.6))
        mesh.slab(bm, rib, *sorted((s * mm(13.6), s * mm(15.6))), mm(0.8), steps=1)
    roof = [[(s * mm(14.0), *K.P(c, r + d)) for s, d in ((1, 0), (-1, 0), (-1, 7), (1, 7))]
            for c, r in ((2745, 447), (2905, 476), (2965, 494), (3056, 494))]
    mesh.loft(bm, roof)


def _strap_cuts(bm):
    window = pts([(2770, 466, 0), (2890, 486, 3), (2890, 503, 2), (2790, 490, 3), (2770, 497, 0)])
    mesh.prism(bm, mesh.fillet(window, 0.0, 2), -mm(30), mm(30))


def _arch(half, top, foot, r, steps=6):
    side = [(half, foot)] + [(half - r + r * math.cos(a), top - r + r * math.sin(a))
                             for a in (math.pi / 2 * k / steps for k in range(steps + 1))]
    return side + [(-x, z) for x, z in reversed(side)]


def _shield(bm):
    top, foot, t = K.Z(SHIELD_TOP), K.Z(SHIELD_FOOT), mm(1.4)
    outer = _arch(SHIELD, top, foot, CORNER)
    inner = _arch(SHIELD - t, top - t, foot, CORNER - t)
    y0, y1 = K.Y(SHIELD_COLS[1]), K.Y(SHIELD_COLS[0])
    mesh.extrude_y(bm, outer + inner[::-1], y0, y1)


def _shield_cuts(bm):
    c = K.Z(SHIELD_TOP) - CORNER
    for col in HOLES:
        y = K.Y(col)
        mesh.cylinder(bm, (0, y, K.Z(450)), (0, y, K.Z(380)), mm(4.9), 10)
        for s in (1, -1):
            x = s * (SHIELD - CORNER)
            d = (s * math.cos(math.radians(32)), math.sin(math.radians(32)))
            mesh.cylinder(bm, (x + d[0] * mm(8), y, c + d[1] * mm(8)),
                          (x + d[0] * mm(20), y, c + d[1] * mm(20)), mm(4.9), 10)
    # room for the handle's hinge
    mesh.cylinder(bm, (PIVOT[0], K.Y(2040), PIVOT[1]), (PIVOT[0], K.Y(2106), PIVOT[1]), mm(7.6), 14)


ROD = [(2096, 0, HANDLE_ROW), (2272, 0, HANDLE_ROW), (2304, 0.6, 406), (2326, 1.6, 398), (2338, 3.2, 380), (2362, 11.6, 318),
       (2366, 13.0, 300), (2360, 14.0, 279), (2340, 14.0, 273)]
GRIP = ((2368, 281), (1980, 157))


def _handle(bm):
    x, z = PIVOT
    mesh.sweep(bm, [(x + mm(dx), *K.P(c, r)) for c, dx, r in ROD], mm(4.1), 10)
    along(bm, HANDLE_ROW, [(1972, 5.6), (1976, 6.6), (2001, 6.6), (2003, 5.0), (2008, 5.0), (2010, 6.6), (2092, 6.6),
                    (2098, 5.6), (2110, 4.2)], 18, x=x)


def _grip(bm):
    (c0, r0), (c1, r1) = GRIP
    a, b = K.P(c0, r0), K.P(c1, r1)
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    n = 16
    line = [(0, 0), (0, mm(8.6)), (mm(1.4), mm(10.0))]
    for k in range(1, n):
        t = k / n
        line.append((length * t, mm(10.0 + 1.0 * math.cos(2 * math.pi * 4 * t))))
    line += [(length - mm(1.5), mm(11.4)), (length, mm(10.2)), (length, 0)]
    mesh.lathe(bm, line, (PIVOT[0] + mm(15.0), *a), (0, b[0] - a[0], b[1] - a[1]), 14)


def build():
    steel = shading.BARREL
    centre = (0.0, frame.BREECH, BORE_Z)
    barrel = made("Barrel", _barrel, steel, 0.2, centre, angle=179.0)
    made("FlashHider", _hider, steel, 0.25, (0.0, K.Y(HIDER), BORE_Z), segments=1, parent=barrel,
         cut=_hider_cuts, sharp=35.0)
    made("GasBlock", _gas_block, steel, 0.4, (0.0, K.Y(3100), BORE_Z), segments=1, parent=barrel,
         cut=_regulator_cuts, sharp=35.0)
    made("FrontSight", _sight, steel, 0.3, (0.0, *K.P(3110, 490)), segments=1, parent=barrel,
         cut=_sight_cuts, sharp=35.0)
    made("ShieldArm", _strap, steel, 0.2, centre, segments=1, parent=barrel, cut=_strap_cuts, sharp=35.0)
    made("HeatShield", _shield, shading.STEEL, 0.2, centre, segments=1, parent=barrel,
         cut=_shield_cuts, sharp=35.0)
    handle = made("CarryHandle", _handle, shading.STEEL, 0.2, (PIVOT[0], K.Y(2050), PIVOT[1]),
                  angle=179.0, parent=barrel)
    made("CarryGrip", _grip, shading.RUBBER, 0.2, (PIVOT[0], K.Y(2050), PIVOT[1]), angle=179.0,
         parent=handle)
