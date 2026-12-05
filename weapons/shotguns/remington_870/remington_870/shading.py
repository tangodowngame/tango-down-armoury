import math

from weapon_kit import shading as kit
from weapon_kit.decal import project

from . import frame, markings
from .frame import R, mm

PREFIX = "R870"

FINISHES = {
    "Steel": kit.FINISHES["Blued"],
    "Alloy": kit.FINISHES["Anodised"],
    "Furniture": kit.FINISHES["Furniture"],
    "Rubber": kit.FINISHES["Rubber"],
}

ENGRAVED = (0.010, 0.010, 0.011)
ENGRAVED_ROUGH = 0.7
LIP = (0.075, 0.075, 0.078)
LIP_OFFSET = mm(0.2)
ENGRAVE = 1.2

PANEL_TIPS = (591.0, 712.0)
PANEL_CORNERS = (591.0, 712.0)
PANEL_ROWS = (45.0, 68.0)
RIB_PITCH = mm(4.8)
RIB = 1.0
SOFT = mm(0.3)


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


def _right(g, co, prop, decal, above=0.0):
    w, n = _world(g, co), _normal(g)
    z = g.math("ADD", w["Z"], above) if above else w["Z"]
    gate = g.math("MULTIPLY", g.ramp(g.math("MULTIPLY", n["X"], -1.0), 0.45, 0.6),
                  g.ramp(g.attr(prop), 0.4, 0.6))
    return project(g, markings.decal(decal), g.math("MULTIPLY", w["Y"], -1.0), z, gate)


def _barrel_marks(g, co, above=0.0):
    return _right(g, co, "markings", "barrel", above=above)


def _steel(g, co, m, col, rough, wear):
    mark = _barrel_marks(g, co)
    lip = g.math("MULTIPLY", _barrel_marks(g, co, LIP_OFFSET), g.math("SUBTRACT", 1.0, mark),
                 clamp=True)
    col = g.mixc(lip, col, LIP)
    col = g.mixc(mark, col, ENGRAVED)
    rough = g.mixf(mark, rough, ENGRAVED_ROUGH)
    wear = g.math("MULTIPLY", wear, g.math("SUBTRACT", 1.0, mark))
    return col, rough, wear, None


def _steel_height(g, co):
    return g.math("MULTIPLY", _barrel_marks(g, co), -ENGRAVE)


def _panel(g, co):
    w, n = _world(g, co), _normal(g)
    mid = sum(PANEL_ROWS) / 2
    (y_rt, _), (y_ft, _) = R(PANEL_TIPS[0], mid), R(PANEL_TIPS[1], mid)
    (y_rc, z_top), (y_fc, z_bot) = R(PANEL_CORNERS[0], PANEL_ROWS[0]), \
        R(PANEL_CORNERS[1], PANEL_ROWS[1])
    zc, hz = (z_top + z_bot) / 2, (z_top - z_bot) / 2
    t = g.math("MINIMUM", g.math("DIVIDE", g.math("ABSOLUTE", g.math("SUBTRACT", w["Z"], zc)),
                                 hz), 1.0)
    rear = g.math("ADD", y_rt, g.math("MULTIPLY", t, y_rc - y_rt))
    front = g.math("ADD", y_ft, g.math("MULTIPLY", t, y_fc - y_ft))
    inside_y = g.math("MULTIPLY", g.ramp(g.math("SUBTRACT", w["Y"], front), -SOFT, SOFT),
                      g.ramp(g.math("SUBTRACT", rear, w["Y"]), -SOFT, SOFT))
    inside_z = kit.band(g, w["Z"], z_bot, z_top, SOFT)
    sides = g.ramp(g.math("ABSOLUTE", n["X"]), 0.5, 0.65)
    panel = g.math("MULTIPLY", g.math("MULTIPLY", inside_y, inside_z), sides)
    return g.math("MULTIPLY", panel, g.ramp(g.attr("ribs"), 0.4, 0.6))


def _furniture(g, co, m, col, rough, wear):
    rough = g.math("ADD", rough, g.math("MULTIPLY", _panel(g, co), 0.06), clamp=True)
    return col, rough, wear, None


def _furniture_height(g, co):
    w = _world(g, co)
    wave = g.math("SINE", g.math("MULTIPLY", w["Y"], 2 * math.pi / RIB_PITCH))
    grooves = g.ramp(wave, -0.25, 0.25)
    return g.math("MULTIPLY", g.math("MULTIPLY", grooves, -RIB), _panel(g, co))


EXTRAS = {"Steel": _steel, "Furniture": _furniture}
HEIGHTS = {"Steel": _steel_height, "Furniture": _furniture_height}
PROPERTIES = {"R870_Barrel": {"markings": 1}, "R870_Forend": {"ribs": 1}}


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
