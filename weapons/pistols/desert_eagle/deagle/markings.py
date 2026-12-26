"""The lettering on the slide and frame, and the grip's grained field and badge."""
import math

import numpy as np

from weapon_kit.decal import Decal as PanelDecal
from weapon_kit.decal import text_tris
from weapon_kit.engraving import SIGN
from weapon_kit.markings import Decal
from weapon_kit.mesh import mm_ as mm
from weapon_kit.pistol.curve import curve

from .frame import MM, PREFIX, P, Y, Z

# (text, first and last column as it reads, top and bottom row)
LEFT = (("DESERT EAGLE .50AE PISTOL", 223, 407, 105.6, 114.2), ("ISRAEL MILITARY INDUSTRIES LTD.(I.M.I.)", 196, 436, 118.2, 126.8))
RIGHT = (("ISRAEL MILITARY INDUSTRIES LTD. (IMI)", 377, 151, 105.4, 113.6), ("MADE IN ISRAEL", 309, 219, 117.6, 125.4), ("36204518", 560, 486, 150.4, 158.4))
COLS, ROWS = (140.0, 570.0), (160.0, 100.0)
RING_AT, RING_R = (214.0, 109.9), 1.6  # the mark in front of the name
# the end of the takedown pin's housing, let into the left side: middle and radius
HOUSING, HOUSING_R = (370.0, 138.6), 13.4

BADGE, BADGE_R = (580.0, 278.0), 22.4 / MM
# the grained field, which on the right goes round the magazine catch's keeper
FIELD = ((511, 188), (560, 188.6), (604, 189.6), (609, 191), (611.4, 199), (614, 215), (623, 250), (633, 288), (642, 314), (651, 335), (660, 354), (665, 372), (664.6, 380), (660, 383), (640, 379.4), (608, 378.4),
         (576, 380.8), (547, 386), (543, 384.4), (540.6, 378), (536, 350), (529.4, 310), (523, 270))
FRONT = {1: ((517, 232), (511, 194)), -1: ((519.4, 238), (519, 216), (519.4, 204), (515, 194), (511, 190))}
GRIP_COLS, GRIP_ROWS = (490.0, 675.0), (392.0, 160.0)
# the pocket in the rubber under the slide stop's thumb piece, on the left
POCKET = ((500, 171), (547.6, 171), (547.6, 179.6), (500, 179.6))

_made = {}


def _fitted(text, c0, c1, r0, r1, s):
    """A line of text stretched to fill a box of the picture; `s` turns it round for the right side."""
    top, foot = Z(r0), Z(r1)
    tris = text_tris(text, top - foot, 0.0, 0.0, spacing=1.12)
    pts = np.concatenate(tris)
    (u0, v0), (u1, v1) = pts.min(axis=0), pts.max(axis=0)
    wide, mid = abs(Y(c1) - Y(c0)) / (u1 - u0), s * (Y(c0) + Y(c1)) / 2
    tall = (top - foot) / (v1 - v0)
    return [np.stack(((t[:, 0] - (u0 + u1) / 2) * wide + mid, foot + (t[:, 1] - v0) * tall), axis=1) for t in tris]


def _window(s, cols, rows):
    u0, u1 = sorted(s * Y(c) for c in cols)
    return u0, Z(rows[0]), u1 - u0, Z(rows[1]) - Z(rows[0])


def _strokes(points, w):
    """The four-sided pieces of a line w wide."""
    for a, b in zip(points, points[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy)
        nx, ny, ex, ey = -dy / n * w / 2, dx / n * w / 2, dx / n * w / 5, dy / n * w / 5
        yield [(a[0] + nx - ex, a[1] + ny - ey), (a[0] - nx - ex, a[1] - ny - ey), (b[0] - nx + ex, b[1] - ny + ey), (b[0] + nx + ex, b[1] + ny + ey)]


def _arc(at, r, a0, a1, n):
    return [(at[0] + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), at[1] + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def _side(side):
    s = SIGN[side]
    d = Decal(PREFIX + "_Marks" + side.title(), _window(s, COLS, ROWS))
    for entry in LEFT if side == "left" else RIGHT:
        d.tris += _fitted(*entry, s)
    if side == "left":
        for at, r, w, a0 in ((RING_AT, mm(RING_R), mm(0.4), 0), (HOUSING, mm(HOUSING_R / MM), mm(0.35), 180)):
            for piece in _strokes(_arc(P(*at), r, a0, 360, 32), w):
                d.shape(piece, 0.0, 0.0, 1.0)
    return d


def _leaf(at, angle, long, wide):
    """A pointed leaf that starts at `at`."""
    a = math.radians(angle)
    u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    line = [(t, math.sin(math.pi * t) * k) for k in (0.5, -0.5) for t in ((0.0, 0.25, 0.5, 0.75) if k > 0 else (1.0, 0.75, 0.5, 0.25))]
    return [(at[0] + u[0] * long * t + v[0] * wide * x, at[1] + u[1] * long * t + v[1] * wide * x) for t, x in line]


def _badge(d, at):
    """A ring round a sprig, with a circle of pegs like a gear's teeth."""
    for r, w in ((BADGE_R - 0.25, 0.5),):
        for piece in _strokes(_arc(at, mm(r), 0, 360, 48), mm(w)):
            d.shape(piece)
    for k in range(20):
        a = 360 * k / 20
        for piece in _strokes([p for r in (5.7, 6.7) for p in _arc(at, mm(r), a, a, 1)[:1]], mm(0.55)):
            d.shape(piece)
    stem = [(at[0] + mm(x), at[1] + mm(z)) for x, z in ((-0.4, -4.6), (-0.1, -2.0), (0.0, 0.6), (0.1, 2.4))]
    for piece in _strokes(stem, mm(0.4)):
        d.shape(piece)
    d.shape(_leaf(stem[-1], 88, mm(2.6), mm(1.1)))
    for z, long in ((-2.6, 2.7), (-0.6, 3.0), (1.3, 2.7)):
        for turn in (42, 138):
            d.shape(_leaf((at[0], at[1] + mm(z)), turn, mm(long), mm(1.0)))


def _panel(side):
    """The badge ("cut"), the grained field ("white") and the pocket under the slide stop ("red")."""
    s = SIGN[side]
    d = PanelDecal(PREFIX + "_Panel" + side.title(), _window(s, GRIP_COLS, GRIP_ROWS))

    def at(points):
        return [(s * y, z) for y, z in (P(*p) for p in points)]
    field = [*FIELD, *(curve(FRONT[s], 0.05, 0.0) if s < 0 else FRONT[s])]
    d.shape(at(field), cut=False, paint="white")
    if side == "left":
        d.shape(at(POCKET), cut=False, paint="red")
    _badge(d, at([BADGE])[0])
    return d


def _once(key, make, side):
    if (key, side) not in _made:
        _made[key, side] = make(side)
    return _made[key, side]


def decal(side):
    return _once("marks", _side, side)


def panel(side):
    return _once("panel", _panel, side)


def names():
    return [PREFIX + n + s for n in ("_Marks", "_Panel") for s in ("Left", "Right")]
