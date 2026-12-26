"""The white and red lettering on both side plates. The rifle's name and calibre are shown; the maker's name and
its ribbon are left out."""
from weapon_kit.engraving import Engraving
from weapon_kit.markings import Decal

from . import frame
from .frame import PLATE, PREFIX, Y, Z, mm

SIGN = {"left": 1, "right": -1}
BOOST = 1.5
WINDOW = (384.0, 625.0, 206.0, 260.0)  # columns and rows
SAFE_COL, FIRE_COL = 576.0, 602.0
RED_FROM = 588.0  # what stands in front of this column is red
WHITE, RED = (0.50, 0.50, 0.47), (0.26, 0.020, 0.018)

_made = {}


def _decal(side):
    s = SIGN[side]
    c0, c1, top, foot = WINDOW
    u0, u1 = sorted((s * Y(c0), s * Y(c1)))
    d = Decal(PREFIX + "_Markings" + side.title(), (u0, Z(foot), u1 - u0, Z(top) - Z(foot)))

    def bar(col, r0, r1, wide):
        x, y0, y1, w = s * Y(col), Z(r1), Z(r0), mm(wide / 2)
        d.shape([(-w, y0), (w, y0), (w, y1), (-w, y1)], x, 0.0, 1.0, filled=True)

    name = 415.0 if side == "right" else 416.0
    d.text(["WA 2000"], s * Y(name), Z(207.6), height=mm(5.6), spacing=1.08, filled=True)
    d.text([".308 Win"], s * Y(name), Z(219.6), height=mm(3.0), spacing=1.05, filled=True)
    for text, col in (("S", SAFE_COL), ("F", FIRE_COL)):
        d.text([text], s * Y(col), Z(213.8), height=mm(5.0), filled=True)
        bar(col, 225.0, 237.0, 0.9)
    # the safety's dots, which stand under the lines
    d.dot(s * Y(SAFE_COL), Z(252.8), mm(1.05), filled=True)
    d.dot(s * Y(FIRE_COL) + s * frame.SAFETY_TRAVEL, Z(252.8), mm(1.05), filled=True)
    return d


def decal(side):
    if side not in _made:
        _made[side] = _decal(side)
    return _made[side]


def names():
    return [PREFIX + "_Markings" + s.title() for s in SIGN]


class Lettering(Engraving):
    """Engraving with its red marks told from the white by where they stand along the rifle."""

    def paint(self, g, co, m, col, rough, wear):
        from weapon_kit import markings as marks
        col, rough, wear, inner = super().paint(g, co, m, col, rough, wear)
        red = g.math("SUBTRACT", 1.0, g.ramp(marks.world(g, co)["Y"], Y(RED_FROM + 1), Y(RED_FROM - 1)))
        red = g.math("MULTIPLY", g.math("MULTIPLY", self._marks(g, co, "Green"), red), 0.95)

        def paint(col, rough, metal):
            col, rough, metal = inner(col, rough, metal)
            return g.mixc(red, col, RED), rough, metal
        return col, rough, wear, paint


LETTERS = Lettering(decal, mm(18.2), Z(900), white=WHITE)


def on_markings(face):
    c, n = face.calc_center_median(), face.normal
    c0, c1, top, foot = WINDOW
    return abs(n.x) > 0.7 and abs(c.x) > mm(PLATE - 0.5) and Y(c1) < c.y < Y(c0)
