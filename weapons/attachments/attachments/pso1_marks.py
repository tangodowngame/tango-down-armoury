"""The PSO-1's finishes: its enamel, the graduated dials, and the lamp switch's lettering."""
import math

from weapon_kit import markings as marks
from weapon_kit import shading as kit

from . import pso1_frame as pso1

mm = marks.mm

FINISHES = {
    "ScopeEnamel": dict(base=(0.040, 0.041, 0.042), rough=(0.42, 0.56), metal=0.0,
                        wear_col=(0.26, 0.26, 0.265), wear_rough=0.36, wear=0.7, grime=0.6, peel=1.3,
                        micro="peel"),
    "Dial": dict(base=(0.34, 0.34, 0.335), rough=(0.34, 0.46), metal=0.75, wear_col=(0.5, 0.5, 0.5),
                 wear_rough=0.3, wear=0.3, grime=0.9, peel=0.1, micro="fine"),
    "ScopeBrass": dict(base=(0.30, 0.215, 0.090), rough=(0.34, 0.48), metal=0.9,
                       wear_col=(0.46, 0.35, 0.17), wear_rough=0.28, wear=0.4, grime=0.8, peel=0.1),
    "ScopeSteel": dict(base=(0.30, 0.30, 0.295), rough=(0.34, 0.48), metal=0.85, wear_col=(0.5, 0.5, 0.5),
                       wear_rough=0.28, wear=0.3, grime=0.8, peel=0.1, micro="fine"),
    "ScopeRubber": dict(kit.FINISHES["Rubber"], base=(0.013, 0.013, 0.0135), rough=(0.62, 0.78)),
}
PROPERTIES = {"_PSO1": {"rub": 0.6}, "_PSO1Mount": {"rub": 0.6, "switch": 1}, "_PSO1Dials": {"rub": 0.7},
              "_PSO1Fittings": {"rub": 0.6}, "_PSO1Eyecup": {"rub": 0.4}}
WHITE = (0.42, 0.41, 0.38)
BLACK = (0.018, 0.018, 0.019)
DRUM_R = mm(11.4)
CENTRE_Y = pso1.right(945, 0)[0]
DRUM_Z = pso1.AXIS_UP + mm(23.4)

_made = {}


def clear():
    _made.clear()


def _switch():
    y, z = pso1.left(577, 557)
    d = marks.Decal("ATT_MarksPSO1Switch", (y - mm(14), z - mm(17), mm(28), mm(34)))
    d.text(["ВКЛ"], y, pso1.left(0, 484)[1], height=mm(5.6), filled=True)
    d.text(["ВЫКЛ"], y, pso1.left(0, 616)[1], height=mm(5.4), filled=True)
    return d


def _drum():
    """Range figures and their ticks, laid round the drum from behind."""
    round_ = 2 * math.pi * DRUM_R
    d = marks.Decal("ATT_MarksPSO1Drum", (-round_ / 2, 0.0, round_, mm(8)))
    for k in range(11):
        u = (k - 5) * round_ / 12.4
        d.tris.append(_bar(u, mm(0.5), mm(2.6), mm(0.32)))
        d.tris.append(_bar(u, mm(0.5), mm(2.6), mm(0.32), True))
        if k:
            d.text([str(k)], u, mm(5.8), height=mm(2.4))
        if k < 10:
            for t in (_bar(u + round_ / 24.8, mm(0.5), mm(1.7), mm(0.24)),
                      _bar(u + round_ / 24.8, mm(0.5), mm(1.7), mm(0.24), True)):
                d.tris.append(t)
    return d


def _bar(u, v0, v1, width, upper=False):
    import numpy as np
    a, b = u - width / 2, u + width / 2
    return np.array([(a, v0), (b, v1), (a, v1)] if upper else [(a, v0), (b, v0), (b, v1)])


def _side():
    z = pso1.AXIS_UP
    d = marks.Decal("ATT_MarksPSO1Side", (-CENTRE_Y - mm(12), z - mm(12), mm(24), mm(24)))
    d.text(["СТП"], -CENTRE_Y - mm(6.4), z + mm(1.2), height=mm(2.2))
    d.text(["СТП"], -CENTRE_Y + mm(6.4), z + mm(1.2), height=mm(2.2))
    d.ring(-CENTRE_Y, z, mm(10.6), mm(0.35))
    return d


MAKE = {"switch": _switch, "drum": _drum, "side": _side}


def _decal(name):
    if name not in _made:
        _made[name] = MAKE[name]()
    return _made[name]


def images():
    return [d.name for d in _made.values()]


def _switch_mark(g, co):
    p, n = marks.xyz(g, co), marks.normal(g)
    gate = g.math("MULTIPLY", g.math("GREATER_THAN", n["X"], 0.9), g.attr("switch"))
    return marks.project(g, _decal("switch"), p["Y"], p["Z"], gate)


def _enamel(g, co, m, col, rough, wear):
    mark = g.math("MULTIPLY", _switch_mark(g, co), 0.9)
    return g.mixc(mark, col, WHITE), rough, wear, None


def _dial(g, co, m, col, rough, wear):
    p, n = marks.xyz(g, co), marks.normal(g)
    x = g.math("SUBTRACT", p["X"], pso1.AXIS[0])
    y = g.math("SUBTRACT", p["Y"], CENTRE_Y)
    side = g.ramp(g.math("MULTIPLY", x, -1.0), mm(20.5), mm(21.0))
    round_ = g.math("MULTIPLY", g.math("ARCTAN2", g.math("MULTIPLY", x, -1.0), y), DRUM_R)
    upright = g.math("SUBTRACT", 1.0, g.ramp(g.math("ABSOLUTE", n["Z"]), 0.2, 0.4))
    figures = marks.project(g, _decal("drum"), round_, g.math("SUBTRACT", p["Z"], DRUM_Z),
                            g.math("MULTIPLY", upright, g.math("SUBTRACT", 1.0, side)))
    col = g.mixc(figures, col, BLACK)
    # the side dial is black with a rim of figures, but for its lock screws
    head = g.ramp(g.math("MULTIPLY", x, -1.0), mm(32.3), mm(32.5))
    dark = g.math("MULTIPLY", side, g.math("SUBTRACT", 1.0, head))
    col = g.mixc(dark, col, BLACK)
    facing = g.math("LESS_THAN", n["X"], -0.9)
    text = marks.project(g, _decal("side"), g.math("MULTIPLY", p["Y"], -1.0), p["Z"],
                         g.math("MULTIPLY", facing, dark))
    col = g.mixc(text, col, WHITE)
    # the drum's rubber-black top
    cap = g.math("MULTIPLY", g.ramp(p["Z"], DRUM_Z + mm(11.0), DRUM_Z + mm(11.2)), g.math("SUBTRACT", 1.0, side))
    col = g.mixc(cap, col, BLACK)
    dull = g.math("MAXIMUM", g.math("MAXIMUM", figures, dark), cap)

    def paint(col, rough, metal):
        return col, g.mixf(dull, rough, 0.55), g.mixf(dull, metal, 0.0)
    return col, rough, wear, paint


def _knurl(g, co):
    """Ridges round the rims of both dials."""
    p, n = marks.xyz(g, co), marks.normal(g)
    x = g.math("SUBTRACT", p["X"], pso1.AXIS[0])
    y = g.math("SUBTRACT", p["Y"], CENTRE_Y)
    z = g.math("SUBTRACT", p["Z"], pso1.AXIS_UP)

    def ridges(a, b, count):
        return g.math("SINE", g.math("MULTIPLY", g.math("ARCTAN2", a, b), count))
    side = g.math("GREATER_THAN", g.math("MULTIPLY", x, -1.0), mm(20.5))
    top = g.math("MULTIPLY", g.math("GREATER_THAN", p["Z"], DRUM_Z + mm(8.2)),
                 g.math("LESS_THAN", g.math("ABSOLUTE", n["Z"]), 0.5))
    rim = g.math("MULTIPLY", side, g.math("LESS_THAN", g.math("ABSOLUTE", n["X"]), 0.5))
    # not on the lock screws, which stand nearer the middle
    out = g.math("ADD", g.math("MULTIPLY", y, y), g.math("MULTIPLY", z, z))
    rim = g.math("MULTIPLY", rim, g.math("GREATER_THAN", out, mm(9.8) ** 2))
    return g.math("ADD", g.math("MULTIPLY", top, ridges(x, y, 48.0)), g.math("MULTIPLY", rim, ridges(y, z, 48.0)))


EXTRAS = {"ScopeEnamel": _enamel, "Dial": _dial}
HEIGHTS = {"ScopeEnamel": lambda g, co: g.math("MULTIPLY", _switch_mark(g, co), -0.8),
           "Dial": lambda g, co: g.math("MULTIPLY", _knurl(g, co), 0.8)}
