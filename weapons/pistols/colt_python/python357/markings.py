"""The barrel's lettering, the horse, the frame's seams and screws, and the grips' chequered field and medallion."""
import math

import numpy as np

from weapon_kit.decal import Decal, text_tris
from weapon_kit.engraving import SIGN

from . import grips
from .frame import MM, PREFIX, P, Y, Z, mm

SLANT = 0.27
# the frame's sideplate, which on this gun is on the left: its seams as the picture shows them
SEAMS = (((426.5, 66.5), (461.0, 66.5)), ((364.0, 157.6), (364.0, 181.0)), ((431.0, 190.6), (436.0, 188.0), (442.6, 185.4), (450.0, 183.2), (456.0, 181.8), (463.0, 181.0)))
# screws and pins: (column, row), radius in mm and the angle of the slot
LEFT_SCREWS = (((374.0, 167.0), 2.3, 35.0),)
RIGHT_SCREWS = (((350.0, 174.0), 2.6, -20.0),)
LEFT_PINS = (((366.0, 27.5), 0.7),)
RIGHT_PINS = (((396.0, 168.0), 1.0), ((477.0, 141.0), 1.7), ((366.0, 27.5), 0.7))
# the rearing horse, which faces the muzzle: its outline in a box one high, and the box's left foot and height in the picture
HORSE = ((0.04, 0.70), (0.02, 0.76), (0.12, 0.90), (0.17, 1.0), (0.22, 0.93), (0.34, 0.88), (0.44, 0.74), (0.50, 0.60), (0.60, 0.48), (0.72, 0.41), (0.80, 0.38), (0.92, 0.37), (0.98, 0.26), (0.95, 0.08), (0.89, 0.22),
         (0.82, 0.28), (0.80, 0.20), (0.86, 0.11), (0.78, 0.0), (0.68, 0.0), (0.74, 0.10), (0.66, 0.20), (0.60, 0.20), (0.59, 0.11), (0.62, 0.0), (0.52, 0.0), (0.50, 0.12), (0.52, 0.25), (0.42, 0.36), (0.34, 0.42),
         (0.22, 0.34), (0.20, 0.20), (0.11, 0.22), (0.13, 0.38), (0.26, 0.50), (0.25, 0.55), (0.12, 0.50), (0.06, 0.38), (-0.02, 0.41), (0.04, 0.56), (0.22, 0.64), (0.24, 0.72), (0.18, 0.76), (0.10, 0.70))
HORSE_FOOT, HORSE_HIGH = (455.0, 142.8), 28.0
COLS, ROWS = (80.0, 490.0), (200.0, 14.0)
GRIP_COLS, GRIP_ROWS = (526.0, 698.0), (404.0, 165.0)

FIELD = ((556, 222), (563, 217), (572, 208), (581, 198), (588, 191), (597, 188.5), (609, 189), (615, 196), (625, 211), (635, 228), (645, 250), (655, 272), (663, 294), (670, 317), (676, 340), (681, 362), (686, 385), (687, 389),
         (543, 389), (546, 375), (549, 350), (551, 320), (551, 295), (550, 270), (547, 255), (541, 243), (545, 236))

_made = {}


def _strokes(d, points, w0, w1=None, **paint):
    """A line of metres, w0 wide at its start and w1 at its end."""
    w1 = w0 if w1 is None else w1
    n = len(points) - 1
    for k, (a, b) in enumerate(zip(points, points[1:])):
        long = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uy = (b[0] - a[0]) / long, (b[1] - a[1]) / long
        ha, hb = (w0 + (w1 - w0) * k / n) / 2, (w0 + (w1 - w0) * (k + 1) / n) / 2
        d.shape([(a[0] - uy * ha, a[1] + ux * ha), (a[0] + uy * ha, a[1] - ux * ha), (b[0] + uy * hb, b[1] - ux * hb), (b[0] - uy * hb, b[1] + ux * hb)], **paint)
        if k:
            d.shape(_circle(a, ha, 12), **paint)


def _horse(foot, high):
    return [(foot[0] + x * high, foot[1] + z * high) for x, z in HORSE]


def _circle(at, r, n=36):
    return [(at[0] + r * math.cos(2 * math.pi * k / n), at[1] + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def _fitted(text, c0, c1, r0, r1):
    """A slanted line of text stretched to fill a box of the picture."""
    tris = [np.stack((t[:, 0] + SLANT * t[:, 1], t[:, 1]), axis=1) for t in text_tris(text, mm(3), 0.0, 0.0, spacing=1.12)]
    pts = np.concatenate(tris)
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    at, size = np.array((Y(c0), Z(r1))), np.array((Y(c1) - Y(c0), Z(r0) - Z(r1)))
    return [(t - lo) / (hi - lo) * size + at for t in tris]


def _window(s, cols, rows):
    u0, u1 = sorted(s * Y(c) for c in cols)
    return u0, Z(rows[0]), u1 - u0, Z(rows[1]) - Z(rows[0])


LIGHT = dict(cut=False, paint="white")


def _metal(side):
    """Seams, screws and pins ("cut"), lettering ("white") and the horse ("red")."""
    s = SIGN[side]
    d = Decal(PREFIX + "_Metal" + side.title(), _window(s, COLS, ROWS))

    def at(points):
        return [(s * y, z) for y, z in (P(*p) for p in points)]
    if s > 0:
        d.tris["white"] += _fitted("PYTHON 357", 88.4, 192.0, 50.8, 59.6) + _fitted(".357 MAGNUM CTG.", 104.0, 177.0, 62.2, 67.8)
        for col in (91.0, 189.6):
            _star(d, P(col, 65.0), mm(1.05))
        d.shape(_horse(P(*HORSE_FOOT), mm(HORSE_HIGH / MM)), cut=False, paint="red")
        for seam in SEAMS:
            _strokes(d, at(seam), mm(0.16))
    for middle, r, turn in LEFT_SCREWS if s > 0 else RIGHT_SCREWS:
        (m,), a = at((middle,)), math.radians(turn)
        ring = _circle(m, mm(r))
        _strokes(d, [*ring, ring[0]], mm(0.2))
        dx, dy = mm(r) * math.cos(a), mm(r) * math.sin(a)
        _strokes(d, [(m[0] - dx, m[1] - dy), (m[0] + dx, m[1] + dy)], mm(0.7))
    for middle, r in LEFT_PINS if s > 0 else RIGHT_PINS:
        ring = _circle(at((middle,))[0], mm(r), 20)
        _strokes(d, [*ring, ring[0]], mm(0.14))
    return d


def _star(d, at, r):
    line = [(at[0] + k * math.sin(a), at[1] + k * math.cos(a)) for k, a in ((r if i % 2 == 0 else r * 0.42, math.pi * i / 5) for i in range(10))]
    d.shape(line, **LIGHT)


def _grip(side):
    """The chequered field ("white"), the grooves round it ("red"), and what stands up on the medallion ("cut")."""
    s = SIGN[side]
    d = Decal(PREFIX + "_Grip" + side.title(), _window(s, GRIP_COLS, GRIP_ROWS))

    def at(points):
        return [(s * y, z) for y, z in (P(*p) for p in points)]
    field = at(FIELD)
    d.shape(field, cut=False, paint="white")
    _strokes(d, [*field, field[0]], mm(0.45), cut=False, paint="red")
    (m,) = at((grips.MEDAL,))
    ring = _circle(m, mm(grips.MEDAL_R - 0.55), 48)
    _strokes(d, [*ring, ring[0]], mm(0.4))
    high = mm(8.4)
    d.shape(_horse((m[0] - 0.48 * high, m[1] - 0.5 * high), high))
    return d


def _once(key, make, side):
    if (key, side) not in _made:
        _made[key, side] = make(side)
    return _made[key, side]


def metal(side):
    return _once("metal", _metal, side)


def grip(side):
    return _once("grip", _grip, side)


def names():
    return [PREFIX + n + s for n in ("_Metal", "_Grip") for s in ("Left", "Right")]
