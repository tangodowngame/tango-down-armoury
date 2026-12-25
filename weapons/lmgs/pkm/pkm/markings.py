"""The safety's lettering, the rear sight's figures and the numbers on the feed cover. The numbers
are invented."""
from weapon_kit import markings as kit
from weapon_kit.engraving import SIGN
from weapon_kit.markings import Decal

from .frame import B, PREFIX, TRIGGER_BOX, mm

BOOST = 1.6
FIRE = ("ОГОНЬ", 302.6, 117.9, 2.9)
SKIN = TRIGGER_BOX - mm(0.6)
COLS = (272.0, 366.0)
CROWN = mm(9.4)
NUMBERS = (("КА", 354.5, 3.4), ("427", 350.0, 3.4), ("1974 г", 345.5, 3.4))
RANGES = (308.0, 280.0)  # the columns of the sight's figures 1 and 15

_made = {}


def _side(side):
    s = SIGN[side]
    u0, u1 = sorted((s * B.Y(296), s * B.Y(318)))
    d = Decal(PREFIX + "_Markings" + side.title(), (u0, B.Z(122.5), u1 - u0, B.Z(113) - B.Z(122.5)))
    if side == "left":
        text, col, row, size = FIRE
        d.text([text], s * B.Y(col), B.Z(row) + mm(size) / 2, height=mm(size), spacing=1.05, filled=True)
    return d


def _crown():
    """Seen from above with the muzzle at the top."""
    v0, v1 = (-B.Y(c) for c in COLS)
    d = Decal(PREFIX + "_MarkingsCrown", (-CROWN, v0, 2 * CROWN, v1 - v0))
    for text, col, size in NUMBERS:
        d.text([text], 0.0, -B.Y(col) + mm(size) / 2, height=mm(size), spacing=1.1)
    first, last = (-B.Y(c) for c in RANGES)
    for n in range(1, 16):
        v = first + (last - first) * (n - 1) / 14
        x = -mm(3.5) if n % 2 else mm(3.5)
        d.text([str(n)], x, v + mm(1.1), height=mm(2.2), filled=True)
        d.shape([(-1, -0.12), (1, -0.12), (1, 0.12), (-1, 0.12)], x, v - mm(1.8), mm(2.6), filled=True)
    return d


def decal(name):
    if name not in _made:
        _made[name] = _crown() if name == "crown" else _side(name)
    return _made[name]


def crown(g, co, channel="Red"):
    w, n = kit.world(g, co), kit.normal(g)
    gate = g.math("MULTIPLY", g.ramp(n["Z"], 0.80, 0.92), g.ramp(g.attr("markings"), 0.4, 0.6))
    u, v = (g.math("MULTIPLY", w[k], -1.0) for k in "XY")
    return kit.project(g, decal("crown"), u, v, gate, channel)


def names():
    return [PREFIX + "_Markings" + s for s in ("Left", "Right", "Crown")]


def on_side(face):
    c = face.calc_center_median()
    return abs(face.normal.x) > 0.9 and abs(c.x) > SKIN and B.Y(318) < c.y < B.Y(296)


def on_crown(face):
    c = face.calc_center_median()
    return face.normal.z > 0.9 and abs(c.x) < CROWN and B.Y(COLS[1]) < c.y < B.Y(COLS[0])
