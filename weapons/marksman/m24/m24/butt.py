"""The butt pad on its two rods, and the knurled wheel on the screw between them that sets how far it stands out."""
import math

from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.shapes import crease, lerp_line

from . import frame, shading
from .frame import P, Y, Z, made, mm

# row, column
REAR = [(153, 47), (156, 43.6), (163, 41), (172, 40), (190, 41), (215, 43), (240, 46.5), (265, 50), (285, 52.6), (305, 55.2), (313, 57), (318, 60), (321, 64.5)]
SEAM = [(153, 62), (165, 62.6), (200, 64.6), (250, 69.4), (300, 78.4), (321, 82.4)]  # where the rubber meets the plate
PLATE = [(153, 71), (156, 73.6), (162, 78), (168, 81), (173, 82.6), (178, 82.6), (184, 66.0), (264, 72.6), (270, 87.0), (290, 89), (312, 91), (321, 88)]
TOP, FOOT = 153.6, 319.6
FOOT_SLOPE = 0.16  # its foot rises towards the front, square to the slope of the back
N = 22


def _half():
    """(share of the height, half width in mm): a long rounded end, a little narrower at its foot."""
    out = []
    for k in range(N):
        a = math.pi * (k + 0.5) / N
        t = 0.5 - 0.5 * math.copysign(abs(math.cos(a)) ** (2 / 3.0), math.cos(a))
        out.append((t, 22.0 * math.sin(a) ** (2 / 2.7) * (1 - 0.06 * t)))
    return out


HALF = _half()

RODS = (80, 180.3, 7), (94, 269.8, 14)  # column, row, and how far back from there each ends
SCREW = (83, 224.8)
TILT = math.radians(frame.PAD_SLOPE)
BACK = Vector((0.0, math.cos(TILT), -math.sin(TILT)))  # the way the pad winds out
WHEEL_AT = P(*SCREW)


def _ring(front, inset):
    ring = []
    for t, w in HALF:
        r = TOP + (FOOT - TOP) * t
        c = front(r)
        r -= FOOT_SLOPE * (c - 62) * t
        ring.append((max(0.8, w - inset * min(1.0, w / 6)), c, r + 0.35 * inset * (1 - 2 * t) / frame.FRAME.mm_per_px))
    out = [(-mm(w), Y(c), Z(r)) for w, c, r in ring]
    return out + [(-x, y, z) for x, y, z in reversed(out)]


def _loft(bm, rings):
    """Closed at both ends straight across the rifle."""
    vs = mesh.loft(bm, rings, cap=False)
    n = len(HALF)
    for ring in (vs[0], vs[-1]):
        for i in range(n - 1):
            mesh._face(bm, (ring[i], ring[i + 1], ring[2 * n - 2 - i], ring[2 * n - 1 - i]))


def _line(line, by=0.0):
    return lambda r: lerp_line(line, r) + by


def _pad(bm):
    _loft(bm, [_ring(_line(REAR), 4.4), _ring(_line(REAR, 0.7), 2.4), _ring(_line(REAR, 2.6), 0.7), _ring(_line(REAR, 5.4), 0.0),
               _ring(_line(SEAM, -0.7), 0.0), _ring(_line(SEAM), 0.5)])
    with mesh.material(1):
        _loft(bm, [_ring(_line(SEAM, -1.0), 1.7), _ring(_line(PLATE, -1.0), 1.7), _ring(_line(PLATE), 2.5)])


def _along(bm, at, line, segs, closed=False):
    """(mm towards the butt pad, radius in mm) turned about the pad's own direction."""
    t0 = line[0][0]
    mesh.lathe(bm, [(mm(t - t0), mm(r)) for t, r in line], Vector((0.0, *at)) + BACK * mm(t0), BACK, segs, closed=closed)


def _rods(bm):
    for c, r, end in RODS:
        _along(bm, P(c, r), [(-70, 5.3), (end, 5.3)], 20)
    _along(bm, WHEEL_AT, [(-70, 4.4), (8, 4.4)], 16)
    y, z = P(87.5, 289)
    mesh.lathe(bm, [(-mm(3), mm(2.6)), (mm(2.6), mm(2.6)), (mm(3.0), mm(2.0))], (0, y, z), -BACK, 12)


def _wheel(bm):
    r = 23.4
    _along(bm, WHEEL_AT, [(-7.8, 5.0), (-7.8, r - 1.4), (-7.0, r - 0.4), (-6.2, r), (3.2, r), (3.6, r - 0.4), (3.8, r - 2.2), (4.8, r - 2.2), (5.0, r - 0.6), (5.4, r - 0.2),
                          (7.2, r - 0.4), (7.8, r - 1.4), (7.8, 5.0)], 48, closed=True)


def _wheel_cuts(bm):
    """Holes round the rim for a pin to turn it with."""
    u = Vector((1, 0, 0))
    v = BACK.cross(u)
    centre = Vector((0.0, *WHEEL_AT)) - BACK * mm(1.6)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        d = u * math.cos(a) + v * math.sin(a)
        mesh.cylinder(bm, centre + d * mm(17), centre + d * mm(26), mm(2.7), 12)


def build():
    pad = crease(made("ButtPad", _pad, [shading.RUBBER, shading.PHOSPHATE], 0.2, (0.0, *P(62, 230)), 179, segments=1), 42)
    crease(made("ButtRods", _rods, shading.STEEL, 0.2, (0.0, *P(62, 230)), 179, segments=1, parent=pad), 45)
    made("LengthWheel", _wheel, shading.KNURLED, 0.2, (0.0, *WHEEL_AT), 179, sharp=32, segments=1, cut=_wheel_cuts)
