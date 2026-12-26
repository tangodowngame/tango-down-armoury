"""The pistol grip and the front grip, both moulded with the receiver, and the ribs round them."""
from weapon_kit import mesh
from weapon_kit.pistol import plan
from weapon_kit.shapes import lerp_line, shell

from .frame import GRIP_FOOT, Y, Z, by_row, mm

FRONT = by_row([(648, 262), (650, 290), (655, 302), (661.5, 322), (665, 342), (664.8, 357), (665, 370), (668.5, 382), (675, 392.5), (681, 403), (687.5, 425), (694, 447.5), (700, 475),
                (705.6, 497), (707.6, 520), (707, 550), (705.4, 570), (704, 590), (703.4, 612), (703.4, 650)])
BACK = by_row([(950, 262), (940, 290), (915, 304), (893, 310), (875, 318), (862, 328), (853.6, 342), (850.6, 360), (852, 380), (856, 400), (862.4, 422), (868, 447), (874.6, 475),
               (880.6, 498), (886.6, 520), (890.6, 540), (892.4, 562), (892.6, 590), (891.6, 620), (891, 650)])
ROWS = (262, 290, 303, 309, 316, 324, 333, 343, 354, 365, 378, 390, 402, 422, 446, 472, 496, 516, 536, 560, 590, 620, 644.4, 648.2, GRIP_FOOT)
HALVES = ((262, 14.6), (300, 14.8), (380, 15.0), (450, 15.4), (620, 15.5), (650, 15.5))
FRONT_R, BACK_R = ((262, 5.0), (340, 6.0), (420, 8.0), (650, 8.0)), ((262, 5.0), (320, 4.6), (385, 4.6), (430, 8.0), (470, 10.0), (650, 10.0))
FOOT_EDGE = ((644.4, 0.0), (648.2, 0.45), (GRIP_FOOT, 1.5))

# the ribs: the rows of their dark upper edges, and the columns at which they end on the grip's sides
RIB_ROWS = tuple(429 + 15 * k for k in range(13))
RIB_FRONT = ((429, 727.0), (474, 740.0), (504, 747.0), (650, 747.0))
RIB_BACK = 814.5
RIB_DEEP, RIB_TALL = mm(0.8), 9.6

# the front grip leans, and so do its ribs: (front col, row), (back col, row), half width in mm
FORE = (((262, 262), (425, 280), 15.0), ((276, 276), (412, 300), 15.0), ((288, 288.5), (397, 311), 14.5), ((298, 301), (389, 322), 14.2), ((302.6, 315), (384.4, 335), 14.0),
        ((302.6, 329), (382.4, 347), 13.9), ((295, 351), (381.8, 368), 14.0), ((286, 377), (381.2, 394), 14.3), ((277, 408), (380.4, 426), 14.8), ((267, 446), (377, 465), 15.1),
        ((258, 487), (373, 507), 15.2), ((250, 526), (369.4, 547), 15.2), ((243.4, 562), (363.4, 583), 15.2), ((237.6, 598), (356.6, 619), 15.1),
        ((236.4, 610.4), (353.8, 631.4), 15.0), ((238.2, 615.4), (351.0, 636.4), 14.5), ((242.6, 618.6), (346.4, 638.8), 13.2))
FORE_R = (10.0, 9.0)
FORE_RIBS = tuple(416 + 14.3 * k for k in range(8))
STEPS = 5


def section(row, inset=0.0, lift=0.0):
    """(front, back, half width, front radius, back radius) of the pistol grip at a row."""
    e = mm(inset + lerp_line(FOOT_EDGE, row))
    half = mm(lerp_line(HALVES, row)) - e
    return Y(FRONT(row)) + e, Y(BACK(row)) - e, half, mm(lerp_line(FRONT_R, row)) - e, mm(lerp_line(BACK_R, row)) - e


def grip(bm):
    mesh.loft(bm, [plan(*section(r), Z(r), STEPS) for r in ROWS])


def _tilted(a, b, half, e=0.0):
    (c0, r0), (c1, r1) = a, b
    y0, y1, z0, z1 = Y(c0), Y(c1), Z(r0), Z(r1)

    def height(y):
        return z0 + (z1 - z0) * (y - y0) / (y1 - y0)
    return plan(y0 + e, y1 - e, mm(half) - e, mm(FORE_R[0]) - e, mm(FORE_R[1]) - e, height, STEPS)


def fore(bm):
    mesh.loft(bm, [_tilted(*s) for s in FORE])


def _fore_at(row):
    """The front grip's section whose front edge is at a row."""
    for a, b in zip(FORE, FORE[1:]):
        if row <= b[0][1]:
            t = (row - a[0][1]) / (b[0][1] - a[0][1])
            return [tuple(u + (v - u) * t for u, v in zip(p, q)) for p, q in zip(a[:2], b[:2])] + [a[2] + (b[2] - a[2]) * t]
    raise ValueError(row)


def _c_ring(row, at_front, inset):
    """Round one strap of the pistol grip: along its skin, `inset` deep, and back again outside it."""
    y0, y1, half, rf, rb = section(row)
    n = STEPS + 1
    ring = plan(y0 + inset, y1 - inset, half - inset, rf - inset, rb - inset, Z(row), STEPS)
    out = mm(4)
    if at_front:
        end = Y(lerp_line(RIB_FRONT, row))
        inner, y = ring[2 * n:], y0 - out
    else:
        end = Y(RIB_BACK)
        inner, y = ring[:2 * n], y1 + out
    s = -1 if at_front else 1
    h = half - inset
    line = [(s * h, end, Z(row)), *inner, (-s * h, end, Z(row))]
    return line + [(-s * (half + out), end, Z(row)), (-s * (half + out), y, Z(row)), (s * (half + out), y, Z(row)), (s * (half + out), end, Z(row))]


def ribs(bm):
    """Each is undercut at its top and runs out to the skin below, so the edge throws a dark line."""
    for row in RIB_ROWS:
        for at_front in (True, False):
            mesh.loft(bm, [_c_ring(row, at_front, RIB_DEEP), _c_ring(row + RIB_TALL, at_front, -mm(0.06))])
    for row in FORE_RIBS:
        rings = [(_tilted(*_fore_at(row + d), e=e), _tilted(*_fore_at(row + d), e=-mm(4))) for d, e in ((0.0, RIB_DEEP), (RIB_TALL, -mm(0.06)))]
        shell(bm, [o for _, o in rings], [i for i, _ in rings])
