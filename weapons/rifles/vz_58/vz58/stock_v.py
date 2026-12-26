"""The V's stock: a grooved steel arm with a pressed shoulder piece, folding to the right on a leaning pin.

It is read off a side picture of a V, whose scale and place on the rifle come from the takedown pin
and the length. The arm is 9 mm longer than in that picture, so that both stocks make the published
length."""
import math

from weapon_kit import mesh
from weapon_kit.shapes import crease

from . import frame, shading
from .frame import HINGE, HINGE_LEAN, P, Y, made, mm

SCALE, PIN_AT, LONGER = 1.1316, (498, 112), 36.0
BACK_BY = 13.5  # how much of that is the hinge standing further back, in columns

ARM = [(38, 197.6, 3), (100, 188.8, 0), (430, 137.4, 0), (447, 137.8, 1), (447, 158.6, 1), (430, 161.4, 0), (100, 212.6, 0), (38, 221.6, 1)]
GROOVE = [(52, 202.4, 1.2), (420, 145.2, 1.2), (420, 155.0, 1.2), (52, 212.0, 1.2)]
ARM_X, ARM_HALF = -mm(10.0), mm(4.6)
BUTT_X, BUTT_HALF = -mm(1.7), mm(15.4)
# the shoulder piece from the side: its back, then the front edge of its turned-in sides
BACK = [(13.4, 200, 3.0), (12.0, 212, 0), (17.6, 246, 30), (24.4, 288, 30), (26.4, 330, 40), (24.6, 372, 20), (25.0, 390, 0), (31.0, 399.4, 4.0)]
SIDES = [(48, 398.4, 6.0), (63.4, 384, 9.0), (69.0, 350, 20), (68.6, 300, 8), (62.0, 283, 3.0), (43, 279, 4.0), (37.0, 250, 10), (36.4, 214, 4), (42, 197.4, 1.5)]
WALL = 5.2  # columns
WEB = [(38, 205, 0), (100, 203, 0), (100, 212.8, 3), (83.6, 222.4, 8), (76, 246, 20), (66.6, 280, 4), (57, 297, 6), (34, 299, 0), (30, 260, 0)]
WEB_HALF = mm(2.1)

EAR_TOP, EAR_FOOT = (124.6, 108.0), (191.4, 167.6)  # rows
KNUCKLE = (163.8, 128.2)
KNUCKLE_R, EYE_R = mm(7.8), mm(9.0)


def _at(c, r, stretch=True):
    longer = BACK_BY + (LONGER - BACK_BY) * min(1.0, max(0.0, (430 - c) / 370)) if stretch else 0.0
    return P(587 + (c - PIN_AT[0]) * SCALE - longer, 82 + (r - PIN_AT[1]) * SCALE)


def _pts(points):
    return [(*_at(p[0], p[1]), mm(p[2]) if len(p) > 2 else 0.0) for p in points]


def _height(row):
    return _at(PIN_AT[0], row, False)[1]


def axis(z):
    """Where the hinge pin stands at a height."""
    x, y, z0 = HINGE
    return x, y + (z - z0) * HINGE_LEAN, z


def _upright(bm, plan, row0, row1, edge=mm(0.6)):
    """An (x, y) outline given from the pin, extruded along the pin between two rows."""
    lo, hi = _height(row0), _height(row1)
    rings = []
    for z, inset in ((lo, edge), (lo + edge, 0.0), (hi - edge, 0.0), (hi, edge)):
        x0, y0, _ = axis(z)
        flat = mesh.offset(plan, inset) if inset else plan
        rings.append([(x0 + x, y0 + y, z) for x, y in flat])
    mesh.loft(bm, rings)


def _round(bm, r, row0, row1, segs=24, edge=mm(0.6)):
    _upright(bm, [(r * math.cos(2 * math.pi * k / segs), r * math.sin(2 * math.pi * k / segs)) for k in range(segs)], row0, row1, edge)


def _bracket(bm):
    """The plate on the receiver's back and the two ears that hold the pin."""
    x0 = HINGE[0]
    front, back = Y(580.4) - HINGE[1], Y(562) - HINGE[1]
    plate = mesh.fillet([(-mm(15.8) - x0, front), (mm(15.8) - x0, front), (mm(15.8) - x0, back, mm(1.5)), (-mm(15.8) - x0, back, mm(1.5))], 0.0, segs=3)
    _upright(bm, plate, 189.0, 103.7)
    out = [(EYE_R * math.cos(math.radians(a)), EYE_R * math.sin(math.radians(a))) for a in range(78, 271, 16)]
    ear = [(mm(17.0), back - mm(1.4)), (mm(17.0), back + mm(1.6)), (mm(9.0), EYE_R * 0.98)] + out + [(EYE_R * 0.2, back - mm(1.4))]
    for row0, row1 in (EAR_TOP, EAR_FOOT):
        _upright(bm, ear, row0 + 0.4, row1)


def _pin(bm):
    """The pin's head over the top ear, and the spring cup under the lower one that is pulled to fold the stock."""
    segs = 20
    rows = [(206.4, 5.4), (205.2, 6.0), (194.0, 6.0), (193.4, 5.2), (190.0, 5.2), (190.0, 3.2), (109.0, 3.2), (109.0, 4.6), (105.6, 4.6), (104.8, 3.8)]
    rings = []
    for row, size in rows:
        x, y, z = axis(_height(row))
        rings.append([(x + mm(size) * math.cos(2 * math.pi * k / segs), y + mm(size) * math.sin(2 * math.pi * k / segs), z) for k in range(segs)])
    mesh.loft(bm, rings)


def _arm(bm):
    mesh.slab(bm, _pts(ARM), ARM_X - ARM_HALF, ARM_X + ARM_HALF, mm(1.0), steps=2, segs=3)
    _round(bm, KNUCKLE_R, *KNUCKLE)


def _arm_cuts(bm):
    for s in (1, -1):
        mesh.flared_cut(bm, _pts(GROOVE), ARM_X + s * (ARM_HALF - mm(1.3)), ARM_X + s * ARM_HALF, mm(0.4), steps=1, segs=3)
    _round(bm, mm(3.5), 175, 118, 18)


def _butt(bm):
    mesh.slab(bm, _pts(BACK + SIDES), BUTT_X - BUTT_HALF, BUTT_X + BUTT_HALF, mm(3.2), steps=3, segs=4)


def _butt_cuts(bm):
    """Hollow from the front, leaving the back plate and its turned-in sides."""
    inner = [(c + WALL, r, k) for c, r, k in BACK[1:6]]
    inner[0] = (inner[0][0], 203.4, 1.0)
    hollow = inner + [(31.4, 386, 4.0), (40, 393.6, 5.0), (56, 382, 8.0), (120, 372, 0), (120, 203.4, 0)]
    mesh.slab(bm, _pts(hollow), BUTT_X - BUTT_HALF + mm(1.9), BUTT_X + BUTT_HALF - mm(1.9), mm(2.0), steps=2, segs=3)


def _web(bm):
    mesh.slab(bm, _pts(WEB), ARM_X - WEB_HALF, ARM_X + WEB_HALF, mm(0.8), steps=1, segs=4)


def build():
    steel = shading.STEEL
    v = made.into(frame.FOLDING)
    crease(v("HingeBracket", _bracket, steel, 0.1, angle=179, segments=1), 38)
    crease(v("HingePin", _pin, shading.CARRIER, 0.1, angle=179, segments=1), 38)
    arm = v("FoldingStock", _arm, steel, 0.1, HINGE, 179, sharp=38, segments=1, cut=_arm_cuts)
    v("FoldingButt", _butt, steel, 0.1, HINGE, 179, sharp=42, segments=1, merge=mm(0.12), parent=arm, cut=_butt_cuts)
    crease(v("FoldingWeb", _web, steel, 0.1, HINGE, 179, segments=1, parent=arm), 42)
