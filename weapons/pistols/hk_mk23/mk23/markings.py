"""The lettering on the slide, and the grip's stippled, ribbed and lettered fields."""
import numpy as np

from weapon_kit.decal import Decal as PanelDecal
from weapon_kit.decal import text_tris
from weapon_kit.engraving import SIGN
from weapon_kit.markings import Decal

from . import lettering
from .frame import PREFIX, P, Y, Z

SERIAL = "23-014582"  # invented
# (text, first and last column, top and bottom row)
LEFT = (("HK", 76, 105, 56.5, 75), ("MARK", 112, 158.5, 61, 75), ("23", 169, 187, 61, 75), ("Cal.", 240, 268, 61, 75), (".45", 280, 301, 61, 75),
        ("Auto", 312, 349.5, 61, 75), ("KH", 322, 335, 93.5, 100.5), (SERIAL, 387, 424, 93.5, 100.5))
RIGHT = (("MADE IN GERMANY", 120, 262, 62, 73), (SERIAL, 387, 424, 93.5, 100.5))
COLS, ROWS = (60.0, 440.0), (106.0, 48.0)

STIPPLE = ((485, 147), (519, 147), (520, 160), (523.5, 178), (529.5, 190), (537, 201), (548, 206.5), (557, 203), (584, 186), (591, 182), (597, 197),
           (606, 213), (613, 228), (622, 245), (632, 268), (641, 290), (649, 310), (656, 330), (662, 352), (667, 375), (669, 392), (557, 392),
           (553, 379.5), (645, 379.5), (645, 351.5), (546, 351.5), (538, 330), (530, 305), (522, 281), (514, 255), (508, 231), (500, 205), (493, 185),
           (487, 165))
FRONT_RIBS = ((470, 254), (507.5, 257), (516, 288), (525.5, 325), (537.5, 368), (528, 383), (505, 383))
BACK_RIBS = ((640, 208), (609, 208), (620, 230), (633, 262), (645, 290), (655, 320), (664, 352), (671, 385), (671.5, 396), (705, 396), (705, 330),
             (670, 250))
PLAQUE = (("HK", 570, 600, 357, 377), (".45", 611, 635, 363, 377))
PLAQUE_MID = 602.5

_made = {}


def _fitted(text, c0, c1, r0, r1, s):
    """A line of text, in the slide's own face where it is large, stretched to fill a box of the picture; `s` turns it round for the right side."""
    y0, y1, top, foot = Y(c0), Y(c1), Z(r0), Z(r1)
    drawn = set(text) <= set(lettering.LETTERS) and top - foot > 0.003
    tris = lettering.text_tris(text, 1.5 if text == "HK" else 1.0) if drawn else text_tris(text, top - foot, 0.0, foot)
    pts = np.concatenate(tris)
    (u0, v0), (u1, v1) = pts.min(axis=0), pts.max(axis=0)
    wide, mid = (y1 - y0) / (u1 - u0), s * (y0 + y1) / 2
    tall = (top - foot) / (v1 - v0)
    return [np.stack(((t[:, 0] - (u0 + u1) / 2) * wide + mid, foot + (t[:, 1] - v0) * tall), axis=1) for t in tris]


def _window(s, cols, rows):
    u0, u1 = sorted(s * Y(c) for c in cols)
    return u0, Z(rows[0]), u1 - u0, Z(rows[1]) - Z(rows[0])


def _side(side):
    s = SIGN[side]
    d = Decal(PREFIX + "_Marks" + side.title(), _window(s, COLS, ROWS))
    for entry in LEFT if side == "left" else RIGHT:
        d.tris += _fitted(*entry, s)
    return d


def _panel(side):
    """The stippled field ("white"), the ribbed straps ("red") and the lettering."""
    s = SIGN[side]
    d = PanelDecal(PREFIX + "_Panel" + side.title(), _window(s, (468.0, 706.0), (400.0, 140.0)))
    for points, paint in ((STIPPLE, "white"), (FRONT_RIBS, "red"), (BACK_RIBS, "red")):
        d.shape([(s * y, z) for y, z in (P(*p) for p in points)], cut=False, paint=paint)
    for text, c0, c1, *rows in PLAQUE:
        if s < 0:  # the right side reads from the back to the front
            c0, c1 = 2 * PLAQUE_MID - c1, 2 * PLAQUE_MID - c0
        d._add(_fitted(text, c0, c1, *rows, s), True, None)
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
