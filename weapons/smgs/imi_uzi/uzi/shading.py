import math

from weapon_kit import shading as kit

from .frame import P, Z, mm

PREFIX = "UZI"
FINISHES = {k: kit.FINISHES[k] for k in ("Steel", "Blued", "MagSteel", "Furniture")}

FOREND_PITCH = mm(2.0)
FOREND_TOP = Z(80)
GRIP_PITCH = mm(2.6)
GRIP_TOP = Z(178)
GRIP_DIAGONAL = (P(300, 178), P(243, 262))
RIB_HEIGHT = 1.6


def _xyz(g, co):
    return g.node("ShaderNodeSeparateXYZ", {"Vector": co}).outputs


def _ridges(g, v, pitch):
    s = g.node("ShaderNodeMath", operation="SINE")
    g.put(s.inputs[0], g.math("MULTIPLY", v, 2 * math.pi / pitch))
    return g.ramp(s.outputs[0], -0.25, 0.35)


def _ribs(g, co):
    p = _xyz(g, co)
    which = g.attr("ribs")
    forend = g.math("MULTIPLY", g.ramp(which, 0.5, 0.6),
                    g.math("SUBTRACT", 1.0, g.ramp(which, 1.4, 1.6)))
    grip = g.ramp(which, 1.4, 1.6)
    f = g.math("MULTIPLY", _ridges(g, p["Y"], FOREND_PITCH),
               g.math("SUBTRACT", 1.0, g.ramp(p["Z"], FOREND_TOP - mm(0.6), FOREND_TOP)))
    (ya, za), (yb, zb) = GRIP_DIAGONAL
    dy, dz = yb - ya, zb - za
    n = math.hypot(dy, dz)
    cross = g.math("SUBTRACT", g.math("MULTIPLY", g.math("SUBTRACT", p["Y"], ya), dz / n),
                   g.math("MULTIPLY", g.math("SUBTRACT", p["Z"], za), dy / n))
    field = g.math("MULTIPLY", g.ramp(cross, 0.0, mm(0.8)),
                   g.math("SUBTRACT", 1.0, g.ramp(p["Z"], GRIP_TOP - mm(0.8), GRIP_TOP)))
    r = g.math("MULTIPLY", _ridges(g, p["Z"], GRIP_PITCH), field)
    h = g.math("ADD", g.math("MULTIPLY", f, forend), g.math("MULTIPLY", r, grip))
    return g.math("MULTIPLY", h, RIB_HEIGHT)


def _furniture_rough(g, co, m, col, rough, wear):
    tops = g.math("MULTIPLY", _ribs(g, co), 1.0 / RIB_HEIGHT)
    rough = g.math("SUBTRACT", rough, g.math("MULTIPLY", tops, 0.06))
    return col, rough, wear, None


def sources():
    return kit.sources(PREFIX, FINISHES, extras={"Furniture": _furniture_rough},
                       heights={"Furniture": _ribs})


def names():
    return kit.names(PREFIX, FINISHES)
