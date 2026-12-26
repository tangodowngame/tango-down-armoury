"""The lettering on the slide, and the grip's seams, grained fields and round studs."""
import math

import numpy as np

from weapon_kit.decal import Decal as PanelDecal
from weapon_kit.decal import text_tris
from weapon_kit.engraving import SIGN
from weapon_kit.markings import Decal
from weapon_kit.mesh import mm_ as mm

from .curve import curve
from .frame import PREFIX, P, Y, Z

# (text, first and last column as it reads, top and bottom row, how far it leans)
RIGHT = (("cal.", 292.5, 304, 58.8, 65.6, 0.2), ("5.7x28", 309, 336, 58.8, 65.6, 0.2), ("Five-seveN", 408, 470, 44.4, 52.4, 0.2))
LEFT = (("FN HERSTAL BELGIUM", 344, 252, 59.4, 65.4, 0.0),)
COLS, ROWS = (240.0, 480.0), (68.0, 42.0)

# the seam round the back of the grip, and the step at the edge of its front field
SEAM = ((18.0, 116), (18.6, 105), (19.6, 97), (21, 94.2), (27, 93), (31, 91.4), (34, 88.2), (36.4, 87.2), (41, 87.1), (47, 87.1), (53, 87.1), (57.6, 87.3), (61.6, 89.4), (65, 92.8), (70, 94.4), (75, 93.4),
        (79, 89.6), (82, 87.4), (86, 87.4), (93, 90), (100, 95), (106, 101.6), (111, 110), (113.8, 119), (114, 127), (112.6, 135), (109, 143), (103, 150.4), (96, 155.4),
        (89, 161), (82.6, 169), (77.4, 178), (73, 189), (70, 200), (66, 217), (61.4, 236), (56.6, 257), (51.6, 280), (46.6, 305), (42.6, 324), (40.4, 335))
STEP = ((157, 178.8), (148, 178.8), (140, 178.8), (132, 178.9), (121, 181.4), (113, 187), (108, 195), (105.6, 206), (103.6, 220), (99, 236), (94.6, 252), (90.8, 270), (87, 288), (83.4, 305),
        (80.6, 317))
SEAM, STEP = tuple(curve(SEAM, 0.01, 0.3)), tuple(curve(STEP, 0.01, 0.3))
BACK_FIELD = SEAM + ((0, 335), (0, 116))
FRONT_FIELD = STEP + ((190, 317), (190, 191), (178, 186.6), (157, 184.6))
# the studs: the top row's columns, then the step from one row to the next
STUDS, STUD_ROW, STUD_STEP, STUD_ROWS, STUD_R = (119.0, 131.0, 143.0, 155.0), 204.4, (-2.72, 11.85), 10, mm(0.72)
PAD_STUDS, PAD_STUD_STEP = ((62.4, 41.8), (74.4, 41.8), (86.4, 41.8), (59.6, 51.8), (71.6, 51.8), (83.6, 51.8)), (-2.8, 10.0)
STUD_PITCH = 12.0
PANEL_COLS, PANEL_ROWS = (0.0, 200.0), (338.0, 20.0)

_made = {}


def _fitted(text, c0, c1, r0, r1, lean, s):
    """A line of text stretched to fill a box of the picture; `s` turns it round for the right side."""
    top, foot = Z(r0), Z(r1)
    tris = text_tris(text, top - foot, 0.0, 0.0)
    pts = np.concatenate(tris)
    (u0, v0), (u1, v1) = pts.min(axis=0), pts.max(axis=0)
    wide, mid = abs(Y(c1) - Y(c0)) / (u1 - u0), s * (Y(c0) + Y(c1)) / 2
    tall = (top - foot) / (v1 - v0)
    out = []
    for t in tris:
        x, z = (t[:, 0] - (u0 + u1) / 2) * wide, (t[:, 1] - v0) * tall
        out.append(np.stack((x + mid + (z - (top - foot) / 2) * lean, foot + z), axis=1))
    return out


def _window(s, cols, rows):
    u0, u1 = sorted(s * Y(c) for c in cols)
    return u0, Z(rows[0]), u1 - u0, Z(rows[1]) - Z(rows[0])


def _side(side):
    s = SIGN[side]
    d = Decal(PREFIX + "_Marks" + side.title(), _window(s, COLS, ROWS))
    for entry in LEFT if side == "left" else RIGHT:
        d.tris += _fitted(*entry, s)
    return d


def _round(at, r, n=14):
    return [(at[0] + r * math.cos(2 * math.pi * k / n), at[1] + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def _stroke(d, points, w):
    for a, b in zip(points, points[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy)
        nx, ny = -dy / n * w / 2, dx / n * w / 2
        d.shape([(a[0] + nx, a[1] + ny), (a[0] - nx, a[1] - ny), (b[0] - nx, b[1] - ny), (b[0] + nx, b[1] + ny)], cut=False, paint="red")
    for p in points:
        d.shape(_round(p, w / 2, 8), cut=False, paint="red")


def _panel(side):
    """Room for the studs ("cut"), the grained fields ("white") and the seams ("red")."""
    s = SIGN[side]
    d = PanelDecal(PREFIX + "_Panel" + side.title(), _window(s, PANEL_COLS, PANEL_ROWS))

    def at(points):
        return [(s * y, z) for y, z in (P(*p) for p in points)]
    for field in (BACK_FIELD, FRONT_FIELD):
        d.shape(at(field), cut=False, paint="white")
    _stroke(d, at(SEAM), mm(0.42))
    _stroke(d, at(STEP), mm(0.34))
    studs = [(c + STUD_STEP[0] * k, STUD_ROW + STUD_STEP[1] * k) for k in range(STUD_ROWS) for c in STUDS]
    for p in at([*studs, *PAD_STUDS]):
        d.shape(_round(p, STUD_R * 1.35))
    return d


def _oval(c, r):
    """The outline of a moulded oval on the magazine, 7 by 3.4 mm, about its middle."""
    ends = [(c + s * 4.0 + 4.0 * math.sin(a) * s, r - 4.0 * math.cos(a) * s) for s in (1, -1) for a in (math.pi * k / 6 for k in range(7))]
    return ends + ends[:1]


def _magazine(side):
    s = SIGN[side]
    d = PanelDecal(PREFIX + "_Mag" + side.title(), _window(s, (10.0, 210.0), (330.0, 50.0)))

    def at(points):
        return [(s * y, z) for y, z in (P(*p) for p in points)]
    for line in (((115.2, 100.5), (57.9, 312.6)), _oval(87.8, 128), _oval(142.6, 106), _oval(89.7, 293)):
        _stroke(d, at(line), mm(0.4))
    text = ("5.7x28", 76, 109, 271.4, 278.4) if s < 0 else ("5.7x28", 109, 76, 271.4, 278.4)
    d._add(_fitted(*text, 0.0, s), True, None)
    return d


def _once(key, make, side):
    if (key, side) not in _made:
        _made[key, side] = make(side)
    return _made[key, side]


def decal(side):
    return _once("marks", _side, side)


def panel(side):
    return _once("panel", _panel, side)


def magazine(side):
    return _once("magazine", _magazine, side)


def names():
    return [PREFIX + n + s for n in ("_Marks", "_Panel", "_Mag") for s in ("Left", "Right")]
