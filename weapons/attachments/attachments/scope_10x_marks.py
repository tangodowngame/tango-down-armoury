"""The 10x scope's finishes and the figures on its dials."""
import math

import numpy as np

from weapon_kit import markings as marks
from weapon_kit import shading as kit

mm = marks.mm

_BLACK = dict(base=(0.0150, 0.0151, 0.0158), rough=(0.40, 0.52), metal=0.0, wear_col=(0.22, 0.22, 0.225), wear_rough=0.36, wear=0.5, grime=0.5, peel=0.12,
              micro="fine")
FINISHES = {
    "Scope10xBlack": _BLACK,
    "Scope10xDial": dict(_BLACK, rough=(0.44, 0.56), wear=0.6),
    # phosphated steel, a shade paler than the scope it holds
    "Scope10xRings": dict(base=(0.040, 0.0395, 0.038), rough=(0.50, 0.64), metal=0.25, wear_col=(0.22, 0.217, 0.21), wear_rough=0.36, wear=0.6, grime=0.6,
                          peel=0.15, micro="mottle"),
}
PROPERTIES = {"_Scope10x": {"rub": 0.4}, "_Scope10xDials": {"rub": 0.6}, "_Scope10xRings": {"rub": 0.6}}
WHITE = (0.44, 0.44, 0.42)

_made = {}


def clear():
    _made.clear()


def images():
    return [d.name for d in _made.values()]


def _spec():
    from .scope_10x import SCOPE
    return SCOPE


def _bar(d, u, v0, v1, width):
    a, b = u - width / 2, u + width / 2
    d.tris += [np.array([(a, v0), (b, v0), (b, v1)]), np.array([(a, v0), (b, v1), (a, v1)])]


def _drum():
    """Hundreds of metres, 1 to 10, with a stroke between."""
    round_ = math.pi * mm(_spec().turret)
    d = marks.Decal("ATT_Marks10xDrum", (-round_ / 2, 0.0, round_, mm(7.0)))
    for k in range(20):
        u = (k - 9.5) * round_ / 20
        _bar(d, u, mm(0.3), mm(2.0 if k % 2 == 0 else 1.2), mm(0.4))
        if k % 2 == 0:
            d.text([str(k // 2 + 1)], u, mm(5.9), height=mm(3.0))
    return d


def _face():
    d = marks.Decal("ATT_Marks10xFace", (-mm(12), -mm(12), mm(24), mm(24)))
    for k in range(24):
        a = 2 * math.pi * k / 24
        r0, r1, w = mm(8.0 if k % 4 else 7.0), mm(9.4), mm(0.22)
        u, v = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        p = [u * r0 - v * w, u * r1 - v * w, u * r1 + v * w, u * r0 + v * w]
        d.tris += [np.array(p[:3]), np.array([p[0], p[2], p[3]])]
    for text, y in (("R", 5.6), ("L", -3.2)):
        d.text([text], 0.0, mm(y), height=mm(2.4))
    return d


MAKE = {"drum": _drum, "face": _face}


def _decal(name):
    if name not in _made:
        _made[name] = MAKE[name]()
    return _made[name]


def _times(g, *values):
    out = values[0]
    for v in values[1:]:
        out = g.math("MULTIPLY", out, v)
    return out


def _local(g, co):
    s, p, n = _spec(), marks.xyz(g, co), marks.normal(g)
    return s, p, n, g.math("ADD", p["Y"], mm(s.turret_at)), g.math("SUBTRACT", p["Z"], mm(s.height))


def _marks(g, co):
    s, p, n, y, z = _local(g, co)
    r = s.turret / 2
    foot = s.tube / 2 + 3.4
    # figures read from behind the scope: the seam is at the front
    round_ = g.math("MULTIPLY", g.math("ARCTAN2", g.math("MULTIPLY", p["X"], -1.0), y), mm(r))
    upright = _times(g, g.math("LESS_THAN", g.math("ABSOLUTE", n["Z"]), 0.3), g.math("GREATER_THAN", z, mm(foot - 0.2)),
                     g.math("LESS_THAN", z, mm(s.turret_height - 9.0)), g.math("LESS_THAN", g.math("ABSOLUTE", p["X"]), mm(r + 0.3)))
    total = marks.project(g, _decal("drum"), round_, g.math("SUBTRACT", z, mm(foot)), upright)
    # the windage dial's face, on the right
    facing = _times(g, g.math("LESS_THAN", n["X"], -0.9), g.math("LESS_THAN", p["X"], -mm(r + 8)))
    face = marks.project(g, _decal("face"), g.math("MULTIPLY", y, -1.0), z, facing)
    return g.math("ADD", total, g.math("MULTIPLY", face, 0.45), clamp=True)


def _dial(g, co, m, col, rough, wear):
    mark = _marks(g, co)

    def paint(col, rough, metal):
        return g.mixc(g.math("MULTIPLY", mark, 0.85), col, WHITE), g.mixf(mark, rough, 0.6), g.mixf(mark, metal, 0.0)
    return col, rough, wear, paint


def _dial_height(g, co):
    """Broad flutes round the rims of the three dials."""
    s, p, n, y, z = _local(g, co)
    r, k = s.turret / 2, s.tube / 2 + 2.8

    def ridges(a, b, count):
        return g.math("SINE", g.math("MULTIPLY", g.math("ARCTAN2", a, b), count))
    top = _times(g, ridges(p["X"], y, 40.0), kit.band(g, z, mm(s.turret_height - 7.6), mm(s.turret_height - 1.8), mm(0.3)), g.math("LESS_THAN", g.math("ABSOLUTE", n["Z"]), 0.4))
    side = _times(g, ridges(y, z, 40.0), kit.band(g, g.math("ABSOLUTE", p["X"]), mm(k + 6.8), mm(k + 13.0), mm(0.3)), g.math("LESS_THAN", g.math("ABSOLUTE", n["X"]), 0.4))
    return g.math("SUBTRACT", g.math("MULTIPLY", g.math("ADD", top, side), 1.0), g.math("MULTIPLY", _marks(g, co), 0.25))


EXTRAS = {"Scope10xDial": _dial}
HEIGHTS = {"Scope10xDial": _dial_height}
