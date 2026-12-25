"""The day scope's finishes and the figures on its dials and power ring."""
import math

import numpy as np

from weapon_kit import markings as marks

mm = marks.mm

FINISHES = {
    "DayScopeBlack": dict(base=(0.0165, 0.0168, 0.0175), rough=(0.36, 0.48), metal=0.0, wear_col=(0.24, 0.24, 0.245),
                          wear_rough=0.34, wear=0.5, grime=0.5, peel=0.12, micro="fine"),
    "DayScopeDial": dict(base=(0.0165, 0.0168, 0.0175), rough=(0.42, 0.54), metal=0.0, wear_col=(0.24, 0.24, 0.245),
                         wear_rough=0.34, wear=0.6, grime=0.5, peel=0.12, micro="fine"),
    "DayScopeMount": dict(base=(0.034, 0.035, 0.037), rough=(0.46, 0.60), metal=0.0, wear_col=(0.28, 0.28, 0.285),
                          wear_rough=0.34, wear=0.65, grime=0.6, peel=0.15, micro="mottle"),
}
PROPERTIES = {"_DayScope56": {"rub": 0.5}, "_DayScope56Dials": {"rub": 0.6}, "_DayScope56Mount": {"rub": 0.5}}
WHITE, YELLOW = (0.50, 0.50, 0.48), (0.50, 0.33, 0.020)

_made = {}


def clear():
    _made.clear()


def _spec():
    from .day_scope import DAY56
    return DAY56


def _bar(d, u, v0, v1, width, filled=False):
    a, b = u - width / 2, u + width / 2
    tris = [np.array([(a, v0), (b, v0), (b, v1)]), np.array([(a, v0), (b, v1), (a, v1)])]
    d.tris += tris
    if filled:
        d.fill_tris += tris


def _drum():
    """Two rows of figures: the first turn's in white and the second's above them in yellow."""
    s = _spec()
    round_ = math.pi * mm(s.turret)
    d = marks.Decal("ATT_MarksDayDrum", (-round_ / 2, 0.0, round_, mm(21.0)))
    for k in range(26):
        u = (k - 12.5) * round_ / 26
        figure = k % 2 == 0
        _bar(d, u, mm(0.6), mm(3.0 if figure else 1.9), mm(0.35))
        _bar(d, u, mm(16.2), mm(18.2 if figure else 17.4), mm(0.35), True)
        if figure:
            d.text([str(k // 2)], u, mm(6.8), height=mm(2.9))
            d.text([str(k // 2 + 13)], u, mm(15.4), height=mm(2.6), filled=True)
    return d


def _face():
    d = marks.Decal("ATT_MarksDayFace", (-mm(17), -mm(17), mm(34), mm(34)))
    d.ring(0.0, 0.0, mm(5.7), mm(0.7))
    d.text(["1 CLICK = 1 CM"], 0.0, mm(11.6), height=mm(2.0))
    d.text(["L  +  R"], 0.0, -mm(8.0), height=mm(2.4))
    return d


def _power():
    """Figures stacked round the tube, each reading along it."""
    s = _spec()
    round_ = math.pi * mm(s.eyepiece)
    d = marks.Decal("ATT_MarksDayPower", (0.0, -round_ / 2, mm(9.0), round_))
    for i, n in enumerate((25, 20, 16, 12, 10, 8, 6, 5)):
        v = (i - 3.0) * mm(8.6)
        d.text([str(n)], mm(3.4), v + mm(1.5), height=mm(3.0))
        d.tris += [t[:, ::-1] for t in _strip(v, mm(6.6), mm(8.6), mm(0.45))]
    return d


def _strip(v, u0, u1, width):
    a, b = v - width / 2, v + width / 2
    return [np.array([(a, u0), (b, u0), (b, u1)]), np.array([(a, u0), (b, u1), (a, u1)])]


MAKE = {"drum": _drum, "face": _face, "power": _power}


def _decal(name):
    if name not in _made:
        _made[name] = MAKE[name]()
    return _made[name]


def images():
    return [d.name for d in _made.values()]


def _times(g, *values):
    out = values[0]
    for v in values[1:]:
        out = g.math("MULTIPLY", out, v)
    return out


def _local(g, co):
    s, p, n = _spec(), marks.xyz(g, co), marks.normal(g)
    y = g.math("ADD", p["Y"], mm(s.turret_at))
    return s, p, n, y, g.math("SUBTRACT", p["Z"], mm(s.height))


def _dial_marks(g, co, channel="Red"):
    s, p, n, y, z = _local(g, co)
    r = s.turret / 2
    foot = s.tube / 2 + 6.4
    # figures read from behind the scope: the seam is at the front
    round_ = g.math("MULTIPLY", g.math("ARCTAN2", g.math("MULTIPLY", p["X"], -1.0), y), mm(r))
    upright = _times(g, g.math("LESS_THAN", g.math("ABSOLUTE", n["Z"]), 0.3), g.math("GREATER_THAN", z, mm(foot - 0.2)),
                     g.math("LESS_THAN", g.math("ABSOLUTE", p["X"]), mm(r + 0.4)))
    drum = marks.project(g, _decal("drum"), round_, g.math("SUBTRACT", z, mm(foot)), upright, channel)
    if channel != "Red":
        return drum
    total = drum
    for sign in (1.0, -1.0):
        facing = g.math("GREATER_THAN", g.math("MULTIPLY", n["X"], sign), 0.9)
        out = g.math("GREATER_THAN", g.math("MULTIPLY", p["X"], sign), mm(r + 8))
        face = marks.project(g, _decal("face"), g.math("MULTIPLY", y, sign), z, g.math("MULTIPLY", facing, out))
        total = g.math("ADD", total, face, clamp=True)
    return total


def _dial(g, co, m, col, rough, wear):
    mark, second = _dial_marks(g, co), _dial_marks(g, co, "Green")
    fill = g.mixc(second, WHITE, YELLOW)

    def paint(col, rough, metal):
        return g.mixc(g.math("MULTIPLY", mark, 0.92), col, fill), g.mixf(mark, rough, 0.6), g.mixf(mark, metal, 0.0)
    return col, rough, wear, paint


def _dial_height(g, co):
    """Fine ridges round the rims of the three dials."""
    s, p, n, y, z = _local(g, co)
    r, k = s.turret / 2, s.tube / 2 + 4.6

    def ridges(a, b, count):
        return g.math("SINE", g.math("MULTIPLY", g.math("ARCTAN2", a, b), count))
    top = _times(g, ridges(p["X"], y, 60.0), g.math("GREATER_THAN", z, mm(s.turret_height - 11.6)),
                 g.math("LESS_THAN", g.math("ABSOLUTE", n["Z"]), 0.4))
    side = _times(g, ridges(y, z, 60.0), g.math("GREATER_THAN", g.math("ABSOLUTE", p["X"]), mm(k + 2.2)),
                  g.math("LESS_THAN", z, mm(r + 2)), g.math("LESS_THAN", g.math("ABSOLUTE", n["X"]), 0.4))
    return g.math("SUBTRACT", g.math("MULTIPLY", g.math("ADD", top, side), 0.7), g.math("MULTIPLY", _dial_marks(g, co), 0.3))


def _power_marks(g, co):
    s, p, _, _, z = _local(g, co)
    ring = s.rear - s.eyepiece_length + 20.0
    left = g.math("MULTIPLY", p["X"], -1.0)
    round_ = g.math("MULTIPLY", g.math("ARCTAN2", z, left), mm(s.eyepiece / 2))
    along = g.math("SUBTRACT", mm(ring + 10.5), p["Y"])
    off = g.math("SQRT", g.math("ADD", g.math("MULTIPLY", left, left), g.math("MULTIPLY", z, z)))
    return marks.project(g, _decal("power"), along, round_, g.math("GREATER_THAN", off, mm(s.eyepiece / 2 - 0.4)))


def _black(g, co, m, col, rough, wear):
    mark = _power_marks(g, co)

    def paint(col, rough, metal):
        return g.mixc(g.math("MULTIPLY", mark, 0.92), col, WHITE), g.mixf(mark, rough, 0.6), metal
    return col, rough, wear, paint


EXTRAS = {"DayScopeDial": _dial, "DayScopeBlack": _black}
HEIGHTS = {"DayScopeDial": _dial_height}
