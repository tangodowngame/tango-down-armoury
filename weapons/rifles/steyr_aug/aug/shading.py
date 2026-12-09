from weapon_kit import shading as kit

PREFIX = "AUG"

FINISHES = {
    "Stock": dict(base=(0.127, 0.122, 0.085), rough=(0.65, 0.80), metal=0.0,
                  wear_col=(0.21, 0.20, 0.165), wear_rough=0.46, wear=0.45,
                  grime=0.6, peel=0.2, micro="stipple"),
    "Anodised": dict(base=(0.030, 0.031, 0.034), rough=(0.38, 0.52), metal=0.0,
                     wear_col=(0.30, 0.30, 0.31), wear_rough=0.32, wear=0.5,
                     grime=0.5, peel=0.15, micro="fine"),
    "Parkerised": dict(base=(0.052, 0.053, 0.052), rough=(0.52, 0.72), metal=0.3,
                       wear_col=(0.16, 0.16, 0.165), wear_rough=0.36, wear=0.75,
                       grime=0.6, peel=0.2, micro="mottle"),
    "Steel": dict(base=(0.07, 0.07, 0.07), rough=(0.48, 0.64), metal=0.4,
                  wear_col=(0.20, 0.20, 0.205), wear_rough=0.32, wear=0.6,
                  grime=0.6, peel=0.2, micro="mottle"),
    "Bore": dict(base=(0.008, 0.008, 0.008), rough=(0.85, 0.95), metal=0.0,
                 wear_col=(0.008, 0.008, 0.008), wear_rough=0.9, wear=0.0, grime=0.0,
                 peel=0.0),
    "Lens": dict(base=(0.04, 0.07, 0.10), rough=(0.03, 0.06), metal=0.0,
                 wear_col=(0.04, 0.07, 0.10), wear_rough=0.05, wear=0.0, grime=0.0,
                 peel=0.0),
}


STIPPLE_SCALE = 1250.0
STIPPLE_DEPTH = 0.2
HANDLED_BELOW = 0.0


def _stipple(g, co):
    cells = g.node("ShaderNodeTexVoronoi", {"Vector": co, "Scale": STIPPLE_SCALE,
                                            "Randomness": 0.85},
                   feature="SMOOTH_F1").outputs["Distance"]
    return g.math("MULTIPLY", g.math("SUBTRACT", 0.0, cells), STIPPLE_DEPTH)


def _polymer(g, co, m, col, rough, wear):
    xyz = g.node("ShaderNodeSeparateXYZ", {"Vector": co}).outputs
    low = g.ramp(g.math("SUBTRACT", HANDLED_BELOW, xyz["Z"]), 0.0, 0.03)
    zone = g.math("ADD", 0.55, g.math("MULTIPLY", low, 0.45))
    wear = kit.zone_wear(g, co, m, wear, zone, 0.85)
    along = g.node("ShaderNodeVectorMath", operation="MULTIPLY")
    g.put(along.inputs[0], co)
    along.inputs[1].default_value = (1.0, 0.07, 1.0)
    streak = g.noise(along.outputs[0], 240.0, detail=3.0)
    line = g.math("SUBTRACT", 1.0, g.ramp(g.math("ABSOLUTE", g.math("SUBTRACT", streak, 0.5)),
                                          0.004, 0.014))
    patches = g.ramp(g.noise(co, 14.0, detail=2.0), 0.55, 0.72)
    scuff = g.math("MULTIPLY", g.math("MULTIPLY", line, patches), 0.55)
    col = g.mixc(scuff, col, (0.24, 0.235, 0.20))
    rough = g.mixf(scuff, rough, 0.86)

    def paint(col, rough, metal):
        return col, rough, 0.0
    return col, rough, wear, paint


def _metal(zone):
    def extra(g, co, m, col, rough, wear):
        wear = kit.zone_wear(g, co, m, wear, zone, 0.8)
        return col, rough, wear, None
    return extra


EXTRAS = {"Stock": _polymer, "Anodised": _metal(0.7), "Parkerised": _metal(0.6),
          "Steel": _metal(0.6)}
HEIGHTS = {"Stock": _stipple}


def names():
    return kit.names(PREFIX, FINISHES)


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def material(finish):
    return PREFIX + "_" + finish
