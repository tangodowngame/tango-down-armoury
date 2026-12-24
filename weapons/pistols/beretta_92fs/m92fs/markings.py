import math

import numpy as np

from weapon_kit import mesh
from weapon_kit.decal import Decal as PanelDecal
from weapon_kit.decal import text_tris
from weapon_kit.engraving import SIGN
from weapon_kit.markings import Decal

from .frame import PREFIX, Y, Z, left, mm

SPAN = (985.0, 1740.0)
ROWS = (352.0, 196.0)
SLIDE_RIGHT = ("MOD. 92FS-CAL. 9mm Parabellum-PATENTED", 1290, 217, mm(2.35))
FRAME_RIGHT = (("READ MANUAL BEFORE USE",), 1455, 303, mm(1.9))
SLIDE_LEFT = (("BERETTA U.S.A. CORP.", 266, 98, mm(2.2)), ("ACKK., MD.-MADE IN USA", 399, 100, mm(1.75)))
SERIAL = ("BER 014273 Z", 210, 152, mm(2.2))
EMBLEM = (493, 103, mm(3.4), mm(2.5))

FIELD = ((383, 432), (605, 432), (566, 596), (536, 612), (512, 640), (504, 675), (511, 706), (526, 728),
         (500, 832), (404, 1170), (84, 1170), (80, 1100), (96, 1040), (180, 832), (262, 640), (276, 535))
MEDALLION = (372, 728)
MEDALLION_R = mm(9.7)
LEAN = 13.0
NAME = "P. BERETTA"

_made = {}


def _oval(cx, cy, rx, ry, width, n=36):
    pts = [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n))
           for k in range(n + 1)]
    return [mesh.strip([a, b], width) for a, b in zip(pts, pts[1:])]


def _side(side):
    s = SIGN[side]
    u0, u1 = sorted(s * Y(c) for c in SPAN)
    d = Decal(PREFIX + "_Marks" + side.title(), (u0, Z(ROWS[0]), u1 - u0, Z(ROWS[1]) - Z(ROWS[0])))
    if side == "right":
        text, col, row, size = SLIDE_RIGHT
        d.text([text], s * Y(col), Z(row), height=size, spacing=1.06)
        lines, col, row, size = FRAME_RIGHT
        d.text(lines, s * Y(col), Z(row), height=size, spacing=1.08)
        return d
    for text, col, row, size in SLIDE_LEFT + (SERIAL,):
        c, r = left(col, row)
        d.text([text], s * Y(c), Z(r - 6), height=size, spacing=0.96)
    c, r = left(*EMBLEM[:2])
    u, v = s * Y(c), Z(r)
    for quad in _oval(u, v, EMBLEM[2], EMBLEM[3], mm(0.28)):
        d.shape(quad, 0.0, 0.0, 1.0)
    d.text(["PB"], u, v + mm(1.35), height=mm(2.7), spacing=0.8)
    return d


def decal(side):
    if side not in _made:
        _made[side] = _side(side)
    return _made[side]


def _turned(points, u, v, degrees):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return [(u + x * c - y * s, v + x * s + y * c) for x, y in points]


def _arrow(x, foot, top):
    w, head = mm(0.42), mm(0.95)
    return [(x - w, foot), (x + w, foot), (x + w, top - mm(1.6)), (x + head, top - mm(1.6)), (x, top),
            (x - head, top - mm(1.6)), (x - w, top - mm(1.6))]


def _panel(side):
    """The chequered field ("white"), the medallion's disc ("red") and what is sunk ("cut")."""
    s = SIGN[side]
    field = [(s * Y(c), Z(r)) for c, r in FIELD]
    us, vs = [p[0] for p in field], [p[1] for p in field]
    m = mm(2)
    d = PanelDecal(PREFIX + "_Panel" + side.title(), (min(us) - m, min(vs) - m, max(us) - min(us) + 2 * m,
                                                      max(vs) - min(vs) + 2 * m))
    d.shape(field, cut=False, paint="white")
    for a, b in zip(field, field[1:] + field[:1]):
        d.shape(mesh.strip([a, b], mm(0.75)))
    u, v = s * Y(MEDALLION[0]), Z(MEDALLION[1])
    disc = [(MEDALLION_R * math.cos(math.pi * k / 24), MEDALLION_R * math.sin(math.pi * k / 24))
            for k in range(48)]
    d.shape(_turned(disc, u, v, 0), cut=False, paint="red")
    lean = LEAN * (1 if side == "left" else -1)
    parts = _oval(0, 0, MEDALLION_R - mm(0.7), MEDALLION_R - mm(0.7), mm(0.3))
    for x, foot, top, ring in ((-mm(3.6), -mm(2.6), mm(4.4), mm(1.0)), (0.0, -mm(1.4), mm(6.6), -mm(2.6)),
                               (mm(3.6), -mm(2.6), mm(4.4), mm(1.0))):
        parts.append(_arrow(x, foot, top))
        parts += _oval(x, ring, mm(1.9), mm(1.9), mm(0.32), 24)
    for quad in parts:
        d.shape(_turned(quad, u, v, lean))
    r, size = MEDALLION_R - mm(1.2), mm(1.75)
    steps = [7.0 if letter in ". " else 14.0 for letter in NAME]
    for i, letter in enumerate(NAME):
        a = -90 + sum(steps[:i]) + (steps[i] - sum(steps)) / 2
        for t in text_tris(letter, size, 0.0, -r):
            d.tris["cut"].append(np.array(_turned(t, u, v, a + 90 + lean)))
    return d


def panel(side):
    key = "panel_" + side
    if key not in _made:
        _made[key] = _panel(side)
    return _made[key]


def names():
    return [PREFIX + n + s for n in ("_Marks", "_Panel") for s in ("Left", "Right")]


BOOST = 1.35


def on_markings(face):
    c, n = face.calc_center_median(), face.normal
    return abs(n.x) > 0.95 and abs(c.x) > mm(12.8) and Y(SPAN[1]) - mm(20) < c.y < Y(200)
