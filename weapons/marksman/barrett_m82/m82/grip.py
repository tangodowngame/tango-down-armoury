"""The plastic pistol grip and the rubber butt pad, both traced from the side picture."""
import math

from weapon_kit import grip, mesh, shapes

from . import shading
from .frame import P, Y, Z, made, mm

# (front strap, back strap) down the grip in the picture, and half its width in mm
STATIONS = [((500.5, 233.5), (453.0, 233.5), 14.6), ((500.5, 247.0), (452.6, 241.0), 14.6), ((500.5, 263.0), (450.5, 250.5), 14.7), ((499.0, 278.5), (440.0, 263.5), 14.8),
            ((493.2, 290.0), (430.0, 275.5), 15.0), ((489.6, 299.0), (421.5, 286.5), 15.3), ((490.2, 304.5), (416.0, 293.5), 15.4), ((492.4, 309.8), (411.0, 299.6), 15.4),
            ((486.0, 312.4), (408.5, 303.0), 15.5), ((478.0, 316.0), (404.0, 308.6), 15.7), ((469.5, 328.5), (394.5, 320.5), 16.0), ((461.0, 343.0), (387.0, 332.0), 16.2),
            ((456.6, 351.5), (383.5, 340.0), 16.3), ((458.2, 358.0), (381.0, 346.0), 16.4), ((458.0, 364.5), (379.0, 352.5), 16.4), ((453.6, 372.0), (381.5, 356.0), 15.4),
            ((450.5, 374.0), (386.0, 358.6), 13.6)]
FOOT_SCREW = (446.5, 366.0)

# the pad: (row, back edge's column, half its width in mm)
PAD = [(114.4, 40.0, 8.0), (115.2, 31.0, 12.5), (117.2, 23.5, 15.5), (120.4, 17.4, 17.6), (124.6, 11.8, 19.2), (129.4, 7.0, 20.3), (134.4, 3.2, 21.0),
       (139.4, 1.0, 21.4), (145.0, 2.2, 21.7), (152.0, 4.8, 21.8), (166.0, 8.8, 21.8), (182.0, 12.6, 21.5),
       (200.0, 16.0, 21.2), (218.0, 17.8, 21.0), (236.0, 17.4, 20.8), (253.0, 14.8, 20.6), (268.0, 12.4, 20.2), (275.0, 11.9, 19.9), (279.5, 13.4, 19.5), (283.0, 17.6, 18.9), (288.0, 26.0, 17.6),
       (292.0, 35.0, 15.6), (295.6, 44.0, 12.6)]
HOLLOW = 3.4  # how far the pad's middle is let in across the shoulder, in mm


def _pad_front(row):
    return shapes.lerp_line([(114, 41.0), (160, 41.0), (296, 48.0)], row)


def _pad_ring(row, back, half):
    """Seen from above: square at the plate, round at the back and hollow across it."""
    z, y0, y1 = Z(row), Y(_pad_front(row)), max(Y(back), Y(_pad_front(row)) + mm(1.0))
    r = min(mm(8.0), (y1 - y0) * 0.75)
    deep = mm(HOLLOW) * min(1.0, max(0.0, (y1 - y0) / mm(21) - 0.19))
    x = mm(half)
    side = [(x - mm(1.2), y0), (x, y0 + mm(1.0) if y1 - y0 > mm(4) else y0 + (y1 - y0) * 0.2)]
    for k in range(5):
        a = math.pi / 2 * k / 4
        side.append((x - r + r * math.cos(a), y1 - r + r * math.sin(a)))
    side += [((x - r) * 0.5, y1 - deep * 0.7), (0.0, y1 - deep)]
    return [(u, v, z) for u, v in side] + [(-u, v, z) for u, v in reversed(side[:-1])]


def _pad(bm):
    mesh.loft(bm, [_pad_ring(*s) for s in PAD])


def _grip(bm):
    grip.grip(bm, [(P(*f), P(*b), mm(h)) for f, b, h in STATIONS], square=2.9, egg=0.05, count=28)


def build():
    shapes.crease(made("Grip", _grip, shading.GRIP, 0.3, angle=179, segments=1), 50)
    shapes.crease(made("ButtPad", _pad, shading.RUBBER, 0.3, angle=179, segments=1), 60)
