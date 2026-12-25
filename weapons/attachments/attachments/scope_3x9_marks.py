"""The 3-9x scope's satin black and the figures round its power ring."""
import math

from weapon_kit import markings as marks

mm = marks.mm

FINISHES = {
    "Scope3x9Black": dict(base=(0.0165, 0.0166, 0.0172), rough=(0.38, 0.50), metal=0.0, wear_col=(0.24, 0.24, 0.245), wear_rough=0.34, wear=0.6,
                          grime=0.5, peel=0.12, micro="fine"),
}
PROPERTIES = {"_Scope3x9": {"rub": 0.5}, "_Scope3x9Dials": {"rub": 0.7}, "_Scope3x9Rings": {"rub": 0.5}}
WHITE = (0.42, 0.42, 0.40)
PITCH = mm(6.4)

_made = {}


def clear():
    _made.clear()


def images():
    return [d.name for d in _made.values()]


def _spec():
    from .scope_3x9 import SCOPE
    return SCOPE


def _decal():
    if "power" not in _made:
        # figures are read from behind, side by side across the top of the tube just behind the ring
        d = marks.Decal("ATT_Marks3x9Power", (-mm(26), 0.0, mm(52), mm(6)))
        for i, n in enumerate((3, 4, 5, 6, 7, 8, 9)):
            d.text([str(n)], (i - 3) * PITCH, mm(4.4), height=mm(3.0))
        _made["power"] = d
    return _made["power"]


def _black(g, co, m, col, rough, wear):
    s, p = _spec(), marks.xyz(g, co)
    r = s.tube / 2 + 1.4
    z = g.math("SUBTRACT", p["Z"], mm(s.height))
    round_ = g.math("MULTIPLY", g.math("ARCTAN2", g.math("MULTIPLY", p["X"], -1.0), z), mm(r))
    start = s.rear - s.eyepiece_length + 22.0
    along = g.math("SUBTRACT", mm(start + 6.0), p["Y"])
    mark = marks.project(g, _decal(), round_, along, g.math("GREATER_THAN", z, 0.0))

    def paint(col, rough, metal):
        return g.mixc(g.math("MULTIPLY", mark, 0.9), col, WHITE), g.mixf(mark, rough, 0.6), metal
    return col, rough, wear, paint


EXTRAS = {"Scope3x9Black": _black}
