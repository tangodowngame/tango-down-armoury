"""What is moulded, engraved or painted on the sides: HK's pictograms, the maker's lines, the closed ovals along the
fore-end and the lines down the front grip."""
import math

from weapon_kit import mesh
from weapon_kit.engraving import SIGN
from weapon_kit.markings import Decal
from weapon_kit.pictograms import pictogram

from . import frame
from .frame import PREFIX, Y, Z, mm, px

SPAN, ROWS = (480.0, 1012.0), (108.0, 322.0)
BOOST = 1.5
# below these rows the paint is red: the two sides carry their signs at different heights
RED_FROM = {"left": Z(250.0), "right": Z(278.5)}
# HK's initials, slanted, as strokes: (x, y) with the height 1
HK = (((0.10, 0), (0.24, 1)), ((0.52, 0), (0.66, 1)), ((0.17, 0.5), (0.59, 0.5)),
      ((0.78, 0), (0.92, 1)), ((0.85, 0.5), (1.32, 1)), ((0.88, 0.55), (1.22, 0)))
LINE = mm(0.4)
SIGNS = {"left": ((874, 900.4, 223.6, 237.4), (889, 914.4, 266, 279.4), (889, 976.4, 301, 315)),
         "right": ((873.4, 899.6, 261.2, 274), (876.4, 902.6, 283, 295.8), (873, 959.4, 305, 318.2))}
GRIP_LINES = ((281, 373, 575), (303, 384, 570), (321, 386, 488), (340.4, 380, 488))
GRIP_LINE_R = 4.2


def _oval(d, s, c0, c1, r0, r1, line=LINE):
    """The outline of a slot with round ends, upright or lying."""
    r = min(c1 - c0, r1 - r0) / 2
    lying = c1 - c0 > r1 - r0
    ends = ((c1 - r, (r0 + r1) / 2, -90), (c0 + r, (r0 + r1) / 2, 90)) if lying else (((c0 + c1) / 2, r1 - r, 0), ((c0 + c1) / 2, r0 + r, 180))
    pts = [(c + r * math.cos(math.radians(a0 + 20 * k)), w + r * math.sin(math.radians(a0 + 20 * k))) for c, w, a0 in ends for k in range(10)]
    _loop(d, s, pts, line)


def _loop(d, s, pts, line=LINE):
    flat = [(s * Y(c), Z(r)) for c, r in pts]
    for a, b in zip(flat, flat[1:] + flat[:1]):
        if math.dist(a, b) > 1e-6:
            d.shape(mesh.strip([a, b], line), 0.0, 0.0, 1.0)


def _decal(side):
    s = SIGN[side]
    u0, u1 = sorted(s * Y(c) for c in SPAN)
    d = Decal(PREFIX + "_Markings" + side.title(), (u0, Z(ROWS[1]), u1 - u0, Z(ROWS[0]) - Z(ROWS[1])))
    for box, kw in zip(SIGNS[side], (dict(count=1, crossed=True), dict(count=1), dict(count=4, open_end=True))):
        c0, c1, r0, r1 = box
        pictogram(d, s * Y(c0), s * Y(c1), Z(r1), Z(r0), nose=-s if s > 0 else 1, **kw)
    _oval(d, s, 517, 577, 112, 131)
    _oval(d, s, 485, 547, 229, 248)
    mid = s * Y(680)
    if s > 0:
        _oval(d, s, 971, 1008, 187.6, 206.4)
        _loop(d, s, [(617, 221), (744, 221), (744, 257), (617, 257)])
        size, left = mm(5.8), s * Y(629)
        for a, b in HK:
            d.shape(mesh.strip([a, b], 0.15), left, Z(242), size)
        d.text(["MP7"], s * Y(691), Z(231), height=mm(3.7), spacing=1.1)
        d.text(["Kal.4,6mmx30"], mid, Z(244.6), height=mm(3.0), spacing=1.04)
        _loop(d, s, [(758, 213.4), (922.4, 213.4), (922.4, 257), (758, 257)], mm(0.25))
    else:
        _loop(d, s, [(614, 222), (745, 222), (745, 257), (614, 257)])
        d.text(["Heckler & Koch", "GmbH", "Made in Germany"], mid, Z(225.4), height=mm(2.2), pitch=1.45)
    return d


def _lines(side):
    """The four sunk ovals down each cheek of the front grip."""
    s = SIGN[side]
    u0, u1 = sorted((s * Y(270), s * Y(352)))
    d = Decal(PREFIX + "_GripLines" + side.title(), (u0, Z(585), u1 - u0, Z(365) - Z(585)))
    for c, r0, r1 in GRIP_LINES:
        _oval(d, s, c - GRIP_LINE_R, c + GRIP_LINE_R, r0, r1, mm(0.45))
    return d


_made = {}


def _once(key, make, side):
    if (key, side) not in _made:
        _made[key, side] = make(side)
    return _made[key, side]


def decal(side):
    return _once("marks", _decal, side)


def grip_lines(side):
    return _once("lines", _lines, side)


def names():
    return [d.name for d in _made.values()]


def on_markings(face):
    c, n = face.calc_center_median(), face.normal
    return abs(n.x) > 0.9 and abs(c.x) > frame.LOWER_HALF - mm(1.2) and Y(600) < c.y < Y(984) and Z(ROWS[1]) < c.z < Z(200)
