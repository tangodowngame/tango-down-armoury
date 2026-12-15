from weapon_kit import shading as kit
from weapon_kit.decal import project

from . import frame, markings
from .frame import Y, Z, mm

PREFIX = "USP"

FINISHES = {
    "Slide": {"base": (0.030, 0.031, 0.033), "rough": (0.50, 0.64), "metal": 0.2,
              "wear_col": (0.17, 0.17, 0.175), "wear_rough": 0.34, "wear": 0.55,
              "grime": 0.6, "peel": 0.2, "micro": "mottle"},
    "Barrel": kit.FINISHES["Blued"],
    "Frame": kit.FINISHES["Furniture"],
    "Steel": {"base": (0.06, 0.06, 0.062), "rough": (0.50, 0.66), "metal": 0.4,
              "wear_col": (0.16, 0.16, 0.165), "wear_rough": 0.34, "wear": 0.5,
              "grime": 0.6, "peel": 0.2, "micro": "mottle"},
    "Magazine": kit.FINISHES["Polymer"],
}


FRONT, REAR = (Y(170), Y(230)), (Y(940), Y(1005))
DOTS = ((0.0, Z(89.5), 0.3, FRONT), (mm(4.0), Z(85.0), 0.7, REAR),
        (-mm(4.0), Z(85.0), 0.7, REAR))
DOT_R = mm(1.0)
WHITE = (0.80, 0.80, 0.78)
RED = (0.55, 0.04, 0.03)
ENGRAVED = (0.010, 0.010, 0.011)
ENGRAVED_ROUGH = 0.7
LIP = (0.075, 0.075, 0.078)
LIP_OFFSET = mm(0.2)
ENGRAVE = 1.2
MOULD = 0.9
PANEL_Z = (Z(700), Z(345))
PLAQUE = (Y(845), Y(1010), Z(668), Z(615))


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


SOFT = mm(0.3)


def _inside(g, v, lo, hi, soft=SOFT):
    return g.math("MULTIPLY", g.ramp(v, lo - soft, lo + soft),
                  g.math("SUBTRACT", 1.0, g.ramp(v, hi - soft, hi + soft)))


def _dots(g, co):
    w, n = _world(g, co), _normal(g)
    total = None
    for x, z, facing, (y0, y1) in DOTS:
        d = g.node("ShaderNodeCombineXYZ", {"X": g.math("SUBTRACT", w["X"], x), "Y": 0.0,
                                            "Z": g.math("SUBTRACT", w["Z"], z)})
        dist = g.node("ShaderNodeVectorMath", {"Vector": d.outputs[0]},
                      operation="LENGTH").outputs["Value"]
        disc = g.math("SUBTRACT", 1.0, g.ramp(dist, DOT_R - mm(0.12), DOT_R + mm(0.12)))
        disc = g.math("MULTIPLY", disc, g.ramp(n["Y"], facing - 0.1, facing + 0.1))
        disc = g.math("MULTIPLY", disc, _inside(g, w["Y"], y0, y1))
        total = disc if total is None else g.math("MAXIMUM", total, disc)
    return g.math("MULTIPLY", total, g.ramp(g.attr("dots"), 0.4, 0.6))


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
    dots = _dots(g, co)

    def paint(col, rough, metal):
        return (g.mixc(dots, col, WHITE), g.mixf(dots, rough, 0.55),
                g.mixf(dots, metal, 0.0))
    return col, rough, wear, paint


def _stipple(g, co):
    w, n = _world(g, co), _normal(g)
    sides = g.ramp(g.math("ABSOLUTE", n["X"]), 0.7, 0.85)
    band = _inside(g, w["Z"], *PANEL_Z)
    y0, y1, z0, z1 = PLAQUE
    plaque = g.math("MULTIPLY", _inside(g, w["Y"], y0, y1), _inside(g, w["Z"], z0, z1))
    panel = g.math("MULTIPLY", g.math("MULTIPLY", sides, band), g.math("SUBTRACT", 1.0, plaque))
    return g.math("MULTIPLY", panel, g.ramp(g.attr("stipple"), 0.4, 0.6))


def _slide_height(g, co):
    return g.math("MULTIPLY", _slide_marks(g, co), -ENGRAVE)


def _frame(g, co, m, col, rough, wear):
    rough = g.math("ADD", rough, g.math("MULTIPLY", _stipple(g, co), 0.08), clamp=True)
    skin = frame.FRAME_HALF - mm(0.4)
    white = _left(g, co, skin, "lever_marks", "lever", "Green")
    red = _left(g, co, skin, "lever_marks", "lever", "Blue")

    def paint(col, rough, metal):
        col = g.mixc(white, col, WHITE)
        col = g.mixc(red, col, RED)
        painted = g.math("MAXIMUM", white, red)
        return col, g.mixf(painted, rough, 0.6), metal
    return col, rough, wear, paint


def _frame_height(g, co):
    cells = g.node("ShaderNodeTexVoronoi", {"Vector": co, "Scale": 1600.0, "Randomness": 0.7},
                   feature="SMOOTH_F1").outputs["Distance"]
    stipple = g.math("MULTIPLY", g.math("SUBTRACT", 0.25, cells),
                     g.math("MULTIPLY", _stipple(g, co), 1.4))
    plaque = _left(g, co, frame.GRIP_HALF - mm(1.0), "plaque", "plaque")
    return g.math("ADD", stipple, g.math("MULTIPLY", plaque, MOULD))


EXTRAS = {"Slide": _slide, "Frame": _frame}
HEIGHTS = {"Slide": _slide_height, "Frame": _frame_height}
PROPERTIES = {"USP_Sights": {"dots": 1}, "USP_Slide": {"markings": 1},
              "USP_Frame": {"lever_marks": 1}, "USP_Grip": {"stipple": 1, "plaque": 1}}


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
