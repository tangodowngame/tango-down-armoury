"""The M203's and its round's finishes, the lettering on its receiver and the figures on its sight."""
import math

from weapon_kit import markings as marks
from weapon_kit import shading as kit
from weapon_kit import wear as edge_wear

mm = marks.mm

_BLACK = dict(base=(0.0165, 0.0163, 0.0162), rough=(0.52, 0.64), metal=0.0, wear_col=(0.20, 0.198, 0.195), wear_rough=0.40, wear=0.0, grime=0.45, peel=0.12,
              micro="fine")
_PLAIN = dict(metal=0.0, wear=0.0, wear_col=(0.2, 0.2, 0.2), wear_rough=0.4)
FINISHES = {
    "M203Black": _BLACK,
    "M203Barrel": dict(_BLACK, rough=(0.50, 0.62)),
    "M203Steel": dict(_BLACK, base=(0.0175, 0.0172, 0.0170), rough=(0.46, 0.58)),
    "M203Grip": dict(base=(0.0140, 0.0138, 0.0136), rough=(0.56, 0.68), metal=0.0, wear_col=(0.034, 0.0335, 0.033), wear_rough=0.44, wear=0.35, grime=0.5,
                     peel=0.2, micro="stipple"),
    "RoundCase": dict(_PLAIN, base=(0.028, 0.030, 0.017), rough=(0.44, 0.56), grime=0.4, peel=0.2, micro="fine"),
    "RoundGreen": dict(_PLAIN, base=(0.040, 0.064, 0.030), rough=(0.48, 0.60), grime=0.4, peel=0.25, micro="fine"),
    "RoundGold": dict(_PLAIN, base=(0.62, 0.37, 0.065), rough=(0.30, 0.40), metal=0.75, grime=0.3, peel=0.05, micro="fine"),
}
PROPERTIES = {"_M203Receiver": {"rub": 0.5, "m203": 1}, "_M203Sight": {"rub": 0.5}, "_M203Leaf": {"rub": 0.4, "m203": 2}, "_M203Grip": {"rub": 0.6},
              "_M203Trigger": {"rub": 0.8}, "_M203Guard": {"rub": 0.6}, "_M203Catch": {"rub": 0.8}, "_M203Barrel9": {"rub": 0.5, "muzzle": 0.2286},
              "_M203Barrel12": {"rub": 0.5, "muzzle": 0.3048}, "_Round40x46": {"rub": 0.3}}
WHITE = (0.40, 0.40, 0.38)

_made = {}


def clear():
    _made.clear()


def images():
    return [d.name for d in _made.values()]


def _side():
    """The receiver's left side, seen as it reads: `u` runs back along the launcher."""
    d = marks.Decal("ATT_MarksM203", (mm(10.0), mm(-26.0), mm(64.0), mm(48.0)))
    for text, x, y, high in (("LAUNCHER, GRENADE", 28.0, 5.4, 2.8), ("40MM : M203", 28.0, 0.7, 2.8), ("S/N XXXXXX", 28.0, -4.0, 2.8), ("U.S.A.", 28.0, -8.7, 2.8)):
        d.text([text], mm(x), mm(y), height=mm(high), align="LEFT", spacing=1.02)
    d.text(["HARTFORD,", "CONN. U.S.A."], mm(48.0), mm(15.6), height=mm(2.5), align="LEFT", pitch=1.6)
    return d


def _leaf():
    """The ranges in hundreds of metres beside the leaf's windows, with a stroke at each."""
    import numpy as np
    d = marks.Decal("ATT_MarksM203Leaf", (-mm(8), mm(21), mm(16), mm(56)))
    for k in range(11):
        y = mm(31.0 + 3.8 * k)
        n = mm(2.2 if k % 2 == 0 else 1.3)
        a, b = mm(4.8), mm(4.8) + n
        w = mm(0.22)
        d.tris += [np.array([(a, y - w), (b, y - w), (b, y + w)]), np.array([(a, y - w), (b, y + w), (a, y + w)])]
    for k, text in enumerate(("1", "2", "3", "4")):
        d.text([text], -mm(6.1), mm(34.0 + 10.4 * k) - mm(1.2), height=mm(2.3))
    return d


MAKE = {"side": _side, "leaf": _leaf}


def _decal(name):
    if name not in _made:
        _made[name] = MAKE[name]()
    return _made[name]


def _times(g, *values):
    out = values[0]
    for v in values[1:]:
        out = g.math("MULTIPLY", out, v)
    return out


def _is(g, which):
    return kit.band(g, g.attr("m203"), which - 0.3, which + 0.3, 0.1)


def _engraved(g, co, above=0.0):
    p, n = marks.xyz(g, co), marks.normal(g)
    gate = _times(g, _is(g, 1), g.math("GREATER_THAN", n["X"], 0.9), g.math("GREATER_THAN", p["X"], mm(15.4)), g.math("LESS_THAN", p["X"], mm(16.4)))
    v = g.math("ADD", p["Z"], above) if above else p["Z"]
    return marks.project(g, _decal("side"), p["Y"], v, gate)


def _figures(g, co):
    # the leaf's own origin is its hinge; the figures read upright to the eye when it stands
    p, n = marks.xyz(g, co), marks.normal(g)
    gate = _times(g, _is(g, 2), g.math("GREATER_THAN", n["Z"], 0.9))
    return marks.project(g, _decal("leaf"), g.math("MULTIPLY", p["X"], -1.0), g.math("MULTIPLY", p["Y"], -1.0), gate)


def _black(g, co, m, col, rough, wear):
    worn = edge_wear.edges(g, co, m, reach=mm(0.5), level=0.34)
    m["rub"] = worn
    mark, figures = _engraved(g, co), _figures(g, co)
    lip = marks.lip(g, mark, _engraved(g, co, marks.LIP_OFFSET))

    def paint(col, rough, metal):
        col = g.mixc(g.math("MULTIPLY", mark, 0.8), col, (0.0045, 0.0045, 0.0045))
        col = g.mixc(g.math("MULTIPLY", lip, 0.55), col, marks.LIP)
        col = g.mixc(g.math("MULTIPLY", figures, 0.85), col, WHITE)
        return col, g.mixf(mark, rough, marks.ENGRAVED_ROUGH), g.math("MULTIPLY", metal, 0.4)
    return col, rough, worn, paint


def _steel(g, co, m, col, rough, wear):
    worn = edge_wear.edges(g, co, m, reach=mm(0.5), level=0.42)
    m["rub"] = worn
    return col, rough, worn, lambda col, rough, metal: (col, rough, g.math("MULTIPLY", metal, 0.4))


def _barrel(g, co, m, col, rough, wear):
    """Barer at the muzzle's rim."""
    p = marks.xyz(g, co)
    ahead = g.math("ADD", p["Y"], g.attr("muzzle"))
    rim = g.math("SUBTRACT", 1.0, g.ramp(ahead, mm(0.2), mm(2.0)))
    worn = edge_wear.edges(g, co, m, reach=mm(0.6), level=0.30, zone=g.math("MULTIPLY", rim, 1.2))
    m["rub"] = worn
    return col, rough, worn, lambda col, rough, metal: (col, rough, g.math("MULTIPLY", metal, 0.4))


def _side_height(g, co):
    return g.math("MULTIPLY", _engraved(g, co), -0.7)


BASE = (0.36, 0.36, 0.35)
PRIMER = (0.42, 0.27, 0.12)


def _case(g, co, m, col, rough, wear):
    """The cap in the middle of the base."""
    p = marks.xyz(g, co)
    r = kit.radius(g, co)
    foot = g.math("GREATER_THAN", p["Y"], -mm(0.3))
    cap = g.math("MULTIPLY", foot, g.math("SUBTRACT", 1.0, g.ramp(r, mm(6.0), mm(6.3))))
    ring = g.math("MULTIPLY", foot, kit.band(g, r, mm(6.3), mm(7.0), mm(0.2)))

    def paint(col, rough, metal):
        col = g.mixc(cap, col, PRIMER)
        return g.mixc(ring, col, (0.004, 0.004, 0.004)), g.mixf(cap, rough, 0.4), g.math("ADD", metal, g.math("MULTIPLY", cap, 0.8), clamp=True)
    return col, rough, wear, paint


EXTRAS = {"M203Black": _black, "M203Barrel": _barrel, "M203Steel": _steel, "RoundCase": _case}
HEIGHTS = {"M203Black": _side_height}
