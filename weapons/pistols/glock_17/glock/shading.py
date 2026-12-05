from weapon_kit import shading as kit
from weapon_kit.decal import project

from . import frame, markings
from .frame import P, Y, Z, mm

PREFIX = "G17"

FINISHES = {
    "Slide": {"base": (0.055, 0.056, 0.059), "rough": (0.46, 0.60), "metal": 0.4,
              "wear_col": (0.17, 0.17, 0.175), "wear_rough": 0.34, "wear": 0.55,
              "grime": 0.6, "peel": 0.2, "micro": "mottle"},
    "Barrel": kit.FINISHES["Blued"],
    "Frame": kit.FINISHES["Furniture"],
    "Sight": kit.FINISHES["Polymer"],
    "Steel": {"base": (0.05, 0.05, 0.052), "rough": (0.50, 0.66), "metal": 0.4,
              "wear_col": (0.16, 0.16, 0.165), "wear_rough": 0.34, "wear": 0.5,
              "grime": 0.6, "peel": 0.2, "micro": "mottle"},
    "Magazine": kit.FINISHES["Polymer"],
    "Brass": kit.FINISHES["Brass"],
    "Gilding": kit.FINISHES["Gilding"],
}

WHITE = (0.80, 0.80, 0.78)
PIN = (0.11, 0.11, 0.115)
ENGRAVED = (0.010, 0.010, 0.011)
ENGRAVED_ROUGH = 0.7
LIP = (0.085, 0.085, 0.088)
LIP_OFFSET = mm(0.2)
ENGRAVE = 1.2
MOULD = 0.9
SOFT = mm(0.3)

FRONT = (Y(130), Y(160))
REAR = (Y(1125), Y(1145))
DOT = (0.0, Z(49))
DOT_R = mm(1.0)
NOTCH_HALF = mm(1.7)
NOTCH_BOTTOM = Z(35) - mm(2.6)
U_WIDTH = mm(0.8)
PINS = ((680, 207, mm(1.3)), (670, 250, mm(1.6)), (1052, 346, mm(1.2)))
SQUARES = mm(2.6)
SQUARE = 0.42
PANEL_Z = (Z(812), Z(400))
PLAQUE = (Y(1052), Y(1135), Z(702), Z(637))


def _xyz(g, v):
    return g.node("ShaderNodeSeparateXYZ", {"Vector": v}).outputs


def _world(g, co):
    info = g.node("ShaderNodeObjectInfo")
    add = g.node("ShaderNodeVectorMath", operation="ADD")
    g.put(add.inputs[0], co)
    g.put(add.inputs[1], info.outputs["Location"])
    return _xyz(g, add.outputs[0])


def _normal(g):
    return _xyz(g, g.node("ShaderNodeNewGeometry").outputs["Normal"])


def _inside(g, v, lo, hi, soft=SOFT):
    return g.math("MULTIPLY", g.ramp(v, lo - soft, lo + soft),
                  g.math("SUBTRACT", 1.0, g.ramp(v, hi - soft, hi + soft)))


def _left(g, co, skin, prop, decal, channel="Red", above=0.0):
    w, n = _world(g, co), _normal(g)
    z = g.math("ADD", w["Z"], above) if above else w["Z"]
    outer = g.ramp(g.math("SUBTRACT", w["X"], skin), mm(-0.2), mm(0.2))
    gate = g.math("MULTIPLY", g.math("MULTIPLY", g.ramp(n["X"], 0.75, 0.9), outer),
                  g.ramp(g.attr(prop), 0.4, 0.6))
    return project(g, markings.decal(decal), w["Y"], z, gate, channel)


SLIDE_SKIN = frame.SLIDE_HALF - mm(0.9)


def _slide_marks(g, co, above=0.0):
    return _left(g, co, SLIDE_SKIN, "markings", "slide", above=above)


def _slide(g, co, m, col, rough, wear):
    mark = _slide_marks(g, co)
    lip = g.math("MULTIPLY", _slide_marks(g, co, LIP_OFFSET), g.math("SUBTRACT", 1.0, mark),
                 clamp=True)
    col = g.mixc(lip, col, LIP)
    col = g.mixc(mark, col, ENGRAVED)
    rough = g.mixf(mark, rough, ENGRAVED_ROUGH)
    wear = g.math("MULTIPLY", wear, g.math("SUBTRACT", 1.0, mark))
    return col, rough, wear, None


def _slide_height(g, co):
    return g.math("MULTIPLY", _slide_marks(g, co), -ENGRAVE)


def _sight_paint(g, co):
    w, n = _world(g, co), _normal(g)
    back = g.ramp(n["Y"], 0.6, 0.8)
    d = g.node("ShaderNodeCombineXYZ", {"X": g.math("SUBTRACT", w["X"], DOT[0]), "Y": 0.0,
                                        "Z": g.math("SUBTRACT", w["Z"], DOT[1])})
    dist = g.node("ShaderNodeVectorMath", {"Vector": d.outputs[0]},
                  operation="LENGTH").outputs["Value"]
    dot = g.math("SUBTRACT", 1.0, g.ramp(dist, DOT_R - mm(0.12), DOT_R + mm(0.12)))
    dot = g.math("MULTIPLY", dot, _inside(g, w["Y"], *FRONT))
    ax = g.math("ABSOLUTE", w["X"])
    u = g.math("MULTIPLY",
               g.math("SUBTRACT", 1.0, g.ramp(ax, NOTCH_HALF + U_WIDTH,
                                              NOTCH_HALF + U_WIDTH + mm(0.1))),
               g.ramp(w["Z"], NOTCH_BOTTOM - U_WIDTH - mm(0.1), NOTCH_BOTTOM - U_WIDTH))
    u = g.math("MULTIPLY", u, _inside(g, w["Y"], *REAR))
    return g.math("MULTIPLY", g.math("MAXIMUM", dot, u), back)


def _sight(g, co, m, col, rough, wear):
    paint = _sight_paint(g, co)

    def put(col, rough, metal):
        return g.mixc(paint, col, WHITE), g.mixf(paint, rough, 0.55), metal
    return col, rough, wear, put


def _pins(g, co):
    w, n = _world(g, co), _normal(g)
    side = g.ramp(g.math("ABSOLUTE", n["X"]), 0.8, 0.9)
    total = None
    for c, r, rad in PINS:
        y, z = P(c, r)
        d = g.node("ShaderNodeCombineXYZ", {"X": 0.0, "Y": g.math("SUBTRACT", w["Y"], y),
                                            "Z": g.math("SUBTRACT", w["Z"], z)})
        dist = g.node("ShaderNodeVectorMath", {"Vector": d.outputs[0]},
                      operation="LENGTH").outputs["Value"]
        disc = g.math("SUBTRACT", 1.0, g.ramp(dist, rad - mm(0.1), rad + mm(0.1)))
        total = disc if total is None else g.math("MAXIMUM", total, disc)
    return g.math("MULTIPLY", g.math("MULTIPLY", total, side), g.ramp(g.attr("pins"), 0.4, 0.6))


def _panel(g, co):
    w, n = _world(g, co), _normal(g)
    sideways = g.math("SUBTRACT", 1.0, g.ramp(g.math("ABSOLUTE", n["Z"]), 0.6, 0.8))
    band = _inside(g, w["Z"], *PANEL_Z)
    y0, y1, z0, z1 = PLAQUE
    left = g.ramp(n["X"], 0.5, 0.7)
    plaque = g.math("MULTIPLY", g.math("MULTIPLY", _inside(g, w["Y"], y0, y1),
                                       _inside(g, w["Z"], z0, z1)), left)
    panel = g.math("MULTIPLY", g.math("MULTIPLY", sideways, band),
                   g.math("SUBTRACT", 1.0, plaque))
    return g.math("MULTIPLY", panel, g.ramp(g.attr("squares"), 0.4, 0.6))


def _squares(g, co):
    w, n = _world(g, co), _normal(g)

    def tri(v):
        f = g.math("FRACT", g.math("DIVIDE", v, SQUARES))
        return g.math("ABSOLUTE", g.math("SUBTRACT", f, 0.5))
    side = g.math("MAXIMUM", tri(w["Y"]), tri(w["Z"]))
    strap = g.math("MAXIMUM", tri(w["X"]), tri(w["Z"]))
    across = g.ramp(g.math("ABSOLUTE", n["X"]), 0.4, 0.6)
    d = g.mixf(across, strap, side)
    return g.math("SUBTRACT", 1.0, g.ramp(d, SQUARE * 0.5 - 0.04, SQUARE * 0.5 + 0.04))


def _frame(g, co, m, col, rough, wear):
    pins = _pins(g, co)
    rough = g.math("ADD", rough, g.math("MULTIPLY", _panel(g, co), 0.06), clamp=True)

    def paint(col, rough, metal):
        return g.mixc(pins, col, PIN), g.mixf(pins, rough, 0.45), g.mixf(pins, metal, 0.8)
    return col, rough, wear, paint


def _frame_height(g, co):
    squares = g.math("MULTIPLY", _squares(g, co), g.math("MULTIPLY", _panel(g, co), 1.6))
    plaque = _left(g, co, frame.GRIP_HALF - mm(1.2), "plaque", "plaque")
    return g.math("ADD", squares, g.math("MULTIPLY", plaque, MOULD))


EXTRAS = {"Slide": _slide, "Frame": _frame, "Sight": _sight}
HEIGHTS = {"Slide": _slide_height, "Frame": _frame_height}
PROPERTIES = {"G17_Slide": {"markings": 1}, "G17_Frame": {"pins": 1},
              "G17_Tang": {"pins": 1}, "G17_Grip": {"squares": 1, "plaque": 1}}


def set_properties():
    import bpy
    for ob_name, props in PROPERTIES.items():
        for k, v in props.items():
            bpy.data.objects[ob_name][k] = v


def name(finish):
    return PREFIX + "_" + finish


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def images():
    return markings.names()
