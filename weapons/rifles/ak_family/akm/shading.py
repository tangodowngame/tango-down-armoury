import math

from weapon_kit import shading as kit

PREFIX = "AKM"

FINISHES = {
    "Steel": dict(base=(0.090, 0.094, 0.102), rough=(0.30, 0.70), metal=0.35,
                  wear_col=(0.42, 0.42, 0.43), wear_rough=0.24, wear=1.0,
                  grime=0.6, peel=0.3, micro="mottle"),
    "Blued": dict(base=(0.075, 0.079, 0.086), rough=(0.32, 0.68), metal=0.4,
                  wear_col=(0.42, 0.42, 0.43), wear_rough=0.22, wear=0.9,
                  grime=0.5, peel=0.1, micro="mottle"),
    "Wood": dict(base=(0.22, 0.042, 0.011), rough=(0.38, 0.55), metal=0.0,
                 wear_col=(0.42, 0.13, 0.04), wear_rough=0.45, wear=0.5,
                 grime=0.6, peel=0.2, micro="fine"),
    "Knurl": dict(base=(0.108, 0.113, 0.122), rough=(0.335, 0.735), metal=0.35,
                  wear_col=(0.42, 0.42, 0.43), wear_rough=0.24, wear=1.0,
                  grime=0.6, peel=0.3, micro="mottle"),
    "Grip": dict(base=(0.085, 0.020, 0.007), rough=(0.32, 0.46), metal=0.0,
                 wear_col=(0.16, 0.05, 0.02), wear_rough=0.35, wear=0.4,
                 grime=0.5, peel=0.1, micro="fine"),
    "Plum": dict(base=(0.029, 0.0055, 0.0045), rough=(0.35, 0.50), metal=0.0,
                 wear_col=(0.06, 0.016, 0.012), wear_rough=0.40, wear=0.4,
                 grime=0.5, peel=0.1, micro="stipple"),
}


def _wood(g, co, m, col, rough, wear):
    stretched = g.node("ShaderNodeVectorMath", operation="MULTIPLY")
    g.put(stretched.inputs[0], co)
    stretched.inputs[1].default_value = (1.0, 0.04, 1.0)
    streak = g.noise(stretched.outputs[0], 260.0, detail=6.0, rough=0.6, distortion=0.3)
    fine = g.noise(stretched.outputs[0], 900.0, detail=3.0)
    late = g.math("MAXIMUM", g.ramp(streak, 0.52, 0.72),
                  g.math("MULTIPLY", g.ramp(fine, 0.55, 0.7), 0.5))
    dark = (0.10, 0.016, 0.005)
    col = g.mixc(g.math("MULTIPLY", late, 0.6), col, dark)
    patches = g.ramp(g.noise(co, 9.0, detail=3.0), 0.45, 0.75)
    col = g.mixc(g.math("MULTIPLY", patches, 0.35), col, dark)
    rough = g.mixf(g.math("MULTIPLY", late, 0.25), rough, 0.6)
    return col, rough, wear, None


CHECKER_PITCH = 0.0016


def _checkered(g, co):
    xyz = g.node("ShaderNodeSeparateXYZ", {"Vector": co}).outputs
    k = 2 * math.pi / CHECKER_PITCH
    a = g.math("MULTIPLY", g.math("ADD", xyz["Y"], xyz["Z"]), k)
    b = g.math("MULTIPLY", g.math("SUBTRACT", xyz["Y"], xyz["Z"]), k)
    diamonds = g.math("MULTIPLY", g.math("SINE", a), g.math("SINE", b))
    side = g.ramp(g.math("ABSOLUTE", xyz["X"]), 0.011, 0.0125)
    return g.math("MULTIPLY", g.math("MULTIPLY", g.math("ABSOLUTE", diamonds), side), -0.6)


KNURL_PITCH = 0.0012


def _knurled(g, co):
    xyz = g.node("ShaderNodeSeparateXYZ", {"Vector": co}).outputs
    k = 2 * math.pi / KNURL_PITCH
    a = g.math("MULTIPLY", g.math("ADD", xyz["Y"], xyz["X"]), k)
    b = g.math("MULTIPLY", g.math("SUBTRACT", xyz["Y"], xyz["X"]), k)
    diamonds = g.math("MULTIPLY", g.math("SINE", a), g.math("SINE", b))
    leaf = g.ramp(g.math("SUBTRACT", 0.0, xyz["X"]), 0.0025, 0.003)
    return g.math("MULTIPLY", g.math("MULTIPLY", g.math("ABSOLUTE", diamonds), leaf), -0.6)


EXTRAS = {"Wood": _wood}
HEIGHTS = {"Grip": _checkered, "Plum": _checkered, "Knurl": _knurled}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def material(finish):
    return PREFIX + "_" + finish
