import math

from weapon_kit.decal import Decal as PanelDecal
from weapon_kit.engraving import SIGN
from weapon_kit.markings import Decal, _text_tris

from . import frame, grips
from .frame import PREFIX, STAR, P, Y, Z, mm

# (text, column of its middle, row of its foot, height, spacing)
LEFT = (("\u0410\u041d1417", 1490, 368, mm(2.3), 1.25), ("1950", 1745, 368, mm(2.3), 1.25))
YEAR_STAR = (1630, 356, mm(1.5))
COLS, ROWS = (1380.0, 1840.0), (330.0, 380.0)
# the four letters round the star, at these angles on either side
LETTERS = (("\u0421", 198), ("\u0421", 126), ("\u0421", 54), ("\u0420", -18))
LETTER, LETTER_R = mm(2.5), mm(7.15)

_made = {}


def _star(u, v, r):
    return [(u + k * math.cos(a), v + k * math.sin(a)) for k, a in ((r if i % 2 == 0 else r * 0.4, math.pi / 2 + math.pi * i / 5) for i in range(10))]


def _side(side):
    s = SIGN[side]
    u0, u1 = sorted(s * Y(c) for c in COLS)
    d = Decal(PREFIX + "_Marks" + side.title(), (u0, Z(ROWS[1]), u1 - u0, Z(ROWS[0]) - Z(ROWS[1])))
    if side == "left":
        for text, col, row, size, spacing in LEFT:
            y, z = P(col, row)
            d.tris += _text_tris(text, size, s * y, z, spacing=spacing)
        col, row, r = YEAR_STAR
        y, z = P(col, row)
        d.shape(_star(s * y, z, r), 0.0, 0.0, 1.0)
    return d


def decal(side):
    if side not in _made:
        _made[side] = _side(side)
    return _made[side]


def _panel(side):
    """The letters ("cut") and the rough fields they stand in ("white")."""
    s = SIGN[side]
    y0, z0 = STAR
    m = mm(12)
    d = PanelDecal(PREFIX + "_Panel" + side.title(), (s * y0 - m, z0 - m, 2 * m, 2 * m))
    for k in range(5):
        d.shape([(s * y0 + y, z0 + z) for y, z in grips.star_field(k)], cut=False, paint="white")
    for letter, angle in LETTERS:
        a = math.radians(angle)
        d.text([letter], s * y0 + LETTER_R * math.cos(a), z0 + LETTER_R * math.sin(a) + LETTER / 2, LETTER)
    return d


def panel(side):
    key = "panel_" + side
    if key not in _made:
        _made[key] = _panel(side)
    return _made[key]


def names():
    return [PREFIX + n + s for n in ("_Marks", "_Panel") for s in ("Left", "Right")]
