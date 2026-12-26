"""The thumbhole stock, sawn from one laminated board, its rubber pad and the steel that holds it."""
import math

from weapon_kit import mesh
from weapon_kit.shapes import crease, lerp_line, side_slab, smooth

from . import frame, shading
from .carve import Edge, carve
from .frame import P, Y, Z, made, mm, pts

# Column, row, corner radius, and the depth and width of the edge's rounding in mm. The outline runs
# past the pad and the grip's foot, which are sawn off flat.
BORDER = 0.35
OUTER = [(84, 417, 1, 0.4, 0.4), (97, 417, 0, 13, 13.5), (300, 415.5, 0, 14, 13.5), (500, 414.5, 0, 14.5, 13.5),
         (600, 412.5, 120, 14, 13), (660, 406, 120, 11, 12), (708, 394.5, 100, 7.5, 9), (742, 380.4, 26, 4, 5),
         (764, 378, 0, 2.6, 3), (812, 377.2, 0, 1.6, 1.8), (821.4, 377.2, 0.5, BORDER, BORDER),
         (821.4, 456, 0, BORDER, BORDER), (822.4, 469.9, 5.2, BORDER, BORDER), (896, 469.9, 2, BORDER, BORDER),
         (904, 487.5, 7, BORDER, BORDER), (923, 493.5, 9, BORDER, BORDER), (942, 487, 7, BORDER, BORDER),
         (950.6, 468.4, 0.4, BORDER, BORDER), (983.4, 546.2, 0.5, BORDER, BORDER), (993.6, 546.6, 0, 0.4, 0.6),
         (992.4, 551.4, 0, 0.6, 2), (976, 559.5, 7, 2.2, 4), (967.5, 582, 14, 12, 8), (946, 684, 0, 13, 8),
         (940.4, 709, 7, 12, 8), (951.2, 726, 0, 8, 7.5), (952.0, 744, 0, 8, 7.5), (952, 756, 1, 0.4, 0.4),
         (820, 756, 0, 0.4, 0.4), (802, 752, 0, 3, 3.5), (779.5, 731.6, 0, 3.4, 4), (757, 716, 12, 5.5, 7),
         (738, 709.4, 12, 7, 9), (550, 718, 0, 8, 10.5), (400, 722.4, 0, 8.5, 11), (200, 729.2, 0, 8.5, 11),
         (97, 731.6, 0, 8.5, 11), (84, 732, 1, 0.4, 0.4)]
REAR_HOLE = [(204, 486, 17, 5.5, 6), (200.5, 545, 24, 6.5, 7), (249, 667.5, 13, 6, 7), (458.5, 667.5, 15, 7, 8),
             (483.5, 575, 75, 12.5, 11), (483, 486, 18, 9, 10)]
FRONT_HOLE = [(604, 486, 15, 8, 9), (569.5, 614, 60, 12.5, 11), (572, 670.6, 16, 7, 8), (800, 670.6, 17, 6.5, 7.5),
              (833.5, 538, 15, 8, 9), (828, 485.6, 19, 6, 7)]

HALF = [(90, 17.8), (240, 17.4), (480, 16.0), (580, 15.8), (700, 16.2), (800, 16.5), (1000, 16.5)]

# where the wood meets the pad
JOINT = [(117.5, 405), (113.2, 418), (113.4, 440), (119.0, 480), (124.6, 530), (127.0, 595), (124.8, 660),
         (119.4, 700), (117.6, 729), (120, 742)]
SAWN = 735.6

PAD_REAR = [(63.8, 432), (66.8, 450), (70.4, 472), (73.6, 495), (75.8, 520), (77.6, 545), (78.6, 580), (79.4, 600),
            (78.6, 625), (76.6, 650), (74.4, 675), (71.4, 697), (69.6, 714)]
WAVE, WAVES = 1.9, 16  # px
PAD_SIDE = 0.35  # it stands this far out of the wood, in mm
BIG = [(82.0, 441), (85.0, 474), (89.8, 508), (92.8, 542), (94.8, 576), (94.8, 609), (93.0, 643),
       (89.8, 676), (86.0, 708)]
FRONT = [(92.0, 457), (97.8, 491), (102.6, 525), (105.6, 559), (106.6, 593), (105.6, 627), (102.6, 661), (98.6, 694)]
REAR = [(74.6, 458), (80.6, 492), (84.6, 525), (87.2, 559), (88.0, 593), (86.6, 626), (84.6, 660), (79.8, 692)]
WEDGE = [(-3.6, -4), (1.0, -8.6), (3.6, -8.6), (4.4, 7.6), (0.4, 7.6)]
MOON = [(-3.4, -5.4), (0.4, -4.4), (2.6, 0), (0.4, 4.4), (-3.4, 5.4)]
HOLE_DEEP = mm(5.0)

STEEL = [(823.4, 379.6, 0.5), (836.6, 379.6, 0.5), (836.6, 419.4, 0.5), (856.2, 450, 0.5), (942.6, 450, 0.4),
         (948.6, 467.6, 0.8), (940.4, 485.2, 7), (923, 491.4, 9), (905.6, 485.6, 7), (898, 467.8, 2.4),
         (824.4, 467.8, 5.0), (823.4, 456, 0)]
STEEL_HALF = mm(16.1)
TONGUE = [(806, 388, 1), (842, 388, 0), (842, 440, 0), (866, 442, 0), (990, 442, 0), (990, 540, 0), (962, 540, 0),
          (900, 510, 2), (806, 480, 2)]
STRUT = [(945.8, 450, 0.4), (995.4, 447.2, 0), (995.4, 545.2, 0.6), (985.6, 544.4, 0.6)]
STRUT_HALF = mm(14.6)
PINS = (((923, 467), 3.3, 16.1), ((785.5, 397), 1.85, 16.5), ((799.6, 425), 1.85, 16.5), ((900, 503), 1.75, 16.5),
        ((977, 486), 1.7, 14.6))

SWIVEL = [(133, 632), (147, 632), (147, 670), (133, 670)]


def _half(y, z):
    c, r = frame.picture(y, z)
    # the grip is waisted, and flares at its foot
    waist = 0.9 * smooth((r - 685) / 50) - 1.7 * math.exp(-((r - 638) / 52) ** 2)
    return mm(lerp_line(HALF, c) + waist * smooth((c - 750) / 90))


def _grid(step, limits):
    c0, c1, r0, r1 = limits
    rows = range(int((r1 - r0) / (step * 0.87)) + 1)
    return [P(c0 + step * (i + 0.5 * (k % 2)), r0 + step * 0.87 * k)
            for k in rows for i in range(int((c1 - c0) / step) + 1)]


def _grooves(y, z):
    """The grip's front is grooved from its top corner down through the foot."""
    c, r = frame.picture(y, z)
    if c < 930 or r < 549:
        return None
    return mm(0.75) * smooth((r - 547) / 12)


def _stock(bm):
    carve(bm, Edge(OUTER, 1), [Edge(h, -1, 9, mm(9)) for h in (REAR_HOLE, FRONT_HOLE)], _half,
          _grid(23, (100, 990, 395, 735)), 4, _grooves)


def _joint(grow, back):
    line = [(c + grow, r) for c, r in JOINT]
    return [P(*p) for p in line] + [P(back, line[-1][1]), P(back, line[0][1])]


def _stock_cuts(bm):
    mesh.prism(bm, _joint(0.5, 60), -mm(30), mm(30))
    mesh.prism(bm, [P(770, SAWN), P(1000, SAWN), P(1000, 780), P(770, 780)], -mm(30), mm(30))


def _pad_half(y, z):
    return _half(y, z) + mm(PAD_SIDE)


def pad_outline():
    n = 4 * WAVES
    rows = [(PAD_REAR[0][1] + 10) + (PAD_REAR[-1][1] - PAD_REAR[0][1] - 18) * k / n for k in range(n + 1)]
    line = [(r, c) for c, r in PAD_REAR]
    rear = [(lerp_line(line, r) + WAVE * (0.5 - 0.5 * math.cos(math.pi * k)), r) for k, r in enumerate(rows[::2])]
    outline = [(140, 416, 1, 0.4, 0.4), (128, 416, 0, 13.4, 13.8), (86, 416.4, 0, 6, 9), (65.4, 417.6, 4, 2.4, 4)]
    outline += [(63.8, 432, 0, 1.2, 1.6)] + [(c, r, 0, 1.0, 1.4) for c, r in rear] + [(69.6, 714, 0, 1.2, 1.6)]
    outline += [(70.4, 731.6, 4, 2.8, 4.5), (94, 732.4, 0, 6, 9), (128, 732.6, 0, 8.9, 11.3),
                (140, 732.6, 1, 0.4, 0.4)]
    return outline


def _pad(bm):
    carve(bm, Edge(pad_outline(), 1, 4), [], _pad_half, _grid(30, (66, 130, 425, 725)), 3)


def _pad_cuts(bm):
    mesh.prism(bm, [P(c, r) for c, r in JOINT] + [P(170, JOINT[-1][1]), P(170, JOINT[0][1])], -mm(30), mm(30))
    for side in (1, -1):
        x0, x1 = mm(17.8) - HOLE_DEEP, mm(30)
        for at in BIG:
            y, z = P(*at)
            mesh.cylinder(bm, (side * x0, y, z), (side * x1, y, z), mm(2.65), 9)
        for places, shape in ((FRONT, WEDGE), (REAR, MOON)):
            for c, r in places:
                side_slab(bm, side, [P(c + a, r + b) for a, b in shape], x0, x1)


def _bracket(bm):
    """The steel shoe behind and under the receiver, with a tongue let into the wood."""
    mesh.slab(bm, pts(STEEL), -STEEL_HALF, STEEL_HALF, mm(0.5), steps=1, segs=5)
    mesh.slab(bm, pts(TONGUE), -mm(8), mm(8), 0.0, segs=2)


def _strut(bm):
    mesh.slab(bm, pts(STRUT), -STRUT_HALF, STRUT_HALF, mm(0.8), steps=1)


def _pins(bm):
    for at, r, x in PINS:
        y, z = P(*at)
        for side in (1, -1):
            # its end is a shallow cone, so that it catches the light
            mesh.lathe(bm, [(-mm(1.5), mm(r)), (mm(0.12), mm(r)), (mm(0.12 + 0.12 * r), 0.0)], (side * mm(x), y, z),
                       (side, 0, 0), 16 if r > 3 else 12)


def _swivel(bm):
    """The rear sling loop, on the left."""
    x = _half(*P(140, 650))
    side_slab(bm, 1, [(*P(*p), mm(1.5)) for p in SWIVEL], x - mm(1), x + mm(1.7), mm(0.4))
    y = Y(140)
    loop = ((0.4, 4.6), (5.0, 4.6), (8.6, 2.6), (9.6, -4), (8.6, -13.4), (4.6, -15.4), (3.4, -13.6), (3.6, -5.0),
            (0.4, -4.6))
    path = [(x + mm(a), y, Z(651) + mm(b)) for a, b in loop]
    mesh.sweep(bm, path, mm(1.35), 6)


def build():
    crease(made("Stock", _stock, shading.WOOD, 0.2, angle=179, segments=1, cut=_stock_cuts), 34)
    crease(made("ButtPad", _pad, shading.RUBBER, 0.2, angle=179, segments=1, cut=_pad_cuts), 34)
    made("StockBracket", _bracket, shading.STEEL, 0.25, segments=1)
    made("GripFrame", _strut, shading.STEEL, 0.25, segments=1)
    crease(made("StockPins", _pins, shading.BRIGHT, 0.2, angle=179, segments=1), 40)
    crease(made("ButtSwivel", _swivel, shading.STEEL, 0.2, angle=179, segments=1), 50)
