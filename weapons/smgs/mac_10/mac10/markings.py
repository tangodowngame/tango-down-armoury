"""What is stamped in the lower's sides. The maker's name and badge are left out."""
from weapon_kit.engraving import SIGN
from weapon_kit.markings import Decal, _text_tris

from .frame import FLOOR, FRONT, HALF, PREFIX, Y, Z, mm


def _right(col, row):
    return -Y(col, HALF), Z(row, HALF)


# (text, column and row of its left foot, height, spacing)
RIGHT = (("MODEL M10   CAL. .45 ACP", 246, 173, mm(2.6), 1.12), ("SUBMACHINE GUN", 246, 184.5, mm(2.6), 1.12), ("MADE IN U.S.A.", 246, 196, mm(2.6), 1.12),
         ("SAFE", 455, 206.5, mm(3.0), 1.10), ("FIRE", 507, 206.5, mm(3.0), 1.10), ("S/N  0004187", 601, 170, mm(2.3), 1.15))
# the lines that lead from each word to the slide's place
LINES = (((452, 210.5), (486, 210.5), (486, 230)), ((534, 210.5), (503, 210.5), (503, 230)))
LINE = mm(0.35)
# (text, distance behind the front of the receiver to its middle, height over the floor, size)
LEFT = (("FULL", mm(64.0), mm(14.0), mm(3.0)), ("SEMI", mm(38.5), mm(15.4), mm(2.6)))

_made = {}


def _side(side):
    s = SIGN[side]
    if side == "right":
        (u0, v0), (u1, v1) = _right(240, 229), _right(684, 158)
    else:
        u0, u1, v0, v1 = FRONT + mm(28), FRONT + mm(74), FLOOR + mm(8), FLOOR + mm(22)
    d = Decal(PREFIX + "_Marks" + side.title(), (u0, v0, u1 - u0, v1 - v0))
    if side == "right":
        for text, col, row, size, spacing in RIGHT:
            d.tris += _text_tris(text, size, *_right(col, row), align="LEFT", spacing=spacing)
        for line in LINES:
            for a, b in zip(line, line[1:]):
                (ua, va), (ub, vb) = _right(*a), _right(*b)
                x0, x1, y0, y1 = min(ua, ub) - LINE / 2, max(ua, ub) + LINE / 2, min(va, vb) - LINE / 2, max(va, vb) + LINE / 2
                d.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0.0, 0.0, 1.0)
    else:
        for text, back, up, size in LEFT:
            d.tris += _text_tris(text, size, s * (FRONT + back), FLOOR + up, spacing=1.1)
    return d


def decal(side):
    if side not in _made:
        _made[side] = _side(side)
    return _made[side]


def names():
    return [PREFIX + "_Marks" + s for s in ("Left", "Right")]
