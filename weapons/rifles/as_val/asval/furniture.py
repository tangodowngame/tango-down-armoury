"""The frame under the receiver, the pistol grip and the tubular stock on its hinge."""

from mathutils import Vector

from weapon_kit import grip as kit_grip
from weapon_kit import mesh
from weapon_kit.shapes import across, crease, side_slab
from weapon_kit.val import sizes

from . import frame, shading
from .frame import HINGE_X, HINGE_Y, P, Y, Z, made, mm, pts

FRAME_HALF = mm(14.6)
FRAME_SIDE = [(252.8, 66.0, 0), (252.8, 79.4, 0.8), (279, 79.4, 5), (286.4, 84, 9), (291.2, 92, 5), (295.6, 98.6, 0.8)]
FRAME_PIN = sizes.P(977, 486)

# front strap, back strap (columns and rows of the Val's picture) and half width in mm
GRIP = [((291, 76), (253.6, 76), 13.2), ((291.4, 82), (255.6, 80.4), 13.4), ((294, 90), (258.8, 86.0), 13.6),
        ((295.8, 97), (258.6, 92.6), 13.8), ((293.6, 104), (255.0, 100.4), 14.1), ((291.4, 112), (251.6, 109.4), 14.4),
        ((289.0, 123), (248.9, 121.4), 14.8), ((286.9, 134), (247.0, 134), 15.0), ((285.5, 143), (246.1, 144), 15.2),
        ((286.8, 147.4), (245.9, 149), 15.3), ((288.4, 151), (246.0, 152.4), 15.3), ((287.8, 155.4), (247.4, 156.0), 15.1),
        ((284.6, 158.8), (251.6, 158.0), 14.2), ((278.6, 160.6), (259.4, 159.6), 11.0)]

TUBE = mm(5.9)
UPPER = [(214, 59.1, 0), (24, 66.9, 0)]
LOWER = [(214, 75.6, 0), (194, 75.6, 60), (150, 96.6, 0), (62, 137.8, 60), (24, 139.6, 0)]

BUTT = [(18.5, 62.6, 1.6), (20.4, 60.8, 1.2), (30.2, 60.8, 1.0), (31.4, 68, 0), (30.2, 84, 0), (29.8, 102, 0), (30.6, 122, 0),
        (32.6, 142, 0), (31.8, 144.8, 1.0), (21.2, 144.8, 1.6), (18.5, 141.6, 1.2)]
BUTT_HALF = mm(15.0)
BUTT_HOLLOW = [(22.6, 66.4, 1.2), (45, 66.4, 0), (45, 139.8, 0), (22.8, 139.8, 1.2)]
TEETH = [80.6 + 4.6 * k for k in range(11)]

PLATE = [(110, 58, 1.5), (128.6, 57.4, 1.5), (130.6, 67, 2), (133.4, 83, 0), (137.6, 104, 1.2), (122.8, 111.4, 1.2),
         (120.4, 95, 0), (117.4, 77, 8), (112.6, 69.4, 2)]
PLATE_HALF = mm(7.3)
PLATE_RIVET = (125, 86.5)
HOOK = [(119.4, 81.6, 0), (110.0, 82.2, 0.4), (109.4, 83.6, 0.4), (114.4, 85.6, 1.5), (120, 90.4, 0)]

# the bracket fixed to the receiver
BRACKET_FRONT = [(252.4, 45.6, 0.4), (243.0, 46.6, 0.6), (243.0, 79.0, 0.6), (252.4, 79.4, 0.4)]
BRACKET = [(245, 48.6, 0), (224.4, 50.8, 0.8), (224.4, 77.8, 0.8), (245, 77.8, 0)]
SLOT = [(245.2, 50.4, 2.6), (251.3, 50.4, 2.7), (251.3, 63.2, 2.7), (245.2, 63.2, 2.6)]
WINDOW = [(227.4, 51.8, 1.4), (238.4, 51.8, 1.4), (238.4, 64.0, 1.4), (227.4, 64.0, 1.4)]
SPRING = (233.0, 52.2, 63.6)
LATCH = (231.4, 71.8)
KNUCKLE = mm(5.4)
PIN_ROWS = (49.4, 79.2)
FIXED_ROWS = ((50.8, 56.4), (72.4, 77.8))
MOVING_ROWS = (56.9, 71.9)

SOCKET = [(222.8, 51.0, 0.8), (211, 52.0, 1), (208.8, 53.4, 1), (208.8, 81.2, 1), (212, 81.8, 1), (222.8, 80.4, 0.8)]
SOCKET_BAND = [(218.4, 49.8, 1), (213.4, 50.4, 1), (213.4, 82.8, 1), (218.4, 82.2, 1)]

LOOP = [(223.2, 62.6), (218, 59.6), (209, 57.4), (201.6, 57.8), (198.2, 62.4), (200.6, 68.6), (212, 73.6), (223, 76.0),
        (230.4, 74.4), (231.8, 69.4), (226.4, 65.7), (223.0, 62.4)]
LOOP_X = mm(15.2)
LOOP_PIVOT = (226.4, 65.9)


def _grip_frame(bm):
    foot = [(*sizes.P(984, 544.4), mm(0.6)), (*sizes.P(995.4, 545.2), mm(0.6)), (*sizes.P(995.4, 447.2), 0.0)]
    mesh.slab(bm, pts(FRAME_SIDE) + foot, -FRAME_HALF, FRAME_HALF, mm(0.8), steps=1, segs=4)


def _grip_frame_pin(bm):
    for side in (1, -1):
        across(bm, FRAME_PIN, mm(2.1), side * mm(13), side * (FRAME_HALF + mm(1.15)), 14, mm(0.4))


def _smooth(stations):
    """Another station halfway between each two, on a curve through them all."""
    rows = [(*f, *b, h) for f, b, h in stations]
    out = [rows[0]]
    for i in range(1, len(rows)):
        a, b = rows[max(0, i - 2)], rows[min(len(rows) - 1, i + 1)]
        out += [tuple((9 * (p + q) - r - s) / 16 for p, q, r, s in zip(rows[i - 1], rows[i], a, b)), rows[i]]
    return [((r[0], r[1]), (r[2], r[3]), r[4]) for r in out]


def _grip(bm):
    stations = [(P(*f), P(*b), mm(h)) for f, b, h in _smooth(GRIP)]
    kit_grip.grip(bm, stations, square=2.7, egg=0.07, count=30)


def _bracket(bm):
    mesh.slab(bm, pts(BRACKET_FRONT), -mm(12.6), mm(12.6), mm(0.7), steps=1)
    mesh.slab(bm, pts(BRACKET), -mm(11.0), mm(11.0), mm(1.0), steps=1)
    for top, foot in FIXED_ROWS:
        lo, hi = Z(foot), Z(top)
        mesh.box(bm, (mm(6), Y(234), lo), (HINGE_X, Y(224.9), hi))
        mesh.cylinder(bm, (HINGE_X, HINGE_Y, lo), (HINGE_X, HINGE_Y, hi), KNUCKLE, 20)
    y, z = P(*LATCH)
    across(bm, (y, z), mm(6.6), -mm(8), -mm(13.2), 20, mm(0.9))


def _bracket_cuts(bm):
    mesh.slab(bm, pts(SLOT), -mm(20), mm(20), 0.0, segs=4)
    side_slab(bm, -1, pts(WINDOW), mm(1.5), mm(20))


def _hinge_pin(bm):
    top, foot = (Z(r) for r in PIN_ROWS)
    r, e = mm(2.9), mm(0.5)
    mesh.lathe(bm, [(0, r - e), (e, r), (top - foot - e, r), (top - foot, r - e)], (HINGE_X, HINGE_Y, foot), (0, 0, 1), 14)


def _spring(bm):
    """The latch's spring, seen through the window."""
    c, top, foot = SPRING
    y, z0, z1 = Y(c), Z(foot), Z(top)
    n = 7
    prof = []
    for k in range(n):
        a, step = z0 + (z1 - z0) * k / n, (z1 - z0) / n
        prof += [(a - z0, mm(2.4)), (a - z0 + step * 0.5, mm(3.4))]
    mesh.lathe(bm, prof + [(z1 - z0, mm(2.4))], (-mm(6.2), y, z0), (0, 0, 1), 12)


def _loop(bm):
    line = [Vector((-LOOP_X, *P(*p))) for p in LOOP]
    line = [Vector((-LOOP_X, y, z)) for y, z in mesh.fillet([(p.y, p.z, mm(9)) for p in line], 0.0, segs=6, closed=False)]
    mesh.sweep(bm, line, mm(1.25), 6)
    across(bm, P(*LOOP_PIVOT), mm(1.9), -mm(9), -LOOP_X - mm(2.1), 14, mm(0.5))


def _path(points):
    return [(0.0, y, z) for y, z in mesh.fillet(pts(points), 0.0, segs=20, closed=False)]


def _stock(bm):
    for line in (UPPER, LOWER):
        mesh.sweep(bm, _path(line), TUBE, 16)
    mesh.slab(bm, pts(SOCKET), -mm(10.4), mm(10.4), mm(2.2), steps=2)
    mesh.slab(bm, pts(SOCKET_BAND), -mm(11.6), mm(11.6), mm(2.4), steps=2)
    top, foot = MOVING_ROWS
    lo, hi = Z(foot), Z(top)
    mesh.box(bm, (mm(6), Y(221.6), lo + mm(1.2)), (HINGE_X, Y(216), hi - mm(1.2)))
    mesh.cylinder(bm, (HINGE_X, HINGE_Y, lo), (HINGE_X, HINGE_Y, hi), KNUCKLE, 20)


def _cross_plate(bm):
    """One sheet folded over the upper tube, its two sides riveted together and gripping the lower."""
    mesh.slab(bm, pts(PLATE), -PLATE_HALF, PLATE_HALF, mm(1.4), steps=2)
    mesh.slab(bm, pts(HOOK), -mm(1.6), mm(1.6), mm(0.4), steps=1)
    for side in (1, -1):
        y, z = P(*PLATE_RIVET)
        mesh.lathe(bm, [(-mm(1), mm(2.6)), (mm(1.4), mm(2.4)), (mm(1.4), mm(1.6)), (mm(1.1), mm(1.3))],
                   (side * PLATE_HALF, y, z), (side, 0, 0), 12)


def _cross_plate_cuts(bm):
    between = [P(140, 72.5), P(100, 72.5), P(100, 109.5), P(108, 109.5), P(140, 95.5)]
    x = PLATE_HALF - mm(1.8)
    for a, b in ((-x, -mm(1.6)), (mm(1.6), x)):
        mesh.prism(bm, between, a, b)


def _butt(bm):
    mesh.slab(bm, pts(BUTT), -BUTT_HALF, BUTT_HALF, mm(2.6), steps=2)


def _butt_cuts(bm):
    mesh.slab(bm, pts(BUTT_HOLLOW), -BUTT_HALF + mm(2.0), BUTT_HALF - mm(2.0), 0.0, segs=2)
    for row in TEETH:
        z = Z(row)
        y = Y(18.5)
        mesh.prism(bm, [(y + mm(1), z + mm(2.3)), (y - mm(1.15), z + mm(0.5)), (y - mm(1.15), z - mm(0.5)),
                        (y + mm(1), z - mm(2.3))], -mm(40), mm(40))


def build():
    steel = shading.STEEL
    made("GripFrame", _grip_frame, steel, 0.25, segments=1)
    crease(made("GripFramePin", _grip_frame_pin, shading.BRIGHT, 0.2, angle=179, segments=1), 40)
    crease(made("Grip", _grip, shading.PEBBLE, 0.2, angle=179, segments=1), 60)
    bracket = made("StockBracket", _bracket, steel, 0.25, segments=1, cut=_bracket_cuts)
    crease(made("LatchSpring", _spring, shading.BRIGHT, 0.2, angle=179, segments=1, parent=bracket), 80)
    crease(made("HingePin", _hinge_pin, steel, 0.2, angle=179, segments=1, parent=bracket), 40)
    crease(made("SlingLoop", _loop, steel, 0.2, (-LOOP_X, *P(*LOOP_PIVOT)), 179, segments=1, parent=bracket), 60)
    stock = made("Stock", _stock, steel, 0.25, (HINGE_X, HINGE_Y, Z(64.3)), 60, segments=1)
    made("CrossPlate", _cross_plate, steel, 0.2, angle=55, segments=1, cut=_cross_plate_cuts, parent=stock)
    made("ButtPlate", _butt, steel, 0.25, angle=50, segments=1, cut=_butt_cuts, parent=stock)
